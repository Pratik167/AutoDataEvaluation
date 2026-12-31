"""Per-user update checks for the installed Windows edition."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
REPO = "Pratik167/AutoDataEvaluation"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
NAME = "DataNotebook-Setup.exe"
MAX_SIZE = 1024 ** 3
INTERVAL = 6 * 60 * 60 * 1000


def installed():
    return os.name == "nt" and (ROOT / "python" / "pythonw.exe").is_file()


def register_instance():
    # Windows releases this handle when the interpreter has fully exited.
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = ctypes.c_void_p
    if not kernel.CreateMutexW(None, False, "DataNotebook.Running"):
        raise ctypes.WinError(ctypes.get_last_error())
    kernel.OpenMutexW.restype = ctypes.c_void_p
    handle = kernel.OpenMutexW(0x100000, False, "DataNotebook.Setup")
    if handle:
        kernel.CloseHandle(ctypes.c_void_p(handle))
        return False
    return True


def version(value):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value):
        raise ValueError("Invalid release version")
    return tuple(map(int, value.split(".")))


def current_version():
    return (ROOT / "version.txt").read_text(encoding="ascii").strip()


def latest_asset(release, current):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not tag.startswith("v"):
        return None
    if version(tag[1:]) <= version(current):
        return None
    assets = [item for item in release["assets"] if item["name"] == NAME]
    if len(assets) != 1:
        raise ValueError("Expected one Windows installer")
    asset = assets[0]
    expected = f"https://github.com/{REPO}/releases/download/{tag}/{NAME}"
    if (asset["browser_download_url"] != expected or asset["state"] != "uploaded"
            or not re.fullmatch(r"sha256:[a-f0-9]{64}", asset.get("digest") or "")
            or not 0 < asset["size"] <= MAX_SIZE):
        raise ValueError("Invalid installer metadata")
    return asset


def fetch(url, limit, output=subprocess.PIPE):
    # Use Windows' TLS stack and ignore per-user curl configuration.
    curl = Path(os.environ["SystemRoot"]) / "System32" / "curl.exe"
    result = subprocess.run(
        [str(curl), "--disable", "--fail", "--silent", "--show-error",
         "--location", "--proto", "=https", "--proto-redir", "=https",
         "--connect-timeout", "15", "--max-time", "900", "--max-filesize",
         str(limit), "--user-agent", "DataNotebook-Updater", url],
        stdout=output, stderr=subprocess.PIPE, check=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    return result.stdout


def verified(path, asset):
    if not path.is_file() or path.stat().st_size != asset["size"]:
        return False
    with path.open("rb") as file:
        return "sha256:" + hashlib.file_digest(file, "sha256").hexdigest() == asset["digest"]


def download(asset, directory):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / NAME
    if verified(target, asset):
        return target
    with tempfile.NamedTemporaryFile(dir=directory, suffix=".part", delete=False) as output:
        partial = Path(output.name)
        try:
            fetch(asset["browser_download_url"], asset["size"], output)
            output.close()
            if not verified(partial, asset):
                raise ValueError("Installer verification failed")
            partial.replace(target)
        finally:
            output.close()
            partial.unlink(missing_ok=True)
    return target


def check():
    release = json.loads(fetch(API, 1024 * 1024))
    asset = latest_asset(release, current_version())
    if asset is None:
        return None
    directory = Path(os.environ["LOCALAPPDATA"]) / "DataNotebook" / "Updates"
    return download(asset, directory), asset


def install_on_exit(update):
    path, asset = update
    if not verified(path, asset):
        raise ValueError("Installer changed after download")
    return subprocess.Popen(
        [str(path), "/UPDATE=1", "/VERYSILENT", "/SUPPRESSMSGBOXES",
         "/NORESTART", "/NOCLOSEAPPLICATIONS", f"/DIR={ROOT}"],
        cwd=path.parent, creationflags=subprocess.CREATE_NO_WINDOW,
    )
