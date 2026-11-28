"""Record candidate routes from the same map-frame pose used for navigation."""

import argparse
import json
import math
import os
from pathlib import Path
import tempfile
import time

from rover.navigation.grid import Point
from rover.navigation.radio_teach import TeachSwitch, read_channel


def mission_point(value) -> Point:
    if not isinstance(value, list) or len(value) != 2 or not all(
        isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
        for v in value
    ):
        raise ValueError("Expected a finite [x, y] point in meters")
    return tuple(value)


class RouteRecorder:
    def __init__(self, mission_path: Path, frame: str, *, max_gap_s: float,
                 max_step_m: float, goal_tolerance_m: float):
        if not frame or not all(math.isfinite(value) and value > 0 for value in (
            max_gap_s, max_step_m, goal_tolerance_m
        )):
            raise ValueError("Frame and positive finite recording limits are required")
        self.path = mission_path
        self.frame = frame
        self.max_gap_s = max_gap_s
        self.max_step_m = max_step_m
        self.goal_tolerance_m = goal_tolerance_m
        self._latest: tuple[Point, float] | None = None
        self._route: list[Point] | None = None
        self._interrupted = False

    def observe(self, point: Point, timestamp: float):
        if not all(map(math.isfinite, (*point, timestamp))):
            self.invalidate()
            return
        previous = self._latest
        if previous is not None and timestamp <= previous[1]:
            return
        self._latest = (point, timestamp)
        if self._route is None:
            return
        if (previous is None or timestamp - previous[1] > self.max_gap_s
                or math.dist(previous[0], point) > self.max_step_m):
            self._interrupted = True
            return
        if self._route[-1] != point:
            self._route.append(point)

    def invalidate(self):
        self._latest = None
        if self._route is not None:
            self._interrupted = True

    def _fresh_pose(self, now: float) -> Point:
        if self._latest is None or not 0 <= now - self._latest[1] <= self.max_gap_s:
            raise ValueError("Waiting for a fresh, valid mapped pose")
        return self._latest[0]

    def start(self, now: float):
        if self._route is not None:
            raise ValueError("A route is already being recorded")
        self._route = [self._fresh_pose(now)]
        self._interrupted = False
        return "Recording the mapped path"

    def discard(self):
        self._route = None
        self._interrupted = False
        return "Unsaved recording cleared"

    def save(self, now: float):
        if self._route is None or len(self._route) < 2:
            raise ValueError("Drive from the start to the destination before saving")
        if self._interrupted:
            raise ValueError("Tracking was interrupted or jumped. Discard this run and record again")
        end = self._fresh_pose(now)
        try:
            mission = json.loads(self.path.read_text())
        except FileNotFoundError:
            mission = {"goal": list(end), "routes": []}
        if not isinstance(mission, dict) or mission.get("frame_id", self.frame) != self.frame:
            raise ValueError("Mission and recording must use the same map frame")
        goal = mission_point(mission.get("goal"))
        routes = mission.get("routes", [])
        if not isinstance(routes, list) or any(
            not isinstance(route, list) or len(route) < 2
            or tuple(mission_point(point) for point in route)[-1] != goal
            for route in routes
        ):
            raise ValueError("Existing candidate routes must end at the mission goal")
        if math.dist(end, goal) > self.goal_tolerance_m:
            raise ValueError("Move closer to the saved destination, then save the run")
        route = list(self._route)
        if end != goal:
            route.append(goal)
        mission.update(frame_id=self.frame, routes=[*routes, route])
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                         prefix=f".{self.path.name}.", delete=False) as output:
            temp = Path(output.name)
            try:
                json.dump(mission, output, indent=2, allow_nan=False)
                output.write("\n")
                output.flush()
                os.fsync(output.fileno())
                os.replace(temp, self.path)
            finally:
                temp.unlink(missing_ok=True)
        self.discard()
        return f"Saved route {len(routes) + 1} to {self.path}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path)
    parser.add_argument("--pose-topic", default="/pose")
    parser.add_argument("--frame", default="map")
    parser.add_argument("--radio-status-file", type=Path)
    parser.add_argument("--teach-channel", type=int, choices=range(1, 11))

    for argument in ("max-pose-gap-s", "max-pose-step-m", "max-xy-std-m", "goal-tolerance-m"):
        parser.add_argument("--" + argument, type=float, required=True)
    options = parser.parse_args()
    if (options.radio_status_file is None) != (options.teach_channel is None):
        parser.error("Set both --radio-status-file and --teach-channel for radio Teach")
    try:
        recorder = RouteRecorder(options.mission, options.frame, max_gap_s=options.max_pose_gap_s,
                                 max_step_m=options.max_pose_step_m,
                                 goal_tolerance_m=options.goal_tolerance_m)
        if not math.isfinite(options.max_xy_std_m) or options.max_xy_std_m <= 0:
            raise ValueError("Pose uncertainty limit must be finite and positive")
    except ValueError as exc:
        parser.error(str(exc))

    import rclpy
    from geometry_msgs.msg import PoseWithCovarianceStamped
    from rclpy.node import Node
    from rclpy.time import Time
    from std_srvs.srv import Trigger

    class RecordNode(Node):
        def __init__(self):
            super().__init__("aether_route_recorder")
            self.create_subscription(PoseWithCovarianceStamped, options.pose_topic, self.pose, 10)
            self.create_service(Trigger, "~/start", self.start)
            self.create_service(Trigger, "~/save", self.save)
            self.create_service(Trigger, "~/discard", self.discard)
            if options.teach_channel is not None:
                self.teach = TeachSwitch(recorder)
                self.create_timer(0.1, self.radio_tick)

        def radio_tick(self):
            value = read_channel(options.radio_status_file, options.teach_channel,
                                 now=time.monotonic())
            try:
                message = self.teach.update(value, self.now_s())
                if message:
                    self.get_logger().info(message)
            except (ValueError, OSError) as exc:
                self.get_logger().warning(str(exc))

        def now_s(self):
            return self.get_clock().now().nanoseconds / 1e9

        def pose(self, msg):
            stamp = Time.from_msg(msg.header.stamp).nanoseconds / 1e9
            covariance = msg.pose.covariance
            if (msg.header.frame_id != options.frame
                    or not 0 <= self.now_s() - stamp <= options.max_pose_gap_s
                    or not all(math.isfinite(covariance[i])
                               and 0 <= covariance[i] <= options.max_xy_std_m ** 2
                               for i in (0, 7))):
                recorder.invalidate()
                return
            position = msg.pose.pose.position
            recorder.observe((position.x, position.y), stamp)

        def start(self, request, response):
            return self.reply(response, lambda: recorder.start(self.now_s()))

        def save(self, request, response):
            return self.reply(response, lambda: recorder.save(self.now_s()))

        def discard(self, request, response):
            return self.reply(response, recorder.discard)

        @staticmethod
        def reply(response, action):
            try:
                response.message = action()
                response.success = True
            except (ValueError, OSError) as exc:
                response.message = str(exc)
            return response

    rclpy.init()
    node = RecordNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
