# Subscribe to CreateCANHub FrameReceived (3 args). Proof class: renode.
try:
    from Antmicro.Renode.Core import EmulationManager
    from Antmicro.Renode.Logging import Logger, LogLevel
except:
    from Antmicro.Renode.Core import EmulationManager
    from Antmicro.Renode.Logging import Logger, LogLevel

emu = EmulationManager.Instance.CurrentEmulation
hub = None
for x in emu.ExternalsManager.Externals:
    if x.GetType().Name == "CANHub":
        hub = x
        break


def _canhub_tap(*args):
    frm = args[-1]
    try:
        msg = "CANHUB-RX id=0x%x" % int(frm.Id)
    except:
        msg = "CANHUB-RX %s" % str(frm)
    Logger.Log(LogLevel.Warning, msg)
    try:
        g = open("model-logs/canhub.txt", "a")
        g.write(msg + "\n")
        g.close()
    except:
        pass


if hub is None:
    Logger.Log(LogLevel.Error, "CANHUB tap: no CANHub external")
else:
    hub.FrameReceived += _canhub_tap
    Logger.Log(LogLevel.Warning, "CANHUB tap armed")
