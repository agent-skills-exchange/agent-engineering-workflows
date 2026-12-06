# Dependencies and acceptance boundary

Reading this guidance and using the blank report template need no target access.
Measurements require the actual private board/transport profile: exact board and
image identity, UART owner/access, reset/power controls, timestamp method and
precision, display recording route where applicable, approved operations and
recovery path. No lab endpoint, credential or board operation is supplied here.

Linux journal/systemd tools and properties must match the target image. The
guidance explicitly handles absent systemd-analyze; a missing journal/timestamp
source requires another qualified measurement route, not invented timings.
For signed-FIT inventory, provision the reviewed U-Boot dumpimage tool separately;
its availability does not verify signatures or grant image-modification rights.
Extractors and the target's image/package graph depend on the actual payload
format and source lock. These are part of the mandatory qualified lab profile.

Board transport, U-Boot operations and screen recording are separate task-scoped
skills only when needed. This package supplies no source-to-board support claim,
serial service, installer, capture implementation or autonomous monitoring loop.
No DUT, boot image or real measurement was used in package tests.
