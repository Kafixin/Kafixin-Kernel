#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Kafixin
# SPDX-License-Identifier: GPL-2.0-only
"""Replace the kernel inside an Android boot image without touching the rest.

The boot image must use header version 3 (the layout used by the Redmi Note 11
`spes` stock boot image). The kernel is replaced, its size is updated in the
header, and the original ramdisk, cmdline and os_version are preserved. The
output is padded to the size of the base image.

Usage:
    python3 tools/rebuild_boot.py <base_boot.img> <Image.gz> <out_boot.img>
"""

from __future__ import annotations

import argparse
import pathlib
import struct
import sys

PAGE = 4096


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Replace the kernel in an Android boot image (header v3).",
    )
    parser.add_argument("base", type=pathlib.Path, help="base boot image with the target ramdisk")
    parser.add_argument("kernel", type=pathlib.Path, help="new kernel image (Image.gz)")
    parser.add_argument("output", type=pathlib.Path, help="output boot image")
    return parser.parse_args()


def align(value: int) -> int:
    return (value + PAGE - 1) // PAGE * PAGE


def main() -> int:
    args = parse_args()
    base = args.base.read_bytes()
    kernel = args.kernel.read_bytes()

    if len(base) < 44:
        raise SystemExit(f"{args.base}: file is too small to be a boot image")

    magic, kernel_size, ramdisk_size, os_version, header_size = struct.unpack_from(
        "<8sIIII", base, 0
    )
    header_version = struct.unpack_from("<I", base, 40)[0]

    if magic != b"ANDROID!" or header_version != 3:
        raise SystemExit(
            f"{args.base}: unsupported boot image (magic={magic!r}, "
            f"header_version={header_version}); only Android header v3 is supported"
        )

    kernel_offset = align(header_size)
    ramdisk_offset = align(kernel_offset + kernel_size)
    ramdisk = base[ramdisk_offset : ramdisk_offset + ramdisk_size]
    if len(ramdisk) != ramdisk_size:
        raise SystemExit(f"{args.base}: truncated ramdisk")

    header = bytearray(base[:header_size])
    struct.pack_into("<I", header, 8, len(kernel))

    output = bytearray(header)
    output += b"\0" * (kernel_offset - len(output))
    output += kernel
    output += b"\0" * (-len(output) % PAGE)
    output += ramdisk
    output += b"\0" * (-len(output) % PAGE)

    if len(output) <= len(base):
        output += b"\0" * (len(base) - len(output))
    else:
        raise SystemExit(
            f"new image is larger than the base image "
            f"({len(output)} > {len(base)} bytes)"
        )

    args.output.write_bytes(output)
    print(f"base:    {args.base} ({len(base)} bytes, os_version={os_version:#x})")
    print(f"kernel:  {args.kernel} ({len(kernel)} bytes)")
    print(f"output:  {args.output} ({len(output)} bytes)")
    print("ramdisk, cmdline and os_version preserved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
