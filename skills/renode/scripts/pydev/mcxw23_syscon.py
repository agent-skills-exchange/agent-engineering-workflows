# MCXW236 SYSCON: store regs; PRESETCTRL SET/CLR/X at 0x120/0x140/0x100.
if request.IsInit:
    mcxw23_syscon = {}
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if 0x120 <= off <= 0x128:
        i = (off - 0x120) // 4
        x = 0x100 + 4 * i
        mcxw23_syscon[x] = int(mcxw23_syscon.get(x, 0)) | val
    elif 0x140 <= off <= 0x148:
        i = (off - 0x140) // 4
        x = 0x100 + 4 * i
        mcxw23_syscon[x] = int(mcxw23_syscon.get(x, 0)) & ~val
    elif 0x220 <= off <= 0x228:
        i = (off - 0x220) // 4
        x = 0x200 + 4 * i
        mcxw23_syscon[x] = int(mcxw23_syscon.get(x, 0)) | val
    elif 0x240 <= off <= 0x248:
        i = (off - 0x240) // 4
        x = 0x200 + 4 * i
        mcxw23_syscon[x] = int(mcxw23_syscon.get(x, 0)) & ~val
    else:
        mcxw23_syscon[off] = val
else:
    off = int(request.Offset)
    request.Value = int(mcxw23_syscon.get(off, 0))
