# MCXW236 ANACTRL (PERI_ANACTRL.h). FRO192M_STATUS.CLK_VALID at 0x14.
if request.IsInit:
    mcxw23_anactrl = {0x10: 0x4000}
elif request.IsWrite:
    mcxw23_anactrl[int(request.Offset)] = int(request.Value) & 0xFFFFFFFF
else:
    off = int(request.Offset)
    val = int(mcxw23_anactrl.get(off, 0))
    if off == 0x10:
        val |= 0x7C000
    if off == 0x14:
        val |= 0x1
    request.Value = val
