"""Raise an existing window by OS pid on the running compositor.

`slate open` focuses a stored kitty pid before it launches another one.
Each compositor is a `Compositor`: `available` checks a live socket (not
`XDG_CURRENT_DESKTOP`, which survives logout), `focus_pid` raises that pid.

Add one by subclassing `Compositor` and appending an instance to `COMPOSITORS`.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path


def _runtime_dir() -> Path:
    raw = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    return Path(raw)


def _is_socket(path: Path) -> bool:
    try:
        return path.is_socket()
    except OSError:
        return False


_USER_ENV: dict[str, str] | None = None


def user_environment() -> dict[str, str]:
    """systemd --user environment. Logout leaves this set after the socket is gone."""
    global _USER_ENV
    if _USER_ENV is not None:
        return _USER_ENV
    try:
        out = subprocess.check_output(
            ["systemctl", "--user", "show-environment"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        _USER_ENV = {}
        return _USER_ENV
    env: dict[str, str] = {}
    for line in out.splitlines():
        key, sep, value = line.partition("=")
        if sep:
            env[key] = value
    _USER_ENV = env
    return _USER_ENV


def _env(key: str) -> str | None:
    return os.environ.get(key) or user_environment().get(key) or None


class Compositor:
    """One Wayland compositor that can raise a window by OS pid."""

    name = ""

    def available(self) -> bool:
        raise NotImplementedError

    def focus_pid(self, pid: int) -> bool:
        raise NotImplementedError


class Umbriel(Compositor):
    name = "umbriel"

    def socket(self) -> Path | None:
        candidates: list[Path] = []
        raw = _env("UMBRIEL_SOCKET")
        if raw:
            candidates.append(Path(raw))
        wayland = _env("WAYLAND_DISPLAY")
        if wayland:
            runtime = _env("XDG_RUNTIME_DIR")
            root = Path(runtime) if runtime else _runtime_dir()
            candidates.append(root / f"umbriel-{wayland}.sock")
        seen: set[Path] = set()
        for path in candidates:
            if path in seen:
                continue
            seen.add(path)
            if _is_socket(path):
                return path
        return None

    def available(self) -> bool:
        return self.socket() is not None

    def focus_pid(self, pid: int) -> bool:
        window_id = self.window_id_for_pid(pid)
        if not window_id:
            return False
        # window-focus-warp also pulls the pointer across outputs. A plain
        # focus leaves the kitty on the other monitor while the panel (and
        # the user's eyes) stay where the click was.
        try:
            result = self._run(["msg", "window-focus-warp", window_id])
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0

    def window_id_for_pid(self, pid: int) -> str | None:
        try:
            result = self._run(["windows", "--json"])
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return None
        if result.returncode != 0:
            return None
        try:
            windows = parse_windows(result.stdout)
        except json.JSONDecodeError:
            return None
        return choose_window_id(windows, pid)

    def _run(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        sock = self.socket()
        if sock is not None:
            env["UMBRIEL_SOCKET"] = str(sock)
        runtime = _env("XDG_RUNTIME_DIR")
        if runtime:
            env["XDG_RUNTIME_DIR"] = runtime
        return subprocess.run(
            ["umbriel", *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
            env=env,
        )


class Hyprland(Compositor):
    name = "hyprland"

    def signature(self) -> str | None:
        sig = _env("HYPRLAND_INSTANCE_SIGNATURE")
        if not sig:
            return None
        runtime = _env("XDG_RUNTIME_DIR")
        root = Path(runtime) if runtime else _runtime_dir()
        sock = root / "hypr" / sig / ".socket.sock"
        if _is_socket(sock):
            return sig
        return None

    def available(self) -> bool:
        return self.signature() is not None

    def focus_pid(self, pid: int) -> bool:
        sig = self.signature()
        if not sig:
            return False
        env = os.environ.copy()
        env["HYPRLAND_INSTANCE_SIGNATURE"] = sig
        expr = f'hl.dsp.focus({{ window = "pid:{pid}" }})'
        try:
            result = subprocess.run(
                ["hyprctl", "dispatch", expr],
                check=False,
                capture_output=True,
                text=True,
                timeout=3,
                env=env,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0 and (result.stdout or "").strip().lower() == "ok"


COMPOSITORS: list[Compositor] = [Umbriel(), Hyprland()]


def active_compositor() -> Compositor | None:
    """The compositor whose socket is actually there.

    When more than one socket exists, `XDG_CURRENT_DESKTOP` breaks the tie.
    A name with no socket does not win: that variable outlives the session.
    """
    live = [comp for comp in COMPOSITORS if comp.available()]
    if not live:
        return None
    desktop = (_env("XDG_CURRENT_DESKTOP") or "").lower()
    tokens = {part.strip() for part in desktop.replace(":", ";").split(";") if part.strip()}
    for comp in live:
        if comp.name in tokens:
            return comp
    return live[0]


def focus_window(pid: int) -> bool:
    """Raise `pid` on the running compositor. False when none can."""
    if pid <= 0:
        return False
    comp = active_compositor()
    if comp is None:
        return False
    return comp.focus_pid(pid)


def parse_windows(raw: str) -> list:
    data = json.loads(raw)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        ok = data.get("ok")
        if isinstance(ok, list):
            return ok
        for key in ("windows", "items"):
            value = data.get(key)
            if isinstance(value, list):
                return value
    return []


def _same_pid(value: object, pid: int) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value == pid
    if isinstance(value, str) and value.isdigit():
        return int(value) == pid
    return False


def choose_window_id(windows: list, pid: int) -> str | None:
    """Pick the toplevel for `pid`. Prefer the one the user can already see."""
    matches = [
        window
        for window in windows
        if isinstance(window, dict) and _same_pid(window.get("pid"), pid)
    ]
    if not matches:
        return None

    def rank(window: dict) -> tuple[int, int, int]:
        return (
            0 if window.get("focused") else 1,
            0 if window.get("visible") else 1,
            1 if window.get("tab_hidden") else 0,
        )

    matches.sort(key=rank)
    window_id = matches[0].get("id")
    if window_id is None or window_id == "":
        return None
    return str(window_id)
