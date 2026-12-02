#include <Arduino.h>
extern "C" {
#include "protocol/packet.h"
#include "safety/failsafe.h"
}

static packet_parser_t parser;
static uint16_t tx_sequence;

// Serial commissioning only. No driver enables, motor PWM or encoder GPIO.
static void reply(const packet_t &request) {
    packet_t response = {};
    response.sequence = tx_sequence++;
    response.payload[0] = static_cast<uint8_t>(request.sequence);
    response.payload[1] = static_cast<uint8_t>(request.sequence >> 8);
    response.length = 3;
    response.type = PKT_NACK;
    response.payload[2] = 5; // Unsupported command

    switch (request.type) {
    case PKT_STATUS_REQ:
        if (request.length == 0) {
            response = {};
            response.sequence = tx_sequence - 1;
            response.type = PKT_TELEMETRY;
            response.length = 59;
            response.payload[52] = STATE_DISARMED; // Validity mask stays zero.
        } else {
            response.payload[2] = 2;
        }
        break;
    case PKT_STOP:
    case PKT_DISARM:
    case PKT_HEARTBEAT:
        if (request.length == 0) {
            response.type = PKT_ACK;
            response.length = 2;
        } else {
            response.payload[2] = 2;
        }
        break;
    case PKT_ARM:
    case PKT_DRIVE:
        response.payload[2] = 4; // Motion interlock
        break;
    }

    uint8_t frame[PROTO_MAX_FRAME];
    size_t size = 0;
    if (packet_encode(&response, frame, sizeof(frame), &size)) {
        Serial.write(frame, size);
    }
}

void setup() {
    packet_parser_init(&parser);
    Serial.begin(115200);
}

void loop() {
    while (Serial.available()) {
        packet_t request;
        if (packet_parser_feed(&parser, Serial.read(), &request) == 1) {
            reply(request);
        }
    }
}
