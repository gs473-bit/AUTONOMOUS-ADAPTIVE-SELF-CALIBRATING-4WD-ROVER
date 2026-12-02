# ESP motor controller

The Raspberry Pi 4B hosts the camera, sonar, IMUs, navigation and phone UI. The ESP replaces the Nucleo on the four-wheel motor-control side. The initial firmware supports USB serial commissioning with motor power disconnected.

1. Build the reference classic ESP32 profile with `pio run -d firmware/esp`. Confirm the actual board ID, USB interface and flash configuration before uploading. The profile uses Arduino Serial at 115200 baud.
2. On the Pi, identify the board's port under `/dev/serial/by-id/`. Fill in the board-specific identifiers in `deploy/99-aether-esp.rules.template`, install it as `/etc/udev/rules.d/99-aether-esp.rules`, reload udev rules and reconnect the board. Verify that `/dev/aether_esp` resolves to the identified port.
3. With motor power disconnected, request STATUS. Expect DISARMED and a zero sensor-validity mask. HEARTBEAT, STOP and DISARM return ACK. ARM and DRIVE return NACK. This build never configures motor outputs.
4. Before powered operation, implement and validate the actual ESP pin allocation for four DRV8876 channels, four quadrature encoders, current and battery sensing, receiver diagnostics and E-stop feedback. Verify shutdown on reset and the independent 200 ms drive timeout on the selected board.

The Nucleo pin tables, ST-LINK upload commands and STM32 bench schematic describe the previous controller only.
