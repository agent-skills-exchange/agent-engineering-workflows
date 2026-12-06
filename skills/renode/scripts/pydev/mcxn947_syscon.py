# MCXN947 SYSCON0: RAM; PRESETCTRL SET/CLR 0x120/0x140; AHBCLKCTRL SET/CLR 0x220/0x240.
if request.IsInit:
    mcxn947_syscon = {}
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if 0x120 <= off <= 0x12C:
        i = (off - 0x120) // 4
        x = 0x100 + 4 * i
        mcxn947_syscon[x] = int(mcxn947_syscon.get(x, 0)) | val
    elif 0x140 <= off <= 0x14C:
        i = (off - 0x140) // 4
        x = 0x100 + 4 * i
        mcxn947_syscon[x] = int(mcxn947_syscon.get(x, 0)) & ~val
    elif 0x220 <= off <= 0x22C:
        i = (off - 0x220) // 4
        x = 0x200 + 4 * i
        mcxn947_syscon[x] = int(mcxn947_syscon.get(x, 0)) | val
    elif 0x240 <= off <= 0x24C:
        i = (off - 0x240) // 4
        x = 0x200 + 4 * i
        mcxn947_syscon[x] = int(mcxn947_syscon.get(x, 0)) & ~val
    else:
        mcxn947_syscon[off] = val
else:
    off = int(request.Offset)
    val = int(mcxn947_syscon.get(off, 0))
    # FLEXCANn CLKSEL: 0 = gated. Pretend FRO_HF (sel=3) so timing calc works.
    if off in (0x5A0, 0x5A8) and (val & 7) == 0:
        val = 3
    request.Value = val
