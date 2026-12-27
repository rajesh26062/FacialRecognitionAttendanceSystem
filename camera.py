"""Camera ownership and local preview shared by enrollment and recognition."""
from contextlib import contextmanager
import sys
import tkinter as tk

import cv2
import numpy as np
from PIL import Image, ImageTk


class CameraError(RuntimeError):
    pass


def _mac_device():
    from mac_camera import BuiltInCamera
    return BuiltInCamera()


def open_device():
    if sys.platform == "darwin":
        try:
            return _mac_device()
        except (OSError, ImportError, AttributeError, ValueError) as exc:
            raise CameraError("Native Mac video support is unavailable on this computer.") from exc
    return cv2.VideoCapture(0)


@contextmanager
def capture():
    device = None
    try:
        device = open_device()
        if not device.isOpened():
            raise CameraError("Camera unavailable. Check the device, permissions and other camera sessions.")
        yield device
    except cv2.error as exc:
        raise CameraError("Video processing failed. Check camera availability and the local model.") from exc
    finally:
        if device is not None:
            device.release()


def read_gray(device):
    ok, frame = device.read()
    if not ok or frame is None or not frame.size:
        raise CameraError("No video received. Check the camera and try again.")
    gray = frame if frame.ndim == 2 else cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if sys.platform == "darwin" and gray.shape[1] > 800:
        gray = cv2.resize(gray, (800, round(800 * gray.shape[0] / gray.shape[1])))
    return gray


def face_crop(crop):
    face = cv2.resize(crop, (200, 200))
    if sys.platform == "darwin":
        mask = np.zeros_like(face)
        cv2.ellipse(mask, (100, 100), (78, 92), 0, 0, 360, 255, -1)
        face = cv2.bitwise_and(face, mask)
    return face


class Preview:
    """Use the existing Tk event loop. A closed window has the same effect as Esc."""
    def __init__(self, parent, title):
        self.key = None
        win = self.window = tk.Toplevel(parent)
        win.title(title)
        win.transient(parent)
        win.geometry("440x420")
        self.status = tk.Label(win, text="Starting camera…", wraplength=410)
        self.status.pack(pady=10)
        self.image = tk.Label(win)
        self.image.pack(expand=True)
        tk.Button(win, text="Cancel (Esc)", command=self.cancel).pack(pady=8)
        win.protocol("WM_DELETE_WINDOW", self.cancel)
        win.bind("<Escape>", self.cancel)
        win.bind("<Return>", self.finish)
        win.grab_set()
        win.focus_set()

    def cancel(self, event=None):
        self.key = 27

    def finish(self, event=None):
        self.key = 13

    def show(self, face, text):
        self.status.config(text=text)
        self.photo = ImageTk.PhotoImage(Image.fromarray(face).resize((300, 300))) if face is not None else None
        self.image.config(image=self.photo or "")
        self.window.update()
        return self.key

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.photo = None
        if self.window.winfo_exists():
            self.window.destroy()
