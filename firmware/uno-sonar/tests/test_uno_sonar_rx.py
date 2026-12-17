"""Run: python3 -B -m unittest discover -s firmware/uno-sonar/tests -v"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "host"))
from uno_sonar_rx import SonarReplay


def line(**frame):
    return (json.dumps(frame, separators=(",", ":")) + "\n").encode("ascii")


def status(configured=True, uptime=0):
    return line(v=1, type="status", configured=configured, uptime_ms=uptime)


def sample(seq=0, channel=0, echo=2000, uptime=100):
    return line(v=1, type="range", channel=channel, seq=seq,
                uptime_ms=uptime, echo_us=echo)


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.rx = SonarReplay(0.5)
        self.assertTrue(self.rx.ingest(status(), 0.0))

    def test_good_range_and_expiry(self):
        self.assertTrue(self.rx.ingest(sample(), 0.1))
        self.assertEqual(self.rx.snapshot(0.4), (2000, None, None, None))
        self.assertEqual(self.rx.snapshot(0.7), (None,) * 4)

    def test_timeout_invalidates_only_its_channel(self):
        for j in range(4):
            self.assertTrue(self.rx.ingest(sample(j, j, uptime=100+j*60), 0.1+j*0.06))
        self.assertFalse(self.rx.ingest(sample(4, 0, None, 340), 0.34))
        self.assertEqual(self.rx.snapshot(0.4), (None, 2000, 2000, 2000))

    def test_bad_frames_fail_closed(self):
        cases = [
            b"x" * 180 + b"\n", b"{\n", b'{"v":1,"v":1}\n',
            b'{"v":2}\n', sample(channel=4), sample(echo=True),
            sample(echo=0), sample(echo=25000), sample()[:-1],
            sample(channel=2, seq=1), sample(seq=1),
        ]
        for bad in cases:
            with self.subTest(bad=bad):
                self.rx.ingest(status(), 0.0)
                self.rx.ingest(sample(), 0.1)
                self.assertFalse(self.rx.ingest(bad, 0.2))
                self.assertEqual(self.rx.snapshot(0.2), (None,) * 4)

    def test_duplicate_clears_cache(self):
        self.rx.ingest(sample(), 0.1)
        self.assertFalse(self.rx.ingest(sample(), 0.11))
        self.assertEqual(self.rx.snapshot(0.15), (None,) * 4)

    def test_unconfigured_disconnect_and_startup(self):
        self.rx.ingest(sample(), 0.1)
        self.rx.reset()
        self.assertFalse(self.rx.ingest(sample(), 0.2))
        self.assertFalse(self.rx.ingest(status(False), 0.3))
        self.assertFalse(self.rx.ingest(sample(), 0.4))
        self.assertEqual(self.rx.snapshot(0.4), (None,) * 4)
        self.assertTrue(self.rx.ingest(status(), 0.5))
        self.assertTrue(self.rx.ingest(sample(), 0.6))

    def test_reboot_and_device_clock_wrap(self):
        self.rx.ingest(status(uptime=0xfffffff0), 0.1)
        self.assertTrue(self.rx.ingest(sample(uptime=32), 0.2))
        self.assertFalse(self.rx.ingest(sample(1, 1, uptime=3), 0.3))
        self.assertEqual(self.rx.snapshot(0.3), (None,) * 4)
        self.assertTrue(self.rx.ingest(status(), 0.4))
        self.assertTrue(self.rx.ingest(sample(), 0.5))

    def test_per_channel_expiry_and_clock_regression(self):
        self.rx.ingest(sample(), 0.1)
        self.rx.ingest(sample(1, 1, uptime=160), 0.5)
        self.assertEqual(self.rx.snapshot(0.65), (None, 2000, None, None))
        self.assertFalse(self.rx.ingest(sample(2, 2, uptime=220), 0.3))
        self.assertEqual(self.rx.snapshot(0.7), (None,) * 4)


if __name__ == "__main__":
    unittest.main()
