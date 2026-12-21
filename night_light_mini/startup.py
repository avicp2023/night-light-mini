"""Create desktop shortcuts and automatic-start entries."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def _launch_command() -> tuple[str, str]:
    if getattr(sys, "frozen", False):
        return sys.executable, ""

    script = str(Path(sys.argv[0]).resolve())
    executable = sys.executable
    if sys.platform == "win32":
        candidate = Path(executable).with_name("pythonw.exe")
        if candidate.exists():
            executable = str(candidate)
    return executable, script


def _windows_shortcut(path: Path, arguments: str = "") -> None:
    target, script_arg = _launch_command()
    script_argument = f'"{script_arg}"' if script_arg else ""
    all_args = " ".join(part for part in (script_argument, arguments) if part)
    ps_quote = lambda value: "'" + value.replace("'", "''") + "'"
    command = (
        "$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut({ps_quote(str(path))}); "
        f"$s.TargetPath = {ps_quote(target)}; "
        f"$s.Arguments = {ps_quote(all_args)}; "
        f"$s.WorkingDirectory = {ps_quote(str(Path(target).parent))}; "
        f"$s.IconLocation = {ps_quote(target + ',0')}; "
        "$s.Save()"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=True, capture_output=True, text=True,
    )


def _desktop_exec(background: bool = True) -> str:
    target, script_arg = _launch_command()

    def quote(value: str) -> str:
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("`", "\\`").replace("$", "\\$") + '"'

    parts = [quote(target)]
    if script_arg:
        parts.append(quote(script_arg))
    if background:
        parts.append("--background")
    return " ".join(parts)


def _linux_desktop_dir() -> Path:
    try:
        result = subprocess.run(
            ["xdg-user-dir", "DESKTOP"], check=True, capture_output=True, text=True, timeout=3
        )
        candidate = Path(result.stdout.strip())
        if candidate.is_dir():
            return candidate
    except (OSError, subprocess.SubprocessError):
        pass
    return Path.home() / "Desktop"


def startup_file() -> Path:
    if sys.platform == "win32":
        appdata = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / "NightLightMini.lnk"
    if sys.platform.startswith("linux"):
        return Path.home() / ".config" / "autostart" / "night-light-mini.desktop"
    raise OSError("Automatic startup is not supported on this operating system.")


def set_startup_enabled(enabled: bool) -> None:
    path = startup_file()
    if not enabled:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        _windows_shortcut(path, "--background")
    else:
        content = (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Night Light Mini\n"
            "Comment=Warm screen tint and schedule\n"
            f"Exec={_desktop_exec()}\n"
            "Terminal=false\n"
            "X-GNOME-Autostart-enabled=true\n"
        )
        path.write_text(content, encoding="utf-8")
        path.chmod(0o755)


def is_startup_enabled() -> bool:
    return startup_file().exists()


def create_desktop_shortcut() -> Path:
    if sys.platform == "win32":
        path = Path(os.environ.get("USERPROFILE", Path.home())) / "Desktop" / "Night Light Mini.lnk"
        path.parent.mkdir(parents=True, exist_ok=True)
        _windows_shortcut(path)
        return path
    if sys.platform.startswith("linux"):
        path = _linux_desktop_dir() / "night-light-mini.desktop"
        path.parent.mkdir(parents=True, exist_ok=True)
        content = (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Night Light Mini\n"
            "Comment=Warm screen tint and schedule\n"
            f"Exec={_desktop_exec(background=False)}\n"
            "Terminal=false\n"
            "Categories=Utility;\n"
        )
        path.write_text(content, encoding="utf-8")
        path.chmod(0o755)
        return path
    raise OSError("Desktop shortcuts are not supported on this operating system.")
