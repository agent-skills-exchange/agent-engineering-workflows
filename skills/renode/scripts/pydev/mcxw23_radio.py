# MCXW236 RADIO @ 0x400B0000 (CMSIS RADIO_BASE).
# 0x14: free-running tick (llhwc_cmn_wait_hclk).
# 0x08: power FSM -- firmware writes bits[2:0], waits bits[10:4] == table[state].
# PHY @ 0x424 (llhwc_phy_write_cfg_fifo_batch r7):
#   bit20 = TX FIFO full (firmware writes the next word only when this is 0)
#   bit22 = skip SW pack (MUST stay 0 or r8 never moves)
#   +0x1C bit0 = cfg-fifo done.
MCXW23_PWR_ACK = [0x01, 0x03, 0x0F, 0x23, 0x2F, 0x17, 0x1F, 0x3F]
PHY = 0x424
if request.IsInit:
    mcxw23_radio = {"tick": 0, 8: 0x10}
    mcxw23_radio[PHY] = 0
    mcxw23_radio[PHY + 0x1C] = 1
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off == 8:
        st = val & 7
        val = (val & ~0x7F0) | ((MCXW23_PWR_ACK[st] & 0x7F) << 4)
    if off == PHY:
        val = val & ~((1 << 20) | (1 << 22))
    if off == PHY + 0x1C:
        val = val | 1
    mcxw23_radio[off] = val
else:
    off = int(request.Offset)
    if off == 0x14:
        mcxw23_radio["tick"] = int(mcxw23_radio.get("tick", 0)) + 1
        request.Value = int(mcxw23_radio["tick"])
    elif off == PHY:
        request.Value = int(mcxw23_radio.get(off, 0)) & ~((1 << 20) | (1 << 22))
    elif off == PHY + 0x1C:
        request.Value = int(mcxw23_radio.get(off, 0)) | 1
    else:
        request.Value = int(mcxw23_radio.get(off, 0xFFFFFFFF))

