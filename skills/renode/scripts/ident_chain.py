# Shared ident-in levels across Renode machines (IronPython sys module).
# Sensor LPC GPIO: in=P0_21 (D2), out=P0_18 (D3)
# Controller kinetis GPIO0: out=P0_29 (D2)
import sys

if getattr(sys, "_renode_ident_in", None) is None:
    sys._renode_ident_in = {}


def _emu():
    try:
        from Antmicro.Renode.Core import EmulationManager
    except:
        from Antmicro.Renode.Core import EmulationManager
    return EmulationManager.Instance.CurrentEmulation


def _my_name():
    try:
        ok, n = _emu().TryGetMachineName(machine)
        if ok:
            return str(n)
    except:
        pass
    return ""


def _next_name(me):
    if me == "controller":
        return "sensor0"
    if me.startswith("sensor") and me[6:].isdigit():
        return "sensor%d" % (int(me[6:]) + 1)
    return ""


def ident_set_out(level):
    nxt = _next_name(_my_name())
    if nxt:
        sys._renode_ident_in[nxt] = 1 if level else 0


def ident_in_bit(pin):
    me = _my_name()
    if sys._renode_ident_in.get(me, 0):
        return 1 << pin
    return 0
