#include "NuMicro.h"
#include "board.h"

#define LO16(value) ((uint8_t)((value) & 255u))
#define HI16(value) ((uint8_t)((value) >> 8))
#define CONFIGURATION(type, packet) \
    9, type, 32, 0, 1, 1, 0, 0x80, 250, \
    9, 4, 0, 0, 2, 0xff, 0xff, 0xff, 0, \
    7, 5, 0x81, 2, LO16(packet), HI16(packet), 0, \
    7, 5, 0x02, 2, LO16(packet), HI16(packet), 0

enum { OS_REQUEST = 0x20, OS_DESCRIPTOR_INDEX = 7 };
enum { IN_EP = 1, OUT_EP = 2 };

static uint8_t device_descriptor[] = {
    18, 1, 0x10, 0x02, 0, 0, 0, 64,
    LO16(M0_USB_VID), HI16(M0_USB_VID), LO16(M0_USB_PID), HI16(M0_USB_PID),
    0x06, 0x01, 1, 2, 0, 1,
};
static uint8_t qualifier[] = {10, 6, 0x10, 0x02, 0, 0, 0, 64, 1, 0};
static uint8_t high_configuration[] = {CONFIGURATION(2, 512)};
static uint8_t full_configuration[] = {CONFIGURATION(2, 64)};
static uint8_t high_other_configuration[] = {CONFIGURATION(7, 512)};
static uint8_t full_other_configuration[] = {CONFIGURATION(7, 64)};
static uint8_t language[] = {4, 3, 9, 4};
static const uint16_t manufacturer[] = {
    0x0318, 'M','o','d','u','l','a','r',' ','O','B','D',
};
static const uint16_t product[] = {
    0x0330, 'M','o','d','u','l','a','r',' ','O','B','D',' ','R','0','6',' ','R','e','c','e','i','v','e',
};
static uint8_t *strings[] = {language, (uint8_t *)manufacturer, (uint8_t *)product};
static uint8_t os20[] = {
    10, 0, 0, 0, 0, 0, 3, 6, 178, 0,
    8, 0, 1, 0, 0, 0, 168, 0,
    8, 0, 2, 0, 0, 0, 160, 0,
    20, 0, 3, 0, 'W', 'I', 'N', 'U', 'S', 'B', 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    132, 0, 4, 0, 7, 0, 42, 0,  // REG_MULTI_SZ DeviceInterfaceGUIDs
    'D', 0, 'e', 0, 'v', 0, 'i', 0, 'c', 0, 'e', 0, 'I', 0, 'n', 0,
    't', 0, 'e', 0, 'r', 0, 'f', 0, 'a', 0, 'c', 0, 'e', 0, 'G', 0,
    'U', 0, 'I', 0, 'D', 0, 's', 0, 0, 0,
    80, 0,
    '{', 0, '0', 0, '0', 0, '8', 0, '5', 0, '3', 0, 'c', 0, '4', 0,
    'b', 0, '-', 0, '7', 0, '3', 0, 'a', 0, 'b', 0, '-', 0, '4', 0,
    'f', 0, 'a', 0, '1', 0, '-', 0, 'b', 0, '6', 0, 'd', 0, 'f', 0,
    '-', 0, '3', 0, 'd', 0, 'a', 0, '9', 0, 'e', 0, '4', 0, '2', 0,
    '3', 0, 'd', 0, 'd', 0, '4', 0, 'c', 0, '}', 0, 0, 0, 0, 0,
};
static uint8_t bos[] = {
    5, 15, 33, 0, 1,
    28, 16, 5, 0,
    0xd8, 0xdd, 0x60, 0xdf, 0x45, 0x89, 0x4c, 0xc7, 0x9c, 0xd2, 0x65, 0x9d, 0x9e, 0x64, 0x8a, 0x9f,
    0, 0, 3, 6, sizeof(os20), 0, OS_REQUEST, 0,
};

static S_HSUSBD_INFO_T descriptors = {
    .gu8DevDesc = device_descriptor,
    .gu8ConfigDesc = high_configuration,
    .gu8StringDesc = strings,
    .gu8QualDesc = qualifier,
    .gu8FullConfigDesc = full_configuration,
    .gu8HSOtherConfigDesc = full_other_configuration,
    .gu8FSOtherConfigDesc = high_other_configuration,
    .gu8BosDesc = bos,
};

_Static_assert(sizeof(product) == 48, "product string length");
_Static_assert(sizeof(bos) == 33 && sizeof(os20) == 178, "WinUSB descriptor lengths");
_Static_assert(sizeof(high_configuration) == 32, "configuration length");

static _Alignas(4) uint8_t ctrl_data[72];
static struct m0_gs_frame frame;
static size_t frame_size, frame_offset, endpoint_packet;
static bool vendor_out_pending, busy, configured;

static void stall_control(void)
{
    HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk);
    HSUSBD_SET_CEP_STATE(HSUSBD_CEPCTL_STALLEN_Msk);
}

static void prepare_control_in(uint8_t *bytes, size_t length)
{
    size_t requested = gUsbCmd.wLength;
    size_t count = length < requested ? length : requested;
    g_hsusbd_CtrlZero = count < requested && count % 64u == 0;
    HSUSBD_PrepareCtrlIn(bytes, (uint32_t)count);
    HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk | HSUSBD_CEPINTEN_INTKIEN_Msk);
}

static void get_descriptor(uint16_t value)
{
    gUsbCmd = (S_HSUSBD_CMD_T){
        .bmRequestType = 0x80, .bRequest = 6, .wValue = value,
        .wIndex = (uint16_t)HSUSBD->SETUP5_4,
        .wLength = (uint16_t)HSUSBD->SETUP7_6,
    };

    unsigned index = value & 255u;
    if ((value >> 8) == 3u && index < sizeof(strings) / sizeof(strings[0])) {
        prepare_control_in(strings[index], strings[index][0]);
        return;
    }
    bool high_speed = (HSUSBD->OPER & HSUSBD_OPER_CURSPD_Msk) != 0;
    if (!index) {
        switch (value >> 8) {
        case 1: prepare_control_in(device_descriptor, sizeof(device_descriptor)); return;
        case 2: prepare_control_in(high_speed ? high_configuration : full_configuration,
                                   sizeof(high_configuration)); return;
        case 6: prepare_control_in(qualifier, sizeof(qualifier)); return;
        case 7: prepare_control_in(high_speed ? full_other_configuration : high_other_configuration,
                                   sizeof(high_other_configuration)); return;
        case 15: prepare_control_in(bos, sizeof(bos)); return;
        default: break;
        }
    }
    stall_control();
}

static void vendor_request(void)
{
    if (gUsbCmd.bmRequestType == 0xc0 && gUsbCmd.bRequest == OS_REQUEST &&
        gUsbCmd.wIndex == OS_DESCRIPTOR_INDEX && !gUsbCmd.wValue) {
        prepare_control_in(os20, sizeof(os20));
        return;
    }

    if (gUsbCmd.wIndex != 0 || !configured) {
        stall_control();
        return;
    }
    if (gUsbCmd.bRequest == M0_GS_CAPTURE_METADATA &&
        (gUsbCmd.bmRequestType != 0xc1 || gUsbCmd.wValue != 0 || gUsbCmd.wLength != 16)) {
        stall_control();
        return;
    }
    if (gUsbCmd.bmRequestType == 0xc1) {
        size_t count = m0_gs_control_in(gUsbCmd.bRequest, gUsbCmd.wValue, ctrl_data);
        if (count) {
            prepare_control_in(ctrl_data, count);
            return;
        }
    } else if (gUsbCmd.bmRequestType == 0x41 && gUsbCmd.wLength &&
               gUsbCmd.wLength <= sizeof(struct m0_bittiming)) {
        vendor_out_pending = true;
        HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk | HSUSBD_CEPINTEN_RXPKIEN_Msk);
        HSUSBD_SET_CEP_STATE(HSUSBD_CEPCTL_NAKCLR);
        return;
    }
    stall_control();
}

static void reset_capture(void)
{
    frame_size = frame_offset = 0;
    busy = false;
    m0_gs_reset_all();
}

static void configure_endpoints(void)
{
    HSUSBD->EP[EPA].EPRSPCTL = HSUSBD_EPRSPCTL_FLUSH_Msk;
    HSUSBD->EP[EPB].EPRSPCTL = HSUSBD_EPRSPCTL_FLUSH_Msk;
    HSUSBD_CLR_EP_INT_FLAG(EPA, HSUSBD_EPINTSTS_TXPKIF_Msk);
    HSUSBD_CLR_EP_INT_FLAG(EPB, HSUSBD_EPINTSTS_RXPKIF_Msk | HSUSBD_EPINTSTS_SHORTRXIF_Msk);
    endpoint_packet = HSUSBD->OPER & HSUSBD_OPER_CURSPD_Msk ? 512 : 64;
    HSUSBD_SetEpBufAddr(EPA, 0x200, 512);
    HSUSBD_SET_MAX_PAYLOAD(EPA, endpoint_packet);
    HSUSBD_ConfigEp(EPA, IN_EP, HSUSBD_EP_CFG_TYPE_BULK, HSUSBD_EP_CFG_DIR_IN);
    HSUSBD_SetEpBufAddr(EPB, 0x400, 512);
    HSUSBD_SET_MAX_PAYLOAD(EPB, endpoint_packet);
    HSUSBD_ConfigEp(EPB, OUT_EP, HSUSBD_EP_CFG_TYPE_BULK, HSUSBD_EP_CFG_DIR_OUT);
}

static void poll_bus(void)
{
    uint32_t flags = HSUSBD->BUSINTSTS & HSUSBD->BUSINTEN;
    if (flags & HSUSBD_BUSINTSTS_RSTIF_Msk) {
        HSUSBD_SwReset();
        HSUSBD_ResetDMA();
        configure_endpoints();
        HSUSBD_SET_ADDR(0);
        HSUSBD_CLR_CEP_INT_FLAG(0x1ffcu);
        HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk);
        vendor_out_pending = configured = false;
        reset_capture();
    }
    if (flags & HSUSBD_BUSINTSTS_HISPDIF_Msk) {
        configure_endpoints();
    }
    if (flags & HSUSBD_BUSINTSTS_SUSPENDIF_Msk) {
        // Capture must be reopened after suspend.
        reset_capture();
        configure_endpoints();
    }
    if (flags & HSUSBD_BUSINTSTS_VBUSDETIF_Msk) {
        if (HSUSBD_IS_ATTACHED()) {
            HSUSBD_ENABLE_USB();
        } else {
            HSUSBD_DISABLE_USB();
            vendor_out_pending = configured = false;
            reset_capture();
        }
    }
    HSUSBD_CLR_BUS_INT_FLAG(flags);
}

static void poll_control(void)
{
    uint32_t flags = HSUSBD->CEPINTSTS & HSUSBD->CEPINTEN;
    if (flags & HSUSBD_CEPINTSTS_SETUPPKIF_Msk) {
        HSUSBD_CLR_CEP_INT_FLAG(0x1fffu);
        vendor_out_pending = false;
        g_hsusbd_CtrlZero = 0;
        uint16_t setup = (uint16_t)HSUSBD->SETUP1_0;
        uint16_t value = (uint16_t)HSUSBD->SETUP3_2;
        if (setup == 0x0680u) {
            get_descriptor(value);
        } else if (((setup & 0xffe0u) == 0x0680u) ||
                   (setup == 0x0900u && value > 1u) || ((setup & 0x60u) == 0x20u)) {
            stall_control();
        } else {
            HSUSBD_ProcessSetupPacket();
        }
    } else if (flags & HSUSBD_CEPINTSTS_RXPKIF_Msk) {
        uint32_t count = HSUSBD->CEPRXCNT & HSUSBD_CEPRXCNT_RXCNT_Msk;
        HSUSBD_CLR_CEP_INT_FLAG(HSUSBD_CEPINTSTS_RXPKIF_Msk);
        for (uint32_t i = 0; i < count; ++i) {
            uint8_t byte = HSUSBD->CEPDAT_BYTE;
            if (i < sizeof(ctrl_data)) {
                ctrl_data[i] = byte;
            }
        }
        bool pending = vendor_out_pending;
        vendor_out_pending = false;
        if (!pending || count != gUsbCmd.wLength || count > sizeof(ctrl_data) ||
            !m0_gs_control_out(gUsbCmd.bRequest, gUsbCmd.wValue, ctrl_data, count)) {
            stall_control();
            return;
        }
        HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk | HSUSBD_CEPINTEN_STSDONEIEN_Msk);
        HSUSBD_SET_CEP_STATE(HSUSBD_CEPCTL_NAKCLR);
    } else if (flags & HSUSBD_CEPINTSTS_INTKIF_Msk) {
        HSUSBD_CLR_CEP_INT_FLAG(HSUSBD_CEPINTSTS_INTKIF_Msk | HSUSBD_CEPINTSTS_TXPKIF_Msk);
        HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk | HSUSBD_CEPINTEN_TXPKIEN_Msk);
        HSUSBD_CtrlIn();
    } else if (flags & HSUSBD_CEPINTSTS_TXPKIF_Msk) {
        HSUSBD_CLR_CEP_INT_FLAG(HSUSBD_CEPINTSTS_TXPKIF_Msk);
        HSUSBD_SET_CEP_STATE(HSUSBD_CEPCTL_NAKCLR);
        if (g_hsusbd_CtrlInSize || g_hsusbd_CtrlZero) {
            g_hsusbd_CtrlZero = 0;
            HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk | HSUSBD_CEPINTEN_INTKIEN_Msk);
        } else {
            HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk | HSUSBD_CEPINTEN_STSDONEIEN_Msk);
        }
    } else if (flags & HSUSBD_CEPINTSTS_STSDONEIF_Msk) {
        HSUSBD_UpdateDeviceState();
        if (gUsbCmd.bmRequestType == 0 && gUsbCmd.bRequest == 9) {
            configured = gUsbCmd.wValue == 1;
            if (!configured) {
                reset_capture();
                configure_endpoints();
            }
        }
        HSUSBD_CLR_CEP_INT_FLAG(HSUSBD_CEPINTSTS_STSDONEIF_Msk);
        HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk);
    }
    HSUSBD->CEPINTEN |= HSUSBD_CEPINTEN_SETUPPKIEN_Msk;
}

bool m0_usb_init(void)
{
    if (HSUSBD_Open(&descriptors, NULL, NULL) != HSUSBD_OK) {
        return false;
    }
    HSUSBD_SetVendorRequest(vendor_request);
    HSUSBD_ENABLE_USB_INT(HSUSBD_GINTEN_USBIEN_Msk | HSUSBD_GINTEN_CEPIEN_Msk);
    HSUSBD_ENABLE_BUS_INT(HSUSBD_BUSINTEN_RSTIEN_Msk | HSUSBD_BUSINTEN_HISPDIEN_Msk |
                          HSUSBD_BUSINTEN_SUSPENDIEN_Msk | HSUSBD_BUSINTEN_RESUMEIEN_Msk |
                          HSUSBD_BUSINTEN_VBUSDETIEN_Msk);
    HSUSBD_SetEpBufAddr(CEP, 0, 64);
    HSUSBD_ENABLE_CEP_INT(HSUSBD_CEPINTEN_SETUPPKIEN_Msk);
    HSUSBD_Start();
    if (HSUSBD_IS_ATTACHED()) {
        HSUSBD_ENABLE_USB();
    }
    return true;
}

void m0_usb_poll(void)
{
    poll_bus();
    poll_control();
    if (!configured) {
        return;
    }

    // Drain the gs_usb-compatible OUT endpoint without forwarding any data.
    HSUSBD_EP_T *out = &HSUSBD->EP[EPB];
    if (out->EPINTSTS & (HSUSBD_EPINTSTS_RXPKIF_Msk | HSUSBD_EPINTSTS_SHORTRXIF_Msk)) {
        unsigned received = out->EPDATCNT & 0xffffu;
        for (unsigned i = 0; i < received; ++i) {
            (void)out->EPDAT_BYTE;
        }
        out->EPINTSTS = HSUSBD_EPINTSTS_RXPKIF_Msk | HSUSBD_EPINTSTS_SHORTRXIF_Msk;
    }

    HSUSBD_EP_T *in = &HSUSBD->EP[EPA];
    if (busy && !(in->EPINTSTS & HSUSBD_EPINTSTS_TXPKIF_Msk)) {
        m0_gs_receive(NULL);
        return;
    }
    busy = false;
    if (frame_offset == frame_size) {
        frame_size = m0_gs_receive(&frame);
        frame_offset = 0;
    } else {
        m0_gs_receive(NULL);
    }
    if (!frame_size) {
        return;
    }

    size_t remaining = frame_size - frame_offset;
    size_t count = remaining < endpoint_packet ? remaining : endpoint_packet;
    const uint8_t *bytes = (const uint8_t *)&frame;
    in->EPINTSTS = HSUSBD_EPINTSTS_TXPKIF_Msk;
    for (size_t i = 0; i < count; ++i) {
        in->EPDAT_BYTE = bytes[frame_offset++];
    }
    in->EPRSPCTL = count < endpoint_packet ? HSUSBD_EP_RSPCTL_SHORTTXEN : 0;
    in->EPTXCNT = (uint32_t)count;
    busy = true;
}
