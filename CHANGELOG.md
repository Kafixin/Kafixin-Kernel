# Changelog

All notable changes to Kafixin Kernel are documented here. This project follows
the upstream kernel's `4.19.325-cip137` base and its own `rN` release naming.

## r1 — 2026-12-16

First public Kafixin build.

### Added

- SukiSU Nova `v3.0.0-r1` (kernel UAPI 6) integration with kprobe hooks
  (`CONFIG_KSU=y`, `CONFIG_KPROBES=y`, `CONFIG_KALLSYMS=y`,
  `CONFIG_KALLSYMS_ALL=y`).
- Linux 4.19 compatibility layer for Nova:
  - thin `kernel/compat/kernel_compat.h` and `kernel/tools/kernel_compat.mk`;
  - `path_mount`/`path_umount` support;
  - fsnotify and `file_operations` adapters;
  - seccomp, `mount_hide`, `selinux_hide`, allowlist and CPU-spoof paths;
  - legacy SELinux port adapted from the upstream `bakasu` branch.
- GitHub Actions workflow that checks out Nova, applies the 4.19 patch series,
  builds with Clang/LLD 18, packages AnyKernel3, uploads an artifact and can
  publish a release.
- Kernel config fragment `arch/arm64/configs/vendor/xiaomi/kafixin-nova.config`.
- Documentation: fork/credits notice, patch inventory, and 4.19 port notes.

### Fixed

- **Init panic on 4.19** (`Attempted to kill init! exitcode=0x00000100`):
  `phys_from_virt()` could not translate the kernel image's block mappings
  because 4.19 has no `pmd_leaf()`. Every `ksu_patch_text()` call failed with
  `-ENOENT`, `sys_call_table[42]` kept pointing at `sys_ni_syscall`, and hooked
  syscalls redirected by the `sys_enter` tracepoint returned `-ENOSYS` to
  `init`. Kernel-image addresses in `[_text, _end)` are now translated with
  `__pa_symbol()` / `kimage_voffset`.
- **Unbootable-kernel failure mode**: dispatcher installation is now verified
  after patching. If it fails, `ksu_dispatcher_nr` stays `-1` and syscall
  redirection is disabled, so the kernel can still boot (without root) instead
  of killing `init`.
- 4.19 `minmax.h` include handling in `sulog/event.c`.

### Verified

- Build: `4.19.325-cip137-st21-perf-00016-g9458e36e35ea-dirty`.
- Boot on Redmi Note 11 (`spes`), Android 17, active slot `_a`.
- Root: `su -c id` → `uid=0(root)`, SELinux context `u:r:ksu:s0`.
- `KernelSU: dispatcher installed at slot 42`; no `failed to patch kernel
  address` errors in dmesg.
- Permanent flash to `boot_a`; readback matches the built boot image byte-for-byte.
- SukiSU Nova manager `v3.0.0` (versionCode 35000, UAPI 6) recognizes the kernel.

### Notes and limitations

- No SUSFS and no NoMount in r1.
- The manager must use kernel UAPI 6.
- The optional Nova preinit runner is not built by the current CI.
- Device/ROM support inherited from upstream remains subject to upstream
  limitations; keep `boot_b` as a stock fallback.
