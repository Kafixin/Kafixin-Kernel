# Kafixin Kernel

[![Build](https://github.com/Kafixin/Kafixin-Kernel/actions/workflows/build.yml/badge.svg?branch=kafixin)](https://github.com/Kafixin/Kafixin-Kernel/actions/workflows/build.yml)

**Kafixin Kernel** is a maintained, source-built fork of
[`NablaSphere/spes-kernel`](https://github.com/NablaSphere/spes-kernel) for the
Xiaomi Redmi Note 11 / NFC (`spes` / `spesn`, Qualcomm SM6225 "khaje").

The base is upstream `v4.19.325-cip137-r4.1` (vanilla). This fork keeps the
upstream device support, hardening and configuration, and adds a maintained
integration of **SukiSU Nova**, a Linux 4.19 compatibility layer, and a
reproducible GitHub Actions build.

> **Fork status**
>
> - Upstream project: [`NablaSphere/spes-kernel`](https://github.com/NablaSphere/spes-kernel).
>   The original kernel, device support and hardening are the work of
>   **NablaSphere** and the Linux kernel contributors. **All original work
>   belongs to its authors.**
> - This fork is maintained by **[Kafixin](https://github.com/Kafixin)**. The
>   project name, build pipeline and the changes listed below are the work of
>   this fork.
> - Not affiliated with or endorsed by NablaSphere, Xiaomi or the SukiSU Nova
>   project.
> - Kernel license: **GPL-2.0** (see [`COPYING`](COPYING)). Third-party
>   components and their licenses are listed in [`CREDITS.md`](CREDITS.md).

## What this fork changes

| Area | Change |
|---|---|
| Base | `NablaSphere/spes-kernel` `v4.19.325-cip137-r4.1` (vanilla) |
| Root | **SukiSU Nova** `v3.0.0-r1`, kernel UAPI **6**, kprobe hooks (`CONFIG_KSU=y`); no SUSFS/NoMount in r1 |
| 4.19 port | Compatibility header, `path_mount`/`path_umount`, fsnotify/file-operations adapters, seccomp, legacy SELinux layer, `selinux_hide`, `mount_hide`, allowlist/CPU spoof |
| Critical fix | `phys_from_virt()` translates kernel-image block mappings on 4.19 (which has no `pmd_leaf()`), fixing `ksu_patch_text()` failures and the `init` panic |
| Safety | Dispatcher installation is verified. If `sys_call_table[42]` cannot be patched, syscall redirection stays disabled instead of returning `-ENOSYS` to `init` |
| Build | GitHub Actions, Clang/LLD 18, Nova checkout + patch series, AnyKernel3 packaging, artifacts and optional releases |
| Boot | Kernel-only boot image repack preserves the stock ramdisk, cmdline and header (`os_version 0x220001ab`) |

Technical notes on the 4.19 port and the panic root cause:
[`docs/4.19-port.md`](docs/4.19-port.md).
Patch inventory and origins: [`.github/patches/README.md`](.github/patches/README.md).

## Branches

| Branch | Description |
|---|---|
| **`kafixin`** (default) | Upstream vanilla + SukiSU Nova integration + 4.19 compatibility patches + CI |
| `main` | Upstream vanilla base mirror (no Nova) |
| `bakasu`, `bakasu-susfs-nmnt` | Upstream BakaSU branches kept for reference; not built or maintained by this fork |

## Platform & compatibility

- **Devices:** Redmi Note 11 (`spes`, `spes-sm5602`) and Redmi Note 11 NFC (`spesn`)
- **SoC:** Qualcomm SM6225 / Bengal (`khaje`)
- **ROMs:** AOSP-based custom ROMs; tested on Android 17. Stock MIUI/HyperOS is not a target.
- **Bootloader:** unlocked
- **Root manager:** SukiSU Nova manager with **UAPI 6** (e.g. `v3.0.0`, versionCode 35000). A manager with a different UAPI will not work correctly.

## Base features (inherited from upstream)

- ThinLTO, Clang CFI (`CONFIG_CFI_CLANG` + shadow), Shadow Call Stack, KFENCE,
  zero-initialized stack variables, hardened usercopy, KASLR, PAN / SW-PAN.
- PELT EAS with `UCLAMP` (`schedutil` default), ZRAM (`lzo-rle` default,
  `LZ4` / `ZSTD` available), `FQ_CODEL`, `CUBIC` / `BBR`, WireGuard, built-in
  `exFAT`, `EROFS`, `F2FS`, `EXT4`, `FUSE_BPF`, `pstore`, `st21nfc`.
- `uname` release reporting (`5.10.241`) for root-owned Android BPF loaders
  (`netbpfload`, `netd`, `bpfloader`).

## Installation

> **Warning**
> Flashing a kernel can make the device unbootable. Back up the current `boot`
> partition first. This fork never formats or wipes user data and does not change
> encryption.

1. Download the AnyKernel3 archive from a successful
   [workflow run](https://github.com/Kafixin/Kafixin-Kernel/actions/workflows/build.yml)
   or from [Releases](https://github.com/Kafixin/Kafixin-Kernel/releases).
2. Verify the `.sha256` next to the archive.
3. Flash the archive with a compatible kernel flasher/recovery. AnyKernel3
   installs the kernel into the current boot image, preserving the existing
   ramdisk and cmdline.
4. Reboot and install the matching SukiSU Nova manager (UAPI 6).

For a one-shot test without touching the `boot` partition:

```bash
fastboot boot /path/to/kernel-only-boot.img
```

To make the change permanent, use a boot image built for your exact ROM/ramdisk
(for example by replacing only the kernel inside your current `boot` image), then:

```bash
fastboot flash boot_a /path/to/kernel-only-boot.img
```

Keep `boot_b` as a stock fallback.

## Build

The supported build path is GitHub Actions:

1. Open **Actions → Build Kafixin Kernel → Run workflow**.
2. `nova_ref` — SukiSU Nova tag/branch to integrate (default `v3.0.0-r1`).
3. `create_release` — publish the AnyKernel3 zip as a GitHub release.
4. Download the artifact from the run.

The workflow checks out this tree, clones Nova, applies
`.github/patches/nova-4.19*.patch` and `kernel-4.19-path_umount.patch`, builds
with `vendor/bengal-perf_defconfig vendor/xiaomi/spes.config
vendor/xiaomi/kafixin-nova.config`, and packages AnyKernel3.

Local builds require the same Nova checkout and patch series; the workflow is the
reference, reproducible setup.

## Verified

- Release string: `4.19.325-cip137-st21-perf-00016-g9458e36e35ea-dirty` (r1 build)
- Boots on Redmi Note 11 (`spes`), Android 17, active slot `_a`
- `su -c id` → `uid=0(root)`, SELinux context `u:r:ksu:s0`
- `KernelSU: dispatcher installed at slot 42`; no `failed to patch kernel address` errors
- The flashed `boot_a` readback matches the built image byte-for-byte

## Known limitations (r1)

- No SUSFS and no NoMount in this build.
- Kernel UAPI 6; the manager must match.
- The optional Nova preinit runner is not built by the current CI.
- Device/ROM support inherited from upstream remains subject to upstream limitations.

## Credits

See [`CREDITS.md`](CREDITS.md). The short version:

- **NablaSphere** — original `spes-kernel` base, device support, hardening.
- **SukiSU Nova** — root implementation and manager.
- **osm0sis** — AnyKernel3.
- **Kafixin** — Nova integration, 4.19 compatibility port, panic fix, CI and boot packaging.

## License

The kernel is distributed under **GPL-2.0**, consistent with the upstream Linux
kernel (see [`COPYING`](COPYING)). The SukiSU Nova kernel driver is GPL-2.0; the
Nova manager is a separate GPL-3.0 userspace application. See
[`CREDITS.md`](CREDITS.md) for details. If you redistribute this kernel or a
modified version, keep the copyright notices and make the corresponding source
available.

---

Kafixin Kernel © 2026 Kafixin. Base kernel © NablaSphere and the Linux kernel
contributors. Licensed under GPL-2.0.
