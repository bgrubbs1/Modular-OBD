#include "NuMicro.h"
#include "board.h"

#include <string.h>

static volatile uint32_t milliseconds;
static unsigned active_on_chip;
static const struct { uint8_t length, dlc; } fd_lengths[] = {
    {12, 9}, {16, 10}, {20, 11}, {24, 12}, {32, 13}, {48, 14}, {64, 15},
};

uint32_t m0_millis(void)
{
    return milliseconds;
}

void SysTick_Handler(void)
{
    ++milliseconds;
}

bool m0_board_init(void)
{
    SYS_UnlockReg();
    CLK_EnableXtalRC(CLK_PWRCTL_HIRCEN_Msk | CLK_PWRCTL_HXTEN_Msk);
    if (!CLK_WaitClockReady(CLK_STATUS_HIRCSTB_Msk | CLK_STATUS_HXTSTB_Msk)) {
        SYS_LockReg();
        return false;
    }
    CLK->PCLKDIV = CLK_PCLKDIV_APB0DIV_DIV2 | CLK_PCLKDIV_APB1DIV_DIV2;
    CLK_SetCoreClock(200000000u);
    SystemCoreClockUpdate();
    if (SystemCoreClock != 200000000u) {
        SYS_LockReg();
        return false;
    }

    CLK->AHBCLK0 |= CLK_AHBCLK0_GPACKEN_Msk | CLK_AHBCLK0_GPBCKEN_Msk;
    // R06A SW1 and R16 keep the shared SILENT net high. PA3 stays high impedance.
    GPIO_SetMode(PA, BIT3 | BIT4, GPIO_MODE_INPUT);
    GPIO_SetMode(PB, BIT7 | BIT11 | BIT12 | BIT13, GPIO_MODE_INPUT);
    PA5 = 0;
    GPIO_SetMode(PA, BIT5, GPIO_MODE_OUTPUT);

    SYS->GPB_MFP2 = (SYS->GPB_MFP2 & ~CAN0_RXD_PB10_Msk) | CAN0_RXD_PB10;
    SYS->GPB_MFP1 = (SYS->GPB_MFP1 & ~CAN1_RXD_PB6_Msk) | CAN1_RXD_PB6;

    CLK_SetModuleClock(CANFD0_MODULE, CLK_CLKSEL0_CANFD0SEL_HCLK, CLK_CLKDIV5_CANFD0(5));
    CLK_SetModuleClock(CANFD1_MODULE, CLK_CLKSEL0_CANFD1SEL_HCLK, CLK_CLKDIV5_CANFD1(5));
    CLK_EnableModuleClock(CANFD0_MODULE);
    CLK_EnableModuleClock(CANFD1_MODULE);

    SYS->USBPHY = (SYS->USBPHY & ~(SYS_USBPHY_HSUSBROLE_Msk | SYS_USBPHY_HSUSBACT_Msk)) |
                  SYS_USBPHY_HSUSBEN_Msk;
    CLK_SysTickDelay(20);
    SYS->USBPHY |= SYS_USBPHY_HSUSBACT_Msk;
    CLK_EnableModuleClock(HSUSBD_MODULE);
    SYS_LockReg();
    return SysTick_Config(SystemCoreClock / 1000u) == 0;
}

static CANFD_T *on_chip(unsigned ch)
{
    return ch == 0 ? CANFD0 : CANFD1;
}

static uint32_t nominal_register(const struct m0_bittiming *t)
{
    return ((t->brp - 1) << CANFD_NBTP_NBRP_Pos) |
           ((t->sjw - 1) << CANFD_NBTP_NSJW_Pos) |
           ((t->prop_seg + t->phase_seg1 - 1) << CANFD_NBTP_NTSEG1_Pos) |
           ((t->phase_seg2 - 1) << CANFD_NBTP_NTSEG2_Pos);
}

static uint32_t data_register(const struct m0_bittiming *t)
{
    return ((t->brp - 1) << CANFD_DBTP_DBRP_Pos) |
           ((t->sjw - 1) << CANFD_DBTP_DSJW_Pos) |
           ((t->prop_seg + t->phase_seg1 - 1) << CANFD_DBTP_DTSEG1_Pos) |
           ((t->phase_seg2 - 1) << CANFD_DBTP_DTSEG2_Pos);
}

static bool base_power_ready(unsigned ch)
{
    if (!PB12 || (ch == 1 && !PB13)) {
        return false;
    }
    PA5 = 1;
    uint32_t started = m0_millis();
    do {
        if (!PB12 || (ch == 1 && !PB13)) {
            break;
        }
        if (PA4) {
            return true;
        }
    } while (m0_millis() - started < 25);
    if (!active_on_chip) {
        PA5 = 0;
    }
    return false;
}

bool m0_can_start(unsigned ch, const struct m0_bittiming *nominal,
                  const struct m0_bittiming *data, bool fd)
{
#if M0_CHANNELS == 4
    if (ch >= 2) {
        return m0_mcp_start(ch - 2, nominal, data);
    }
#endif
    if (ch >= 2 || !base_power_ready(ch)) {
        return false;
    }

    CANFD_T *controller = on_chip(ch);
    // 14 receive entries of 72 bytes fit in the controller's 1 KiB message RAM.
    CANFD_FD_T config = {.sElemSize = {.u32UserDef = 1, .u32RxFifo0 = 14}};
    CANFD_GetDefaultConfig(&config, fd ? CANFD_OP_CAN_FD_MODE : CANFD_OP_CAN_MODE);
    CANFD_Open(controller, &config);
    // The vendor library leaves the controller in INIT/CCE until RunToNormal.
    uint32_t halted = CANFD_CCCR_INIT_Msk | CANFD_CCCR_CCE_Msk;
    if ((controller->CCCR & halted) != halted ||
        (controller->RXF0C & CANFD_RXF0C_F0S_Msk) != (14u << CANFD_RXF0C_F0S_Pos)) {
        m0_can_stop(ch);
        return false;
    }

    controller->CCCR |= CANFD_CCCR_MON_Msk | CANFD_CCCR_DAR_Msk;
    controller->NBTP = nominal_register(nominal);
    if (fd) {
        controller->DBTP = data_register(data);
    }
    controller->TXBC = 0;
    controller->TXEFC = 0;
    CANFD_SetGFC(controller, eCANFD_ACC_NON_MATCH_FRM_RX_FIFO0,
                 eCANFD_ACC_NON_MATCH_FRM_RX_FIFO0, 0, 0);
    controller->IR = CANFD_IR_RF0N_Msk | CANFD_IR_RF0L_Msk;
    if (CANFD_RunToNormal(controller, TRUE) != 0 ||
        (controller->CCCR & (CANFD_CCCR_MON_Msk | CANFD_CCCR_INIT_Msk)) != CANFD_CCCR_MON_Msk) {
        m0_can_stop(ch);
        return false;
    }
    active_on_chip |= 1u << ch;
    return true;
}

void m0_can_stop(unsigned ch)
{
#if M0_CHANNELS == 4
    if (ch >= 2) {
        m0_mcp_stop(ch - 2);
        return;
    }
#endif
    if (ch < 2) {
        on_chip(ch)->CCCR |= CANFD_CCCR_INIT_Msk;
        active_on_chip &= ~(1u << ch);
        if (!active_on_chip) {
            PA5 = 0;
        }
    }
}

static uint8_t to_wire_dlc(uint32_t length, bool fd)
{
    if (length <= 8) {
        return (uint8_t)length;
    }
    if (fd) {
        for (unsigned i = 0; i < sizeof(fd_lengths) / sizeof(fd_lengths[0]); ++i) {
            if (fd_lengths[i].length == length) {
                return fd_lengths[i].dlc;
            }
        }
    }
    return 0xff;
}

bool m0_can_receive(unsigned ch, struct m0_gs_frame *frame, bool *overrun)
{
#if M0_CHANNELS == 4
    if (ch >= 2) {
        return m0_mcp_receive(ch - 2, frame, overrun);
    }
#endif
    *overrun = false;
    if (ch >= 2 || !(active_on_chip & (1u << ch))) {
        return false;
    }
    if (!PB12 || !PA4 || (ch == 1 && !PB13)) {
        m0_can_stop(ch);
        return false;
    }

    CANFD_T *controller = on_chip(ch);
    CANFD_FD_MSG_T msg;
    *overrun = (controller->IR & CANFD_IR_RF0L_Msk) != 0;
    unsigned received = CANFD_ReadRxFifoMsg(controller, 0, &msg);
    if (*overrun) {
        controller->IR = CANFD_IR_RF0L_Msk;
    }
    if (!received) {
        return false;
    }
    bool fd = msg.bFDFormat != 0;
    uint32_t payload_size = !fd && msg.u32DLC > 8 ? 8 : msg.u32DLC;
    frame->dlc = to_wire_dlc(payload_size, fd);
    if (frame->dlc == 0xff) {
        return false;
    }
    frame->can_id = msg.u32Id;
    if (msg.eIdType == eCANFD_XID) {
        frame->can_id |= M0_GS_EFF;
    }
    if (msg.eFrmType == eCANFD_REMOTE_FRM) {
        frame->can_id |= M0_GS_RTR;
    } else {
        memcpy(frame->data, msg.au8Data, payload_size);
    }
    if (fd) {
        frame->flags = M0_GS_FDF | (msg.bBitRateSwitch ? M0_GS_BRS : 0u) |
                       (msg.bErrStaInd ? M0_GS_ESI : 0u);
    }
    return true;
}
