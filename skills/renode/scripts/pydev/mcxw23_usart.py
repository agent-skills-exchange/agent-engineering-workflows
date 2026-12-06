# LPC Flexcomm USART: CFG/STAT plus FIFO at 0xE00 so Zephyr poll_out can TX.
# STAT TXIDLE=bit3 RXIDLE=bit1; FIFOSTAT TXEMPTY=bit4 TXNOTFULL=bit5.
if request.IsInit:
    fc_usart = {"cfg": 0, "ctl": 0, "inten": 0, "fifocfg": 0, "n": 0, "logn": 0}
elif request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    n = int(fc_usart.get("logn", 0))
    if n < 40:
        g = open("model-logs/usart-acc.txt", "a")
        g.write("W %x %x\n" % (off, val))
        g.close()
        fc_usart["logn"] = n + 1
    if off == 0:
        fc_usart["cfg"] = val
    elif off == 4:
        fc_usart["ctl"] = val
    elif off == 0xC:
        fc_usart["inten"] = int(fc_usart.get("inten", 0)) | val
    elif off == 0x10:
        fc_usart["inten"] = int(fc_usart.get("inten", 0)) & ~val
    elif off == 0xE00:
        fc_usart["fifocfg"] = val
    elif off in (0x1C, 0xE20):
        f = open("model-logs/uart-out.txt", "a")
        f.write(chr(val & 0xFF))
        f.close()
else:
    off = int(request.Offset)
    if off == 0:
        request.Value = int(fc_usart.get("cfg", 0))
    elif off == 4:
        request.Value = int(fc_usart.get("ctl", 0))
    elif off == 8:
        request.Value = 0xA
    elif off == 0xC:
        request.Value = int(fc_usart.get("inten", 0))
    elif off == 0x24:
        request.Value = int(fc_usart.get("inten", 0))
    elif off == 0xE00:
        request.Value = int(fc_usart.get("fifocfg", 0))
    elif off == 0xE04:
        request.Value = 0x10 | 0x20
    elif off == 0xE18:
        request.Value = 0
    elif off == 0xFF8:
        request.Value = 0x11
    elif off == 0xFFC:
        request.Value = 0x01007C00
    else:
        request.Value = 0
