# Required project BSP contract

The named low-power-core MACHINE_FEATURES, conf/machine/include/low-power-core.inc,
LOW_POWER_CORE and lpcorectl interfaces describe an existing project BSP contract,
not standard functionality guaranteed by every Yocto checkout or an implementation
bundled with this skill. The actual feature document and implementation remain
with the project's BSP owner. Do not invent replacements or claim working support
from this guidance alone.

Before use, the required qualified project BSP profile must provide the exact
source/revision/licence, feature include and management tool, SoC/core selection,
signed firmware recipe, device tree/reserved memory, resource table/linker layout,
RDC/TRDC ownership and boot policy. It must also cover the matching Linux
remoteproc/RPMsg stack, firmware build tools, transport, hardware approval and
recovery. Without that complete qualified closure the operational feature is
unavailable, even though its guidance can be read independently.

The mcu-low-power guidance is bundled for measurement principles; consulting it
does not qualify rails, wake sources or a board. General BSP engineering and
actual transport access remain separate task-scoped inputs. This source package
does not stage firmware, change ownership, start/stop remoteproc or install a BSP.
