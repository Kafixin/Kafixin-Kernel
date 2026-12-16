# Kafixin Kernel

[![Build](https://github.com/Kafixin/Kafixin-Kernel/actions/workflows/build.yml/badge.svg?branch=kafixin)](https://github.com/Kafixin/Kafixin-Kernel/actions/workflows/build.yml)
[![Release](https://img.shields.io/github/v/release/Kafixin/Kafixin-Kernel?label=release)](https://github.com/Kafixin/Kafixin-Kernel/releases)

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
| Root | **SukiSU Nova** `v3.0.0-r1`, kernel UAPI **6**, kprobe hooks (`CONFIG_KSU=y`); no SUSFS/NoMount in r1/r2 |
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

### Option A — tested fastboot image

The [Releases](https://github.com/Kafixin/Kafixin-Kernel/releases) page provides
`Kafixin-Kernel-r2-spes-boot.img`, the exact image that was booted and flashed to
`boot_a` during testing. It is built from the r4.1 boot image for `spes` on
Android 17, with only the kernel replaced.

Use this image only if your `spes` runs the same ROM/ramdisk. On a different
ROM, use Option B or build an image from your own `boot` partition (Option C).

1. Download the image and its `.sha256` file.
2. Verify it:
   ```bash
   sha256sum -c Kafixin-Kernel-r2-spes-boot.img.sha256
   ```
3. Back up the current boot partition:
   ```bash
   adb shell su -c 'dd if=/dev/block/by-name/boot_a of=/sdcard/boot_a-backup.img'
   adb pull /sdcard/boot_a-backup.img
   ```
4. Test it once without writing the partition:
   ```bash
   fastboot boot Kafixin-Kernel-r2-spes-boot.img
   ```
5. Flash it permanently:
   ```bash
   fastboot flash boot_a Kafixin-Kernel-r2-spes-boot.img
   fastboot reboot
   ```
6. Install the matching SukiSU Nova manager (kernel UAPI 6).

Rollback:

```bash
fastboot flash boot_a boot_a-backup.img
```

Keep `boot_b` untouched as a stock fallback.

### Option B — AnyKernel3 (boot-only)

The release archive keeps the existing ramdisk and cmdline and only replaces
the kernel. It does **not** contain `dtbo.img` or `dtb.img`, so it does not touch
the `dtbo` partition. Flash it with a compatible kernel manager.

> Do not use the upstream r4.1 AnyKernel3 archive on this device: it also flashes
> `dtbo.img`, which differs from the current `dtbo` partition.

### Option C — build a boot image from your own partition

If your ROM has a different ramdisk, extract the kernel from the AnyKernel3
archive and replace it inside your own boot image:

```bash
unzip Kafixin-Kernel-r2-AnyKernel3.zip Image.gz
python3 tools/rebuild_boot.py boot_a-backup.img Image.gz kafixin-boot.img
fastboot boot kafixin-boot.img
```

`tools/rebuild_boot.py` changes only the kernel and its size field. The header,
ramdisk, cmdline, `os_version` and image size stay as in the base image.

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

The current config (`-perf-Kafixin-r2`) disables `CONFIG_LOCALVERSION_AUTO`, so
release kernels report a clean `4.19.325-cip137-st21-perf-Kafixin-r2` release
string. The packaging step removes `dtbo.img`/`dtb.img` and the
`flash_generic dtbo` line from the upstream AnyKernel3 archive, keeping the
installer boot-only.

Local builds require the same Nova checkout and patch series; the workflow is the
reference, reproducible setup. The release checklist is documented in
[`docs/release-process.md`](docs/release-process.md).

## Verified

- **r2**: release string `4.19.325-cip137-st21-perf-Kafixin-r2`
  - Boots on Redmi Note 11 (`spes`), Android 17, active slot `_a`
  - `fastboot boot` and permanent `boot_a` flash; readback matches the built image
    byte-for-byte (`6f427915…`)
  - `su -c id` → `uid=0(root)`, SELinux context `u:r:ksu:s0`; `ksud 3.0.0 (uapi: 6)`
  - `KernelSU: dispatcher installed at slot 42`; no `failed to patch kernel
    address` errors or panics
  - Battery and encrypted f2fs `/data` unaffected; `boot_b` untouched
- **r1**: release string `4.19.325-cip137-st21-perf-00016-g9458e36e35ea-dirty`
  - First boot and permanent flash on the same device; same root and stability
    checks

## Known limitations (r2)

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
