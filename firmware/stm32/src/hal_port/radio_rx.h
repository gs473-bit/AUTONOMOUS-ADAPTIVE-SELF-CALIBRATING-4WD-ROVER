#ifndef AETHER_RADIO_RX_H
#define AETHER_RADIO_RX_H
#include "drivers/ibus.h"

void radio_rx_init(void);
uint8_t radio_rx_snapshot(uint16_t channels[IBUS_CHANNELS]);
#endif
