#ifndef M0_GS_USB_H
#define M0_GS_USB_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifndef M0_CHANNELS
#define M0_CHANNELS 2
#endif

#define M0_CAN_CLOCK_HZ 40000000u
#define M0_GS_CLASSIC_SIZE 20u
#define M0_GS_FD_SIZE 76u
#define M0_GS_METADATA_SIZE 8u
#define M0_GS_MODE_METADATA (1u << 16)

#define M0_GS_EFF 0x80000000u
#define M0_GS_RTR 0x40000000u
#define M0_GS_ERR 0x20000000u

enum {
    M0_GS_HOST_FORMAT = 0,
    M0_GS_BITTIMING = 1,
    M0_GS_MODE = 2,
    M0_GS_BT_CONST = 4,
    M0_GS_DEVICE_CONFIG = 5,
    M0_GS_DATA_BITTIMING = 10,
    M0_GS_BT_CONST_EXT = 11,
    M0_GS_CAPTURE_COUNTERS = 0xa0,
    M0_GS_CAPTURE_METADATA = 0xa1,
};

enum {
    M0_GS_OVERFLOW = 1u << 0,
    M0_GS_FDF = 1u << 1,
    M0_GS_BRS = 1u << 2,
    M0_GS_ESI = 1u << 3,
};

struct m0_bittiming {
    uint32_t prop_seg;
    uint32_t phase_seg1;
    uint32_t phase_seg2;
    uint32_t sjw;
    uint32_t brp;
};

struct m0_gs_frame {
    uint32_t echo_id;
    uint32_t can_id;
    uint8_t dlc;
    uint8_t channel;
    uint8_t flags;
    uint8_t reserved;
    uint8_t data[64];
    uint8_t metadata_storage[M0_GS_METADATA_SIZE];
};

struct m0_channel {
    struct m0_bittiming nominal;
    struct m0_bittiming data;
    bool running;
    bool fd;
    bool metadata;
    bool overflow_pending;
    uint32_t received;
    uint32_t queue_drops;
    uint32_t fifo_overruns;
};

extern struct m0_channel m0_channels[M0_CHANNELS];

size_t m0_gs_control_in(uint8_t request, uint16_t channel, void *reply);
bool m0_gs_control_out(uint8_t request, uint16_t channel, const void *data, size_t size);
void m0_gs_reset_all(void);
size_t m0_gs_receive(struct m0_gs_frame *out);

/* Board integration. Hardware start must enter listen-only before live reception. */
bool m0_can_start(unsigned channel, const struct m0_bittiming *nominal,
                   const struct m0_bittiming *data, bool fd);
void m0_can_stop(unsigned channel);
bool m0_can_receive(unsigned channel, struct m0_gs_frame *frame, bool *overrun);

#endif
