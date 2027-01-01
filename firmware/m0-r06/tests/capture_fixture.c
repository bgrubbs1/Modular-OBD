#include "gs_usb.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

enum { PATTERN_FRAMES = 32 };
static unsigned next[M0_CHANNELS], remaining[M0_CHANNELS];
static bool ready = true, overrun_pending;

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
    assert(!set_mode(0, 1, 1));
    assert(m0_gs_control_in(M0_GS_DEVICE_CONFIG, 1, config) == 12);
    assert(config[3] == M0_CHANNELS - 1);
    uint32_t wrong_format = 0xefbe0000u;
    assert(!m0_gs_control_out(M0_GS_HOST_FORMAT, 1, &wrong_format, sizeof(wrong_format)));
    handshake();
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

static void write_patterns(FILE *output)
{
    m0_gs_reset_all();
    handshake();
    for (unsigned ch = 0; ch < M0_CHANNELS; ++ch) {
        next[ch] = 0;
        remaining[ch] = PATTERN_FRAMES;
        assert(set_mode(ch, 1, 1 | (1u << 8)));
    }
    unsigned counts[M0_CHANNELS] = {0};
    for (unsigned i = 0; i < PATTERN_FRAMES * M0_CHANNELS; ++i) {
        struct m0_gs_frame frame;
        assert(m0_gs_receive(&frame) == M0_GS_FD_SIZE);
        assert(frame.channel < M0_CHANNELS && frame.echo_id == UINT32_MAX);
        assert(fwrite(&frame, sizeof(frame), 1, output) == 1);
        ++counts[frame.channel];
    }
    for (unsigned ch = 0; ch < M0_CHANNELS; ++ch) {
        assert(counts[ch] == PATTERN_FRAMES);
    }
}

int main(int argc, char **argv)
{
    assert(argc == 2);
    check_protocol();
    FILE *output = fopen(argv[1], "wb");
    assert(output);
    write_patterns(output);
    assert(fclose(output) == 0);
    printf("gs_usb protocol and overflow tests passed for %u channels (%u sample frames)\n",
           M0_CHANNELS, M0_CHANNELS * PATTERN_FRAMES);
    return 0;
}
