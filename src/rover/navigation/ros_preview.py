"""ROS 2 adapter for inspecting navigation with a live occupancy grid and pose.

The preview topic is intentionally separate from the STM32 and teleop paths.
"""

import argparse
import json
import math
from pathlib import Path

from rover.config import load_config
from rover.control.kinematics import MecanumGeometry
from rover.navigation.follower import Follower, STOP
from rover.navigation.grid import Grid, shortest_path
from rover.navigation.route_recorder import mission_point


def _yaw(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y**2 + q.z**2))


def _command(grid, pose, goal, follower, clearance, routes, shortcuts, face_motion):
    path = shortest_path(grid, pose[:2], goal, clearance_m=clearance,
                         routes=routes, allow_shortcuts=shortcuts)
    if not path:
        return [], STOP
    tolerance = grid.resolution / 8
    if math.dist(pose[:2], goal) <= tolerance and grid.cell(pose[:2]) == grid.cell(goal):
        return path, STOP
    targets = path[1:]
    target = next((p for p in targets if math.dist(pose[:2], p) > tolerance), goal)
    heading = math.atan2(target[1] - pose[1], target[0] - pose[0]) if face_motion else None
    return path, follower.command(pose, target, heading)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path, help="JSON with goal and optional candidate paths")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--map-topic", default="/global_costmap/costmap")
    parser.add_argument("--pose-topic", default="/pose")
    parser.add_argument("--corridors-only", action="store_true")
    parser.add_argument("--face-motion", action="store_true")
    for argument in ("clearance-m", "max-translation-m-s", "max-turn-rad-s",
                     "max-map-age-s", "max-pose-age-s", "max-xy-std-m", "max-yaw-std-rad"):
        parser.add_argument("--" + argument, required=True, type=float)
    options = parser.parse_args()
    limits = (options.clearance_m, options.max_map_age_s, options.max_pose_age_s,
              options.max_xy_std_m, options.max_yaw_std_rad)
    if not all(math.isfinite(value) and value > 0 for value in limits):
        parser.error("Clearance, age and pose uncertainty limits must be finite and positive")

    try:
        mission = json.loads(options.mission.read_text())
        if not isinstance(mission, dict):
            raise ValueError("Expected a mission JSON object")
        mission_frame = mission.get("frame_id")
        if mission_frame is not None and (not isinstance(mission_frame, str) or not mission_frame):
            raise ValueError("Mission map frame must be a nonempty string")
        goal = mission_point(mission["goal"])
        routes = [tuple(mission_point(p) for p in route) for route in mission.get("routes", [])]
        if any(len(route) < 2 or route[-1] != goal for route in routes):
            raise ValueError("Each candidate route must end at the mission goal")
        if options.corridors_only and not routes:
            raise ValueError("Corridors-only mode requires at least one candidate route")
        config = load_config(options.config) if options.config else load_config()
        follower = Follower(MecanumGeometry.from_config(config),
                            float(config["mecanum"]["max_wheel_rad_s"]),
                            options.max_translation_m_s, options.max_turn_rad_s)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(f"Mission or measured rover configuration is invalid: {exc}")

    import rclpy
    from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped, TwistStamped
    from nav_msgs.msg import OccupancyGrid, Path as RosPath
    from rclpy.node import Node
    from rclpy.qos import DurabilityPolicy, QoSProfile
    from rclpy.time import Time

    class Preview(Node):
        def __init__(self):
            super().__init__("aether_navigation_preview")
            self.map_msg = None
            self.pose_msg = None
            self.route_pub = self.create_publisher(RosPath, "~/route", 1)
            self.twist_pub = self.create_publisher(TwistStamped, "~/suggested_twist", 1)
            qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
            self.create_subscription(OccupancyGrid, options.map_topic, self.set_map, qos)
            self.create_subscription(PoseWithCovarianceStamped, options.pose_topic,
                                     self.set_pose, 1)
            self.create_timer(0.2, self.tick)

        def set_map(self, msg):
            self.map_msg = msg

        def set_pose(self, msg):
            self.pose_msg = msg

        def current(self, header, seconds, now):
            age = now.nanoseconds - Time.from_msg(header.stamp).nanoseconds
            return header.frame_id and 0 <= age <= seconds * 1e9

        def tick(self):
            now = self.get_clock().now()
            m, p = self.map_msg, self.pose_msg
            path, twist = [], STOP
            frame = m.header.frame_id if m is not None else ""
            if (m is not None and p is not None and frame == p.header.frame_id
                    and (mission_frame is None or mission_frame == frame)
                    and self.current(m.header, options.max_map_age_s, now)
                    and self.current(p.header, options.max_pose_age_s, now)):
                cov = p.pose.covariance
                if (all(math.isfinite(cov[i]) and 0 <= cov[i] <= options.max_xy_std_m**2
                        for i in (0, 7))
                        and math.isfinite(cov[35]) and 0 <= cov[35] <= options.max_yaw_std_rad**2):
                    try:
                        origin = m.info.origin
                        if any(abs(v) > 1e-6 for v in (
                            origin.orientation.x, origin.orientation.y, origin.orientation.z
                        )):
                            raise ValueError("Rotated grid origin is unsupported")
                        pose = p.pose.pose
                        xy_yaw = (pose.position.x, pose.position.y, _yaw(pose.orientation))
                        grid = Grid(m.info.width, m.info.height, m.info.resolution,
                                    (origin.position.x, origin.position.y), tuple(m.data))
                        path, twist = _command(grid, xy_yaw, goal, follower, options.clearance_m,
                                               routes, not options.corridors_only, options.face_motion)
                    except (ValueError, OverflowError) as exc:
                        self.get_logger().warning(f"Waiting for a usable map and pose: {exc}")
            route = RosPath()
            route.header.frame_id = frame
            route.header.stamp = now.to_msg()
            for x, y in path:
                point = PoseStamped()
                point.header = route.header
                point.pose.position.x, point.pose.position.y = x, y
                point.pose.orientation.w = 1.0
                route.poses.append(point)
            self.route_pub.publish(route)
            suggestion = TwistStamped()
            suggestion.header.frame_id = "base_link"
            suggestion.header.stamp = route.header.stamp
            (suggestion.twist.linear.x, suggestion.twist.linear.y,
             suggestion.twist.angular.z) = twist
            self.twist_pub.publish(suggestion)

    rclpy.init()
    node = Preview()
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
