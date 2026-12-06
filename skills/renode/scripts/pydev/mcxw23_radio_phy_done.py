# PHY cfg-fifo done @ 0x400B0440 (FIFOSTAT+0x1C bit0). Always ready.
if request.IsRead:
    request.Value = 1
