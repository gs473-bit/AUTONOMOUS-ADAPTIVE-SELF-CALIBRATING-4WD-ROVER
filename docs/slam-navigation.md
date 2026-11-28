# Mapping, route replanning, and iPhone video

## Teach routes with manual driving

Start the recorder on the Pi in the ROS 2 environment that provides the mapped
pose. Use one recorder per mission file. Its allowed pose gap and step should
match your localization update rate, measured manual speeds and position noise.
Use a goal tolerance that matches the space at the destination. See all flags
with `python -m rover.navigation.route_recorder --help`. For example, with
values for a small test course:

```sh
python -m rover.navigation.route_recorder mission.json \
  --max-pose-gap-s 0.5 --max-pose-step-m 0.15 \
  --max-xy-std-m 0.10 --goal-tolerance-m 0.10
```

1. Put the rover at the start and wait for a stable map-frame pose. From a
   second shell in the same ROS domain, call
   `ros2 service call /aether_route_recorder/start std_srvs/srv/Trigger '{}'`.
2. Drive manually to the destination. The recorder collects mapped positions
   regardless of how steering commands reach the rover. The documented
   FlySky receiver path is receive-only diagnostics. Use the existing phone
   controls if commissioned, or a transmitter setup that already drives the rover.
3. Stop at the destination, then call
   `ros2 service call /aether_route_recorder/save std_srvs/srv/Trigger '{}'`.
   The first saved run creates the mission and sets its destination. Repeat
   to append routes that finish near the same point, using the same map.
4. If a run loses pose tracking or the pose jumps, call
   `ros2 service call /aether_route_recorder/discard std_srvs/srv/Trigger '{}'`
   and begin that run again. Close the recorder after saving your final run.

The recorder is independent of the phone page and transmitter. Start and Save
are ROS service calls. Reopen the navigation preview after saving routes so
that it reads the updated mission file.

## Inspect a navigation mission

`rover.navigation.ros_preview` uses a metric ROS 2 occupancy or cost grid and the rover's pose in the same map frame. Use a live grid that combines the SLAM map with current obstacles from a range or depth source. A saved map provides only static obstacles. The Pi CSI preview provides RGB images to the operator. It does not generate a metric free-space grid.

- For SLAM Toolbox, supply laser scans and odometry/TF to the mapping stack. To use a camera for obstacle clearance, use a calibrated source that publishes metric depth and convert it to a cost grid. Keep unseen cells unknown.
- The preview subscribes to `/global_costmap/costmap` by default. It needs a full `nav_msgs/OccupancyGrid` on every update (Nav2 `always_send_full_costmap: true`) and `geometry_msgs/PoseWithCovarianceStamped` on `/pose`. Match the topic QoS to the adapter (reliable, transient-local map and reliable, volatile pose), and use an axis-aligned grid and matching pose/grid frame.
- Set the goal and any number of candidate paths in map-frame meters. Each route ends at the same goal. For example:

  ```json
  {
    "goal": [4.0, 2.0],
    "routes": [
      [[1.0, 1.0], [4.0, 1.0], [4.0, 2.0]],
      [[1.0, 1.0], [1.0, 2.0], [4.0, 2.0]]
    ]
  }
  ```

- With shortcuts enabled, the route is the shortest eight-connected known-free grid path from the latest pose to the goal. The listed candidate paths are useful when setting up the mission, but they do not restrict the planner. Use `--corridors-only` to restrict the search to the union of those rasterized paths. A detour may rejoin any connected corridor.
- Set clearance to cover the rover’s swept radius plus a measured margin. The planner rejects unknown or occupied cells, inflates around them and disallows squeezing diagonally between blocked corners. A missing route, stale map, stale pose, or excessive pose uncertainty yields a zero command. Replanning never resets to the mission start.
- Pass the measured wheel geometry and speed ceiling through the rover YAML. Run `python -m rover.navigation.ros_preview --help` for the required clearance, age, uncertainty and velocity arguments. The node publishes `/aether_navigation_preview/route` and `/aether_navigation_preview/suggested_twist`. Add `--face-motion` to turn toward the next waypoint while translating. The default holds off on yaw commands, using Mecanum strafe when needed. When wired to the production command path, the STM32 mixer turns a chassis twist into distinct speeds for each wheel.

This is an off-motor preview. The ROS mapper, dynamic obstacle grid, calibrated pose source and command arbitration have to be validated on the rover before connecting the preview output to the leased STM32 DRIVE path.

## Watch the CSI camera on an iPhone

1. On the existing Pi service, set `AETHER_PHONE_ENABLE_CAMERA=1` and configure `AETHER_PHONE_TOKEN` as for the phone control page. This uses the Pi’s Picamera2 installation and can run while motor actuation is disabled.
2. Reach the existing authenticated loopback UI through the configured HTTPS proxy or private VPN. Open that URL in Safari on the iPhone, enter the token and tap **Start camera**.
3. The page continuously refreshes authenticated JPEG frames while visible. It stops the preview on a connection failure or when the page is hidden. Keep one owner for the CSI camera. A second SLAM process must use a coordinated frame source or a separate sensor.

Mapping stack reference: [ROS SLAM Toolbox](https://index.ros.org/p/slam_toolbox/).
