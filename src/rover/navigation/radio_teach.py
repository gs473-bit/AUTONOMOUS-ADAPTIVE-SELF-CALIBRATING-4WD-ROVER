"""Share i-BUS diagnostics locally and translate a three-position Teach switch."""

import json
import math
import os
from pathlib import Path
import struct
import tempfile

_STATUS = struct.Struct("<B10H")
MAX_SAMPLE_AGE_S = 0.35


def radio_writer(path: Path):
    """The serial owner publishes samples; other processes never open the VCP."""
    def write(timestamp, payload):
        if len(payload) != _STATUS.size:
            return
        fresh, *channels = _STATUS.unpack(payload)
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as output:
            temp = Path(output.name)
            try:
                json.dump({"at": timestamp, "channels": channels if fresh == 1 else []}, output)
                output.flush()
                os.replace(temp, path)
            finally:
                temp.unlink(missing_ok=True)
    return write


def read_channel(path: Path, channel: int, *, now: float):
    if not 1 <= channel <= 10:
        return None
    try:
        sample = json.loads(path.read_text())
        stamp, channels = sample["at"], sample["channels"]
        value = channels[channel - 1]
        if math.isfinite(stamp) and 0 <= now - stamp <= MAX_SAMPLE_AGE_S:
            if type(value) is int and 900 <= value <= 2100:
                return value
    except (OSError, IndexError, KeyError, TypeError, ValueError):
        pass
    return None


class TeachSwitch:
    """Idle -> Record -> Save. Missing frames abandon an unfinished run."""

    def __init__(self, recorder):
        self.recorder = recorder
        self.ready = False
        self.recording = False

    def update(self, value, now):
        if value is None:
            self.ready = False
            if self.recording:
                self.recording = False
                self.recorder.discard()
                return "Radio lost. Discarded unfinished Teach run"
        elif value <= 1250:
            self.ready = True
            if self.recording:
                self.recording = False
                return self.recorder.discard()
        elif 1350 <= value <= 1650 and self.ready:
            self.ready = False
            message = self.recorder.start(now)
            self.recording = True
            return message
        elif value >= 1750 and self.recording:
            # Consume even a rejected Save. The operator can use the ROS
            # service to retry or discard. Holding Save must not repeat.
            self.recording = False
            return self.recorder.save(now)
        elif value >= 1750:
            self.ready = False
        return None
