"""SeatDesk FastAPI application: health, auth, trips, bookings, and operator desk."""
import logging
import time
from datetime import datetime, timedelta

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from advisories import ADVISORIES
from algo import cosine_similarity, merge_sorted
from db import get_db
from llm_client import extract_trip_query
from mock_llm import mock_embed
from models import Booking, Ledger, Route, Trip, User
from schemas import (
    AdvisoryOut,
    AISearchRequest,
    AISearchResponse,
    BookingCancelResponse,
    BookingCreateRequest,
    BookingOut,
    BookingPage,
    BookingStatusUpdateRequest,
    LoginRequest,
    OperatorSummaryResponse,
    RegisterRequest,
    ReleaseStaleHoldsResponse,
    TimetableItem,
    TokenResponse,
    TripOut,
    TripPage,
    UserOut,
)
from security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)
from seed_data import DESK_NOW, FMT, hours_until

logger = logging.getLogger("seatdesk")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False

app = FastAPI(title="SeatDesk API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "https://seatdesk-1-quqj.onrender.com",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_and_log(request: Request, call_next):
    """Measure request duration, attach X-Process-Time header, and log one line."""
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    response.headers["X-Process-Time"] = f"{elapsed:.6f}"
    logger.info("%s %s -> %s (%.6fs)", request.method, request.url.path, response.status_code, elapsed)
    return response


def _write_booking_notification(booking_id: int, trip_id: int, passenger_id: int, seats: int) -> None:
    """Append a single booking notification line after the response is sent."""
    with open("notifications.log", "a", encoding="utf-8") as log_file:
        log_file.write(
            f"booking {booking_id}: trip={trip_id} passenger={passenger_id} "
            f"seats={seats} created_at={DESK_NOW}\n"
        )


def _get_booked_seats_map(db: Session, trip_ids: list[int]) -> dict[int, int]:
    """Return non-cancelled booked seat totals keyed by trip_id."""
    if not trip_ids:
        return {}
    rows = db.execute(
        select(Booking.trip_id, func.coalesce(func.sum(Booking.seats), 0))
        .where(
            Booking.trip_id.in_(trip_ids),
            Booking.status.in_(("held", "confirmed", "boarded", "completed")),
        )
        .group_by(Booking.trip_id)
    ).all()
    return {trip_id: int(seats) for trip_id, seats in rows}


def _trip_to_out(trip: Trip, booked_seats: int) -> TripOut:
    """Convert a Trip ORM instance and booked seat count into TripOut."""
    return TripOut(
        id=trip.id,
        origin=trip.route.origin,
        destination=trip.route.destination,
        operator=trip.operator,
        departure_at=trip.departure_at,
        bus_type=trip.bus_type,
        fare_inr=trip.fare_inr,
        seats_left=trip.total_seats - booked_seats,
    )


@app.get("/health")
def health_check():
    """Simple liveness endpoint."""
    return {"status": "ok"}


@app.post("/auth/register", status_code=status.HTTP_201_CREATED, response_model=TokenResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new passenger account and return an access token."""
    existing = db.execute(select(User).where(User.email == payload.email)).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        role="passenger",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id, user.role)
    return TokenResponse(access_token=token)


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate an existing user and return an access token."""
    user = db.execute(select(User).where(User.email == payload.email)).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong email or password",
        )
    token = create_access_token(user.id, user.role)
    return TokenResponse(access_token=token)


@app.get("/auth/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    """Return the signed-in user's public profile."""
    return current_user


def _query_trips(
    db: Session,
    *,
    origin: str | None = None,
    destination: str | None = None,
    bus_type: str | None = None,
    max_fare: int | None = None,
    offset: int = 0,
    limit: int = 10,
) -> tuple[list[TripOut], int]:
    """Filter upcoming (>= DESK_NOW) trips, sort by id, and return page items and total."""
    filters = [Trip.departure_at >= DESK_NOW]
    if origin is not None:
        filters.append(func.lower(Route.origin) == origin.lower())
    if destination is not None:
        filters.append(func.lower(Route.destination) == destination.lower())
    if bus_type is not None:
        filters.append(func.lower(Trip.bus_type) == bus_type.lower())
    if max_fare is not None:
        filters.append(Trip.fare_inr <= max_fare)

    total = db.execute(
        select(func.count(Trip.id)).join(Route).where(*filters)
    ).scalar_one()

    trips = db.execute(
        select(Trip)
        .join(Route)
        .options(joinedload(Trip.route))
        .where(*filters)
        .order_by(Trip.id.asc())
        .offset(offset)
        .limit(limit)
    ).scalars().all()

    booked_map = _get_booked_seats_map(db, [t.id for t in trips])
    items = [_trip_to_out(t, booked_map.get(t.id, 0)) for t in trips]
    return items, int(total)


@app.get("/trips", response_model=TripPage)
def list_trips(
    origin: str | None = None,
    destination: str | None = None,
    bus_type: str | None = None,
    max_fare: int | None = Query(default=None, gt=0),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """List upcoming trips (>= DESK_NOW) with optional filters and pagination."""
    items, total = _query_trips(
        db,
        origin=origin,
        destination=destination,
        bus_type=bus_type,
        max_fare=max_fare,
        offset=(page - 1) * limit,
        limit=limit,
    )
    return TripPage(items=items, total=total, page=page, limit=limit)


@app.get("/trips/{trip_id}", response_model=TripOut)
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    """Return details for a single trip (including departed trips)."""
    trip = db.execute(
        select(Trip).options(joinedload(Trip.route)).where(Trip.id == trip_id)
    ).scalar_one_or_none()
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    booked_map = _get_booked_seats_map(db, [trip.id])
    return _trip_to_out(trip, booked_map.get(trip.id, 0))


@app.post("/bookings", status_code=status.HTTP_201_CREATED, response_model=BookingOut)
def create_booking(
    payload: BookingCreateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_roles("passenger")),
    db: Session = Depends(get_db),
):
    """Hold seats for an authenticated passenger on an upcoming trip."""
    trip = db.get(Trip, payload.trip_id)
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    if trip.departure_at < DESK_NOW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot book a departed trip",
        )

    booked_map = _get_booked_seats_map(db, [trip.id])
    seats_left = trip.total_seats - booked_map.get(trip.id, 0)
    if payload.seats > seats_left:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Only {seats_left} seats left",
        )

    booking = Booking(
        trip_id=trip.id,
        passenger_id=current_user.id,
        seats=payload.seats,
        amount_inr=trip.fare_inr * payload.seats,
        status="held",
        created_at=DESK_NOW,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)

    background_tasks.add_task(
        _write_booking_notification,
        booking.id,
        booking.trip_id,
        booking.passenger_id,
        booking.seats,
    )
    return booking


@app.get("/bookings", response_model=BookingPage)
def list_bookings(
    status_param: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(require_roles("passenger", "operator")),
    db: Session = Depends(get_db),
):
    """List bookings (own for passenger, all for operator; conductors get 403)."""
    filters = []
    if current_user.role == "passenger":
        filters.append(Booking.passenger_id == current_user.id)
    if status_param is not None:
        filters.append(Booking.status == status_param)

    total = db.execute(select(func.count(Booking.id)).where(*filters)).scalar_one()
    bookings = db.execute(
        select(Booking)
        .where(*filters)
        .order_by(Booking.id.asc())
        .offset((page - 1) * limit)
        .limit(limit)
    ).scalars().all()
    return BookingPage(items=bookings, total=total, page=page, limit=limit)


@app.post("/bookings/{booking_id}/pay", response_model=BookingOut)
def pay_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Confirm a held booking for its owning passenger and record a ledger charge."""
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if current_user.role != "passenger" or booking.passenger_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to pay for this booking",
        )
    if booking.status != "held":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only held bookings can be paid",
        )

    booking.status = "confirmed"
    db.add(Ledger(booking_id=booking.id, entry_type="charge", amount_inr=booking.amount_inr))
    db.commit()
    db.refresh(booking)
    return booking


@app.patch("/bookings/{booking_id}/status", response_model=BookingOut)
def update_booking_status(
    booking_id: int,
    payload: BookingStatusUpdateRequest,
    current_user: User = Depends(require_roles("operator", "conductor")),
    db: Session = Depends(get_db),
):
    """Advance booking status along confirmed -> boarded -> completed."""
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    allowed_next = {"confirmed": "boarded", "boarded": "completed"}
    if allowed_next.get(booking.status) != payload.status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot change status from {booking.status} to {payload.status}",
        )

    booking.status = payload.status
    db.commit()
    db.refresh(booking)
    return booking


@app.post("/bookings/{booking_id}/cancel", response_model=BookingCancelResponse)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cancel a held or confirmed booking for its owning passenger with tiered refund."""
    booking = db.execute(
        select(Booking).options(joinedload(Booking.trip)).where(Booking.id == booking_id)
    ).scalar_one_or_none()
    if booking is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if current_user.role != "passenger" or booking.passenger_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this booking",
        )
    if booking.status not in ("held", "confirmed"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking cannot be cancelled",
        )

    refund_inr = 0
    if booking.status == "confirmed":
        hours_left = hours_until(booking.trip.departure_at, DESK_NOW)
        pct = 90 if hours_left >= 24 else (50 if hours_left >= 12 else 0)
        refund_inr = booking.amount_inr * pct // 100
        if refund_inr > 0:
            db.add(Ledger(booking_id=booking.id, entry_type="refund", amount_inr=refund_inr))

    booking.status = "cancelled"
    db.commit()
    return BookingCancelResponse(id=booking.id, status="cancelled", refund_inr=refund_inr)


@app.get("/operator/summary", response_model=OperatorSummaryResponse)
def operator_summary(
    current_user: User = Depends(require_roles("operator")),
    db: Session = Depends(get_db),
):
    """Return net revenue, non-zero status counts, and busiest route for operators."""
    ledger_totals = db.execute(
        select(Ledger.entry_type, func.coalesce(func.sum(Ledger.amount_inr), 0))
        .group_by(Ledger.entry_type)
    ).all()
    ledger_map = {entry_type: int(total) for entry_type, total in ledger_totals}
    revenue_inr = ledger_map.get("charge", 0) - ledger_map.get("refund", 0)

    status_rows = db.execute(
        select(Booking.status, func.count(Booking.id)).group_by(Booking.status)
    ).all()
    bookings_by_status = {row_status: int(cnt) for row_status, cnt in status_rows if cnt > 0}

    busiest_row = db.execute(
        select(
            Route.origin,
            Route.destination,
            func.coalesce(func.sum(Booking.seats), 0).label("seat_total"),
        )
        .join(Trip, Trip.route_id == Route.id)
        .join(Booking, Booking.trip_id == Trip.id)
        .where(Booking.status != "cancelled")
        .group_by(Route.id, Route.origin, Route.destination)
        .order_by(func.sum(Booking.seats).desc(), Route.id.asc())
        .limit(1)
    ).first()

    if busiest_row is None:
        busiest_route = None
        busiest_route_seats = 0
    else:
        busiest_route = f"{busiest_row.origin} to {busiest_row.destination}"
        busiest_route_seats = int(busiest_row.seat_total)

    return OperatorSummaryResponse(
        revenue_inr=revenue_inr,
        bookings_by_status=bookings_by_status,
        busiest_route=busiest_route,
        busiest_route_seats=busiest_route_seats,
    )


@app.post("/operator/release-stale-holds", response_model=ReleaseStaleHoldsResponse)
def release_stale_holds(
    current_user: User = Depends(require_roles("operator")),
    db: Session = Depends(get_db),
):
    """Cancel all held bookings older than 15 minutes at DESK_NOW without ledger rows."""
    cutoff = (datetime.strptime(DESK_NOW, FMT) - timedelta(minutes=15)).strftime(FMT)
    stale_bookings = db.execute(
        select(Booking)
        .where(Booking.status == "held", Booking.created_at < cutoff)
        .order_by(Booking.id.asc())
    ).scalars().all()

    booking_ids = [b.id for b in stale_bookings]
    for booking in stale_bookings:
        booking.status = "cancelled"
    db.commit()
    return ReleaseStaleHoldsResponse(released=len(booking_ids), booking_ids=booking_ids)


@app.get("/routes/{route_id}/timetable", response_model=list[TimetableItem])
def get_route_timetable(
    route_id: int,
    operator_a: str,
    operator_b: str,
    db: Session = Depends(get_db),
):
    """Return upcoming trips on a route for two operators merged by departure_at."""
    route = db.get(Route, route_id)
    if route is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Route not found")

    trips_a = db.execute(
        select(Trip)
        .where(
            Trip.route_id == route_id,
            Trip.departure_at >= DESK_NOW,
            Trip.operator == operator_a,
        )
        .order_by(Trip.departure_at.asc())
    ).scalars().all()

    trips_b = db.execute(
        select(Trip)
        .where(
            Trip.route_id == route_id,
            Trip.departure_at >= DESK_NOW,
            Trip.operator == operator_b,
        )
        .order_by(Trip.departure_at.asc())
    ).scalars().all()

    list_a = [
        {"trip_id": t.id, "operator": t.operator, "departure_at": t.departure_at}
        for t in trips_a
    ]
    list_b = [
        {"trip_id": t.id, "operator": t.operator, "departure_at": t.departure_at}
        for t in trips_b
    ]
    return merge_sorted(list_a, list_b, key=lambda item: item["departure_at"])


@app.post("/ai/search", response_model=AISearchResponse)
def ai_search(payload: AISearchRequest, db: Session = Depends(get_db)):
    """Parse natural-language trip query and return total + first 5 matching trips."""
    try:
        parsed = extract_trip_query(payload.query)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not understand trip search query",
        )

    trips, total = _query_trips(
        db,
        origin=parsed.origin,
        destination=parsed.destination,
        bus_type=parsed.bus_type,
        max_fare=parsed.max_fare_inr,
        offset=0,
        limit=5,
    )
    return AISearchResponse(parsed=parsed, total=total, trips=trips)


ADVISORY_EMBEDDINGS = [
    (doc["id"], doc["title"], mock_embed(f"{doc['title']} {doc['text']}"))
    for doc in ADVISORIES
]


@app.get("/advisories/search", response_model=list[AdvisoryOut])
def search_advisories(
    q: str = Query(min_length=3),
    top_k: int = Query(default=3, ge=1, le=8),
):
    """Rank advisory documents by cosine similarity against query embedding."""
    query_vec = mock_embed(q)
    scored = []
    for doc_id, title, doc_vec in ADVISORY_EMBEDDINGS:
        score = round(cosine_similarity(query_vec, doc_vec), 4)
        scored.append((score, doc_id, title))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [
        AdvisoryOut(id=doc_id, title=title, score=score)
        for score, doc_id, title in scored[:top_k]
    ]
