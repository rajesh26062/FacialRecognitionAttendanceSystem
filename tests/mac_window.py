"""Save only this process's named Cocoa content view (Apple Silicon)."""
import ctypes as c
from pathlib import Path
import platform


def save_window(window, name):
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise RuntimeError("Window capture requires Apple Silicon")
    window.lift()
    window.update()
    window.after(250)
    window.update()
    lib = c.CDLL("/usr/lib/libobjc.A.dylib")
    ptr = c.c_void_p
    lib.objc_getClass.restype = lib.sel_registerName.restype = ptr
    class Rect(c.Structure):
        _fields_ = [(key, c.c_double) for key in ("x", "y", "width", "height")]

    def send(obj, selector, result=ptr, *args):
        method = c.CFUNCTYPE(result, ptr, ptr, *(t for t, _ in args))(("objc_msgSend", lib))
        return method(obj, lib.sel_registerName(selector.encode()), *(v for _, v in args))

    app = send(lib.objc_getClass(b"NSApplication"), "sharedApplication")
    windows = send(app, "windows")
    for index in range(send(windows, "count", c.c_ulong)):
        native = send(windows, "objectAtIndex:", ptr, (c.c_ulong, index))
        title = send(send(native, "title"), "UTF8String", c.c_char_p)
        if title != window.title().encode() or not send(native, "isVisible", c.c_bool):
            continue
        view = send(native, "contentView")
        bounds = send(view, "bounds", Rect)
        bitmap = send(view, "bitmapImageRepForCachingDisplayInRect:", ptr, (Rect, bounds))
        send(view, "cacheDisplayInRect:toBitmapImageRep:", None, (Rect, bounds), (ptr, bitmap))
        data = send(bitmap, "representationUsingType:properties:", ptr, (c.c_ulong, 4),
                    (ptr, send(lib.objc_getClass(b"NSDictionary"), "dictionary")))
        length = send(data, "length", c.c_ulong)
        if length < 1000:
            raise RuntimeError("No rendered image")
        path = Path(__file__).resolve().parents[1] / "docs" / "screenshots" / (name + ".png")
        with path.open("xb") as f:
            f.write(c.string_at(send(data, "bytes"), length))
        return
    raise RuntimeError("Application window not found")
