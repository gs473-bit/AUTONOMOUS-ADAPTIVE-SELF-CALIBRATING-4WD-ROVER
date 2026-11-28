#ifndef AETHER_RADIO_CONTROLS_H
#define AETHER_RADIO_CONTROLS_H

#include "drivers/ibus.h"

typedef struct {
    uint8_t stop;
    uint8_t inhibit_mask;
} radio_controls_t;

/* Channel numbers are 1-based. Zero means the input is disabled. */
static inline radio_controls_t radio_controls(uint8_t fresh, const uint16_t *channels,
                                              unsigned stop_channel, unsigned first_wheel_channel) {
    radio_controls_t control={0u, 0u};
    if(!fresh){
        control.stop=(stop_channel || first_wheel_channel) ? 1u : 0u;
        return control;
    }
    if(stop_channel){
        const uint16_t value=channels[stop_channel-1u];
        control.stop=(uint8_t)(value<900u || value>1250u);
    }
    if(first_wheel_channel){
        for(unsigned i=0;i<4u;i++){
            const uint16_t value=channels[first_wheel_channel-1u+i];
            if(value<900u || value>2100u)control.stop=1u;
            if(value<900u || value>1250u)control.inhibit_mask|=(uint8_t)(1u<<i);
        }
    }
    return control;
}

#endif
