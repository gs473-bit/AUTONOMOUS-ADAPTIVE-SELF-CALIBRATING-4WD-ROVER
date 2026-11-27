#ifndef AETHER_IBUS_H
#define AETHER_IBUS_H
#include <stdint.h>

#define IBUS_FRAME_BYTES 32u
#define IBUS_CHANNELS 10u
#define IBUS_MAX_AGE_MS 100u

typedef struct {
    uint8_t frame[IBUS_FRAME_BYTES];
    uint8_t used;
    uint8_t seen_byte;
    uint32_t last_byte_ms;
    uint8_t valid;
    uint32_t last_frame_ms;
    uint16_t channels[IBUS_CHANNELS];
} ibus_t;

void ibus_feed(ibus_t *receiver, uint8_t byte, uint32_t now_ms);
#endif
