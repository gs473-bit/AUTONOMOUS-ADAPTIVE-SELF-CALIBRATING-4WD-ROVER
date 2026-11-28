"""AETHER Pi VCP heartbeat and optional loopback smartphone service."""
import logging
import os
from pathlib import Path
import signal
import threading
import time
from rover.comms.transport import HeartbeatLink, SerialTransport
from rover.navigation.radio_teach import radio_writer
from rover.phone_control import from_environment, make_server
from rover.sensors.phone_video import open_phone_video

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    stop = threading.Event()
    def request_stop(signum, frame):
        del signum, frame
        stop.set()
    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    radio_path = os.getenv("AETHER_RADIO_STATUS_PATH")
    report = radio_writer(Path(radio_path)) if radio_path else None
    radio_sample = None

    def receive_radio(payload):
        nonlocal radio_sample
        radio_sample = (time.monotonic(), payload)

    link = HeartbeatLink(SerialTransport(), radio_status=receive_radio if report else None)
    web = None
    web_thread = None
    video = None
    token = os.environ.get("AETHER_PHONE_TOKEN")
    if token:
        controller = from_environment(link)
        # Never bind directly to LAN/Internet; use HTTPS reverse proxy/VPN to phone.
        if os.getenv("AETHER_PHONE_ENABLE_CAMERA") == "1":
            try:
                video = open_phone_video()
            except (ImportError, OSError, RuntimeError, ValueError):
                logging.exception("Phone camera unavailable")
        try:
            web = make_server(controller, token, port=int(os.getenv("AETHER_PHONE_PORT", "8080")),
                              video=video)
        except Exception:
            if video is not None:
                video.close()
            raise
        web_thread = threading.Thread(target=web.serve_forever, daemon=True, name="aether-phone-ui")
        web_thread.start()
        logging.info("Phone UI ready on loopback port %s; ARM enabled: %s",
                     web.server_address[1], controller.motion_enabled)
    else:
        logging.info("Phone UI disabled: configure AETHER_PHONE_TOKEN")
    link.start()
    logging.info("STM32 heartbeat started; motor actuation disabled until hardware signoff")
    try:
        last_radio = None
        next_link_warning = 0.0
        while not stop.wait(0.1 if report else 1.0):
            sample = radio_sample
            if report and sample is not None and sample is not last_radio:
                last_radio = sample
                try:
                    report(*sample)
                except OSError:
                    logging.exception("Could not publish radio diagnostics")
            now = time.monotonic()
            if link.transport.port is None and now >= next_link_warning:
                logging.warning("STM32 USB serial disconnected; waiting for reconnect")
                next_link_warning = now + 1.0
    finally:
        if web is not None:
            web.shutdown()
            web.server_close()
            if web_thread:
                web_thread.join(timeout=2)
        try:
            link.disarm()
        except (OSError, ConnectionError):
            pass
        link.close()
        if video is not None:
            video.close()
        logging.info("AETHER service stopped")

if __name__ == "__main__":
    main()
