#include "gs_usb.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

enum { PATTERN_FRAMES = 32 };
static unsigned next[M0_CHANNELS], remaining[M0_CHANNELS];
static bool ready = true, overrun_pending;
static uint32_t tick_ms;

uint32_t m0_millis(void) { return tick_ms; }

static uint32_t read_le32(const uint8_t *p)
{
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

bool m0_can_start(unsigned ch, const struct m0_bittiming *nominal,
                  const struct m0_bittiming *data, bool fd)
{
    assert(ch < M0_CHANNELS && nominal->phase_seg1 && (!fd || data->phase_seg1));
    return ready;
}

void m0_can_stop(unsigned ch)
{
    assert(ch < M0_CHANNELS);
}

bool m0_can_receive(unsigned ch, struct m0_gs_frame *out, bool *overrun)
{
    *overrun = overrun_pending;
    overrun_pending = false;
    if (!remaining[ch]) {
        return false;
    }
    --remaining[ch];
    unsigned n = next[ch]++;
    switch (n % 4) {
    case 0:
        out->can_id = 0x100u + 64u * ch + n;
        out->dlc = 8;
        break;
    case 1:
        out->can_id = M0_GS_EFF | (0x18a00000u + 4096u * ch + n);
        out->dlc = 15;
        out->flags = M0_GS_FDF | M0_GS_BRS | M0_GS_ESI;
        break;
    case 2:
        out->can_id = M0_GS_EFF | (0x18a00000u + 4096u * ch + n);
        out->dlc = 0;
        break;
    default:
        out->can_id = 0x100u + 64u * ch + n;
        out->dlc = 9;
        out->flags = M0_GS_FDF;
        break;
    }
    for (unsigned i = 0; i < sizeof(out->data); ++i) {
        out->data[i] = (uint8_t)(ch * 19 + n * 7 + i);
    }
    return true;
}

static bool set_mode(unsigned ch, uint32_t mode, uint32_t flags)
{
    uint32_t config[] = {mode, flags};
    return m0_gs_control_out(M0_GS_MODE, (uint16_t)ch, config, sizeof(config));
}

static void handshake(void)
{
    uint32_t format = 0x0000beefu;
    assert(m0_gs_control_out(M0_GS_HOST_FORMAT, 1, &format, sizeof(format)));
}

static void check_protocol(void)
{
    uint8_t config[72];
    m0_gs_reset_all();
    assert(!m0_gs_control_in(M0_GS_CAPTURE_METADATA, 0, config));
    assert(!set_mode(0, 1, 1));
    assert(m0_gs_control_in(M0_GS_DEVICE_CONFIG, 1, config) == 12);
    assert(config[3] == M0_CHANNELS - 1);
    uint32_t wrong_format = 0xefbe0000u;
    assert(!m0_gs_control_out(M0_GS_HOST_FORMAT, 1, &wrong_format, sizeof(wrong_format)));
    handshake();
    assert(!m0_gs_control_in(M0_GS_CAPTURE_METADATA, 1, config));
    assert(!set_mode(0, 1, 1 | M0_GS_MODE_METADATA));
    assert(m0_gs_control_in(M0_GS_BT_CONST, 0, config) == 40);
    assert(m0_gs_control_in(M0_GS_BT_CONST_EXT, M0_CHANNELS - 1, config) == 72);
    assert(!m0_gs_control_in(M0_GS_BT_CONST_EXT, M0_CHANNELS, config));
    assert(!set_mode(M0_CHANNELS, 1, 1));
    assert(!set_mode(0, 1, 0));
    assert(!set_mode(0, 1, 3));
    assert(!set_mode(0, 1, 1u << 8));

    struct m0_bittiming wrong = {0, 1, 1, 1, 1};
    assert(!m0_gs_control_out(M0_GS_BITTIMING, 0, &wrong, sizeof(wrong)));
    ready = false;
    assert(!set_mode(0, 1, 1));
    assert(!m0_channels[0].running);
    ready = true;
    assert(set_mode(0, 1, 1));
    assert(!m0_gs_control_out(M0_GS_BITTIMING, 0, &wrong, sizeof(wrong)));
    remaining[0] = 2;
    overrun_pending = true;
    struct m0_gs_frame captured;
    assert(m0_gs_receive(&captured) == M0_GS_CLASSIC_SIZE);
    assert(captured.flags & M0_GS_OVERFLOW);
    assert(!m0_gs_receive(&captured)); // FD has no representation in classic mode.
    uint32_t stats[3];
    assert(m0_gs_control_in(M0_GS_CAPTURE_COUNTERS, 0, stats) == 12);
    assert(stats[0] == 1 && stats[1] == 0 && stats[2] == 1);
    assert(set_mode(0, 0, 0));
    assert(!m0_channels[0].running);
    m0_gs_reset_all();
    handshake();
    assert(set_mode(0, 1, 1 | (1u << 8)));
    remaining[0] = 193;
    for (unsigned i = 0; i < 193; ++i) {
        assert(!m0_gs_receive(NULL));
    }
    assert(m0_gs_control_in(M0_GS_CAPTURE_COUNTERS, 0, stats) == 12);
    assert(stats[0] == 193 && stats[1] == 1 && stats[2] == 0);
    assert(set_mode(0, 0, 0));
    assert(!m0_gs_receive(&captured)); // Stopping a channel purges its queued frames.
}

static void check_metadata(void)
{
    uint8_t caps[72];
    const uint8_t expected[16] = {0x4d, 0x30, 0x52, 0x58, 1, 0, 0, 0,
                                  0xe8, 3, 0, 0, 0xc0, 0, 0, 0};
    struct m0_gs_frame captured;
    uint32_t stats[3];
    memset(remaining, 0, sizeof(remaining));
    m0_gs_reset_all();
    handshake();
    assert(!set_mode(0, 1, 1 | M0_GS_MODE_METADATA));
    assert(m0_gs_control_in(M0_GS_CAPTURE_METADATA, 0, caps) == 16);
    assert(!memcmp(caps, expected, 16));
    assert(!set_mode(0, 1, M0_GS_MODE_METADATA));
    assert(set_mode(0, 1, 1 | M0_GS_MODE_METADATA));
    next[0] = 0;
    remaining[0] = 1;
    tick_ms = UINT32_MAX;
    m0_channels[0].received = UINT32_MAX - 1;
    assert(m0_gs_receive(&captured) == M0_GS_CLASSIC_SIZE + M0_GS_METADATA_SIZE);
    assert(read_le32((uint8_t *)&captured + 20) == UINT32_MAX);
    assert(read_le32((uint8_t *)&captured + 24) == UINT32_MAX);
    next[0] = 0;
    remaining[0] = 1;
    tick_ms = 0;
    assert(m0_gs_receive(&captured) == M0_GS_CLASSIC_SIZE + M0_GS_METADATA_SIZE);
    assert(read_le32((uint8_t *)&captured + 20) == 0);
    assert(read_le32((uint8_t *)&captured + 24) == 0);

    assert(set_mode(0, 0, 0));
    assert(set_mode(0, 1, 1 | (1u << 8) | M0_GS_MODE_METADATA));
    next[0] = 0;
    remaining[0] = 193;
    for (unsigned i = 0; i < 193; ++i) assert(!m0_gs_receive(NULL));
    assert(m0_gs_control_in(M0_GS_CAPTURE_COUNTERS, 0, stats) == 12);
    assert(stats[1] == 1);
    for (unsigned i = 0; i < 192; ++i) {
        assert(m0_gs_receive(&captured) == M0_GS_FD_SIZE + M0_GS_METADATA_SIZE);
        assert(read_le32((uint8_t *)&captured + 80) == i + 1);
    }
    remaining[0] = 1;
    assert(m0_gs_receive(&captured) == M0_GS_FD_SIZE + M0_GS_METADATA_SIZE);
    assert(read_le32((uint8_t *)&captured + 80) == 194);
    assert(captured.flags & M0_GS_OVERFLOW);
    m0_gs_reset_all();
    handshake();
    assert(!set_mode(0, 1, 1 | M0_GS_MODE_METADATA));
}

static void write_patterns(FILE *output, bool metadata)
{
    m0_gs_reset_all();
    handshake();
    if (metadata) {
        uint8_t caps[16];
        assert(m0_gs_control_in(M0_GS_CAPTURE_METADATA, 0, caps) == 16);
    }
    for (unsigned ch = 0; ch < M0_CHANNELS; ++ch) {
        next[ch] = 0;
        remaining[ch] = PATTERN_FRAMES;
        assert(set_mode(ch, 1, 1 | (1u << 8) | (metadata ? M0_GS_MODE_METADATA : 0)));
    }
    unsigned counts[M0_CHANNELS] = {0};
    for (unsigned i = 0; i < PATTERN_FRAMES * M0_CHANNELS; ++i) {
        struct m0_gs_frame frame;
        size_t length = m0_gs_receive(&frame);
        assert(length == M0_GS_FD_SIZE + (metadata ? M0_GS_METADATA_SIZE : 0));
        assert(frame.channel < M0_CHANNELS && frame.echo_id == UINT32_MAX);
        assert(fwrite(&frame, length, 1, output) == 1);
        ++counts[frame.channel];
    }
    for (unsigned ch = 0; ch < M0_CHANNELS; ++ch) {
        assert(counts[ch] == PATTERN_FRAMES);
    }
}

int main(int argc, char **argv)
{
    assert(argc == 2 || (argc == 3 && !strcmp(argv[2], "--metadata")));
    check_protocol();
    check_metadata();
    FILE *output = fopen(argv[1], "wb");
    assert(output);
    write_patterns(output, argc == 3);
    assert(fclose(output) == 0);
    printf("gs_usb protocol and overflow tests passed for %u channels (%u sample frames)\n",
           M0_CHANNELS, M0_CHANNELS * PATTERN_FRAMES);
    return 0;
}
