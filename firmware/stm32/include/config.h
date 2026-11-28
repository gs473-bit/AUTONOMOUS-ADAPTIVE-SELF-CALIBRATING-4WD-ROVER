#ifndef AETHER_CONFIG_H
#define AETHER_CONFIG_H
/* Must stay 0 until wiring, interlocks and current limits are verified. */
#define AETHER_ACTUATION_ENABLED 0
/* Optional 1-based i-BUS stop channel. 0 disables the radio interlock.
 * Enable only after measuring both switch positions and the loss-of-RF preset.
 * Low is permit; high, intermediate, stale or invalid is stop. */
#ifndef AETHER_RADIO_STOP_CHANNEL
#define AETHER_RADIO_STOP_CHANNEL 0
#endif
#if AETHER_RADIO_STOP_CHANNEL < 0 || AETHER_RADIO_STOP_CHANNEL > 10
#error "Invalid radio stop channel"
#endif
/* Optional contiguous FL, FR, RL, RR inhibit channel block. */
#ifndef AETHER_RADIO_FIRST_WHEEL_CHANNEL
#define AETHER_RADIO_FIRST_WHEEL_CHANNEL 0
#endif
#if AETHER_RADIO_FIRST_WHEEL_CHANNEL < 0 || AETHER_RADIO_FIRST_WHEEL_CHANNEL > 7
#error "Invalid radio wheel channel block"
#endif
#if AETHER_RADIO_FIRST_WHEEL_CHANNEL && (!AETHER_RADIO_STOP_CHANNEL || \
    (AETHER_RADIO_STOP_CHANNEL >= AETHER_RADIO_FIRST_WHEEL_CHANNEL && \
     AETHER_RADIO_STOP_CHANNEL < AETHER_RADIO_FIRST_WHEEL_CHANNEL + 4))
#error "Wheel inhibits require a distinct radio stop channel"
#endif
#define AETHER_WHEELS 4u
#define AETHER_PWM_HZ 20000u
#define AETHER_TICK_HZ 1000u
#define AETHER_PID_HZ 200u
#define AETHER_TELEMETRY_HZ 20u
#define AETHER_TIMEOUT_MS 200u
#define AETHER_STOP_SETTLE_MS 30u
/* 0 = unresolved and non-armable; never synthesize mechanical/electrical ratings. */
#define AETHER_WHEEL_RADIUS_M 0.0f
#define AETHER_WHEELBASE_M 0.0f
#define AETHER_TRACK_WIDTH_M 0.0f
#define AETHER_ENCODER_COUNTS_WHEEL_REV 0.0f
#define AETHER_MAX_WHEEL_RAD_S 0.0f
#define AETHER_RAMP_DUTY_PER_S 0.0f /* TODO measure allowed duty rise per second */
#define AETHER_CURRENT_LIMIT_A 0.0f
#define AETHER_IPROPI_VOLTS_PER_AMP 0.0f
#define AETHER_BATTERY_DIVIDER_RATIO 0.0f
#define AETHER_BATTERY_LOW_V 0.0f
#define AETHER_BATTERY_CRITICAL_V 0.0f
#define AETHER_HCSR04_COUNT 4u /* Pi owns all four; no ultrasonic GPIO on STM32 */
#define AETHER_HOST_BAUD 115200u
#endif
