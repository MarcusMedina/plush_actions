"""Tests for the Hotel Continental pricing logic."""

import pytest

from hotel import ROOMS, cat, quote


def find(quotes, key):
    return next(q for q in quotes if q.room.key == key)


def test_one_adult_two_nights_in_a_single_room():
    quotes = quote(adults=1, children=0, nights=2, club_member=False)
    single = find(quotes, "enkel")
    assert single.rooms_needed == 1
    assert single.total == 1590


@pytest.mark.parametrize(
    "value, expected",
    [
        (5, "x is mewositve"),
        (0, "x is meow"),
        (-3, "x is negameow"),
    ],
)
def test_cat_function(value, expected):
    assert cat(value) == expected


def test_double_room_is_cheaper_than_two_singles():
    quotes = quote(adults=2, children=0, nights=1, club_member=False)
    double = find(quotes, "dubbel")
    single = find(quotes, "enkel")
    assert single.rooms_needed == 2
    assert double.total == 1495
    assert double.total < single.total


def test_child_under_15_pays_half_price():
    quotes = quote(adults=2, children=1, nights=1, club_member=False)
    deluxe = find(quotes, "deluxe")
    per_person = deluxe.room.price_per_night / deluxe.room.capacity
    assert deluxe.child_discount == pytest.approx(per_person * 0.5)
    assert deluxe.total == pytest.approx(deluxe.nightly_before - per_person * 0.5)


def test_club_member_gets_ten_percent_off():
    quotes = quote(adults=1, children=0, nights=3, club_member=True)
    single = find(quotes, "enkel")
    assert single.subtotal == 2385
    assert single.club_discount == pytest.approx(238.5)
    assert single.total == pytest.approx(2146.5)


def test_guests_without_membership_get_no_discount():
    quotes = quote(adults=1, children=0, nights=3, club_member=False)
    assert find(quotes, "enkel").club_discount == 0


def test_large_party_needs_more_rooms():
    quotes = quote(adults=4, children=0, nights=1, club_member=False)
    assert find(quotes, "enkel").rooms_needed == 4
    assert find(quotes, "dubbel").rooms_needed == 2
    assert find(quotes, "deluxe").rooms_needed == 2


def test_one_quote_per_room_type():
    quotes = quote(adults=2, children=0, nights=1, club_member=False)
    assert [q.room.key for q in quotes] == [room.key for room in ROOMS]


def test_cheapest_option_matches_the_ui_example():
    quotes = quote(adults=2, children=1, nights=3, club_member=True)
    cheapest = min(quotes, key=lambda q: q.total)
    assert cheapest.room.key == "deluxe"
    assert cheapest.total == pytest.approx(4938.75)


@pytest.mark.parametrize(
    "adults, children, nights",
    [(0, 0, 1), (1, -1, 1), (1, 0, 0)],
)
def test_invalid_input_is_rejected(adults, children, nights):
    with pytest.raises(ValueError):
        quote(adults=adults, children=children, nights=nights, club_member=False)
