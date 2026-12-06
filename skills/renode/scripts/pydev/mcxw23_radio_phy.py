# PHY FIFO window @ 0x400B0400 (page-aligned 0x400).
# +0x24 = FIFOSTAT @ 0x400B0424: bit20=full, bit22=skip-pack. Keep both 0.
# +0x40 = +0x1C cfg-done (bit0). Always ready so firmware does not spin 2.5M times.
if request.IsInit:
    pass
elif request.IsRead:
    off = int(request.Offset)
    if off == 0x40:
        request.Value = 1
    else:
        request.Value = 0
