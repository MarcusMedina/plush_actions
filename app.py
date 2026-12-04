"""Hotel Continental — a small booking demo built with Bottle."""

import os
from dataclasses import dataclass

from bottle import TEMPLATE_PATH, Bottle, request, run, static_file, template

from hotel import (
    ADULTS_REQUIRED,
    ADULTS_TOO_MANY,
    CHILD_DISCOUNT,
    CHILDREN_GET_OWN_ROOM,
    CHILDREN_NEGATIVE,
    CHILDREN_TOO_MANY,
    CLUB_DISCOUNT,
    MAX_ADULTS,
    MAX_CHILDREN,
    MAX_NIGHTS,
    NIGHTS_REQUIRED,
    NIGHTS_TOO_MANY,
    BookingError,
    Quote,
    cheapest,
    quote,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATE_DIR = os.path.join(BASE_DIR, "views")
TEMPLATE_PATH.insert(0, TEMPLATE_DIR)

app = Bottle()

DEFAULT_FORM = {"adults": "2", "children": "0", "children_get_own_room": False, "nights": "2", "club": False}
CHECKBOX_ON = "on"
CHILD_PERCENT = round(CHILD_DISCOUNT * 100)
CLUB_PERCENT = round(CLUB_DISCOUNT * 100)
PARSE_ERROR = "Ange heltal för personer och nätter."
DEFAULT_PORT = "8080"
RELOAD_DEFAULT = "1"
RELOAD_DISABLED = "0"

ERROR_MESSAGES = {
    ADULTS_REQUIRED: "Minst en vuxen krävs.",
    ADULTS_TOO_MANY: f"För många vuxna (max {MAX_ADULTS}).",
    CHILDREN_NEGATIVE: "Antal barn kan inte vara negativt.",
    CHILDREN_TOO_MANY: f"För många barn (max {MAX_CHILDREN}).",
    NIGHTS_REQUIRED: "Minst en natt krävs.",
    NIGHTS_TOO_MANY: f"För många nätter (max {MAX_NIGHTS}).",
}


@dataclass(frozen=True)
class BookingResult:
    quotes: list[Quote]
    cheapest: Quote | None
    error: str | None
    guests: int
    nights: int


@app.route("/", method=["GET", "POST"])
def index():
    form = dict(DEFAULT_FORM)
    result = BookingResult(quotes=[], cheapest=None, error=None, guests=0, nights=0)

    if request.method == "POST":
        form = _read_form(request.forms)
        result = _booking_result(form)

    nights_label = "natt" if result.nights == 1 else "nätter"

    return template(
        "index",
        title="Hotel Continental",
        form=form,
        quotes=result.quotes,
        cheapest=result.cheapest,
        error=result.error,
        guests=result.guests,
        nights=result.nights,
        nights_label=nights_label,
        kr=kr,
        club_percent=CLUB_PERCENT,
        child_percent=CHILD_PERCENT,
        max_adults=MAX_ADULTS,
        max_children=MAX_CHILDREN,
        max_nights=MAX_NIGHTS,
    )


def kr(value: float) -> str:
    """Format a number as Swedish kronor, e.g. 2 195 kr."""
    return f"{value:,.0f}".replace(",", " ") + " kr"


@app.route("/static/<filepath:path>")
def serve_static(filepath: str):
    return static_file(filepath, root=STATIC_DIR)


def _booking_result(form: dict) -> BookingResult:
    try:
        adults, children, nights = _parse_booking(form)
    except ValueError:
        return BookingResult([], None, PARSE_ERROR, 0, 0)

    guests = adults + children
    try:
        quotes = quote(
            adults=adults,
            children=children,
            children_get_own_room=form["children_get_own_room"],
            nights=nights,
            club_member=form["club"],
        )
    except BookingError as exc:
        return BookingResult([], None, ERROR_MESSAGES[exc.code], guests, nights)

    cheapest_quote = cheapest(quotes)
    return BookingResult(quotes, cheapest_quote, None, guests, nights)


def _parse_booking(form: dict) -> tuple[int, int, int]:
    return int(form["adults"]), int(form["children"]), int(form["nights"])


def _read_form(form_data) -> dict:
    return {
        "adults": form_data.get("adults", DEFAULT_FORM["adults"]),
        "children": form_data.get("children", DEFAULT_FORM["children"]),
        "children_get_own_room": form_data.get("children_get_own_room", DEFAULT_FORM["children_get_own_room"]),
        "nights": form_data.get("nights", DEFAULT_FORM["nights"]),
        "club": form_data.get("club") == CHECKBOX_ON,
    }


if __name__ == "__main__":
    port = int(os.environ.get("PORT", DEFAULT_PORT))
    reloader = os.environ.get("RELOAD", RELOAD_DEFAULT) != RELOAD_DISABLED
    run(app, host="127.0.0.1", port=port, reloader=reloader)
