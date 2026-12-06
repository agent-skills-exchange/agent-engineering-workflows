# Kinetis TRNG (PERI_TRNG.h). MCTL ENT_VAL bit10; ENT[0..15] at 0x40.
# No NVIC: IMX_TRNG IRQ caused z_arm_exc_spurious in PRE_KERNEL.
if request.IsInit:
    mcxw23_trng = {"mctl": 0x420, "n": 1}
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off == 0:
        mcxw23_trng["mctl"] = val
else:
    off = int(request.Offset)
    if off == 0:
        request.Value = (int(mcxw23_trng.get("mctl", 0)) | 0x400 | 0x2000) & ~0x1000
    elif 0x40 <= off < 0x80:
        n = int(mcxw23_trng.get("n", 1))
        mcxw23_trng["n"] = n + 1
        request.Value = (0xA5A5A5A5 ^ (n * 0x9E3779B9)) & 0xFFFFFFFF
    else:
        request.Value = 0
