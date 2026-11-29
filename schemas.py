"""Pydantic v2 request and response schemas for SeatDesk API."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RegisterRequest(BaseModel):
    """Registration payload. Role is never accepted from the client."""

    model_config = ConfigDict(extra="forbid")

    email: str = Field(min_length=1)
    password: str
    full_name: str = Field(min_length=1)

    @field_validator("email", "full_name")
    @classmethod
    def _strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank")
        return cleaned

    @field_validator("password")
    @classmethod
    def _validate_password_bounds(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters")
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must not exceed 72 bytes")
        return value


class LoginRequest(BaseModel):
    """JSON login payload."""

    email: str
    password: str


class TokenResponse(BaseModel):
    """Bearer JWT response returned on register and login."""

    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    """Public user representation (never includes password_hash)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: str


class TripOut(BaseModel):
    """Serialized trip item with route details and remaining seats."""

    id: int
    origin: str
    destination: str
    operator: str
    departure_at: str
    bus_type: str
    fare_inr: int
    seats_left: int


class TripPage(BaseModel):
    """Paginated trip listing response."""

    items: list[TripOut]
    total: int
    page: int
    limit: int


class BookingCreateRequest(BaseModel):
    """Booking creation payload."""

    trip_id: int
    seats: int = Field(ge=1, le=6)


class BookingOut(BaseModel):
    """Serialized booking record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    trip_id: int
    passenger_id: int
    seats: int
    amount_inr: int
    status: str
    created_at: str


class BookingPage(BaseModel):
    """Paginated booking listing response."""

    items: list[BookingOut]
    total: int
    page: int
    limit: int


class BookingStatusUpdateRequest(BaseModel):
    """Booking lifecycle transition payload."""

    status: Literal["boarded", "completed"]


class BookingCancelResponse(BaseModel):
    """Booking cancellation and refund summary."""

    id: int
    status: str
    refund_inr: int


class OperatorSummaryResponse(BaseModel):
    """Operator revenue, booking status counts, and busiest route."""

    revenue_inr: int
    bookings_by_status: dict[str, int]
    busiest_route: str | None
    busiest_route_seats: int


class ReleaseStaleHoldsResponse(BaseModel):
    """Summary of stale held bookings released by an operator."""

    released: int
    booking_ids: list[int]


class TimetableItem(BaseModel):
    """Combined operator timetable entry for a route."""

    trip_id: int
    operator: str
    departure_at: str


class TripQuery(BaseModel):
    """Structured trip-search filters extracted from natural language."""

    origin: str | None = None
    destination: str | None = None
    max_fare_inr: int | None = None
    bus_type: str | None = None


class AISearchRequest(BaseModel):
    """Natural-language trip search request payload."""

    query: str


class AISearchResponse(BaseModel):
    """Natural-language trip search response with parsed filters and top 5 trips."""

    parsed: TripQuery
    total: int
    trips: list[TripOut]


class AdvisoryOut(BaseModel):
    """Ranked advisory search result item."""

    id: int
    title: str
    score: float
