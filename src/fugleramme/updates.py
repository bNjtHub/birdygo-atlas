"""Release checks and the self-update for the private BirdyGo Atlas repository.

`Restart=always` on the unit means updating needs no privileges: check out the
tag, sync, exit, and systemd brings the new code up. A container has neither a
checkout nor systemd, so there it only ever checks: the image is the unit.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from . import __version__
from .config import BIRDYGO_REPO_URL, DEFAULT_DB_PATH, RELEASES_API, REPO_ROOT

log = logging.getLogger(__name__)

_OK_TTL = 3600
_FAIL_TTL = 300
_next_check = 0.0
_check_lock = threading.Lock()

CONTAINER_COMMAND = "docker compose pull && docker compose up -d"
_FETCH_URL = f"{BIRDYGO_REPO_URL}.git"

_STALL_SECONDS = 300  # a big release is slow, not stuck: every progress line resets it
_PROGRESS = re.compile(r"^(?:remote: )?([A-Za-z][A-Za-z ]+):\s+(\d+)%")
_TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
_TOKEN = re.compile(r"[a-zA-Z0-9_]+")

Progress = Callable[[str, int | None], None]


@dataclass(frozen=True)
class ReleaseCheck:
    tag: str | None = None
    error: str | None = None


_result = ReleaseCheck()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_release_opener = urllib.request.build_opener(_NoRedirect())


def _token_file() -> Path:
    return Path.home() / ".config" / "birdygo-atlas" / "update-token"


def _token() -> str:
    path = _token_file()
    try:
        info = path.stat()
        if not stat.S_ISREG(info.st_mode) or (
            sys.platform != "win32" and (info.st_uid != os.getuid() or info.st_mode & 0o077)
        ):
            raise RuntimeError(
                "Le fichier du jeton doit appartenir au compte du cadre (chmod 600)."
            )
        token = path.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        raise RuntimeError("Accès au dépôt privé non configuré sur cet appareil.") from None
    except (OSError, UnicodeError):
        raise RuntimeError("Impossible de lire le fichier du jeton de mise à jour.") from None
    if not _TOKEN.fullmatch(token):
        raise RuntimeError("Le fichier doit contenir un jeton GitHub valide.")
    return token


def _version(tag: str) -> tuple[int, ...]:
    release = _TAG.fullmatch(tag) if len(tag) <= 255 else None
    return tuple(map(int, release.groups())) if release else ()


def _uv() -> str:
    # systemd's default PATH misses ~/.local/bin, where the uv installer puts it.
    return shutil.which("uv") or str(Path.home() / ".local" / "bin" / "uv")


def _fetch_latest() -> ReleaseCheck:
    try:
        token = _token()
    except RuntimeError as error:
        return ReleaseCheck(error=str(error))
    request = urllib.request.Request(
        RELEASES_API,
        headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}"},
    )
    try:
        with _release_opener.open(request, timeout=5) as response:
            release = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return ReleaseCheck(error="Dépôt privé ou version publiée introuvable sur GitHub.")
        if error.code in (401, 403):
            return ReleaseCheck(error="Accès refusé par GitHub. Vérifiez le jeton du dépôt privé.")
        return ReleaseCheck(error=f"Vérification indisponible sur GitHub (HTTP {error.code}).")
    except (OSError, ValueError):
        return ReleaseCheck(error="Impossible de vérifier les mises à jour auprès de GitHub.")
    if not isinstance(release, dict):
        return ReleaseCheck(error="Version publiée non reconnue sur GitHub.")
    tag = release.get("tag_name")
    if not isinstance(tag, str) or not (version := _version(tag)):
        return ReleaseCheck(error="Version publiée non reconnue sur GitHub.")
    if release.get("draft") or release.get("prerelease"):
        return ReleaseCheck(error="Aucune version stable publiée sur GitHub.")
    installed = _version(f"v{__version__}")
    return ReleaseCheck(tag=tag if installed and version > installed else None)


def check(force: bool = False) -> ReleaseCheck:
    """Check the private release source. Failed checks are cached for less time."""
    global _next_check, _result
    if not (can_reboot() or in_container()):
        return ReleaseCheck()
    with _check_lock:
        if force or time.monotonic() >= _next_check:
            _result = _fetch_latest()
            _next_check = time.monotonic() + (_FAIL_TTL if _result.error else _OK_TTL)
        return _result


def in_container() -> bool:
    """Whether the frame is an image rather than a checkout. The image sets the
    variable itself; the two files catch one built somewhere else."""
    return bool(os.environ.get("FUGLERAMME_CONTAINER")) or any(
        Path(marker).exists() for marker in ("/.dockerenv", "/run/.containerenv")
    )


def update_command() -> str:
    """What updates a frame that cannot update itself: the image's pull, unless the
    install that launched it names its own in FUGLERAMME_UPDATE_COMMAND."""
    return os.environ.get("FUGLERAMME_UPDATE_COMMAND", "").strip() or CONTAINER_COMMAND


def can_reboot() -> bool:
    """Whether the admin may reboot the machine: only the Pi's systemd service,
    which sets INVOCATION_ID. An image's host and a dev run's workstation are not
    the frame's to restart."""
    return bool(os.environ.get("INVOCATION_ID")) and not in_container()


def reboot() -> None:
    """Reboot the Pi. Raises if its user may not without a password - the first
    user on Raspberry Pi OS may."""
    try:
        done = subprocess.run(
            ["sudo", "-n", "systemctl", "reboot"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(str(error)) from error
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or "the reboot was refused")


def apply(tag: str, progress: Progress | None = None) -> None:
    """Move the checkout onto `tag`. Raises on failure; the caller exits on success."""
    if in_container():
        raise RuntimeError(f"Mettez à jour le conteneur depuis son hôte avec `{update_command()}`.")
    if not can_reboot():
        raise RuntimeError("L’installation est réservée au service du Raspberry Pi.")
    installed = _version(f"v{__version__}")
    if not installed or _version(tag) <= installed:
        raise RuntimeError("Cette version ne peut pas être installée.")
    if check().tag != tag:
        raise RuntimeError("Vérifiez les mises à jour avant d’installer cette version.")
    token = _token()
    previous = _head()
    ref = f"refs/tags/{tag}"
    # One tag, shallow: a full fetch would pull every past version of the artwork.
    try:
        _run(
            ["git", "fetch", "--progress", "--depth", "1", _FETCH_URL, f"{ref}:{ref}"],
            "Téléchargement",
            progress,
            env=_fetch_environment(token),
        )
    except (OSError, RuntimeError):
        raise RuntimeError("Impossible de télécharger la version depuis le dépôt privé.") from None
    _ensure_clean_checkout()
    # A checkout cut short by power loss or the stall guard leaves this behind, and git
    # refuses every checkout after it. Nothing else runs git here, so it is stale.
    lock = REPO_ROOT / ".git" / "index.lock"
    if lock.is_file():
        lock.unlink()
    # Older installs can have a rewritten uv.lock. Only tracked files are discarded.
    syncing = False
    try:
        _run(["git", "checkout", "--progress", "--force", "--detach", ref], "Extraction", progress)
        syncing = True
        _sync(progress)
    except Exception:
        # The next restart would run the new code on the old dependencies, and keep failing.
        # Not only RuntimeError: a missing uv is the FileNotFoundError Popen raises.
        if not syncing:
            lock.unlink(missing_ok=True)
        _run(
            ["git", "checkout", "--progress", "--force", "--detach", previous],
            "Retour arrière",
            progress,
        )
        if syncing:
            try:
                _sync(progress)
            except (OSError, RuntimeError) as exc:
                log.warning("Previous dependencies could not be restored: %s", exc)
        raise
    # After the install has held, so a failed update leaves the tags as they were.
    try:
        _drop_stale_tags(tag, progress)
    except (RuntimeError, OSError) as exc:
        log.warning("Old release tags could not be removed: %s", exc)
    _converge_detector(progress)


def _sync(progress: Progress | None = None) -> None:
    try:
        _run(
            [_uv(), "sync", "--locked", "--extra", "panel"],
            "Installation des dépendances",
            progress,
        )
    except RuntimeError:
        # Same fallback as run.sh: no panel driver still leaves a working kiosk.
        _run([_uv(), "sync", "--locked"], "Installation des dépendances", progress)


def _head() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env=_env(),
        check=True,
    ).stdout.strip()


def _ensure_clean_checkout() -> None:
    # Older installs rewrote uv.lock on every sync. Leave all other local edits alone.
    changed = subprocess.run(
        [
            "git",
            "status",
            "--porcelain",
            "--untracked-files=normal",
            "--",
            ".",
            ":(exclude)uv.lock",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env=_env(),
        check=True,
    ).stdout
    if changed:
        raise RuntimeError("Le dossier d’installation contient des modifications locales.")


def _converge_detector(progress: Progress | None = None) -> None:
    """Bring the container onto the image the new checkout pins. `up -d` pulls a
    tag that is not local yet and recreates only what changed, so a release that
    left the pin alone costs a second. Not fatal: the frame is already on the new
    version, and a detector left on its old container still serves the DB."""
    env_file = REPO_ROOT / "detector" / ".env"
    if not env_file.exists():
        return  # run.sh writes it, so this is a dev checkout, not an appliance
    compose = ["docker", "compose", "--env-file", str(env_file), "-f", str(_compose_file())]
    try:
        back_up_detections(_detector_image(compose), progress)
        _run([*compose, "up", "-d"], "Mise à jour du détecteur", progress)
    except (RuntimeError, OSError, sqlite3.Error, subprocess.TimeoutExpired) as exc:
        log.warning("Detector left on its current image: %s", exc)


def _compose_file() -> Path:
    return REPO_ROOT / "detector" / "docker-compose.yml"


def _detector_image(compose: list[str]) -> str:
    """The image the container was made from, stopped or not; "" when unknown."""
    return subprocess.run(
        [*compose, "ps", "-a", "--format", "{{.Image}}"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env=_env(),
        check=False,
        timeout=60,
    ).stdout.strip()


def back_up_detections(image: str, progress: Progress | None = None) -> None:
    """Copy the database before the pinned BirdNET-Go migrates it. Not when the
    container's `image` is that one or a newer one: nothing is about to migrate, and
    the copy would replace the one from before the last migration. Upstream's tags
    end in a date; an image without one is copied for. `run.sh` calls this too."""
    ran = re.fullmatch(r"\S*[:-](\d{8})", image)
    pinned = re.search(r"image: \S*[:-](\d{8})$", _compose_file().read_text(), re.MULTILINE)
    if ran and pinned and ran[1] >= pinned[1]:
        return
    _backup_db(progress)


def _backup_db(progress: Progress | None = None) -> None:
    """A copy beside the original, taken before the new container migrates it in
    place - upstream has shipped migrations that lost the database, and the
    detections are the one thing here that cannot be fetched again. Raising skips
    the swap: an un-backed-up migration is the risk this whole step exists for."""
    if not DEFAULT_DB_PATH.exists():
        return  # a frame pointed at a detector elsewhere has no file of its own to keep
    if progress:
        progress("Sauvegarde des détections", None)
    source = sqlite3.connect(f"file:{DEFAULT_DB_PATH}?mode=ro", uri=True)
    target = sqlite3.connect(DEFAULT_DB_PATH.with_suffix(".db.bak"))
    try:
        source.backup(target)  # consistent under WAL, which copying the file is not
    finally:
        target.close()
        source.close()


def _drop_stale_tags(keep: str, progress: Progress | None = None) -> None:
    """Delete every release tag but the one just checked out: each one pins a whole
    copy of the artwork that `git gc` can never reclaim. The delete goes through
    `_run` like every other git call here - reaching for subprocess directly puts
    it outside the seam the tests patch, and it deletes the developer's own tags."""
    listed = subprocess.run(
        ["git", "tag", "--list"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env=_env(),
        check=False,
    ).stdout.split()
    if stale := [t for t in listed if t != keep and _version(t)]:
        _run(["git", "tag", "--delete", *stale], "Nettoyage", progress)


def _run(
    cmd: list[str],
    phase: str,
    progress: Progress | None = None,
    *,
    env: dict[str, str] | None = None,
) -> None:
    if progress:
        progress(phase, None)
    proc = subprocess.Popen(
        cmd,
        cwd=REPO_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        env=_env() if env is None else env,
    )
    stderr = proc.stderr
    assert stderr is not None  # stderr=PIPE
    last, tail, fatal = time.monotonic(), "", ""

    def pump() -> None:
        nonlocal last, tail, fatal
        for line in stderr:  # git separates progress with \r, a line ending in text mode
            last, line = time.monotonic(), line.strip()
            if not line:
                continue
            tail = line
            if not fatal and line.startswith(("fatal:", "error:")):
                fatal = line
            if progress:
                match = _PROGRESS.match(line)
                if match:
                    progress(phase, int(match.group(2)))
                else:
                    progress(phase, None)

    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    while True:
        try:
            code = proc.wait(timeout=1)
            break
        except subprocess.TimeoutExpired:
            if time.monotonic() - last > _STALL_SECONDS:
                proc.kill()
                raise RuntimeError(
                    f"{cmd[0]} {cmd[1]}: no progress for {_STALL_SECONDS}s"
                ) from None
    reader.join(timeout=5)
    if code:
        raise RuntimeError(f"{cmd[0]} {cmd[1]}: {fatal or tail or code}")


def _env() -> dict[str, str]:
    return {
        **os.environ,
        "UV_HTTP_TIMEOUT": str(_STALL_SECONDS),  # uv's own default is 30s per request
        "GIT_TERMINAL_PROMPT": "0",
    }


def _fetch_environment(token: str) -> dict[str, str]:
    # The empty first header discards any inherited extra headers for this URL.
    auth = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    scope = f"http.{_FETCH_URL}"
    config = (
        (f"{scope}.extraHeader", ""),
        (f"{scope}.extraHeader", f"Authorization: Basic {auth}"),
        (f"{scope}.sslVerify", "true"),
        (f"{scope}.followRedirects", "false"),
        ("credential.helper", ""),
    )
    env = {
        key: value
        for key, value in _env().items()
        if not key.startswith(("GIT_TRACE", "GIT_CONFIG_"))
        and key not in {"GIT_CURL_VERBOSE", "GIT_SSL_NO_VERIFY"}
    }
    env.update(GIT_CONFIG_COUNT=str(len(config)), GIT_ASKPASS="", SSH_ASKPASS="")
    for index, (key, value) in enumerate(config):
        env[f"GIT_CONFIG_KEY_{index}"] = key
        env[f"GIT_CONFIG_VALUE_{index}"] = value
    return env
