# Release process

This is the checklist used for Kafixin Kernel releases (`kafixin-rN`). It keeps
the source tag, the CI artifact and the tested boot image in sync.

## 1. Prepare the source

1. Update `CONFIG_LOCALVERSION` in
   `arch/arm64/configs/vendor/xiaomi/kafixin-nova.config` to the new release
   name (for example `-perf-Kafixin-r2`).
2. Add the release entry to [`CHANGELOG.md`](../CHANGELOG.md).
3. Update the tested/verified information in [`README.md`](../README.md) after
   the device test, not before.
4. Run `git diff --check` and make sure the workflow YAML is valid.

## 2. Build in CI

Run **Actions → Build Kafixin Kernel → Run workflow** on `kafixin` with the
Nova tag to integrate (`v3.0.0-r1` for the current series). Leave
`create_release` off for the first build.

The workflow:

- applies the `nova-4.19*` patch series and `kernel-4.19-path_umount.patch`;
- builds with the `kafixin-nova.config` fragment;
- packages a **boot-only** AnyKernel3 archive (no `dtbo.img` / `dtb.img`);
- uploads the archive, its `.sha256` and `kernel-release.txt`.

## 3. Build and test the fastboot image

Download the artifact, then rebuild a boot image from the user's own `boot`
partition:

```bash
unzip Kafixin-Kernel-...-AnyKernel3.zip Image.gz
python3 tools/rebuild_boot.py boot_a-backup.img Image.gz kafixin-boot.img
```

Test it without writing the partition:

```bash
adb reboot bootloader
fastboot boot kafixin-boot.img
```

After boot, verify at least:

```bash
adb shell getprop sys.boot_completed
adb shell su -c id
adb shell su -c dmesg | grep -E 'dispatcher installed|failed to patch|Kernel panic'
adb shell dumpsys battery | grep -E 'level|temperature'
```

## 4. Flash and verify

```bash
fastboot flash boot_a kafixin-boot.img
fastboot reboot
```

Read the partition back and compare it with the image:

```bash
adb shell su -c 'sha256sum /dev/block/by-name/boot_a'
sha256sum kafixin-boot.img
```

Keep `boot_b` untouched as a fallback.

## 5. Publish

Create the tag and release from the verified commit. The release must include:

- `Kafixin-Kernel-rN-spes-boot.img` — tested image;
- `Kafixin-Kernel-rN-AnyKernel3.zip` — boot-only package;
- `.sha256` for both;
- `kernel-release.txt`.

The workflow publishes its own AnyKernel3 artifact when run on a tag. Add the
boot image and checksum to that release afterwards, or upload both manually.
Existing releases are not overwritten by the workflow (`preflight` skips a tag
build when the release already exists).

## 6. After publishing

- Update the release notes with the verified release string and any known
  limitations.
- Check that the README release badge points to the new release.
- If the release changes the 4.19 patch series, update
  [`.github/patches/README.md`](../.github/patches/README.md).
- Keep `boot_b` as a stock fallback; never publish an image with the wrong
  `dtbo` payload.
