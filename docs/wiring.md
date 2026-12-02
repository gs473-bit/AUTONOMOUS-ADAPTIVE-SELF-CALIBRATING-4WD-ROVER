> **Controller revision — ESP.** See the [ESP setup guide](esp-controller.md). The Nucleo-specific wiring and flashing instructions below apply only to the previous board.

# AETHER-X 01 split-architecture wiring — DRAFT, not verified

**PROPOSED: verify against actual wiring before applying power.** This diagram does NOT authorize motor power. Pi UART GPIO14/15 are **NOT USED**; Nucleo communicates through ST-LINK USB VCP on USART2 PA2/PA3.

| Component | Pin/port | Connects to | Voltage | Notes |
|---|---|---|---|---|
| Wattnine 3S2P battery (+) | Pack output | Fuse then physical NC E-stop then motor power distribution | 9.2–12.6V label | User confirms 4 A CONTINUOUS, 12 V nominal, 4,000 mAh; still verify short-circuit/BMS peak current and connector polarity |
| Motor distribution | Fused motor branch | 4x Pololu DRV8876 #4037 VIN | pack voltage | Motor power **DISCONNECTED** for Pi and firmware tests |
| Battery (−) | Motor return wiring | Driver GND return, separate heavy current path | 0V ref | Do not send motor current through Pi GPIO/header ground |
| Pi USB-C | Independent 5.1V 3A-rated regulated supply | Raspberry Pi 4B | 5.1V | Verify actual PSU and cable; **never raw 12.6V battery** |
| Nucleo ST-LINK USB | USB-A from powered Pi | NUCLEO-F303RE ST-LINK/V2-1 | USB 5V | Check JP5 / Nucleo power jumpers and board manual before other supplies; never backfeed Pi 5V rail |
| Nucleo UART2 | PA2 TX / PA3 RX internal to ST-LINK VCP | Pi `/dev/aether_stm32` (fallback /dev/ttyACM0) | MCU 3.3V logic, USB external | DO NOT cross-wire Pi GPIO UART to these pins |
| Pi GY-521 VCC/GND | Pi physical pins 1 / 6 | GY-521 VCC/GND | 3.3V proposed | Confirm breakout regulator and pull-up levels with actual board |
| Pi GY-521 SDA/SCL | Pi physical pins 3 / 5 | GPIO2 SDA1 / GPIO3 SCL1 | 3.3V I2C | Default address 0x68 subject to i2cdetect |
| 4× Pi HC-SR04 VCC/GND | Pi regulated 5 V/GND distribution | Each sensor VCC/GND | 5 V | Four separate units; verify total supply budget and grounding |
| Pi HC-SR04 TRIG ×4 | 4 distinct BCM GPIO outputs | Each sensor TRIG | 3.3 V logic | BCM numbers TODO; no guessing mounting positions |
| Pi HC-SR04 ECHO ×4 | Four separate 2.2kΩ upper / 3.3kΩ lower divider circuits then 4 distinct BCM GPIO inputs | Each sensor ECHO | 5 V -> ~3.0 V at GPIO (nominal) | FOUR protected echoes; measure each divider before Pi hookup; resistor choices preliminary |
| Nucleo PWM 1/2/3/4 | TIM1 PA8/PA9/PA10 + TIM17 PB9 | DRV8876 EN/IN1 FL/FR/RL/RR | 3.3V | PH/EN chosen; PWM ~20kHz if verified 72MHz clock |
| Nucleo DIR x4 | PC8 / PC9 / PC10 / PC11 | DRV8876 PH/IN2 | 3.3V | Proposed |
| Nucleo nSLEEP x4 | PB3 / PB4 / PB5 / PB12 | DRV8876 SLP | 3.3V | External fail-low pulldowns required; PB3/4 debug conflict review |
| Nucleo nFAULT x4 | PC4 / PC5 / PB10 / PB8 | DRV8876 FLT (active low) | 3.3V or carrier pullup TODO | Four distinct EXTI lines if enabled |
| Nucleo CS/IPROPI x4 | PB0/PB1/PC0/PC1 ADC1 | DRV8876 CS | **0–3.3V MAX** | Pololu nominal 2.49 V/A may exceed ADC input at high current; analog divider/clamp TBD |
| Nucleo battery ADC | PC2 ADC1 | Battery via selected voltage divider | 0–3.3V | MUST handle full 12.6V and spikes, resistor values TODO |
| Nucleo encoders A/B | TIM2 PA0/PA1 (FL); TIM3 PA6/PA7 (FR); TIM4 PB6/PB7 (RL); TIM8 PC6/PC7 (RR) | Yellow A, Green B per motor | 3.3V IO only | Blue encoder VCC 3.3V only after physical verification, Black GND |
| NC E-stop status | PB13 input pullup | Normally-closed contact to GND when released | 3.3V | Open circuit = ESTOP; use independent *motor-power* cut contact |
| FS-iA10B i-BUS servo signal | Non-inverting 3.3 V buffer output | PB11 / CN10-18 (USART3 RX) | 3.3 V logic into STM32 | Bench diagnostics only. Servo output, not the SENS port. |
| FS-iA10B power | B/VCC + and GND | Regulated 5 V and shared logic GND (CN10-20) | 5 V | Verify port polarity and join only grounds between the receiver supply and Nucleo USB supply. |
| Second MPU6050 | Same I²C, 3.3 V and GND pins as primary | Pi I²C1 | 3.3 V | Primary AD0 to GND (0x68), secondary AD0 to verified 3.3 V logic rail (0x69). Verify both breakout pull-ups. |
| Smartphone manual UI | Wi-Fi -> HTTPS/VPN reverse proxy -> Pi loopback web API -> USB VCP -> Nucleo | Dedicated Pi-to-STM32 serial link | software | PIN/port independent of STM32; token & limits required; browser STOP is NOT E-stop |
| Motor outputs | DRV8876 OUT1/OUT2 | Motor red / white | 12V nominal | Swapping leads reverses rotation; do not hot-plug |
| Driver PMODE | GND | Each driver PMODE | 0V | PH/EN mode selected before awakening drivers |

Why **PH/EN**: one PWM plus one direction per motor, easier to enforce signed limits and independent nSLEEP defaults. On Pololu #4037 confirm PMODE and on-board defaults, fault/current-sense scaling against its actual schematic; 3.3V on SLEEP changes current limiting.

**No-go until inspected:** tested fuse/E-stop, Nucleo board power jumpers, verified independent motor supply/ground routing, encoder voltage, IC ADC protection, external SLEEP pull-downs, per-motor current and stall data. A normal 4A-marked pack can be overloaded by four motor stalls. Electrical cut-off may permit coasting.
