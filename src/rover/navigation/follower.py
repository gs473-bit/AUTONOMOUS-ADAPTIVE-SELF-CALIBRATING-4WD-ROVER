"""Convert a fresh map-frame pose and a route into a bounded Mecanum command."""

from dataclasses import dataclass
import math

from rover.control.kinematics import MecanumGeometry, inverse_mecanum

Twist = tuple[float, float, float]
STOP: Twist = (0.0, 0.0, 0.0)


@dataclass(frozen=True)
class Follower:
    geometry: MecanumGeometry
    max_wheel_rad_s: float
    max_translation_m_s: float
    max_turn_rad_s: float

    def __post_init__(self):
        if not all(math.isfinite(v) and v > 0 for v in (
            self.max_wheel_rad_s, self.max_translation_m_s, self.max_turn_rad_s
        )):
            raise ValueError("Motion limits must be finite and positive")

    def command(self, pose: tuple[float, float, float], target: tuple[float, float],
                desired_yaw: float | None = None) -> Twist:
        """Return body-frame forward, strafe and yaw speeds in SI units."""
        x, y, yaw = pose
        dx, dy = target[0] - x, target[1] - y
        if not all(map(math.isfinite, (dx, dy, yaw))) or (
            desired_yaw is not None and not math.isfinite(desired_yaw)
        ):
            raise ValueError("Pose and target must be finite")
        distance = math.hypot(dx, dy)
        speed_scale = min(1.0, self.max_translation_m_s / distance) if distance else 0.0
        c, s = math.cos(yaw), math.sin(yaw)
        vx, vy = speed_scale * (c * dx + s * dy), speed_scale * (-s * dx + c * dy)
        wz = 0.0
        if desired_yaw is not None:
            error = math.remainder(desired_yaw - yaw, math.tau)
            wz = max(-self.max_turn_rad_s, min(self.max_turn_rad_s, error))

        # Compute the required wheel limit in the existing X-pattern model.
        # Scaling the whole twist preserves the direction and turn ratio.
        lever = (self.geometry.wheelbase_m + self.geometry.track_width_m) / 2
        wheel_bound = (abs(vx) + abs(vy) + lever * abs(wz)) / self.geometry.radius_m
        scale = (math.nextafter(self.max_wheel_rad_s, 0.0) / wheel_bound
                 if wheel_bound >= self.max_wheel_rad_s else 1.0)
        return vx * scale, vy * scale, wz * scale

    def wheels(self, twist: Twist):
        """Normalized FL, FR, RL, RR for diagnostics. STM32 does its own mixing."""
        return inverse_mecanum(*twist, self.geometry, self.max_wheel_rad_s)
