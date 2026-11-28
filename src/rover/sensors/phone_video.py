"""Camera JPEG snapshots shared across authenticated phone viewers."""

from io import BytesIO
import threading
import time


class PhoneVideo:
    def __init__(self, camera, *, period_s=0.2):
        self.camera = camera
        self.period_s = period_s
        self._lock = threading.Lock()
        self._next_capture = 0.0
        self._jpeg = None

    def jpeg(self) -> bytes:
        with self._lock:
            now = time.monotonic()
            if now >= self._next_capture:
                self._jpeg = None
                output = BytesIO()
                self.camera.capture_file(output, format="jpeg")
                data = output.getvalue()
                if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
                    raise RuntimeError("Camera returned an incomplete JPEG")
                self._jpeg = data
                self._next_capture = time.monotonic() + self.period_s
            if self._jpeg is None:
                raise RuntimeError("Camera frame unavailable")
            return self._jpeg

    def close(self):
        with self._lock:
            try:
                self.camera.stop()
            finally:
                self.camera.close()


def open_phone_video():
    from picamera2 import Picamera2

    camera = Picamera2()
    try:
        camera.configure(camera.create_video_configuration(main={"size": (640, 480)}))
        camera.start()
    except Exception:
        camera.close()
        raise
    return PhoneVideo(camera)
