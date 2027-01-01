#include "gs_usb.h"
#include "board.h"

#include <string.h>

enum {
    MODE_LISTEN = 1u << 0,
    MODE_FD = 1u << 8,
    FEATURE_BT_CONST_EXT = 1u << 10,
    QUEUE_CAPACITY = 192,
};

static const uint8_t dlc_to_length[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64};
static const struct m0_bittiming default_nominal = {0, 31, 8, 4, 2};
static const struct m0_bittiming default_data = {0, 14, 5, 4, 1};

struct timing_limits {
    uint32_t seg1_min, seg1_max, seg2_min, seg2_max, sjw_max, brp_min, brp_max, brp_step;
};

struct configuration {
    uint8_t reserved[3], channel_count_minus_one;
    uint32_t software_version, hardware_version;
};

struct mode_request {
    uint32_t mode;
    uint32_t flags;
};

struct m0_channel m0_channels[M0_CHANNELS];

struct queued_frame {
    struct m0_gs_frame frame;
    uint32_t tick_ms, sequence;
};
static struct queued_frame queue[QUEUE_CAPACITY];
static unsigned count, first, next_channel;
static bool little_endian_host, metadata_negotiated;

static const struct {
    uint32_t features, clock_hz;
    struct timing_limits nominal, data;
} caps = {
    MODE_LISTEN | MODE_FD | FEATURE_BT_CONST_EXT, M0_CAN_CLOCK_HZ,
    {2, 256, 1, 128, 128, 1, 256, 1},
    {1, 32, 1, 16, 16, 1, 32, 1},
};

_Static_assert(sizeof(struct m0_gs_frame) == M0_GS_FD_SIZE + M0_GS_METADATA_SIZE, "gs_usb frame storage");
_Static_assert(offsetof(struct m0_gs_frame, data) == 12, "gs_usb header ABI");
_Static_assert(sizeof(struct configuration) == 12, "gs_usb configuration ABI");
_Static_assert(sizeof(caps) == 72, "gs_usb timing constants ABI");
_Static_assert(M0_CHANNELS == 2 || M0_CHANNELS == 4, "invalid hardware profile");

static bool timing_valid(const struct m0_bittiming *timing, bool data_phase)
{
    const struct timing_limits *limits = data_phase ? &caps.data : &caps.nominal;
    uint32_t seg1 = timing->prop_seg + timing->phase_seg1;
    uint32_t ceiling = data_phase ? 8000000u : 1000000u;

    if (timing->prop_seg > limits->seg1_max || timing->phase_seg1 > limits->seg1_max ||
        seg1 < limits->seg1_min || seg1 > limits->seg1_max ||
        timing->phase_seg2 < limits->seg2_min || timing->phase_seg2 > limits->seg2_max ||
        timing->brp < 1 || timing->brp > limits->brp_max ||
        timing->sjw < 1 || timing->sjw > limits->sjw_max || timing->sjw > timing->phase_seg2) {
        return false;
    }

    return (uint64_t)timing->brp * (1u + seg1 + timing->phase_seg2) * ceiling >= M0_CAN_CLOCK_HZ;
}

static void flush_channel(unsigned channel)
{
    unsigned kept = 0;
    for (unsigned i = 0; i < count; ++i) {
        struct queued_frame *item = &queue[(first + i) % QUEUE_CAPACITY];
        if (item->frame.channel != channel) {
            queue[(first + kept++) % QUEUE_CAPACITY] = *item;
        }
    }
    count = kept;
}

static void stop_channel(unsigned ch)
{
    if (m0_channels[ch].running) {
        m0_can_stop(ch);
    }
    m0_channels[ch].running = false;
    m0_channels[ch].fd = false;
    m0_channels[ch].metadata = false;
    m0_channels[ch].overflow_pending = false;
    flush_channel(ch);
}

void m0_gs_reset_all(void)
{
    for (unsigned ch = 0; ch < M0_CHANNELS; ++ch) {
        stop_channel(ch);
        m0_channels[ch] = (struct m0_channel){
            .nominal = default_nominal,
            .data = default_data,
        };
    }
    count = first = next_channel = 0;
    little_endian_host = false;
    metadata_negotiated = false;
}

bool m0_gs_control_out(uint8_t request, uint16_t ch, const void *buffer, size_t size)
{
    if (request == M0_GS_HOST_FORMAT) {
        uint32_t byte_order;
        metadata_negotiated = false;
        if (size != sizeof(byte_order)) {
            return false;
        }
        memcpy(&byte_order, buffer, sizeof(byte_order));
        little_endian_host = byte_order == 0x0000beefu;
        return little_endian_host;
    }
    if (!little_endian_host || ch >= M0_CHANNELS) {
        return false;
    }

    struct m0_channel *channel = &m0_channels[ch];
    switch (request) {
    case M0_GS_BITTIMING:
    case M0_GS_DATA_BITTIMING: {
        struct m0_bittiming timing;
        bool data_phase = request == M0_GS_DATA_BITTIMING;
        if (channel->running || size != sizeof(timing)) {
            return false;
        }
        memcpy(&timing, buffer, sizeof(timing));
        if (!timing_valid(&timing, data_phase)) {
            return false;
        }
        if (data_phase) {
            channel->data = timing;
        } else {
            channel->nominal = timing;
        }
        return true;
    }
    case M0_GS_MODE: {
        struct mode_request mode;
        if (size != sizeof(mode)) {
            return false;
        }
        memcpy(&mode, buffer, sizeof(mode));
        if (mode.mode == 0) {
            stop_channel(ch);
            return true;
        }
        if (mode.mode != 1 || !(mode.flags & MODE_LISTEN) ||
            (mode.flags & ~(MODE_LISTEN | MODE_FD | M0_GS_MODE_METADATA)) ||
            ((mode.flags & M0_GS_MODE_METADATA) && !metadata_negotiated)) {
            return false;
        }
        stop_channel(ch);
        bool fd = (mode.flags & MODE_FD) != 0;
        if (!m0_can_start(ch, &channel->nominal, &channel->data, fd)) {
            return false;
        }
        channel->fd = fd;
        channel->metadata = (mode.flags & M0_GS_MODE_METADATA) != 0;
        channel->running = true;
        return true;
    }
    default:
        return false;
    }
}

size_t m0_gs_control_in(uint8_t request, uint16_t ch, void *reply)
{
    if (request == M0_GS_CAPTURE_METADATA) {
        if (!little_endian_host || ch != 0) {
            return 0;
        }
        const uint8_t metadata_caps[16] = {
            0x4d, 0x30, 0x52, 0x58, 1, 0, 0, 0,
            0xe8, 0x03, 0, 0, 0xc0, 0, 0, 0,
        };
        memcpy(reply, metadata_caps, sizeof(metadata_caps));
        metadata_negotiated = true;
        return sizeof(metadata_caps);
    }
    if (request == M0_GS_DEVICE_CONFIG) {
        const struct configuration config = {{0}, M0_CHANNELS - 1, 2, 6};
        memcpy(reply, &config, sizeof(config));
        return sizeof(config);
    }

    if (ch >= M0_CHANNELS) {
        return 0;
    }
    switch (request) {
    case M0_GS_BT_CONST:
        memcpy(reply, &caps, 40);
        return 40;
    case M0_GS_BT_CONST_EXT:
        memcpy(reply, &caps, sizeof(caps));
        return sizeof(caps);
    case M0_GS_CAPTURE_COUNTERS: {
        const struct m0_channel *channel = &m0_channels[ch];
        const uint32_t counters[] = {channel->received, channel->queue_drops, channel->fifo_overruns};
        memcpy(reply, counters, sizeof(counters));
        return sizeof(counters);
    }
    default:
        return 0;
    }
}

static void take_hardware(unsigned ch)
{
    struct m0_channel *state = &m0_channels[ch];
    if (!state->running) {
        return;
    }

    struct m0_gs_frame frame = {0};
    bool overrun = false;
    bool found = m0_can_receive(ch, &frame, &overrun);
    if (overrun) {
        state->fifo_overruns++;
        state->overflow_pending = true;
    }
    if (!found || frame.dlc >= sizeof(dlc_to_length)) {
        return;
    }
    if (!state->fd && (frame.flags & M0_GS_FDF)) {
        return;
    }
    uint32_t tick_ms = m0_millis();
    ++state->received;
    if (count == QUEUE_CAPACITY) {
        ++state->queue_drops;
        state->overflow_pending = true;
        return;
    }
    frame.echo_id = UINT32_MAX;
    frame.channel = (uint8_t)ch;
    if (state->overflow_pending) {
        frame.flags |= M0_GS_OVERFLOW;
        state->overflow_pending = false;
    }
    queue[(first + count++) % QUEUE_CAPACITY] = (struct queued_frame){
        .frame = frame, .tick_ms = tick_ms, .sequence = state->received,
    };
}

static void put_le32(uint8_t *p, uint32_t value)
{
    for (unsigned i = 0; i < 4; ++i) {
        p[i] = (uint8_t)(value >> (8u * i));
    }
}

size_t m0_gs_receive(struct m0_gs_frame *out)
{
    for (unsigned i = 0; i < M0_CHANNELS; ++i) {
        take_hardware((next_channel + i) % M0_CHANNELS);
    }
    next_channel = (next_channel + 1) % M0_CHANNELS;
    if (!out || !count) {
        return 0;
    }
    struct queued_frame item = queue[first];
    *out = item.frame;
    first = (first + 1) % QUEUE_CAPACITY;
    --count;
    size_t length = m0_channels[out->channel].fd ? M0_GS_FD_SIZE : M0_GS_CLASSIC_SIZE;
    if (m0_channels[out->channel].metadata) {
        uint8_t *bytes = (uint8_t *)out;
        put_le32(bytes + length, item.tick_ms);
        put_le32(bytes + length + 4, item.sequence);
        length += M0_GS_METADATA_SIZE;
    }
    return length;
}
