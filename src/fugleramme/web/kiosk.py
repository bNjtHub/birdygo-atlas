"""HTML for the live page and its gallery."""

from __future__ import annotations

from datetime import date

from babel.dates import format_date
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from . import TEMPLATES_DIR

_ENV = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR), autoescape=True, undefined=StrictUndefined
)


def page(gallery: bool) -> bytes:
    return _ENV.get_template("kiosk.html").render(gallery=gallery).encode()


def gallery_page(days: list[date]) -> bytes:
    entries = [(day.isoformat(), format_date(day, format="long", locale="fr")) for day in days]
    return _ENV.get_template("gallery.html").render(entries=entries).encode()
