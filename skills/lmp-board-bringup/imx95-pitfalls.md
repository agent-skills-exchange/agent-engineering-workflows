# LmP board bringup — IMX95 pitfalls

> Board-specific examples below are historical reference, not ready-to-run
> commands or universal SoC layouts. Verify exact board/storage/artifact/tool
> identities, live authority and recovery through the required private project
> profile. No flash, erase, fuse or service operation is authorised here.


Use this for FRDM / IMX95-specific gotchas that should not bloat the generic
bringup skill.

## WKS / SPL-FIT / VFAT overlap

Critical IMX95 layout issue:

- `u-boot.itb` user-area slot starts at LBA `0x300`
- stock VFAT p1 may start at `0x800`
- those regions overlap, so writes can trample each other

Preferred fix:

- use `emmc-imx-gpt-sota-imx95.wks`
- move p1 far enough beyond the raw FIT slot (the proven FRDM layout uses
  `0x2000`)
- rebuild the factory WIC

## eMMC boot container and FIT are in different hardware areas

A recorded FRDM-IMX95 layout (verify the exact current target) is:

- intact `imx-boot` AHAB container at eMMC boot0 block zero;
- optional intact container copy at eMMC boot1 block zero;
- `u-boot.itb` at eMMC **user-area** LBA `0x300`;
- `CONFIG_SUPPORT_EMMC_BOOT` disabled so SPL reads that user-area FIT.

Do not apply the i.MX8-style `bootloader2` abstraction blindly. On the tested
i.MX95 FSL fastboot implementation it follows the selected boot hardware
partition; writing a FIT at boot0/boot1 LBA `0x300` overlays the AHAB container.
For factory programming, select user hwpart zero and use a size-checked direct
`mmc write` with a dynamically rounded block count.

For unsigned local `sota` builds, match the BSP default's full override scope:
`UBOOT_SIGN_ENABLE:sota:mx95-generic-bsp = "0"`. A shorter or unqualified
assignment loses to that more-specific default, leaving
`CONFIG_SPL_FIT_SIGNATURE_STRICT=y` against an unsigned FIT. Never weaken the
signed production default to solve this local-development case.

## Exact builds on the approved host: isolate the KAS container TMPDIR

On the project-approved build host, run exact-pinned i.MX95 proofs through its KAS
container configuration, not by sourcing `oe-init-build-env` on the operator workstation.
Example commands do not override the private remote-build-only policy. The LmP v96 tree currently builds pseudo 1.9; on an Ubuntu host
with glibc 2.39 and GNU tar 1.35, `linux-libc-headers:do_package` reproducibly
failed with:

```text
got *at() syscall for unknown directory, fd 4
unknown base path for fd 4, path include
tar: ./usr/include: Cannot mkdir: Bad address
```

The same exact commits passed in the Debian 12 KAS container. Treat this
signature as a host/pseudo compatibility failure unless a supported-container
reproduction proves otherwise; it is not evidence of a layer regression.

Never alternate host and container BitBake in one TMPDIR. Yocto records
absolute paths and will correctly stop with `TMPDIR has changed location` when
the container sees a host-stamped tree. Preserve the old tree for diagnosis and
give the container an explicit, isolated build directory outside the source
worktree:

```bash
KAS_BUILD_DIR=/absolute/path/to/imx95-kas-build \
  kas-container --ssh-agent --ssh-dir /absolute/path/to/ssh-config \
  --runtime-args "-v /absolute/path/to/yocto-cache:/var/cache" \
  shell kas/lmp-imx95-frdm-evk-smoke.yml \
  -c "bitbake -c package waydroid"
```

Proof is the named target task succeeding in the container, with the effective
machine, distro, product and partner commit IDs retained in the transcript.

## Layer-adoption gates: inject exact product tuples and exercise signing

Do not rely on exporting a product selector such as `PROJECT_PRODUCT_FEATURES`, even
when it is added to `BB_ENV_PASSTHROUGH_ADDITIONS`. KAS constructs a sanitised
BitBake environment and can silently discard both variables. This failure is
dangerous because the requested machine and distro still resolve correctly
while the supposedly protected UI or Android build becomes a headless build.

Make every product selector an immutable field of the protected tuple matrix.
Inject its reviewed value through a generated KAS `local_conf_header` overlay,
capture the final `bitbake -e` value, and fail unless it exactly matches the
tuple. For example, the i.MX8MM Screen protection is not valid unless it proves
`PROJECT_PRODUCT_FEATURES="display flutter godot"`.

A legacy image parse that fails because factory signing keys are absent is not
a reason to disable signing in the adoption gate. Generate one genuine,
disposable test identity set per tuple job and share it between baseline and
candidate. Cover U-Boot, SPL, kernel modules, UEFI, TF-A and OP-TEE paths;
validate the keys and certificates; build the real image and recovery targets;
and retain only normalised signing variables plus public-key fingerprints in
the evidence. Never upload the disposable private keys and never substitute an
invalid placeholder file merely to satisfy parse-time existence checks.

## OP-TEE TA `libgcc.a` lookup on the NXP 6.12 stack

If `optee-os-fio` or `optee-os-tadevkit` reaches a TA link command ending in a
bare `libgcc.a` and `aarch64-lmp-linux-ld.bfd` cannot find it, inspect resolved
`EXTRA_OEMAKE` before adding dependencies. The compiler and compiler-libs may
already be present while NXP OP-TEE's `mk/gcc.mk` calls
`$(CC) $(LIBGCC_LOCATE_CFLAGS) ... -print-libgcc-file-name` without a sysroot.

For the i.MX95 NXP BSP override, preserve Foundries' sysroot-bearing
`CFLAGS32`/`CFLAGS64` when adding reproducibility maps and supply
`LIBGCC_LOCATE_CFLAGS='${HOST_CC_ARCH}${TOOLCHAIN_OPTIONS}'`. Prove the fix by:

1. reproducing the old bare-`libgcc.a` link failure from the exact old pin;
2. checking `bitbake -e optee-os-fio` contains the recipe sysroot in all three
   resolved flag paths; and
3. forcing `do_compile` for both `optee-os-fio` and `optee-os-tadevkit` through
   the standalone partner KAS stack and the real product KAS stack.

Before that compile, require the standalone partner stack to parse cleanly. A
dangling exact-version append (observed when `tensorflow-lite_2.16.1.bbappend`
met NXP's `2.16.2` recipe) is a layer-version contract failure. If the change is
patch-release-compatible, use the narrowest version wildcard and retain its
machine scope; never suppress BitBake's dangling-append error.

## Common IMX95 failures

| Symptom | Likely fix / workaround |
|---------|-------------------------|
| ITB and VFAT trample each other | IMX95-specific WKS; verify write order |
| SPL says `No signature node found` | Match signing policy; use the `:sota` unsigned override only for local builds |
| No SPL after bootloader2 flash | Restore intact AHAB container; FIT belongs at user LBA `0x300`, not inside boot0 |
| `run --test` reflashes again | Use `boot-test TARGET` |
| SDPV + recovery boot path fails | Use the matched NXP `flash_all` recovery payload and bundled UUU 1.5.201 |
| Wrong MMC device | Force `mmcdev 0` and matching env config |
| Suspiciously quick flash | Require the complete Foundries `flash -raw2sparse all …wic.gz/*` flow and preserve its transcript |
| Sparse flash leaves empty GPT / zeroed p1 | Reject the bundle unless its exact i.MX95 partition preflight runs before the whole-device write |
| False-positive VFAT verification | Check actual bytes, not just "Okay" in logs |
| `nativesdk-qemu` prefers unavailable NXP version | NXP QEMU is target-machine constrained; select the available OE-core SDK QEMU in the i.MX95 machine config and prove target/native `QEMUVERSION` is unchanged |
| Signing policy reports duplicate inclusion in mfgtools | The mfgtool distro loads both Factory custom includes; keep the shared signing policy in `lmp-factory-custom.inc` only |
| `linux-libc-headers:do_package` reports unknown fd paths / `Bad address` | Reproduce in the pinned KAS container with an isolated `KAS_BUILD_DIR`; do not mix host and container TMPDIRs |
| Protected screen/Android tuple resolves empty product features | Inject the immutable tuple through a generated KAS overlay and assert its final `bitbake -e` value |
| Layer-adoption parse fails on absent factory keys | Use one shared ephemeral real test-key set for baseline/candidate; retain signing coverage and only public fingerprints |
| OP-TEE TA link ends in bare `libgcc.a` | Preserve CFLAGS sysroot and pass `${HOST_CC_ARCH}${TOOLCHAIN_OPTIONS}` as `LIBGCC_LOCATE_CFLAGS`; force both OP-TEE compiles |
| Partner standalone parse reports a dangling patch-version append | Align the provider pin or use the narrowest compatible version wildcard; never warn-only or mask it |
| Board sits at `0152` with no Linux serial | SW1 still in download mode; switch to boot mode |
| ModemManager / USB instability | Stop MM before `uuu`; apply ignore rules |
| Readable serial becomes garbage after ACM reset | Reopen the ser2net client connection, then confirm readable output before deeper diagnosis |

## Mfgtool status

For IMX95, use NXP's `flash_all` target for the RAM-only recovery payload, then
retain Foundries' production WIC/FIT/OSTree partition programming. Assemble an
exact matched bundle and use its bundled UUU 1.5.201; older UUU builds cannot
split the AHAB-v2/V2X container reliably. Keep read-back verification separate
and optional.

Foundries artifact transport has two important proof rules:

- A run can list artifact names while it is still `UPLOADING`; downloading then
  may yield a small JSON `Run in progress` body instead of the named file. Wait
  for the run/target's terminal pass, then require non-zero expected size and
  validate archive format or checksum before admitting the artifact. Use the
  partner layer's `test-plan/download-imx95-target-artifacts.sh` to fetch one
  matched, provenance-recorded programming set fail closed.
- The artifact API materialises Yocto deploy symlinks as regular files. For the
  downloaded production `imx-boot`, accept either the original `flash_a55`
  symlink or exact accompanying `testdata.json` values for both
  `IMXBOOT_TARGETS` and `IMXBOOT_TARGETS:imx95-frdm-evk`; retain the slot-size
  check and prove it differs from the recovery `imx-boot-mfgtool` payload.

## Serial reopen

After USB/ACM reset, use the actual private lab profile's approved
serial-owner/keeper recovery. Verify a new connection and readable
new serial output, not merely an active systemd state. Do not restart
unrelated sessions/services or infer privilege from this guidance.
The persistent trace/keeper is separate private host infrastructure.

## Quick verify points

- SPL FIT header where expected
- VFAT BPB where expected
- correct SW1 mode for the current step
- serial proof after flash, not just tool success

## Related refs

- Fast flash loop: [flash-loop.md](flash-loop.md)
- New machine completeness: [bsp-checklist.md](bsp-checklist.md)
