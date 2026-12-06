# MCXN947 GPIO0 @ 0x40096000 — ident-out Arduino D2 = P0_29.
# CMSIS GPIO_Type: PDOR/PSOR/PCOR/PTOR/PDIR/PDDR at 0x40..0x54 (not kinetis 0x00).
import sys

if getattr(sys, "_renode_ident_in", None) is None:
    sys._renode_ident_in = {}

IDENT_OUT_PIN = 29

if request.IsInit:
    kgpio = {"ddr": 0, "dor": 0}


def _drive_next(level):
    sys._renode_ident_in["sensor0"] = 1 if level else 0


if request.IsWrite:
    off = int(request.Offset)
    val = int(request.Value) & 0xFFFFFFFF
    if off in (0x00, 0x40):
        kgpio["dor"] = val
        _drive_next((val >> IDENT_OUT_PIN) & 1)
    elif off in (0x04, 0x44):
        kgpio["dor"] = int(kgpio["dor"]) | val
        if val & (1 << IDENT_OUT_PIN):
            _drive_next(1)
    elif off in (0x08, 0x48):
        kgpio["dor"] = int(kgpio["dor"]) & ~val
        if val & (1 << IDENT_OUT_PIN):
            _drive_next(0)
    elif off in (0x0C, 0x4C):
        kgpio["dor"] = int(kgpio["dor"]) ^ val
        _drive_next((int(kgpio["dor"]) >> IDENT_OUT_PIN) & 1)
    elif off in (0x14, 0x54):
        kgpio["ddr"] = val
else:
    off = int(request.Offset)
    if off in (0x00, 0x10, 0x40, 0x50):
        request.Value = int(kgpio["dor"])
    elif off in (0x14, 0x54):
        request.Value = int(kgpio["ddr"])
    else:
        request.Value = 0
