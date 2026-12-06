# Notices

The guidance skills preserve reviewed reusable material from Briar's
existing engineering skills. Original generic contributions are GPL-3.0-or-later.
Private host/product bindings and complete private originals are not distributed.

The checker adapter is reused unchanged from agent-host-operations at
dbe5357032fd043ff41c3157828789aa4803937f. The validation workflow is derived
from that source and now installs the hash-pinned NumPy test dependency into a
job-local virtual environment. Both retain their GPL-3.0-only notices. The
validator implementation is not vendored.

First-party helpers include the existing Bus Pirate serial interface, Renode
models/templates, WAV assembler, adapted emulator launcher and Linux input
helper. Source review and mocked/offline tests do not qualify their hardware,
provider, engine, privilege or production use. Private wrappers/integrations and
historical scanner baselines remain outside this collection.

NumPy is a separately maintained BSD-3-Clause dependency, not vendored here.
Its test wheel hashes identify artifacts, not advisory clearance. SEGGER tools,
Godot/godot-cpp, Renode, Flutter/Android/Xcode and managed media/store services
retain their own licences/terms. Referencing them does not grant their use or
redistribution rights; qualify the actual selected versions and project assets.

Cannelloni is a separately maintained GPL-2.0 tool, not bundled or relicensed here.
Android/LineageOS/Waydroid and their build dependencies retain their own licences;
guidance is not redistribution clearance for vendor binaries or generated images.

Assisted-by: Briar
