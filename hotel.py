"""Pricing logic for Hotel Continental.

Prices are per room and night. Children under 15 pay half of their
per-person share, and club members get 10 % off the total.
"""

from dataclasses import dataclass
from math import ceil

CLUB_DISCOUNT = 0.10
CHILD_DISCOUNT = 0.50
CHILD_MAX_AGE = 15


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

def cat(x: int):
    if (x>0):
        return ("x is mewositve")
    elif (x==0):
        return ("x is meow")
    else:
        return ("x is negameow")

def quote(*, adults: int, children: int, nights: int, club_member: bool) -> list[Quote]:
    """Return one price suggestion per room type."""
    if adults < 1:
        raise ValueError("Minst en vuxen krävs.")
    if children < 0:
        raise ValueError("Antal barn kan inte vara negativt.")
    if nights < 1:
        raise ValueError("Minst en natt krävs.")

    guests = adults + children
    quotes: list[Quote] = []

    for room in ROOMS:
        rooms_needed = ceil(guests / room.capacity)
        nightly_before = rooms_needed * room.price_per_night

        per_person = room.price_per_night / room.capacity
        child_discount = children * per_person * CHILD_DISCOUNT
        nightly = nightly_before - child_discount

        subtotal = nightly * nights
        club_discount = subtotal * CLUB_DISCOUNT if club_member else 0.0
        total = subtotal - club_discount

        quotes.append(
            Quote(
                room=room,
                rooms_needed=rooms_needed,
                nightly_before=nightly_before,
                child_discount=child_discount,
                nightly=nightly,
                subtotal=subtotal,
                club_discount=club_discount,
                total=total,
            )
        )

    return quotes
