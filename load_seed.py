"""Deterministic database seed loader for SeatDesk."""
import bcrypt

import seed_data
from db import Base, SessionLocal, engine
from models import Booking, Ledger, Route, Trip, User


def load():
    """Drop and recreate all tables, then load deterministic seed data."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    data = seed_data.build()
    demo_password_bytes = data["demo_password"].encode("utf-8")

    db = SessionLocal()
    try:
        for row in data["users"]:
            password_hash = bcrypt.hashpw(demo_password_bytes, bcrypt.gensalt()).decode("utf-8")
            db.add(
                User(
                    id=row["id"],
                    email=row["email"],
                    password_hash=password_hash,
                    full_name=row["full_name"],
                    role=row["role"],
                )
            )
        db.flush()

        for row in data["routes"]:
            db.add(
                Route(
                    id=row["id"],
                    origin=row["origin"],
                    destination=row["destination"],
                    distance_km=row["distance_km"],
                )
            )
        db.flush()

        for row in data["trips"]:
            db.add(
                Trip(
                    id=row["id"],
                    route_id=row["route_id"],
                    operator=row["operator"],
                    departure_at=row["departure_at"],
                    bus_type=row["bus_type"],
                    fare_inr=row["fare_inr"],
                    total_seats=row["total_seats"],
                )
            )
        db.flush()

        for row in data["bookings"]:
            db.add(
                Booking(
                    id=row["id"],
                    trip_id=row["trip_id"],
                    passenger_id=row["passenger_id"],
                    seats=row["seats"],
                    amount_inr=row["amount_inr"],
                    status=row["status"],
                    created_at=row["created_at"],
                )
            )
        db.flush()

        for row in data["ledger"]:
            db.add(
                Ledger(
                    booking_id=row["booking_id"],
                    entry_type=row["entry_type"],
                    amount_inr=row["amount_inr"],
                )
            )

        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

    return {
        "users": len(data["users"]),
        "routes": len(data["routes"]),
        "trips": len(data["trips"]),
        "bookings": len(data["bookings"]),
        "ledger": len(data["ledger"]),
    }


if __name__ == "__main__":
    counts = load()
    print(
        f"loaded: users={counts['users']} routes={counts['routes']} "
        f"trips={counts['trips']} bookings={counts['bookings']} ledger={counts['ledger']}"
    )
