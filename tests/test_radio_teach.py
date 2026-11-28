import struct

from rover.navigation.radio_teach import TeachSwitch, radio_writer, read_channel
from rover.navigation.route_recorder import RouteRecorder


def test_radio_teach_saves_once_and_discards_on_loss(tmp_path):
    mission = tmp_path / "mission.json"
    recorder = RouteRecorder(mission, "map", max_gap_s=1, max_step_m=2, goal_tolerance_m=0.1)
    switch = TeachSwitch(recorder)

    recorder.observe((0, 0), 1)
    assert switch.update(1500, 1) is None
    switch.update(1000, 1)
    assert switch.update(1500, 1) == "Recording the mapped path"
    recorder.observe((1, 0), 1.5)
    assert switch.update(2000, 1.5).startswith("Saved route 1")
    assert switch.update(2000, 1.6) is None

    saved = mission.read_bytes()
    recorder.observe((0, 0), 2)
    switch.update(1000, 2)
    switch.update(1500, 2)
    recorder.observe((1, 0), 2.5)
    assert "Discarded" in switch.update(None, 2.5)
    assert switch.update(2000, 2.5) is None
    assert mission.read_bytes() == saved


def test_radio_status_requires_fresh_valid_channel(tmp_path):
    path = tmp_path / "radio.json"
    write = radio_writer(path)
    channels = [1000] * 8 + [1500, 2000]
    write(10, struct.pack("<B10H", 1, *channels))
    assert read_channel(path, 9, now=10.1) == 1500
    assert read_channel(path, 0, now=10.1) is None
    assert read_channel(path, 9, now=10.5) is None
    write(11, struct.pack("<B10H", 0, *channels))
    assert read_channel(path, 9, now=11.1) is None
