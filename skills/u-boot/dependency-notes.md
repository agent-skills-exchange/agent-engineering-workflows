# Boot-firmware prerequisites

Use the actual private board/boot-firmware profile: exact SoC/storage layout,
running and packaged source identities, build/signing policy, environment device/
offset/redundancy, ownership, transport, approved operations and recovery route.
The host must supply qualified U-Boot tools including the environment utilities
and dumpimage needed by the chosen operation. Their upstream presence alone is
not proof that the target's environment configuration is safe.

Foundries LmP rollout needs the actual enrolled factory/project and its firmware
payload/marker, signing and redundant-update contract. Generic guidance does not
grant factory access or allow changing an enrolled device's factory. FIT signature
checks, cold/warm reset and rollback/recovery proof remain mandatory as described.

The local BSP screen-support handoff reference is bundled, not copied into a
second competing method. Its broader engineering/bringup dependencies must also
be present before this collection is published. Board/transport access remains
task-scoped and private. No host paths, board operations, firmware, keys, images,
boot overrides or environment writes are supplied or exercised here.
