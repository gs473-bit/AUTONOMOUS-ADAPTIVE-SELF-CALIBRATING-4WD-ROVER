#include <Arduino.h>
#include <stdint.h>

namespace {
constexpr int8_t kUnassigned = -1;
constexpr uint8_t kCount = 4;
constexpr uint32_t kPingPeriodMs = 60;
constexpr uint32_t kEchoTimeoutUs = 25000;
constexpr uint32_t kMinimumEchoUs = 117;
constexpr uint32_t kMaximumEchoUs = 23324;
constexpr uint32_t kStatusPeriodMs = 1000;

#if defined(AETHER_SONAR_TRIG_0) || defined(AETHER_SONAR_TRIG_1) ||     defined(AETHER_SONAR_TRIG_2) || defined(AETHER_SONAR_TRIG_3) ||     defined(AETHER_SONAR_ECHO_0) || defined(AETHER_SONAR_ECHO_1) ||     defined(AETHER_SONAR_ECHO_2) || defined(AETHER_SONAR_ECHO_3)
#if !defined(AETHER_SONAR_TRIG_0) || !defined(AETHER_SONAR_TRIG_1) ||     !defined(AETHER_SONAR_TRIG_2) || !defined(AETHER_SONAR_TRIG_3) ||     !defined(AETHER_SONAR_ECHO_0) || !defined(AETHER_SONAR_ECHO_1) ||     !defined(AETHER_SONAR_ECHO_2) || !defined(AETHER_SONAR_ECHO_3)
#error "Provide all eight reviewed sonar pins, or omit all of them"
#endif
constexpr int kTrigger[kCount] = {AETHER_SONAR_TRIG_0, AETHER_SONAR_TRIG_1,
                                  AETHER_SONAR_TRIG_2, AETHER_SONAR_TRIG_3};
constexpr int kEcho[kCount] = {AETHER_SONAR_ECHO_0, AETHER_SONAR_ECHO_1,
                               AETHER_SONAR_ECHO_2, AETHER_SONAR_ECHO_3};
#else
constexpr int kTrigger[kCount] = {-1, -1, -1, -1};
constexpr int kEcho[kCount] = {-1, -1, -1, -1};
#endif

bool configured = false;
uint8_t channel = 0;
uint32_t sequence = 0;
uint32_t previousMs = 0;

bool pinsAreConfigured() {
    bool used[20] = {};
    for (uint8_t i = 0; i < kCount; ++i) {
        const int pins[] = {kTrigger[i], kEcho[i]};
        for (int pin : pins) {
            // Reserve Uno D0/D1 for USB serial.
            if (pin == kUnassigned || pin < 2 || pin > 19 || used[pin]) return false;
            used[pin] = true;
        }
    }
    return true;
}

void status() {
    Serial.print(F("{\"v\":1,\"type\":\"status\",\"configured\":"));
    Serial.print(configured ? F("true") : F("false"));
    Serial.print(F(",\"uptime_ms\":"));
    Serial.print(static_cast<unsigned long>(millis()));
    Serial.println(F("}"));
}

void publishSample(uint32_t echoUs) {
    Serial.print(F("{\"v\":1,\"type\":\"range\",\"channel\":"));
    Serial.print(channel);
    Serial.print(F(",\"seq\":"));
    Serial.print(static_cast<unsigned long>(sequence++));
    Serial.print(F(",\"uptime_ms\":"));
    Serial.print(static_cast<unsigned long>(millis()));
    Serial.print(F(",\"echo_us\":"));
    if (echoUs >= kMinimumEchoUs && echoUs <= kMaximumEchoUs) {
        Serial.print(static_cast<unsigned long>(echoUs));
    } else {
        Serial.print(F("null"));
    }
    Serial.println(F("}"));
}
}  // namespace

void setup() {
    Serial.begin(115200);
    configured = pinsAreConfigured();
    if (configured) {
        for (uint8_t i = 0; i < kCount; ++i) {
            digitalWrite(kTrigger[i], LOW);
            pinMode(kTrigger[i], OUTPUT);
            pinMode(kEcho[i], INPUT);
        }
    }
    previousMs = millis();
    status();
}

void loop() {
    const uint32_t now = millis();
    const uint32_t period = configured ? kPingPeriodMs : kStatusPeriodMs;
    if (static_cast<uint32_t>(now - previousMs) < period) return;
    previousMs = now;
    if (!configured) {
        status();
        return;
    }

    digitalWrite(kTrigger[channel], HIGH);
    delayMicroseconds(10);
    digitalWrite(kTrigger[channel], LOW);
    publishSample(pulseIn(kEcho[channel], HIGH, kEchoTimeoutUs));
    channel = (channel + 1) % kCount;
}
