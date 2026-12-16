# Credits and third-party components

Kafixin Kernel is a fork. Most of the kernel is upstream work; this file records
where it comes from and what this fork contributes. It is informational and does
not replace the full license texts in [`COPYING`](COPYING), [`LICENSES/`](LICENSES/)
or the upstream repositories.

## Upstream kernel

- **[NablaSphere/spes-kernel](https://github.com/NablaSphere/spes-kernel)** —
  the original Redmi Note 11 (`spes` / `spesn`) kernel tree used as the base of
  this fork, tag `v4.19.325-cip137-r4.1` (vanilla). Device support, hardening,
  configuration, build scripts and all original kernel changes are the work of
  **NablaSphere** and the upstream contributors.
- **[Linux CIP 4.19](https://git.kernel.org/pub/scm/linux/kernel/git/cip/linux-cip.git)**
  — `linux-4.19.y-cip` stable base. Copyright belongs to the Linux kernel
  contributors; licensed under `GPL-2.0 WITH Linux-syscall-note`.
- **[Angxddeep/android_kernel_xiaomi_spes](https://github.com/Angxddeep/android_kernel_xiaomi_spes)**
  — device tree / kernel layout reference used by the upstream project.
- **[Baka-SU/BakaSU](https://github.com/Baka-SU/BakaSU)** — upstream root
  implementation used by the upstream `bakasu` and `bakasu-susfs-nmnt` branches.
  The legacy-SELinux parts of the 4.19 port in this fork were adapted from the
  upstream `bakasu` branch.
- **[simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu)** and
  **[maxsteeel/nomount](https://github.com/maxsteeel/nomount)** — upstream
  references for the SUSFS/NoMount branches. **Neither is included in the r1
  Kafixin build.**

## Root implementation

- **[SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)** (primary mirror:
  `https://git.zako.shirkneko.top:20004/shirkneko/SukiSU`) — root implementation
  integrated by this fork, tag `v3.0.0-r1` (kernel UAPI 6).
  - Kernel driver (`drivers/kernelsu`, patched into this tree): **GPL-2.0**.
  - Nova manager application: **GPL-3.0**, distributed separately by the Nova
    project. This repository does not include the manager APK.
  - Nova is not affiliated with Kafixin Kernel; support for Nova itself belongs
    to its upstream project.

## Packaging and build

- **[osm0sis/AnyKernel3](https://github.com/osm0sis/AnyKernel3)** — AnyKernel3
  installer scripts used to package the kernel. The scripts are distributed
  under a BSD-3-Clause-style license; the bundled binaries (`magiskboot`,
  `magiskpolicy`, BusyBox, `lptools`, `fec`, `snapshotupdater`, etc.) are covered
  by their own licenses (GPL-3.0+, GPL-2.0, Apache-2.0). See the `LICENSE` file
  inside the AnyKernel3 archive.
- **LLVM / Clang / LLD** — build toolchain (Apache-2.0 with LLVM exceptions).
- **GitHub Actions** — CI runners and the `actions/checkout` /
  `actions/upload-artifact` actions (MIT).
- Other build dependencies (bison, flex, libssl, libelf, ncurses, cpio, rsync,
  zip, xz, Python) are provided by the Ubuntu build environment under their
  respective licenses.

## Kafixin contributions

The following work is specific to this fork:

- Integration of SukiSU Nova `v3.0.0-r1` (UAPI 6) into the 4.19.325 vendor
  kernel, including the thin `kernel_compat.h` layer and the Kbuild probes for
  legacy SELinux.
- Port/adaptation of the 4.19 compatibility pieces: `path_mount`/`path_umount`,
  fsnotify / `file_operations`, seccomp, legacy SELinux, `selinux_hide`,
  `mount_hide`, allowlist and CPU-spoof paths.
- The `phys_from_virt()` fix for 4.19: kernel-image addresses are translated via
  `__pa_symbol()` / `kimage_voffset` because 4.19 has no `pmd_leaf()` and the
  page-table walk cannot decode the image's block mappings.
- The dispatcher-install guard: syscall redirection is enabled only after
  `sys_call_table[42]` is verified to contain the dispatcher.
- The GitHub Actions build pipeline, patch application, AnyKernel3 packaging and
  release flow.
- Kernel config fragment (`kafixin-nova.config`), boot-image repack that preserves
  the stock ramdisk/cmdline/header, and the pstore-based boot verification method.

## Reporting attribution issues

If you believe a component is missing or incorrectly credited, please open an
issue in this repository with the relevant file and upstream link. Attribution
fixes are welcome.
