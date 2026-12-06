# MCXW236 PMC (PERI_PMC.h). 1 in PDRUNCFG0 = powered off.
# PDRUNCFGSET0 @ 0xC0, PDRUNCFGCLR0 @ 0xC8, PDRUNCFG0 @ 0xB8.
# BLE wait: STATUS.FSMBLESTATE (bits 24:20) == 2 (clock out) or 6 (radio).
if request.IsInit:
    mcxw23_pmc = {0xB8: 0}
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off == 0xC0:
        mcxw23_pmc[0xB8] = int(mcxw23_pmc.get(0xB8, 0)) | val
    elif off == 0xC8:
        mcxw23_pmc[0xB8] = int(mcxw23_pmc.get(0xB8, 0)) & ~val
    else:
        mcxw23_pmc[off] = val
else:
    off = int(request.Offset)
    if off == 0x4:
        request.Value = 2 << 20
    elif off == 0x74:
        request.Value = 0x3
    elif off == 0xB8:
        request.Value = int(mcxw23_pmc.get(0xB8, 0)) & ~0x20
    else:
        request.Value = int(mcxw23_pmc.get(off, 0))
