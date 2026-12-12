"""Calendar-driven ink ornaments for the collage."""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from PIL import Image, ImageDraw

from .page import Edges

DECOR_OPTIONS = {
    "off": "Désactivé",
    "north": "Hémisphère nord",
    "south": "Hémisphère sud",
}


class Season(StrEnum):
    WINTER = "winter"
    SPRING = "spring"
    SUMMER = "summer"
    AUTUMN = "autumn"


_SEASONS = tuple(Season)
_INK = {
    Season.WINTER: ((148, 157, 145), (138, 155, 171)),
    Season.SPRING: ((135, 156, 119), (186, 128, 128)),
    Season.SUMMER: ((139, 151, 110), (189, 154, 80)),
    Season.AUTUMN: ((159, 141, 107), (186, 122, 80)),
}
_ORNAMENTS = {
    Season.WINTER: (
        ((-6, 0), (6, 0)),
        ((-3, -5), (3, 5)),
        ((-3, 5), (3, -5)),
    ),
    Season.SPRING: (
        ((0, 0), (-6, 1), (-7, 4), (-4, 6), (-1, 4), (0, 8), (3, 8), (5, 5), (3, 2)),
        ((0, 0), (4, -3), (8, -1), (8, 2), (3, 2), (0, 0)),
    ),
    Season.SUMMER: (
        ((0, 0), (0, 6), (4, 11), (11, 12), (9, 6), (5, 2), (0, 0)),
        ((0, 0), (7, 8)),
    ),
    Season.AUTUMN: (
        ((0, 0), (-6, 5), (-6, 10), (-2, 9), (1, 15), (3, 9), (8, 11), (7, 6), (0, 0)),
        ((0, 0), (1, 10)),
    ),
}


def season_for(day: int, decor: str) -> Season | None:
    """The local day's meteorological season in the chosen hemisphere."""
    if decor == "off":
        return None
    month = date.fromordinal(day).month
    quarter = month % 12 // 3
    return _SEASONS[(quarter + 2 if decor == "south" else quarter) % 4]


def decorate(canvas: Image.Image, margin: Edges, season: Season) -> None:
    """Print a botanical detail below and, in passage seasons, a dotted trail above."""
    draw = ImageDraw.Draw(canvas)
    left, top, right, bottom = margin.window(canvas.size)
    unit = min(right - left, bottom - top)
    if unit < 40:
        return
    stem, accent = _INK[season]
    thin = max(1, round(unit * 0.002))

    def sprig(x: int, y: int, scale: float, direction: int) -> None:
        def point(dx: int, dy: int) -> tuple[int, int]:
            return x + round(dx * scale * direction), y - round(dy * scale)

        def ornament(dx: int, dy: int) -> None:
            for path in _ORNAMENTS[season]:
                draw.line([point(dx + a, dy + b) for a, b in path], accent, thin, joint="curve")

        draw.line(
            [point(0, 0), point(2, 28), point(12, 57), point(29, 86)], stem, thin, joint="curve"
        )
        for root, tip in (
            ((2, 24), (-13, 43)),
            ((7, 42), (28, 54)),
            ((13, 59), (5, 76)),
            ((21, 72), (39, 78)),
        ):
            draw.line([point(*root), point(*tip)], stem, thin)
            ornament(*tip)
        ornament(29, 86)

        if season == Season.AUTUMN:
            ornament(45, 25)

    sprig(left + round(unit * 0.052), bottom - round(unit * 0.03), unit * 0.00155, 1)
    sprig(right - round(unit * 0.04), bottom - round(unit * 0.03), unit * 0.0011, -1)

    if season in (Season.SPRING, Season.AUTUMN):
        # A directional mark, kept abstract so it cannot read as a detection.
        for step in range(13):
            t = step / 12
            rise = t**1.7 if season == Season.SPRING else (1 - t) ** 1.7
            x = right - round(unit * (0.28 - 0.24 * t))
            y = top + round(unit * (0.14 - 0.105 * rise))
            radius = max(1, round(unit * (0.0012 + 0.002 * t)))
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=accent)
