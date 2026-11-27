#include "drivers/ibus.h"

void ibus_feed(ibus_t *receiver, uint8_t byte, uint32_t now_ms) {
    if (receiver->seen_byte && now_ms - receiver->last_byte_ms > 3u)
        receiver->used = 0;
    receiver->seen_byte = 1;
    receiver->last_byte_ms = now_ms;

    if (receiver->used == 0u && byte != IBUS_FRAME_BYTES)
        return;
    if (receiver->used == 1u && byte != 0x40u) {
        receiver->used = byte == IBUS_FRAME_BYTES ? 1u : 0u;
        return;
    }
    receiver->frame[receiver->used++] = byte;
    if (receiver->used < IBUS_FRAME_BYTES)
        return;
    receiver->used = 0;

    uint16_t checksum = 0xffffu;
    for (unsigned i = 0; i < IBUS_FRAME_BYTES - 2u; ++i)
        checksum -= receiver->frame[i];
    const uint16_t received = receiver->frame[30] | ((uint16_t)receiver->frame[31] << 8u);
    if (checksum != received)
        return;

    for (unsigned i = 0; i < IBUS_CHANNELS; ++i)
        receiver->channels[i] = receiver->frame[2u + 2u*i] |
                               ((uint16_t)receiver->frame[3u + 2u*i] << 8u);
    receiver->last_frame_ms = now_ms;
    receiver->valid = 1;
}
