import math

import pytest

from rover.control.kinematics import MecanumGeometry
from rover.navigation.follower import Follower, STOP
from rover.navigation.grid import Grid, shortest_path
from rover.navigation.ros_preview import _command


def make_grid(*rows):
    return Grid(len(rows[0]), len(rows), 1.0, (0.0, 0.0),
                tuple({".": 0, "#": 100, "?": -1}[c] for row in rows for c in row))


def test_selects_shortest_corridor_then_reroutes_from_current_pose():
    original = make_grid(".......", ".......", ".......", ".......", ".......")
    start, goal = (0.5, 2.5), (6.5, 2.5)
    current = (2.5, 2.5)
    routes = [
        [start, goal],
        [start, current, (2.5, 0.5), (6.5, 0.5), goal],
        [start, (0.5, 4.5), (6.5, 4.5), goal],
    ]

    def plan(grid, from_point):
        return shortest_path(grid, from_point, goal, clearance_m=0,
                             routes=routes, allow_shortcuts=False)

    direct = plan(original, start)
    assert sum(math.dist(a, b) for a, b in zip(direct, direct[1:])) == 6
    updated = make_grid(".......", ".......", "...#...", ".......", ".......")
    detour = plan(updated, current)
    assert detour[0] == current and detour[-1] == goal
    assert any(y == 0.5 for x, y in detour)
    assert all(x >= current[0] for x, y in detour)
    assert all(updated.free(updated.cell(p)) for p in detour)


def test_can_cross_confirmed_open_space_but_avoids_corners_and_unknown():
    grid = make_grid(".....", ".....", ".....", ".....", ".....")
    start, goal = (0.5, 0.5), (4.5, 4.5)
    routes = [[start, (4.5, 0.5), goal]]
    path = shortest_path(grid, start, goal, clearance_m=0, routes=routes)
    assert (2.5, 2.5) in path
    blocked = make_grid(".#.", "?..", "...")
    assert shortest_path(blocked, start, (2.5, 2.5), clearance_m=0) == []


def test_respects_all_direction_footprint_clearance():
    narrow = make_grid("#####", ".....", "#####")
    start, goal = (0.5, 1.5), (4.5, 1.5)
    assert shortest_path(narrow, start, goal, clearance_m=0)
    assert shortest_path(narrow, start, goal, clearance_m=0.1) == []


def test_preview_uses_body_frame_strafe_and_limits_combined_turn():
    follower = Follower(MecanumGeometry(0.04, 0.2, 0.2), 6, 1, 2)
    twist = follower.command((0, 0, math.pi / 2), (1, 0))
    assert twist[0] == pytest.approx(0, abs=1e-12)
    assert twist[1] < 0 and twist[2] == 0
    wheels = follower.wheels(follower.command((0, 0, 0), (1, 0), math.pi / 2))
    assert max(map(abs, wheels)) <= 1
    assert wheels[0] == wheels[2] and wheels[1] == wheels[3]
    assert wheels[0] != wheels[1]
    assert _command(make_grid(".#."), (0.5, 0.5, 0), (2.5, 0.5),
                    follower, 0, [], True, True) == ([], STOP)
