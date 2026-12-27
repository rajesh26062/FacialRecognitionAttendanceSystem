"""Resolve resources relative to the application, independent of the launch directory."""

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
import cv2
CASCADE = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
RUNTIME = Path(os.environ.get("ATTENDANCE_STATE_DIR", ROOT / ".attendance-local"))
if not RUNTIME.is_absolute() or RUNTIME.resolve() != RUNTIME:
    raise ValueError("Use an absolute, link-free private directory.")
MODEL = RUNTIME / "clf.xml"
ATTENDANCE = RUNTIME / "attendance.csv"



def runtime_dir():
    if RUNTIME.is_symlink():
        raise ValueError("The local runtime directory cannot be a symlink")
    RUNTIME.mkdir(mode=0o700, exist_ok=True)
    if os.name == "posix" and (RUNTIME.stat().st_uid != os.getuid() or RUNTIME.stat().st_mode & 0o077):
        raise PermissionError("The local runtime directory must be owner-only")
    return RUNTIME


def dataset_dir():
    folder = runtime_dir() / "data_img"
    if folder.is_symlink():
        raise ValueError("Invalid dataset path")
    folder.mkdir(mode=0o700, exist_ok=True)
    return folder


def open_dataset():
    folder = str(dataset_dir())
    if sys.platform == "win32":
        os.startfile(folder)
    else:
        opener = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.Popen([opener, folder])
