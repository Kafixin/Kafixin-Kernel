# 4.19 patch inventory

The workflow clones SukiSU Nova into `KernelSU/`, then applies these patches
before building the kernel. They adapt Nova `v3.0.0-r1` (kernel UAPI 6) to the
Linux `4.19.325-cip137` tree used by `spes`.

## Application order

The workflow runs:

```bash
for patch in "$GITHUB_WORKSPACE"/.github/patches/nova-4.19*.patch; do
    git -C KernelSU apply "$patch"
done
git -C KernelSU apply "$GITHUB_WORKSPACE/.github/patches/kernel-4.19-path_umount.patch"
```

The shell expands the glob in lexical order, so the effective order is:

1. `nova-4.19-allowlist-cpu-seccomp.patch`
2. `nova-4.19-file-wrapper-fsnotify.patch`
3. `nova-4.19-patch-memory.patch`
4. `nova-4.19-seccomp-mount.patch`
5. `nova-4.19-selinux-port.patch`
6. `nova-4.19.patch`
7. `kernel-4.19-path_umount.patch` (applied to the kernel tree, separate step)

Keep the names stable: changing a prefix can change the order and break the
series.

## Patches

| Patch | Target | Purpose / origin |
|---|---|---|
| `nova-4.19.patch` | `kernel/core/init.c` | Selects the pre-5.4 init path (`#elif LINUX_VERSION_CODE >= KERNEL_VERSION(5, 4, 0)`), keeping the 4.19 fallback. |
| `nova-4.19-allowlist-cpu-seccomp.patch` | `kernel/extension/cpu_spoof.c`, `kernel/policy/allowlist.c`, `kernel/policy/app_profile.c` | 4.19/5.x API guards: `task_work` notification argument, `task_work_add`/`TWA_RESUME`, seccomp helpers and headers. |
| `nova-4.19-file-wrapper-fsnotify.patch` | `kernel/infra/file_wrapper.c`, `kernel/manager/pkg_observer.c` | 4.19 `file_operations` layout (`iopoll`, `copy_file_range`, `remap_file_range`) and the old `fsnotify_ops->handle_event` callback. |
| `nova-4.19-patch-memory.patch` | `kernel/hook/arm64/patch_memory.c`, `kernel/hook/arm64/syscall_hook.c` | **Kafixin fix:** translate kernel-image block mappings with `__pa_symbol()` on 4.19 (no `pmd_leaf()`), and verify dispatcher installation before enabling syscall redirection. |
| `nova-4.19-seccomp-mount.patch` | `kernel/infra/seccomp_cache.c`, `kernel/infra/su_mount_ns.c` | 4.19 has no `struct action_cache` (5.9+); provide no-op cache helpers. Also drops the unavailable `<uapi/linux/mount.h>` include from the mount-namespace path. |
| `nova-4.19-selinux-port.patch` | `kernel/Kbuild`, `kernel/compat/*`, `kernel/core/init.c`, `kernel/feature/selinux_hide/*`, `kernel/include/ksu.h`, `kernel/runtime/ksud_integration.c`, `kernel/selinux/*`, `kernel/sulog/event.c` | **Legacy SELinux/4.19 port**, adapted from the upstream `bakasu` branch and rebased onto Nova. Adds the thin `kernel_compat.h`, Kbuild probes, `ksu_selinux_init()`, `setup_ksu_cred_selinux()`, and the 4.19 `minmax.h` handling. |
| `kernel-4.19-path_umount.patch` | `fs/namespace.c` | Backport of `path_umount()` from Linux 5.9 for KernelSU/SukiSU on 4.19; uses `can_umount()` + `do_umount()`. |

## Notes

- `nova-4.19-selinux-port.patch` is intentionally a port, not a reimplementation.
  It reuses the upstream `bakasu` legacy-SELinux layer where possible and keeps
  the global `kernel/kernel_compat.h` untouched to avoid conflicts with Nova
  (for example `struct user_arg_ptr`).
- `nova-4.19-patch-memory.patch` is the fix for the r1 init panic; see
  [`../../docs/4.19-port.md`](../../docs/4.19-port.md).
- `kernel-4.19-path_umount.patch` touches the kernel tree, not Nova, so it is
  applied in a separate workflow step.
- When rebasing Nova, re-check the patch series against the new tag and keep the
  glob order in mind.
- The kernel's root `.gitignore` contains `.*`, so new files under `.github/`
  must be staged with `git add -f` (existing tracked files are unaffected).
