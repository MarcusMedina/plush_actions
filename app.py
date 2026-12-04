"""Hotel Continental — a small booking demo built with Bottle."""

import os

from bottle import Bottle, request, run, static_file, template

from hotel import quote

app = Bottle()


def kr(value: float) -> str:
    """Format a number as Swedish kronor, e.g. 2 195 kr."""
    return f"{value:,.0f}".replace(",", " ") + " kr"


@app.route("/static/<filepath:path>")
def serve_static(filepath: str):
    return static_file(filepath, root="static")


@app.route("/", method=["GET", "POST"])
def index():
    form = {"adults": "2", "children": "0", "nights": "2", "club": False}
    quotes = []
    cheapest = None
    error = None
    guests = 0

    if request.method == "POST":
        form["adults"] = request.forms.get("adults", "2")
        form["children"] = request.forms.get("children", "0")
        form["nights"] = request.forms.get("nights", "2")
        form["club"] = request.forms.get("club") == "on"

        try:
            adults = int(form["adults"])
            children = int(form["children"])
            nights = int(form["nights"])
        except ValueError:
            error = "Ange heltal för personer och nätter."
        else:
            guests = adults + children
            try:
                quotes = quote(
                    adults=adults,
                    children=children,
                    nights=nights,
                    club_member=form["club"],
                )
            except ValueError as exc:
                error = str(exc)
            else:
                cheapest = min(quotes, key=lambda q: q.total)

    return template(
        "index",
        title="Hotel Continental",
        form=form,
        quotes=quotes,
        cheapest=cheapest,
        error=error,
        guests=guests,
        kr=kr,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    reloader = os.environ.get("RELOAD", "1") != "0"
    run(app, host="127.0.0.1", port=port, reloader=reloader)
