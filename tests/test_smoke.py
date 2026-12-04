"""Smoke tests that run the real Bottle server in a subprocess."""

import os
import socket
import subprocess
import sys
import time

import pytest
import requests

from app import kr
from hotel import cheapest, quote


@pytest.fixture(scope="module")
def base_url():
    port = _free_port()
    env = {**os.environ, "PORT": str(port), "RELOAD": "0"}
    proc = subprocess.Popen(
        [sys.executable, "app.py"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    url = f"http://127.0.0.1:{port}"

    deadline = time.time() + 10
    while time.time() < deadline:
        try:
            requests.get(url, timeout=0.5)
            break
        except requests.ConnectionError:
            if proc.poll() is not None:
                output = proc.stdout.read().decode()
                pytest.fail(f"Servern startade inte:\n{output}")
            time.sleep(0.1)
    else:
        proc.kill()
        pytest.fail("Servern svarade inte inom 10 sekunder")

    yield url

    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


def test_booking_form_returns_a_price(base_url):
    response = requests.post(
        base_url,
        data={"adults": "2", "children": "1", "nights": "3", "club": "on"},
        timeout=5,
    )
    best = cheapest(quote(adults=2, children=1, nights=3, club_member=True))
    assert response.status_code == 200
    assert kr(best.total) in response.text


def test_home_page_is_served(base_url):
    response = requests.get(base_url, timeout=5)
    assert response.status_code == 200
    assert "Hotel Continental" in response.text


def test_stylesheet_is_served(base_url):
    response = requests.get(f"{base_url}/static/style.css", timeout=5)
    assert response.status_code == 200
    assert "text/css" in response.headers["Content-Type"]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]
