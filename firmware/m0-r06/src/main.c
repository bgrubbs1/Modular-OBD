#include "NuMicro.h"
#include "board.h"

bool m0_usb_init(void);
void m0_usb_poll(void);

void ProcessHardFault(void)
{
    // Reset releases the transceiver muxes and returns the power permit to its hardware default.
    NVIC_SystemReset();
}

int main(void)
{
    if (m0_board_init()) {
        m0_gs_reset_all();
        if (m0_usb_init()) {
            for (;;) {
                m0_usb_poll();
            }
        }
    }
    for (;;) {
        __WFI();
    }
}
