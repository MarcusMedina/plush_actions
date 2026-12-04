"""Tests for the Hotel Continental web app."""

import html

import pytest
from webtest import TestApp

from app import ERROR_MESSAGES, PARSE_ERROR, app, kr
from hotel import (
    ADULTS_REQUIRED,
    CHILDREN_NEGATIVE,
    NIGHTS_REQUIRED,
    cheapest,
    quote,
)


@pytest.fixture
def client():
    return TestApp(app)


def _decoded(response) -> str:
    """Return the response body with HTML entities resolved."""
    return html.unescape(response.text)


def test_best_price_badge_and_discount_rows(client):
    response = client.post(
        "/", {"adults": "2", "children": "1", "nights": "3", "club": "on"}
    )
    assert response.status_int == 200
    assert "Bäst pris" in _decoded(response)
    assert "Barnrabatt" in response.text
    assert "Klubbrabatt" in response.text


def test_blank_field_shows_friendly_error(client):
    response = client.post("/", {"adults": "", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert PARSE_ERROR in response.text


def test_error_for_invalid_numbers(client):
    response = client.post("/", {"adults": "abc", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert PARSE_ERROR in response.text


def test_error_for_zero_adults(client):
    response = client.post("/", {"adults": "0", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert ERROR_MESSAGES[ADULTS_REQUIRED] in response.text


def test_float_field_shows_friendly_error(client):
    response = client.post("/", {"adults": "2.5", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert PARSE_ERROR in response.text


def test_form_values_are_preserved_after_error(client):
    response = client.post("/", {"adults": "abc", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert 'value="abc"' in response.text


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_int == 200
    assert "Hotel Continental" in response.text


def test_huge_numbers_show_friendly_error(client):
    response = client.post("/", {"adults": "9" * 400, "children": "0", "nights": "1"})
    assert response.status_int == 200
    assert "För många vuxna" in response.text


def test_missing_fields_fall_back_to_defaults(client):
    response = client.post("/", {})
    assert response.status_int == 200
    assert "2 gäster" in response.text


def test_negative_children_show_friendly_error(client):
    response = client.post("/", {"adults": "2", "children": "-1", "nights": "2"})
    assert response.status_int == 200
    assert ERROR_MESSAGES[CHILDREN_NEGATIVE] in response.text


def test_no_discount_rows_without_membership_or_children(client):
    response = client.post("/", {"adults": "1", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert "Klubbrabatt" not in response.text
    assert "Barnrabatt" not in response.text


def test_booking_shows_best_price_for_two_adults_and_one_child(client):
    response = client.post(
        "/", {"adults": "2", "children": "1", "nights": "3", "club": "on"}
    )
    assert response.status_int == 200
    best = cheapest(quote(adults=2, children=1, children_get_own_room=False, nights=3, club_member=True))
    assert "Deluxerum" in response.text
    assert kr(best.total) in response.text


def test_room_count_note_for_large_party(client):
    response = client.post("/", {"adults": "4", "children": "0", "nights": "1"})
    assert response.status_int == 200
    assert "rum behövs" in _decoded(response)


def test_children_get_own_room_shows_separate_rooms(client):
    response = client.post(
        "/", {"adults": "2", "children": "1", "nights": "1", "children_get_own_room": "on"}
    )
    assert response.status_int == 200
    # With children_get_own_room=True: 1 double room for adults + 1 single room for child
    assert "1 person per rum" in response.text


def test_singular_labels_for_one_guest_and_one_night(client):
    response = client.post("/", {"adults": "1", "children": "0", "nights": "1"})
    assert response.status_int == 200
    assert "1 gäst" in response.text
    assert "1 natt" in response.text
    assert "1 person per rum" in response.text


def test_static_css_is_served(client):
    response = client.get("/static/style.css")
    assert response.status_int == 200
    assert "text/css" in response.content_type


def test_whitespace_field_shows_friendly_error(client):
    response = client.post("/", {"adults": "  ", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert PARSE_ERROR in response.text


def test_zero_nights_show_friendly_error(client):
    response = client.post("/", {"adults": "2", "children": "0", "nights": "0"})
    assert response.status_int == 200
    assert ERROR_MESSAGES[NIGHTS_REQUIRED] in response.text
