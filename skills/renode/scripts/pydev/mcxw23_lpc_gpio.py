# LPC GPIO @ 0x4008C000 - DIR/SET/CLR/PIN enough for ident D2/D3 (P0_21 / P0_18).
import sys

if getattr(sys, "_renode_ident_in", None) is None:
    sys._renode_ident_in = {}

IDENT_IN_PIN = 21
IDENT_OUT_PIN = 18

if request.IsInit:
    lpc_gpio = {"dir": 0, "out": 0, "mask": 0}


def _name():
    try:
        from Antmicro.Renode.Core import EmulationManager
        ok, n = EmulationManager.Instance.CurrentEmulation.TryGetMachineName(machine)
        if ok:
            return str(n)
    except:
        pass
    return ""


def _drive_next(level):
    me = _name()
    nxt = ""
    if me.startswith("sensor") and me[6:].isdigit():
        nxt = "sensor%d" % (int(me[6:]) + 1)
    if nxt:
        sys._renode_ident_in[nxt] = 1 if level else 0


def _pin_vis():
    d = int(lpc_gpio["dir"])
    o = int(lpc_gpio["out"])
    ext = 0
    if sys._renode_ident_in.get(_name(), 0):
        ext = 1 << IDENT_IN_PIN
    return (o & d) | (ext & ~d)


if request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off == 0x2000:
        lpc_gpio["dir"] = val
    elif off == 0x2080:
        lpc_gpio["mask"] = val
    elif off == 0x2180:
        lpc_gpio["out"] = (int(lpc_gpio["out"]) & int(lpc_gpio["mask"])) | (
            val & ~int(lpc_gpio["mask"])
        )
        _drive_next((int(lpc_gpio["out"]) >> IDENT_OUT_PIN) & 1)
    elif off == 0x2200:
        lpc_gpio["out"] = int(lpc_gpio["out"]) | val
        if val & (1 << IDENT_OUT_PIN):
            _drive_next(1)
    elif off == 0x2280:
        lpc_gpio["out"] = int(lpc_gpio["out"]) & ~val
        if val & (1 << IDENT_OUT_PIN):
            _drive_next(0)
    elif off == 0x2300:
        lpc_gpio["out"] = int(lpc_gpio["out"]) ^ val
        _drive_next((int(lpc_gpio["out"]) >> IDENT_OUT_PIN) & 1)
    elif off == 0x2100:
        lpc_gpio["out"] = val
        _drive_next((val >> IDENT_OUT_PIN) & 1)
else:
    off = int(request.Offset)
    if off == 0x2000:
        request.Value = int(lpc_gpio["dir"])
    elif off == 0x2100:
        request.Value = _pin_vis()
    elif off == 0x2200:
        request.Value = int(lpc_gpio["out"])
    else:
        request.Value = 0
