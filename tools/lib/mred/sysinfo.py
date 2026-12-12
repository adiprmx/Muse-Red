"""Cross-platform helpers. Every Arsenal script imports this instead of
touching os.uname / hardcoded shells, so the same file runs on Android (Termux
or Harness), Linux, macOS and Windows."""
import os
import platform
import shutil
import subprocess
import sys
import tempfile

PLATFORM = platform.system().lower()          # linux, android, darwin, windows…
IS_WINDOWS = PLATFORM.startswith("win")
IS_MACOS = PLATFORM == "darwin"
IS_LINUX = PLATFORM == "linux"
IS_ANDROID_PLATFORM = PLATFORM == "android"


def is_android():
    """True on Android/Termux: Android platform string, or Linux plus runtime marker."""
    if IS_ANDROID_PLATFORM:
        return True
    if not IS_LINUX:
        return False
    for var in ("ANDROID_ROOT", "ANDROID_DATA", "ANDROID_STORAGE"):
        if os.environ.get(var):
            return True
    for marker in ("/system/build.prop", "/system/bin/app_process",
                   "/apex/com.android.runtime", "/vendor/build.prop"):
        try:
            if os.path.exists(marker):
                return True
        except Exception:
            continue
    return False


def hostname():
    try:
        return platform.node() or os.environ.get("HOSTNAME", "host")
    except Exception:
        return "host"


def arch():
    return (platform.machine() or "unknown").lower()


def home():
    return os.path.expanduser("~")


def tmpdir():
    """Writable scratch that works on Windows, Android and containers."""
    for candidate in (os.environ.get("HARNESS_SCRATCH"), tempfile.gettempdir(),
                      "/data/local/tmp" if is_android() else None, "."):
        if not candidate:
            continue
        try:
            os.makedirs(candidate, exist_ok=True)
            probe = os.path.join(candidate, ".mred-write-test")
            with open(probe, "w") as f:
                f.write("1")
            os.remove(probe)
            return candidate
        except Exception:
            continue
    return "."


def shell_argv(cmd, interactive=False):
    """argv for running a shell command on this platform."""
    if IS_WINDOWS:
        exe = os.environ.get("COMSPEC", "cmd.exe")
        return [exe, "/c", cmd]
    sh = "/system/bin/sh" if is_android() and os.path.exists("/system/bin/sh") else "/bin/sh"
    if not os.path.exists(sh):
        sh = shutil.which("sh") or sh
    return [sh, "-c", cmd]


def run(cmd, timeout=30, text=True):
    """Run a shell command; never raises."""
    try:
        return subprocess.run(shell_argv(cmd), capture_output=True, text=text,
                              timeout=timeout)
    except FileNotFoundError:
        return subprocess.CompletedProcess([cmd], 127, "", "shell tidak ditemukan")
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess([cmd], 124, "", "timeout")
    except Exception as e:
        return subprocess.CompletedProcess([cmd], 1, "", str(e))


def out(cmd, timeout=30):
    r = run(cmd, timeout=timeout)
    return (r.stdout or "").strip()


def which(name):
    return shutil.which(name)


def python():
    return sys.executable or "python3"


def summary():
    return {"platform": PLATFORM, "android": is_android(), "arch": arch(),
            "python": sys.version.split()[0], "host": hostname(),
            "tmp": tmpdir(), "windows": IS_WINDOWS}
