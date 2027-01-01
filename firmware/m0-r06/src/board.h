#ifndef M0_R06_BOARD_H
#define M0_R06_BOARD_H

#include "gs_usb.h"

bool m0_board_init(void);
uint32_t m0_millis(void);
bool m0_mcp_start(unsigned chip, const struct m0_bittiming *nominal,
                  const struct m0_bittiming *data);
void m0_mcp_stop(unsigned chip);
bool m0_mcp_receive(unsigned chip, struct m0_gs_frame *frame, bool *overrun);

#endif
