"""Read-only bench diagnostics for the two MPU6050s and the motor controller radio link."""
import argparse
import struct
import time

from rover.comms.protocol import Packet, RADIO_REQ, RADIO_STATUS
from rover.comms.transport import SerialTransport
from rover.sensors.mpu6050 import MPU6050


def check_imus(bus_number):
    from smbus2 import SMBus

    healthy = True
    with SMBus(bus_number) as bus:
        for address in (0x68, 0x69):
            try:
                imu = MPU6050(bus=bus, address=address)
                sample = imu.read()
            except OSError:
                sample = None
            if sample is None or not sample.valid:
                print(f"0x{address:02x}: unavailable")
                healthy = False
                continue
            gyro = ", ".join(f"{value:+.3f}" for value in sample.gyro_rad_s)
            print(f"0x{address:02x}: responding, gyro rad/s: {gyro}")
    return 0 if healthy else 1


def check_radio(device):
    transport = SerialTransport(device=device)
    transport.connect()
    try:
        sequence = 0
        while True:
            transport.send(Packet(sequence, RADIO_REQ))
            sequence = (sequence + 1) & 0xFFFF
            deadline = time.monotonic() + 0.5
            while time.monotonic() < deadline:
                status = next(
                    (p for p in transport.receive() if p.type == RADIO_STATUS), None
                )
                if status is None:
                    continue
                if len(status.payload) != struct.calcsize("<B10H"):
                    raise ValueError("Unexpected motor controller receiver status format")
                fresh, *channels = struct.unpack("<B10H", status.payload)
                print(
                    " ".join(f"CH{i}={value}" for i, value in enumerate(channels, 1))
                    if fresh else "No recent valid i-BUS frame",
                    flush=True,
                )
                break
            else:
                raise ConnectionError("No receiver status reply from motor controller")
            time.sleep(0.2)
    finally:
        transport.disconnect()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", choices=("imu", "radio"))
    parser.add_argument("--bus", type=int, default=1)
    parser.add_argument("--device", default="/dev/aether_esp")
    args = parser.parse_args()
    try:
        if args.input == "imu":
            return check_imus(args.bus)
        check_radio(args.device)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
