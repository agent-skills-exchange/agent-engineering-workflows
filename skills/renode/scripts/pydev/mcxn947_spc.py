# MCXN947 SPC0: not busy; SRAMCTL ACK; DCDC burst ACK.
if request.IsInit:
    mcxn947_spc = {0x40: 0x80000000, 0x504: 0x8}
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off == 0x40:
        val |= 0x80000000
    if off == 0x504:
        val |= 0x8
    mcxn947_spc[off] = val
else:
    off = int(request.Offset)
    if off == 0x10:
        request.Value = 0
    else:
        request.Value = int(mcxn947_spc.get(off, 0))
