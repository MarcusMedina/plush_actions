"""Smoke tests that run the real Bottle server in a subprocess."""

import os
import socket
import subprocess
import sys
import tempfile
import time

import pytest
import requests

from app import kr
from hotel import cheapest, quote

STARTUP_TIMEOUT = 10
HTTP_TIMEOUT = 5
SHUTDOWN_TIMEOUT = 5


@pytest.fixture(scope="module")
def base_url():
    port = _free_port()
    env = {**os.environ, "PORT": str(port), "RELOAD": "0", "PYTHONUNBUFFERED": "1"}

    with tempfile.TemporaryFile() as log:
        proc = subprocess.Popen(
            [sys.executable, "app.py"],
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        url = f"http://127.0.0.1:{port}"
        try:
            _wait_until_ready(proc, url, log)
            yield url
        finally:
            _terminate(proc)


def test_booking_form_returns_a_price(base_url):
    response = requests.post(
        base_url,
        data={"adults": "2", "children": "1", "nights": "3", "club": "on"},
        timeout=HTTP_TIMEOUT,
    )
    best = cheapest(quote(adults=2, children=1, children_get_own_room=False, nights=3, club_member=True))
    assert response.status_code == 200
    assert kr(best.total) in response.text


def test_home_page_is_served(base_url):
    response = requests.get(base_url, timeout=HTTP_TIMEOUT)
    assert response.status_code == 200
    assert "Hotel Continental" in response.text


def test_stylesheet_is_served(base_url):
    response = requests.get(f"{base_url}/static/style.css", timeout=HTTP_TIMEOUT)
    assert response.status_code == 200
    assert "text/css" in response.headers["Content-Type"]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _server_output(log) -> str:
    log.seek(0)
    return log.read().decode(errors="replace")


def _terminate(proc) -> None:
    proc.terminate()
    try:
        proc.wait(timeout=SHUTDOWN_TIMEOUT)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=SHUTDOWN_TIMEOUT)


def _wait_until_ready(proc, url, log) -> None:
    deadline = time.time() + STARTUP_TIMEOUT
    while time.time() < deadline:
        if proc.poll() is not None:
            pytest.fail(f"Servern startade inte:\n{_server_output(log)}")
        try:
            response = requests.get(url, timeout=0.5)
        except requests.RequestException:
            time.sleep(0.1)
            continue
        if response.status_code == 200:
            return
        time.sleep(0.1)
    pytest.fail(f"Servern svarade inte inom {STARTUP_TIMEOUT} sekunder")
