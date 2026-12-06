# MCXN947 SCG0: RAM plus VALID/LOCK bits so CLOCK_* wait loops exit.
# CSR SCS mirrors RCCR. Bit24 = FIRCVLD / SOSCVLD / APLL_LOCK / ROSCVLD.
if request.IsInit:
    mcxn947_scg = {0x14: 0x05000000}
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    mcxn947_scg[off] = val
    if off == 0x14:
        mcxn947_scg[0x10] = (int(mcxn947_scg.get(0x10, 0)) & ~0x0F000000) | (
            val & 0x0F000000
        )
else:
    off = int(request.Offset)
    val = int(mcxn947_scg.get(off, 0))
    if off == 0x10:
        val = (val & ~0x0F000000) | (int(mcxn947_scg.get(0x14, 0)) & 0x0F000000)
    if off == 0x200:
        val |= 0x20
    if off == 0x300:
        val |= 0x11
    if off in (0x100, 0x200, 0x300, 0x400, 0x500, 0x600):
        val |= 0x01000000
    request.Value = val
