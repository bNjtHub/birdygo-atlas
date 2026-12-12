import os
from datetime import date, timedelta
from unittest.mock import Mock

from fugleramme.gallery import RETENTION_DAYS, Gallery, from_env


def test_the_gallery_is_opt_in_and_lives_beside_settings(tmp_path, monkeypatch):
    monkeypatch.delenv("FUGLERAMME_GALLERY", raising=False)
    assert from_env(tmp_path) is None
    monkeypatch.setenv("FUGLERAMME_GALLERY", "1")
    assert from_env(tmp_path).directory == tmp_path / "gallery"


def test_a_snapshot_is_kept_through_restarts_and_listed_only_next_day(tmp_path):
    today = date(2026, 12, 13)
    tomorrow = today + timedelta(days=1)
    gallery = Gallery(tmp_path)
    render = Mock(return_value=b"first page")
    gallery.capture(today, render)
    gallery.capture(today, render)
    restarted = Gallery(tmp_path)
    restarted.capture(today, render)
    render.assert_called_once()
    assert restarted.days(today) == []
    assert restarted.days(tomorrow) == [today]
    assert restarted.image(today.isoformat(), tomorrow) == b"first page"


def test_retention_runs_without_a_render_and_leaves_other_files_alone(tmp_path):
    today = date(2026, 12, 13)
    oldest = today - timedelta(days=RETENTION_DAYS)
    expired = tmp_path / f"{oldest - timedelta(days=1)}.png"
    first = tmp_path / f"{oldest}.png"
    future = tmp_path / f"{today + timedelta(days=1)}.png"
    other = tmp_path / "test-page.png"
    scratch = tmp_path / ".snapshot-old.tmp"
    for path in (expired, first, future, other, scratch):
        path.write_bytes(b"first page")
    os.utime(scratch, (0, 0))

    gallery = Gallery(tmp_path)
    gallery.capture(today)
    assert not expired.exists() and not scratch.exists()
    assert first.is_file() and future.is_file() and other.is_file()
    assert gallery.days(today) == [oldest]
