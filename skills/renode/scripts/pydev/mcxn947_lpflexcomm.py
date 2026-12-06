# LP_FLEXCOMM ISTAT/PSELID at +0xFF4/+0xFF8 (mapped at base+0xF00).
# Always advertise UART present + TX IRQ so the MFD ISR can run.
if request.IsInit:
    mcxn947_lpf = {"psel": 0x13}
elif request.IsWrite:
    if int(request.Offset) == 0xF8:
        mcxn947_lpf["psel"] = int(request.Value) & 0xFFFFFFFF
else:
    off = int(request.Offset)
    if off == 0xF4:
        request.Value = 0x1
    elif off == 0xF8:
        request.Value = int(mcxn947_lpf.get("psel", 0x13)) | 0x10
    else:
        request.Value = 0
