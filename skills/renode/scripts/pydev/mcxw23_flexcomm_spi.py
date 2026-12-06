# LPC Flexcomm SPI @ 0x40088000 + TCAN4550 (SPI 0x41/0x61).
# Wire DEVICE_ID is BE "TCAN" / "4550". MISO[0] SPIERR=0.
# FIFOSTAT RXNOTEMPTY is bit 6 (0x40), not USART bit 0.
if request.IsInit:
    fc_spi = {
        "cfg": 0, "inten": 0, "fifocfg": 0, "pselid": 0x02,
        "rxq": [], "phase": 0, "op": 0, "addr": 0, "nneed": 0,
        "pay": [], "rdata": [], "ridx": 0, "nlog": 0,
    }
    tcan = {
        0x0000: 0x4E414354,
        0x0004: 0x30353534,
        0x0008: 0x00000001,
        0x000C: 0x00000000,
        0x0800: 0x00000080,
        0x1018: 0x00000001,
        0x1050: 0,
        0x0820: 0,
        0x10D0: 0,
        0x10F4: 0,
    }


def _be32(v):
    v = int(v) & 0xFFFFFFFF
    return [(v >> 24) & 0xFF, (v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF]


def _ids():
    tcan[0x0000] = 0x4E414354
    tcan[0x0004] = 0x30353534
    tcan[0x0008] = 1


def _tcan_read(addr, nwords):
    out = []
    a = int(addr) & 0xFFFF
    i = 0
    while i < nwords:
        out.extend(_be32(tcan.get(a, 0)))
        a = (a + 4) & 0xFFFF
        i += 1
    return out


def _dlc_len(dlc):
    dlc = int(dlc) & 15
    if dlc <= 8:
        return dlc
    tab = [12, 16, 20, 24, 32, 48, 64]
    return tab[dlc - 9]


def _log_can(msg):
    try:
        g = open("model-logs/canhub.txt", "a")
        g.write(msg + "\n")
        g.close()
    except:
        pass
    try:
        try:
            from Antmicro.Renode.Logging import Logger, LogLevel
        except:
            from Antmicro.Renode.Logging import Logger, LogLevel
        Logger.Log(LogLevel.Warning, msg)
    except:
        pass


def _node_shift(m, emu):
    name = ""
    try:
        ok, name = emu.TryGetMachineName(m)
        if not ok:
            name = str(name)
    except:
        try:
            name = str(m)
        except:
            name = ""
    name = str(name)
    # Ident firmware assigns 0x500+n*0x10. Do not also shift here.
    return 0


def _own_machine(emu):
    cand = None
    try:
        cand = machine
    except NameError:
        try:
            cand = self
        except NameError:
            cand = None
    if cand is None:
        return None
    try:
        ok, m = emu.TryGetMachineForPeripheral(cand)
        if ok:
            return m
    except:
        pass
    try:
        _ = cand["sysbus.tcan_wire"]
        return cand
    except:
        return cand


def _send_can(can_id, payload, xtd, rtr, fdf, brs):
    try:
        try:
            from Antmicro.Renode.Core.CAN import CANMessageFrame
            from Antmicro.Renode.Core import EmulationManager
        except:
            from Antmicro.Renode.Core.CAN import CANMessageFrame
            from Antmicro.Renode.Core import EmulationManager
        from System import Array, Byte
        from System.Reflection import BindingFlags
        emu = EmulationManager.Instance.CurrentEmulation
        m = _own_machine(emu)
        shift = _node_shift(m, emu) if m is not None else 0
        can_id = int(can_id) + int(shift)
        line = "CANHUB id=0x%x dlc=%d data=%s" % (
            can_id,
            len(payload),
            " ".join("%02x" % (int(b) & 0xFF) for b in payload),
        )
        _log_can(line)
        n = len(payload)
        data = Array.CreateInstance(Byte, n)
        i = 0
        while i < n:
            data[i] = int(payload[i]) & 0xFF
            i += 1
        frm = CANMessageFrame(
            can_id, data, bool(xtd), bool(rtr), bool(fdf), bool(brs)
        )
        wire = None
        if m is not None:
            try:
                wire = m["sysbus.tcan_wire"]
            except:
                wire = None
        if wire is None:
            en = emu.Machines.GetEnumerator()
            while en.MoveNext():
                try:
                    wire = en.Current["sysbus.tcan_wire"]
                    break
                except:
                    pass
        if wire is None:
            _log_can("CANHUB no tcan_wire")
            return
        fi = wire.GetType().GetField(
            "FrameSent",
            BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public,
        )
        d = fi.GetValue(wire)
        if d is not None:
            d.Invoke(frm)
        else:
            _log_can("CANHUB tcan_wire has no FrameSent subscribers")
    except Exception as e:
        _log_can("CANHUB emit-fail %s" % str(e))


def _emit_txbar(bar):
    bar = int(bar) & 0xFFFFFFFF
    if bar == 0:
        return
    txbc = int(tcan.get(0x10C0, 0))
    tbsa = txbc & 0xFFFC
    i = 0
    while i < 32:
        if bar & (1 << i):
            base = 0x8000 + tbsa + i * 72
            t0 = int(tcan.get(base, 0))
            t1 = int(tcan.get(base + 4, 0))
            xtd = (t0 >> 30) & 1
            rtr = (t0 >> 29) & 1
            if xtd:
                can_id = t0 & 0x1FFFFFFF
            else:
                can_id = (t0 >> 18) & 0x7FF
            dlc = (t1 >> 16) & 0xF
            fdf = (t1 >> 21) & 1
            brs = (t1 >> 20) & 1
            n = _dlc_len(dlc)
            payload = []
            off = 8
            while len(payload) < n:
                w = int(tcan.get(base + off, 0))
                payload.append(w & 0xFF)
                payload.append((w >> 8) & 0xFF)
                payload.append((w >> 16) & 0xFF)
                payload.append((w >> 24) & 0xFF)
                off += 4
            _send_can(can_id, payload[:n], xtd, rtr, fdf, brs)
        i += 1
    tcan[0x10D8] = int(tcan.get(0x10D8, 0)) | bar


def _tcan_write(addr, data):
    a = int(addr) & 0xFFFF
    i = 0
    n = len(data)
    while i + 3 < n:
        w = (data[i] << 24) | (data[i + 1] << 16) | (data[i + 2] << 8) | data[i + 3]
        tcan[a] = w
        if a == 0x0800 and (w & 4):
            _ids()
            tcan[0x0800] = 0x80
        if a == 0x10D0 and w != 0:
            tcan[0x1050] = int(tcan.get(0x1050, 0)) | (1 << 12)
            tcan[0x0820] = int(tcan.get(0x0820, 0)) | 2
            tcan[0x10F4] = 1
            _emit_txbar(w)
        a = (a + 4) & 0xFFFF
        i += 4


def _reset_xfer():
    fc_spi["phase"] = 0
    fc_spi["op"] = 0
    fc_spi["addr"] = 0
    fc_spi["nneed"] = 0
    fc_spi["pay"] = []
    fc_spi["rdata"] = []
    fc_spi["ridx"] = 0


def _spi_byte(tx):
    tx = int(tx) & 0xFF
    phase = int(fc_spi["phase"])
    if phase == 0:
        fc_spi["op"] = tx
        fc_spi["phase"] = 1
        return 0
    if phase == 1:
        fc_spi["addr"] = tx << 8
        fc_spi["phase"] = 2
        return 0
    if phase == 2:
        fc_spi["addr"] = int(fc_spi["addr"]) | tx
        fc_spi["phase"] = 3
        return 0
    if phase == 3:
        nw = tx
        if nw == 0:
            nw = 256
        fc_spi["nneed"] = nw * 4
        fc_spi["pay"] = []
        fc_spi["ridx"] = 0
        op = int(fc_spi["op"])
        if op == 0x41:
            fc_spi["rdata"] = _tcan_read(fc_spi["addr"], nw)
            fc_spi["phase"] = 4
        elif op == 0x61:
            fc_spi["phase"] = 5
        else:
            _reset_xfer()
            return 0
        nlog = int(fc_spi.get("nlog", 0))
        if nlog < 80:
            g = open("model-logs/tcan-spi.txt", "a")
            g.write("op %02x addr %04x nw %d\n" % (op, int(fc_spi["addr"]), nw))
            g.close()
            fc_spi["nlog"] = nlog + 1
        return 0
    if phase == 4:
        rdata = fc_spi["rdata"]
        ridx = int(fc_spi["ridx"])
        b = 0
        if ridx < len(rdata):
            b = rdata[ridx]
            fc_spi["ridx"] = ridx + 1
        if int(fc_spi["ridx"]) >= int(fc_spi["nneed"]):
            _reset_xfer()
        return b
    if phase == 5:
        pay = fc_spi["pay"]
        pay.append(tx)
        if len(pay) >= int(fc_spi["nneed"]):
            _tcan_write(fc_spi["addr"], pay)
            _reset_xfer()
        return 0
    _reset_xfer()
    return 0


if request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off == 0x400:
        fc_spi["cfg"] = val
    elif off == 0x40C:
        fc_spi["inten"] = int(fc_spi["inten"]) | val
    elif off == 0x410:
        fc_spi["inten"] = int(fc_spi["inten"]) & ~val
    elif off == 0xE00:
        fc_spi["fifocfg"] = val
        if val & 0x30000:
            fc_spi["rxq"] = []
    elif off == 0xE20:
        rx = _spi_byte(val & 0xFF)
        fc_spi["rxq"].append(rx)
    elif off == 0xFF8:
        fc_spi["pselid"] = (val & 7) | 0x20
else:
    off = int(request.Offset)
    if off == 0x400:
        request.Value = int(fc_spi["cfg"])
    elif off == 0x408:
        request.Value = 1
    elif off == 0xE00:
        request.Value = int(fc_spi["fifocfg"]) | 0x10
    elif off == 0xE04:
        q = fc_spi["rxq"]
        st = 0x10
        if len(q) < 8:
            st |= 0x20
        if len(q) > 0:
            st |= 0x40
        request.Value = st
    elif off == 0xE30:
        q = fc_spi["rxq"]
        if q:
            request.Value = int(q.pop(0)) & 0xFF
        else:
            request.Value = 0
    elif off == 0xFF8:
        request.Value = int(fc_spi["pselid"])
    elif off == 0xFFC:
        request.Value = 0x01002000
    else:
        request.Value = 0
