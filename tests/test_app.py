"""Tests for the Hotel Continental web app."""

import pytest
from webtest import TestApp

from app import app


@pytest.fixture
def client():
    return TestApp(app)


def test_error_for_invalid_numbers(client):
    response = client.post("/", {"adults": "abc", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert "Ange heltal" in response.text


def test_error_for_zero_adults(client):
    response = client.post("/", {"adults": "0", "children": "0", "nights": "2"})
    assert response.status_int == 200
    assert "Minst en vuxen" in response.text


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_int == 200
    assert "Hotel Continental" in response.text


def test_huge_numbers_show_friendly_error(client):
    response = client.post("/", {"adults": "9" * 400, "children": "0", "nights": "1"})
    assert response.status_int == 200
    assert "För många vuxna" in response.text


def test_price_suggestions_for_two_adults_and_one_child(client):
    response = client.post(
        "/", {"adults": "2", "children": "1", "nights": "3", "club": "on"}
    )
    assert response.status_int == 200
    assert "Deluxerum" in response.text
    assert "4 939 kr" in response.text


def test_static_css_is_served(client):
    response = client.get("/static/style.css")
    assert response.status_int == 200
    assert "text/css" in response.content_type
