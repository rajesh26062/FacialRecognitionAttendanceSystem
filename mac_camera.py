"""Lazy macOS video-only adapter. No stream or permission prompt on import."""
import ctypes as c
from threading import Event

import cv2
import numpy as np

from camera import CameraError

P = c.c_void_p
objc = c.CDLL("/usr/lib/libobjc.A.dylib")
objc.objc_getClass.restype = objc.sel_registerName.restype = P


def framework(name):
    return c.CDLL(f"/System/Library/Frameworks/{name}.framework/{name}")


av = framework("AVFoundation")
video = framework("CoreVideo")
media = framework("CoreMedia")
dispatch = c.CDLL("/usr/lib/libSystem.B.dylib")
BGRA = 0x42475241


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, args
    return fn


def send(obj, selector, result=P, *args):
    # Integer/pointer arguments only. No structures or floating point messages.
    fn = c.CFUNCTYPE(result, P, P, *([P] * len(args)))(("objc_msgSend", objc))
    return fn(obj, objc.sel_registerName(selector.encode()), *args)


def cls(name):
    return objc.objc_getClass(name.encode())


def new(name):
    return send(send(cls(name), "alloc"), "init")


buffer_of = bind(media, "CMSampleBufferGetImageBuffer", P, P)
address = bind(video, "CVPixelBufferGetBaseAddress", P, P)
width = bind(video, "CVPixelBufferGetWidth", c.c_size_t, P)
height = bind(video, "CVPixelBufferGetHeight", c.c_size_t, P)
stride = bind(video, "CVPixelBufferGetBytesPerRow", c.c_size_t, P)
pixel_format = bind(video, "CVPixelBufferGetPixelFormatType", c.c_uint, P)
lock = bind(video, "CVPixelBufferLockBaseAddress", c.c_int, P, c.c_ulong)
unlock = bind(video, "CVPixelBufferUnlockBaseAddress", c.c_int, P, c.c_ulong)

# One serial delegate for the process. Never retain a native buffer past return.
_active = None


@c.CFUNCTYPE(None, P, P, P, P, P)
def receive(_delegate, _selector, output, sample, _connection):
    owner = _active
    if owner is None or owner.output != output or owner.ready.is_set():
        return
    buf = buffer_of(sample)
    if not buf or pixel_format(buf) != BGRA or lock(buf, 1):
        return
    try:
        h, w, pitch = height(buf), width(buf), stride(buf)
        base = address(buf)
        if not base or not (0 < w <= 4096 and 0 < h <= 3072 and 4*w <= pitch <= 32768):
            return
        data = np.ctypeslib.as_array((c.c_ubyte * (pitch*h)).from_address(base))
        pixels = data.reshape(h, pitch)[:, :4*w].reshape(h, w, 4)
        gray = cv2.cvtColor(pixels, cv2.COLOR_BGRA2GRAY)
        if _active is owner:
            owner.frame = gray
            owner.ready.set()
    finally:
        unlock(buf, 1)


def delegate_pair():
    name = b"LocalAttendanceVideoDelegate"
    allocate = bind(objc, "objc_allocateClassPair", P, P, c.c_char_p, c.c_size_t)
    add = bind(objc, "class_addMethod", c.c_bool, P, P, P, c.c_char_p)
    register = bind(objc, "objc_registerClassPair", None, P)
    delegate_type = allocate(cls("NSObject"), name, 0)
    selector = objc.sel_registerName(b"captureOutput:didOutputSampleBuffer:fromConnection:")
    if not delegate_type or not add(delegate_type, selector, c.cast(receive, P), b"v@:@@@"):
        raise CameraError("Cannot initialize the Mac video interface. Restart the app.")
    register(delegate_type)
    queue = bind(dispatch, "dispatch_queue_create", P, c.c_char_p, P)(b"attendance.video", None)
    delegate = new(name.decode())
    if not queue or not delegate:
        raise CameraError("Cannot initialize the Mac video queue.")
    return delegate, queue


_delegate, _queue = delegate_pair()


def builtin_device():
    device = cls("AVCaptureDevice")
    video_type = P.in_dll(av, "AVMediaTypeVideo")
    if send(device, "authorizationStatusForMediaType:", c.c_long, video_type) != 3:
        raise CameraError("Camera access is not authorized for this app. Check Mac camera permissions.")
    dev = send(device, "defaultDeviceWithMediaType:", P, video_type)
    if not dev or send(send(dev, "deviceType"), "UTF8String", c.c_char_p) != b"AVCaptureDeviceTypeBuiltInWideAngleCamera":
        raise CameraError("A built-in Mac wide-angle camera must be the default. External cameras are unsupported.")
    if send(dev, "isInUseByAnotherApplication", c.c_bool) or send(dev, "isSuspended", c.c_bool):
        raise CameraError("The built-in camera is busy or suspended. Close other camera sessions.")
    return dev


class BuiltInCamera:
    def __init__(self):
        global _active
        if _active is not None:
            raise CameraError("Another camera session is already active.")
        dev = builtin_device()
        source = send(cls("AVCaptureDeviceInput"), "deviceInputWithDevice:error:", P, dev, None)
        if not source:
            raise CameraError("Cannot create a built-in video input.")
        self.frame = None
        self.ready = Event()
        self.session = new("AVCaptureSession")
        self.output = new("AVCaptureVideoDataOutput")
        try:
            if not self.output or not send(self.session, "canAddInput:", c.c_bool, source):
                raise CameraError("Mac video input is unavailable.")
            send(self.session, "addInput:", None, source)
            value = send(cls("NSNumber"), "numberWithUnsignedInt:", P, BGRA)
            key = P.in_dll(video, "kCVPixelBufferPixelFormatTypeKey")
            settings = send(cls("NSDictionary"), "dictionaryWithObject:forKey:", P, value, key)
            send(self.output, "setVideoSettings:", None, settings)
            send(self.output, "setAlwaysDiscardsLateVideoFrames:", None, 1)
            if not send(self.session, "canAddOutput:", c.c_bool, self.output):
                raise CameraError("Mac video output is unavailable.")
            send(self.session, "addOutput:", None, self.output)
            send(self.output, "setSampleBufferDelegate:queue:", None, _delegate, _queue)
            _active = self
            send(self.session, "startRunning", None)
        except BaseException:
            self.release()
            raise

    def isOpened(self):
        return bool(self.session and send(self.session, "isRunning", c.c_bool))

    def read(self):
        if not self.ready.wait(4):
            return False, None
        frame, self.frame = self.frame, None
        self.ready.clear()
        return frame is not None, frame

    def release(self):
        global _active
        if not self.session:
            return
        if _active is self:
            _active = None
        send(self.output, "setSampleBufferDelegate:queue:", None, None, None)
        send(self.session, "stopRunning", None)
        stopped = not self.isOpened()
        send(self.output, "release", None)
        send(self.session, "release", None)
        self.session = self.output = self.frame = None
        if not stopped:
            raise CameraError("Camera shutdown could not be verified. Close the application.")
