"""Offline Uno sonar frame validator. Not connected to motion or hardware."""
import json
import math

LIMIT = 160
MASK = (1 << 32) - 1


def _u32(x):
    return type(x) is int and 0 <= x <= MASK


def _fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


class SonarReplay:
    """Ingest one complete byte line, timestamped by the receiving host.

    Caller must reset on serial session boundaries and discard queued data.
    Freshness is an injected replay threshold, not a stopping-distance claim.
    Missing, timed-out, malformed and stale data are never valid clearance.
    """

    def __init__(self, max_age_s):
        if not math.isfinite(max_age_s) or max_age_s <= 0:
            raise ValueError("positive finite replay freshness required")
        self.max_age_s = max_age_s
        self.reset()

    def reset(self):
        self._configure = False
        self._readings = {}
        self._device = self._host = self._seq = self._channel = None

    def ingest(self, line, received_s):
        try:
            return self._ingest(line, received_s)
        except (ValueError, TypeError, UnicodeError, RecursionError):
            self.reset()
            return False

    def _ingest(self, line, received_s):
        if (type(line) is not bytes or len(line) > LIMIT or
                not line.endswith(b"\n") or line.count(b"\n") != 1 or
                not math.isfinite(received_s) or received_s < 0 or
                (self._host is not None and received_s < self._host)):
            raise ValueError("invalid envelope or host clock")
        frame = json.loads(line.decode("ascii"), object_pairs_hook=_fields)
        if (type(frame) is not dict or type(frame.get("v")) is not int or
                frame["v"] != 1):
            raise ValueError("invalid version")
        dev = frame.get("uptime_ms")
        if not _u32(dev):
            raise ValueError("invalid uptime")
        if frame.get("type") == "status":
            if set(frame) != {"v", "type", "configured", "uptime_ms"} or type(frame["configured"]) is not bool:
                raise ValueError("invalid status")
            self.reset()
            self._configure = frame["configured"]
            self._device, self._host = dev, received_s
            return self._configure
        if (frame.get("type") != "range" or
                set(frame) != {"v", "type", "channel", "seq", "uptime_ms", "echo_us"} or
                not self._configure):
            raise ValueError("range without a compatible configured session")
        ch, seq, echo = frame["channel"], frame["seq"], frame["echo_us"]
        if (type(ch) is not int or not 0 <= ch <= 3 or not _u32(seq) or
                (echo is not None and (type(echo) is not int or not 117 <= echo <= 23324))):
            raise ValueError("invalid sample")
        if ((dev - self._device) & MASK) >= (1 << 31):
            raise ValueError("device clock went backwards; require new status")
        if self._seq is None:
            if seq != 0 or ch != 0:
                raise ValueError("unrecognized sample origin")
        elif seq != ((self._seq + 1) & MASK) or ch != (self._channel + 1) % 4:
            raise ValueError("duplicate, missing or out-of-order sample")
        self._seq, self._channel = seq, ch
        self._device, self._host = dev, received_s
        if echo is None:
            self._readings.pop(ch, None)
        else:
            self._readings[ch] = (echo, received_s)
        return echo is not None

    def snapshot(self, now_s):
        """Return four echo widths. Unknown channels are None; no permit output."""
        if (not math.isfinite(now_s) or not self._configure or
                self._host is None or now_s < self._host):
            return (None,) * 4
        return tuple(
            reading[0] if reading and now_s - reading[1] <= self.max_age_s else None
            for reading in (self._readings.get(ch) for ch in range(4))
        )
