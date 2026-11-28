from unittest.mock import Mock

from rover.phone_control import make_server
from rover.sensors.phone_video import PhoneVideo

JPEG = b"\xff\xd8fake jpeg\xff\xd9"
TOKEN = "test-camera-token-long-enough"


class FakeCamera:
    captures = 0

    def capture_file(self, output, *, format):
        assert format == "jpeg"
        self.captures += 1
        output.write(JPEG)


def test_phone_camera_requires_token_and_reuses_fresh_frame(monkeypatch):
    monkeypatch.setattr("rover.phone_control.ThreadingHTTPServer", lambda address, handler: handler)
    camera = FakeCamera()
    handler_type = make_server(None, TOKEN, port=0, video=PhoneVideo(camera, period_s=10))
    handler = handler_type.__new__(handler_type)
    handler.path = "/api/camera.jpg"
    handler.headers = {}
    handler._send = Mock()

    handler.do_GET()
    handler._send.assert_called_once_with(401, {"error": "unauthorized"})
    assert camera.captures == 0

    handler.headers = {"Authorization": f"Bearer {TOKEN}"}
    for _ in range(2):
        handler._send.reset_mock()
        handler.do_GET()
        handler._send.assert_called_once_with(200, JPEG, "image/jpeg")
    assert camera.captures == 1
