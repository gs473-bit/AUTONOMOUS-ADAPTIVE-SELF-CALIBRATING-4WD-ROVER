import json

import pytest

from rover.navigation.route_recorder import RouteRecorder


def test_teaches_multiple_routes_and_shared_destination(tmp_path):
    mission = tmp_path / "mission.json"
    recorder = RouteRecorder(mission, "map", max_gap_s=1, max_step_m=2, goal_tolerance_m=0.1)
    recorder.observe((0, 0), 1)
    recorder.start(1)
    recorder.observe((1, 0), 1.5)
    recorder.save(1.5)
    recorder.observe((0, 0), 2)
    recorder.start(2)
    recorder.observe((0.5, 0.25), 2.5)
    recorder.observe((1.05, 0), 3)
    recorder.save(3)

    assert json.loads(mission.read_text()) == {
        "frame_id": "map",
        "goal": [1, 0],
        "routes": [[[0, 0], [1, 0]], [[0, 0], [0.5, 0.25], [1.05, 0], [1, 0]]],
    }


def test_rejects_discontinuous_and_wrong_destination_runs(tmp_path):
    mission = tmp_path / "mission.json"
    original = '{"goal": [2, 0], "routes": []}'
    mission.write_text(original)
    recorder = RouteRecorder(mission, "map", max_gap_s=1, max_step_m=2, goal_tolerance_m=0.1)
    with pytest.raises(ValueError, match="fresh"):
        recorder.start(0)
    recorder.observe((0, 0), 1)
    recorder.start(1)
    recorder.observe((1, 0), 1.5)
    with pytest.raises(ValueError, match="destination"):
        recorder.save(1.5)
    recorder.observe((2, 0), 3)
    with pytest.raises(ValueError, match="interrupted"):
        recorder.save(3)
    assert mission.read_text() == original
