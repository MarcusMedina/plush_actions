"""Pricing logic for Hotel Continental.

Prices are per room and night. Children under 15 pay half of their
per-person share, and club members get 10 % off the total.
"""

from dataclasses import dataclass
from math import ceil

CLUB_DISCOUNT = 0.10
CHILD_DISCOUNT = 0.50
MAX_ADULTS = 12
MAX_CHILDREN = 12
MAX_NIGHTS = 30

ADULTS_REQUIRED = "adults_required"
ADULTS_TOO_MANY = "adults_too_many"
CHILDREN_NEGATIVE = "children_negative"
CHILDREN_TOO_MANY = "children_too_many"
NIGHTS_REQUIRED = "nights_required"
NIGHTS_TOO_MANY = "nights_too_many"


class BookingError(ValueError):
    """Raised when a booking request is invalid.

    The message is a machine-readable code so the domain stays free of
    user-facing copy; the web layer maps codes to display text.
    """

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Room:
    key: str
    name: str
    capacity: int
    price_per_night: int  # SEK, per room and night


ROOMS = (
    Room("enkel", "Enkelrum", 1, 795),
    Room("dubbel", "Dubbelrum", 2, 1495),
    Room("deluxe", "Deluxerum", 3, 2195),
)


@dataclass(frozen=True)
class Quote:
    room: Room
    rooms_needed: int
    nightly_before: float
    child_discount: float
    nightly: float
    subtotal: float
    club_discount: float
    total: float


def cheapest(quotes: list[Quote]) -> Quote:
    """Return the quote with the lowest total."""
    return min(quotes, key=lambda q: q.total)


def quote(*, adults: int, children: int, nights: int, club_member: bool) -> list[Quote]:
    """Return one price suggestion per room type."""
    _validate(adults=adults, children=children, nights=nights)
    guests = adults + children

    return [
        _quote_for_room(
            room,
            adults=adults,
            children=children,
            guests=guests,
            nights=nights,
            club_member=club_member,
        )
        for room in ROOMS
    ]


def _quote_for_room(
    room: Room,
    *,
    adults: int,
    children: int,
    guests: int,
    nights: int,
    club_member: bool,
) -> Quote:
    rooms_needed = ceil(guests / room.capacity)
    nightly_before = rooms_needed * room.price_per_night

    per_person = room.price_per_night / room.capacity
    child_discount = children * per_person * CHILD_DISCOUNT
    nightly = nightly_before - child_discount

    subtotal = nightly * nights
    club_discount = subtotal * CLUB_DISCOUNT if club_member else 0.0

    return Quote(
        room=room,
        rooms_needed=rooms_needed,
        nightly_before=nightly_before,
        child_discount=child_discount,
        nightly=nightly,
        subtotal=subtotal,
        club_discount=club_discount,
        total=subtotal - club_discount,
    )


def _validate(*, adults: int, children: int, nights: int) -> None:
    if adults < 1:
        raise BookingError(ADULTS_REQUIRED)
    if adults > MAX_ADULTS:
        raise BookingError(ADULTS_TOO_MANY)
    if children < 0:
        raise BookingError(CHILDREN_NEGATIVE)
    if children > MAX_CHILDREN:
        raise BookingError(CHILDREN_TOO_MANY)
    if nights < 1:
        raise BookingError(NIGHTS_REQUIRED)
    if nights > MAX_NIGHTS:
        raise BookingError(NIGHTS_TOO_MANY)
