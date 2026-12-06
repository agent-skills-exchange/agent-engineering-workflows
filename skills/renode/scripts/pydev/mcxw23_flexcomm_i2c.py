# LPC Flexcomm I2C master @ 0x40087000 + dual BMP581 @ 0x46/0x47.
# Registers: PERI_I2C.h. MSTSTATE: 0 idle, 1 RX, 2 TX, 3 NACK addr, 4 NACK data.
# BMP581: CHIP_ID 0x01=0x50, STATUS 0x28 NVM_RDY, INT_STATUS 0x27 POR+DRDY.
if request.IsInit:
    fc_i2c = {
        "cfg": 0,
        "stat": 1,
        "inten": 0,
        "mstdat": 0,
        "pselid": 0x70,
        "state": 0,
        "pending": 1,
        "addr": 0,
        "reading": 0,
        "have_ptr": 0,
        "ptr": 0,
        "rx": 0,
    }
    bmp = {
        0x46: {0x01: 0x50, 0x02: 0x01, 0x11: 0x02, 0x27: 0x10, 0x28: 0x02,
               0x1D: 0x00, 0x1E: 0x00, 0x1F: 0x19, 0x20: 0x40, 0x21: 0xE1, 0x22: 0x62,
               0x36: 0, 0x37: 0, 0x7E: 0},
        0x47: {0x01: 0x50, 0x02: 0x01, 0x11: 0x02, 0x27: 0x10, 0x28: 0x02,
               0x1D: 0x00, 0x1E: 0x00, 0x1F: 0x19, 0x20: 0x00, 0x21: 0xDB, 0x22: 0x62,
               0x36: 0, 0x37: 0, 0x7E: 0},
        # FXLS8974 @ 0x19 on the same Flexcomm1 (WHO_AM_I 0x13 = 0x84).
        0x19: {0x13: 0x84},
    }

def _stat():
    st = int(fc_i2c["state"]) & 7
    pend = 1 if fc_i2c["pending"] else 0
    return pend | (st << 1)

def _nvic():
    try:
        from Antmicro.Renode.Core import EmulationManager
    except:
        from Antmicro.Renode.Core import EmulationManager
    emu = EmulationManager.Instance.CurrentEmulation
    en = emu.Machines.GetEnumerator()
    if not en.MoveNext():
        return None
    mach = en.Current
    try:
        return mach["sysbus.nvic0"]
    except:
        return mach["nvic0"]

def _irq(on):
    # Level IRQ 15 = MSTPENDING && INTENSET. Always drop the line when
    # INTENCLR turns the source off, or the ISR retriggers forever.
    try:
        n = _nvic()
        active = bool(on and fc_i2c["pending"] and (int(fc_i2c["inten"]) & 1))
        n.OnGPIO(15, False)
        if active:
            n.OnGPIO(15, True)
        nirq = int(fc_i2c.get("nirq", 0))
        if nirq < 40:
            g = open("model-logs/i2c-irq.txt", "a")
            g.write("irq act=%s pend=%s st=%s inten=%x\n" % (active, fc_i2c["pending"], fc_i2c["state"], int(fc_i2c["inten"])))
            g.close()
            fc_i2c["nirq"] = nirq + 1
    except Exception as e:
        g = open("model-logs/i2c-irq.txt", "a")
        g.write("irq-err %s\n" % e)
        g.close()

def _bmp_write(addr, ptr, val):
    d = bmp.get(addr)
    if d is None:
        return
    val = int(val) & 0xFF
    d[ptr] = val
    if ptr == 0x7E and val == 0xB6:
        d[0x27] = 0x10
        d[0x28] = 0x02
        d[0x01] = 0x50

def _bmp_read(addr, ptr):
    d = bmp.get(addr)
    if d is None:
        return 0xFF
    return int(d.get(ptr, 0)) & 0xFF

if request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off == 0x800:
        fc_i2c["cfg"] = val
        # CFG/MSTEN must not reset MSTSTATE: a NoStop write leaves
        # TXREADY, then the next msg is kI2C_TransferNoStartFlag.
        if not (val & 1):
            fc_i2c["state"] = 0
            fc_i2c["pending"] = 1
        _irq(True)
    elif off == 0x808:
        fc_i2c["inten"] = int(fc_i2c["inten"]) | val
        _irq(True)
    elif off == 0x80C:
        fc_i2c["inten"] = int(fc_i2c["inten"]) & ~val
        _irq(False)
    elif off == 0x828:
        fc_i2c["mstdat"] = val & 0xFF
    elif off == 0x824:
        fc_i2c["msttime"] = val
    elif off == 0xFF8:
        fc_i2c["pselid"] = (val & 7) | 0x70
    elif off == 0x820:
        ctl = val & 7
        dat = int(fc_i2c["mstdat"]) & 0xFF
        if ctl & 2:
            fc_i2c["addr"] = dat >> 1
            fc_i2c["reading"] = dat & 1
            fc_i2c["have_ptr"] = 0
            if fc_i2c["addr"] in bmp:
                if fc_i2c["reading"]:
                    # After (repeated) START+R, MSTSTATE=RXREADY with the
                    # first payload byte. Dummy MSTDAT is only for NoStart
                    # kReceiveDataBeginState (a read of MSTDAT, not START).
                    fc_i2c["rx"] = _bmp_read(fc_i2c["addr"], fc_i2c["ptr"])
                    fc_i2c["ptr"] = (int(fc_i2c["ptr"]) + 1) & 0xFF
                    fc_i2c["state"] = 1
                else:
                    fc_i2c["state"] = 2
            else:
                fc_i2c["state"] = 3
            fc_i2c["pending"] = 1
            _irq(True)
        elif ctl & 4:
            fc_i2c["state"] = 0
            fc_i2c["pending"] = 1
            _irq(True)
        elif ctl & 1:
            if fc_i2c["reading"]:
                fc_i2c["rx"] = _bmp_read(fc_i2c["addr"], fc_i2c["ptr"])
                fc_i2c["ptr"] = (int(fc_i2c["ptr"]) + 1) & 0xFF
                fc_i2c["state"] = 1
            else:
                if not fc_i2c["have_ptr"]:
                    fc_i2c["ptr"] = dat
                    fc_i2c["have_ptr"] = 1
                else:
                    _bmp_write(fc_i2c["addr"], fc_i2c["ptr"], dat)
                    fc_i2c["ptr"] = (int(fc_i2c["ptr"]) + 1) & 0xFF
                fc_i2c["state"] = 2
            fc_i2c["pending"] = 1
            _irq(True)
else:
    off = int(request.Offset)
    if off == 0x800:
        request.Value = int(fc_i2c["cfg"])
    elif off == 0x804:
        request.Value = _stat()
    elif off == 0x818:
        request.Value = _stat() & int(fc_i2c["inten"])
    elif off == 0x808:
        request.Value = int(fc_i2c["inten"])
    elif off == 0x824:
        request.Value = int(fc_i2c.get("msttime", 0))
    elif off == 0x828:
        if fc_i2c["reading"]:
            request.Value = int(fc_i2c["rx"]) & 0xFF
        else:
            request.Value = int(fc_i2c["mstdat"]) & 0xFF
    elif off == 0xFF8:
        request.Value = int(fc_i2c["pselid"])
    elif off == 0xFFC:
        request.Value = 0x01000A00
    else:
        request.Value = 0
