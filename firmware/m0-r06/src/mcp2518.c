#include "NuMicro.h"
#include "board.h"

#if M0_CHANNELS == 4

/* Microchip MCP2518FD DS20006027, CiCON/RX FIFO/register and standard SPI read/write opcodes. */
enum {
    MCP_CON = 0x000,
    MCP_NBTCFG = 0x004,
    MCP_DBTCFG = 0x008,
    MCP_FIFOCON1 = 0x05c,
    MCP_FIFOSTA1 = 0x060,
    MCP_FIFOUA1 = 0x064,
    MCP_FLTCON0 = 0x1d0,
    MCP_FLTOBJ0 = 0x1f0,
    MCP_MASK0 = 0x1f4,
    MCP_RAM = 0x400,
    MCP_OSC = 0xe00,
    MCP_OSC_READY = 1u << 10,
    MCP_MODE_LISTEN = 3,
    MCP_MODE_CONFIG = 4,
    MCP_RX_NOT_EMPTY = 1,
    MCP_RX_OVERRUN = 1u << 3,
    MCP_ISO_CRC = 1u << 5,
    MCP_MODE_SHIFT = 24,
    MCP_CURRENT_MODE_SHIFT = 21,
    MCP_RX_FIFO_INCREMENT = 1,
};

static bool spi_configured;
static bool running[2];
static const uint8_t dlc_bytes[16] = {0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64};

static void configure_spi(void)
{
    if (spi_configured) {
        return;
    }
    SYS_UnlockReg();
    // Deassert both chip selects before enabling push-pull outputs.
    PB1 = 1;
    PB2 = 1;
    GPIO_SetMode(PB, BIT1 | BIT2, GPIO_MODE_OUTPUT);
    SYS->GPB_MFP0 = (SYS->GPB_MFP0 & ~SPI1_CLK_PB3_Msk) | SPI1_CLK_PB3;
    SYS->GPB_MFP1 = (SYS->GPB_MFP1 & ~(SPI1_MOSI_PB4_Msk | SPI1_MISO_PB5_Msk)) |
                    SPI1_MOSI_PB4 | SPI1_MISO_PB5;
    CLK_SetModuleClock(SPI1_MODULE, CLK_CLKSEL2_SPI1SEL_HXT, 0);
    CLK_EnableModuleClock(SPI1_MODULE);
    SPI_Open(SPI1, SPI_MASTER, SPI_MODE_0, 8, 6000000u);
    SPI_DisableAutoSS(SPI1);
    SYS_LockReg();
    spi_configured = true;
}

static void select_chip(unsigned chip, bool enable)
{
    if (chip == 0) {
        PB2 = !enable;
    } else {
        PB1 = !enable;
    }
}

static bool exchange(uint8_t value, uint8_t *received)
{
    SPI_WRITE_TX(SPI1, value);
    uint32_t deadline = m0_millis() + 3;
    while (SPI_GET_RX_FIFO_EMPTY_FLAG(SPI1)) {
        if ((int32_t)(m0_millis() - deadline) >= 0) {
            return false;
        }
    }
    uint8_t result = (uint8_t)SPI_READ_RX(SPI1);
    if (received) {
        *received = result;
    }
    return true;
}

static bool transfer(unsigned chip, uint8_t opcode, uint16_t address, uint8_t *bytes,
                     size_t length, bool read)
{
    select_chip(chip, true);
    bool ok = exchange(opcode | (uint8_t)(address >> 8), NULL) &&
              exchange((uint8_t)address, NULL);
    for (size_t i = 0; ok && i < length; ++i) {
        ok = read ? exchange(0, &bytes[i]) : exchange(bytes[i], NULL);
    }
    select_chip(chip, false);
    return ok;
}

static bool read_bytes(unsigned chip, uint16_t address, void *data, size_t size)
{
    return transfer(chip, 0x30, address, data, size, true);
}

static bool write_word(unsigned chip, uint16_t address, uint32_t value)
{
    return transfer(chip, 0x20, address, (uint8_t *)&value, sizeof(value), false);
}

static bool mode_is(unsigned chip, unsigned mode)
{
    uint32_t began = m0_millis();
    do {
        uint32_t con;
        if (!read_bytes(chip, MCP_CON, &con, sizeof(con))) {
            return false;
        }
        if (((con >> MCP_CURRENT_MODE_SHIFT) & 7u) == mode) {
            return true;
        }
    } while (m0_millis() - began < 30);
    return false;
}

static uint32_t timing_word(const struct m0_bittiming *timing)
{
    return ((timing->brp - 1) << 24) |
           ((timing->prop_seg + timing->phase_seg1 - 1) << 16) |
           ((timing->phase_seg2 - 1) << 8) | (timing->sjw - 1);
}

bool m0_mcp_start(unsigned chip, const struct m0_bittiming *nominal,
                  const struct m0_bittiming *data)
{
    if (chip >= 2) {
        return false;
    }
    configure_spi();
    running[chip] = false;
    if (!transfer(chip, 0, 0, NULL, 0, false)) {
        return false;
    }

    uint32_t began = m0_millis();
    while (m0_millis() - began < 2) {
        // The device's SPI commands are allowed after reset recovery.
    }

    uint32_t osc;
    if (!mode_is(chip, MCP_MODE_CONFIG) ||
        !read_bytes(chip, MCP_OSC, &osc, sizeof(osc)) || !(osc & MCP_OSC_READY)) {
        return false;
    }

    // With TXQ and TEF disabled, RAM is reserved for receive FIFO1.
    const uint32_t rx_fifo = (7u << 29) | (15u << 24);
    uint32_t config = MCP_ISO_CRC | (MCP_MODE_CONFIG << MCP_MODE_SHIFT);
    if (!write_word(chip, MCP_CON, config) ||
        !write_word(chip, MCP_NBTCFG, timing_word(nominal)) ||
        !write_word(chip, MCP_DBTCFG, timing_word(data)) ||
        !write_word(chip, MCP_FIFOCON1, rx_fifo) ||
        !write_word(chip, MCP_FLTOBJ0, 0) ||
        !write_word(chip, MCP_MASK0, 0) ||
        !write_word(chip, MCP_FLTCON0, 0x81u)) {
        return false;
    }

    running[chip] = write_word(chip, MCP_CON, MCP_ISO_CRC | (MCP_MODE_LISTEN << MCP_MODE_SHIFT)) &&
                    mode_is(chip, MCP_MODE_LISTEN);
    return running[chip];
}

void m0_mcp_stop(unsigned chip)
{
    if (chip < 2 && running[chip]) {
        running[chip] = false;
        (void)write_word(chip, MCP_CON, MCP_ISO_CRC | (MCP_MODE_CONFIG << MCP_MODE_SHIFT));
    }
}

bool m0_mcp_receive(unsigned chip, struct m0_gs_frame *frame, bool *overrun)
{
    *overrun = false;
    if (chip >= 2 || !running[chip]) {
        return false;
    }

    uint32_t status;
    if (!read_bytes(chip, MCP_FIFOSTA1, &status, sizeof(status))) {
        return false;
    }
    if (status & MCP_RX_OVERRUN) {
        *overrun = true;
        uint8_t clear = 0;
        (void)transfer(chip, 0x20, MCP_FIFOSTA1, &clear, sizeof(clear), false);
    }
    if (!(status & MCP_RX_NOT_EMPTY)) {
        return false;
    }

    uint32_t offset, header[2];
    if (!read_bytes(chip, MCP_FIFOUA1, &offset, sizeof(offset)) ||
        offset > 2048u - 72u || !read_bytes(chip, MCP_RAM + (uint16_t)offset, header, sizeof(header))) {
        return false;
    }

    uint32_t flags = header[1];
    frame->dlc = (uint8_t)(flags & 15u);
    uint32_t sid = header[0] & 0x7ffu;
    bool extended = (flags & (1u << 4)) != 0;
    bool remote = (flags & (1u << 5)) != 0;
    frame->can_id = extended ? M0_GS_EFF | (sid << 18) | ((header[0] >> 11) & 0x3ffffu) : sid;
    if (remote) {
        frame->can_id |= M0_GS_RTR;
    }
    if (flags & (1u << 7)) {
        frame->flags = M0_GS_FDF | (flags & (1u << 6) ? M0_GS_BRS : 0u) |
                       (flags & (1u << 8) ? M0_GS_ESI : 0u);
    } else if (frame->dlc > 8) {
        frame->dlc = 8;
    }
    size_t bytes = dlc_bytes[frame->dlc];
    if (!remote && bytes &&
        !read_bytes(chip, MCP_RAM + (uint16_t)offset + sizeof(header), frame->data, bytes)) {
        return false;
    }

    uint8_t increment = MCP_RX_FIFO_INCREMENT;
    return transfer(chip, 0x20, MCP_FIFOCON1 + 1, &increment, sizeof(increment), false);
}

#endif
