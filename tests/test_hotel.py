"""Tests for the Hotel Continental pricing logic."""

import pytest

from hotel import (
    MAX_ADULTS,
    MAX_CHILDREN,
    MAX_NIGHTS,
    ROOMS,
    BookingError,
    cheapest,
    quote,
)


def test_cheapest_option_is_the_deluxe_room_with_club_discount():
    quotes = quote(adults=2, children=1, children_get_own_room=True, nights=3, club_member=True)
    best = cheapest(quotes)
    assert best.room.key == "deluxe"
    assert best.total == pytest.approx(4938.75)


def test_child_under_15_pays_half_price():
    quotes = quote(adults=2, children=1, children_get_own_room=True, nights=1, club_member=False)
    deluxe = _find(quotes, "deluxe")
    assert deluxe.child_discount == pytest.approx(365.83, abs=0.01)
    assert deluxe.total == pytest.approx(1829.17, abs=0.01)


def test_club_member_gets_ten_percent_off():
    quotes = quote(adults=1, children=0, children_get_own_room=False, nights=3, club_member=True)
    single = _find(quotes, "enkel")
    assert single.subtotal == 2385
    assert single.club_discount == pytest.approx(238.5)
    assert single.total == pytest.approx(2146.5)


def test_double_room_is_cheaper_than_two_singles():
    quotes = quote(adults=2, children=0, children_get_own_room=False, nights=1, club_member=False)
    double = _find(quotes, "dubbel")
    single = _find(quotes, "enkel")
    assert single.rooms_needed == 2
    assert double.total == 1495
    assert double.total < single.total


def test_guests_without_membership_get_no_discount():
    quotes = quote(adults=1, children=0, children_get_own_room=False, nights=3, club_member=False)
    assert _find(quotes, "enkel").club_discount == 0


@pytest.mark.parametrize(
    "adults, children, nights",
    [(0, 0, 1), (1, -1, 1), (1, 0, 0)],
)
def test_invalid_input_is_rejected(adults, children, nights):
    with pytest.raises(BookingError):
        quote(adults=adults, children=children, children_get_own_room=False, nights=nights, club_member=False)


@pytest.mark.parametrize(
    "adults, children, nights",
    [
        (MAX_ADULTS + 1, 0, 1),
        (1, MAX_CHILDREN + 1, 1),
        (1, 0, MAX_NIGHTS + 1),
    ],
)
def test_out_of_range_input_is_rejected(adults, children, nights):
    with pytest.raises(BookingError):
        quote(adults=adults, children=children, children_get_own_room=False, nights=nights, club_member=False)


def test_large_party_needs_more_rooms():
    quotes = quote(adults=4, children=0, children_get_own_room=False, nights=1, club_member=False)
    assert _find(quotes, "enkel").rooms_needed == 4
    assert _find(quotes, "dubbel").rooms_needed == 2
    assert _find(quotes, "deluxe").rooms_needed == 2


def test_one_adult_two_nights_in_a_single_room():
    quotes = quote(adults=1, children=0, children_get_own_room=False, nights=2, club_member=False)
    single = _find(quotes, "enkel")
    assert single.rooms_needed == 1
    assert single.total == 1590


def test_one_quote_per_room_type():
    quotes = quote(adults=2, children=0, children_get_own_room=False, nights=1, club_member=False)
    assert {q.room.key for q in quotes} == {room.key for room in ROOMS}


def test_children_get_own_room_when_checked():
    quotes = quote(adults=2, children=1, children_get_own_room=True, nights=1, club_member=False)
    # 2 adults + 1 child = 3 guests, each needs a room in single rooms
    double = _find(quotes, "dubbel")
    single = _find(quotes, "enkel")
    assert double.rooms_needed == 2
    assert single.rooms_needed == 3


def _find(quotes, key):
    """Return the quote for the given room key."""
    return next(q for q in quotes if q.room.key == key)
