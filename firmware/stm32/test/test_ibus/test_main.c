#include "unity.h"
#include "drivers/radio_controls.h"
#include "../../src/drivers/ibus.c"

void setUp(void) {}
void tearDown(void) {}

static void make_frame(uint8_t frame[IBUS_FRAME_BYTES], uint16_t first) {
    frame[0] = IBUS_FRAME_BYTES;
    frame[1] = 0x40u;
    for (unsigned channel = 0; channel < IBUS_CHANNELS; ++channel) {
        const uint16_t value = first + channel;
        frame[2u + 2u * channel] = (uint8_t)value;
        frame[3u + 2u * channel] = (uint8_t)(value >> 8u);
    }

    uint16_t checksum = 0xffffu;
    for (unsigned i = 0; i < IBUS_FRAME_BYTES - 2u; ++i)
        checksum -= frame[i];
    frame[30] = (uint8_t)checksum;
    frame[31] = (uint8_t)(checksum >> 8u);
}

static void feed_frame(ibus_t *receiver, const uint8_t frame[IBUS_FRAME_BYTES],
                       uint32_t now_ms) {
    for (unsigned i = 0; i < IBUS_FRAME_BYTES; ++i)
        ibus_feed(receiver, frame[i], now_ms);
}

static void test_valid_frame_after_truncated_frame(void) {
    ibus_t receiver = {0};
    uint8_t frame[IBUS_FRAME_BYTES] = {0};
    make_frame(frame, 1100u);

    ibus_feed(&receiver, 0x99u, 10u);
    ibus_feed(&receiver, frame[0], 10u);
    ibus_feed(&receiver, frame[1], 10u);
    ibus_feed(&receiver, frame[2], 10u);
    TEST_ASSERT_FALSE(receiver.valid);

    feed_frame(&receiver, frame, 18u);
    TEST_ASSERT_TRUE(receiver.valid);
    TEST_ASSERT_EQUAL_UINT16(1100u, receiver.channels[0]);
    TEST_ASSERT_EQUAL_UINT16(1109u, receiver.channels[9]);
    TEST_ASSERT_EQUAL_UINT32(18u, receiver.last_frame_ms);
}

static void test_bad_checksum_does_not_replace_last_good_frame(void) {
    ibus_t receiver = {0};
    uint8_t frame[IBUS_FRAME_BYTES] = {0};
    make_frame(frame, 1500u);
    feed_frame(&receiver, frame, 20u);

    make_frame(frame, 1900u);
    frame[30] ^= 1u;
    feed_frame(&receiver, frame, 28u);

    TEST_ASSERT_EQUAL_UINT16(1500u, receiver.channels[0]);
    TEST_ASSERT_EQUAL_UINT32(20u, receiver.last_frame_ms);
}

static void test_independent_wheel_inhibits_and_radio_stop(void) {
    uint16_t channels[IBUS_CHANNELS];
    for (unsigned i = 0; i < IBUS_CHANNELS; ++i)
        channels[i] = 1000u;
    for (unsigned wheel = 0; wheel < 4u; ++wheel) {
        channels[4u + wheel] = 2000u;
        const radio_controls_t control = radio_controls(1u, channels, 10u, 5u);
        TEST_ASSERT_FALSE(control.stop);
        TEST_ASSERT_EQUAL_UINT8(1u << wheel, control.inhibit_mask);
        channels[4u + wheel] = 1000u;
    }
    channels[9] = 1500u;
    TEST_ASSERT_TRUE(radio_controls(1u, channels, 10u, 5u).stop);
    TEST_ASSERT_TRUE(radio_controls(0u, channels, 10u, 5u).stop);
    TEST_ASSERT_FALSE(radio_controls(0u, channels, 0u, 0u).stop);
}

int main(void) {
    UNITY_BEGIN();
    RUN_TEST(test_valid_frame_after_truncated_frame);
    RUN_TEST(test_bad_checksum_does_not_replace_last_good_frame);
    RUN_TEST(test_independent_wheel_inhibits_and_radio_stop);
    return UNITY_END();
}
