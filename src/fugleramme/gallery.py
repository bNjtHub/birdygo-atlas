"""One local kiosk snapshot per day, with no detector data alongside it."""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Callable, Iterator
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

from .source import Unavailable

log = logging.getLogger(__name__)

RETENTION_DAYS = 30
_RETRY_SECONDS = 60


def _date(value: str) -> date | None:
    if len(value) != 10:
        return None
    try:
        day = date.fromisoformat(value)
    except ValueError:
        return None
    return day if day.isoformat() == value else None


class Gallery:
    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self._day: date | None = None
        self._pruned = False
        self._saved = False
        self._retry_at = 0.0

    def _entries(self) -> Iterator[date]:
        for path in self.directory.glob("????-??-??.png"):
            day = _date(path.stem)
            if day is not None and not path.is_symlink() and path.is_file():
                yield day

    def _path(self, day: date) -> Path:
        return self.directory / f"{day.isoformat()}.png"

    def days(self, today: date) -> list[date]:
        return sorted(
            (day for day in self._entries() if 0 < (today - day).days <= RETENTION_DAYS),
            reverse=True,
        )

    def image(self, value: str, today: date) -> bytes | None:
        day = _date(value)
        if day is None or not 0 < (today - day).days <= RETENTION_DAYS:
            return None
        path = self._path(day)
        if path.is_symlink():
            return None
        try:
            return path.read_bytes()
        except OSError:
            return None

    def capture(self, today: date, render: Callable[[], bytes | None] | None = None) -> None:
        """Called by the frame loop even when the detector cannot supply a page."""
        if self._day != today:
            self._day = today
            self._pruned = self._saved = False
            self._retry_at = 0
        now = time.monotonic()
        if self._saved or now < self._retry_at:
            return
        try:
            if not self._pruned:
                self._prune(today)
                self._pruned = True
            if render is not None:
                self._retry_at = now + _RETRY_SECONDS
                target = self._path(today)
                if target.is_file() and not target.is_symlink():
                    self._saved = True
                elif (png := render()) is not None:
                    self._write(target, png)
                    self._saved = True
        except Unavailable:
            return
        except Exception:
            # A failed archive must never interrupt the current page or the panel.
            self._retry_at = now + _RETRY_SECONDS
            log.exception("Could not capture the kiosk page for the gallery")

    def _prune(self, today: date) -> None:
        for day in self._entries():
            if (today - day).days > RETENTION_DAYS:
                self._path(day).unlink(missing_ok=True)
        for temp in self.directory.glob(".snapshot-*.tmp"):
            try:
                # Leave a concurrent writer alone and reclaim interrupted saves.
                if temp.is_file() and time.time() - temp.stat().st_mtime > 24 * 60 * 60:
                    temp.unlink(missing_ok=True)
            except FileNotFoundError:
                pass

    def _write(self, target: Path, png: bytes) -> None:
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        # A browser can read the complete snapshot as soon as the rename publishes it.
        temp = None
        try:
            with NamedTemporaryFile(
                dir=self.directory, prefix=".snapshot-", suffix=".tmp", delete=False
            ) as output:
                temp = Path(output.name)
                output.write(png)
            temp.replace(target)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)


def from_env(data_dir: Path) -> Gallery | None:
    return Gallery(data_dir / "gallery") if os.environ.get("FUGLERAMME_GALLERY") == "1" else None
