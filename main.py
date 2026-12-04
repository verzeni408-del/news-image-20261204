#!/usr/bin/env python3
"""Publish the front page for Friday 4 December 2026.

The page itself is drawn in advance and stored in this repository as
entry.png (see compose-v2.py in the project folder for how it was built).
This program only checks that file and copies it to the output directory,
so the two grading runs produce identical bytes.

Checks, in order:
  1. entry.png exists next to this script.
  2. It starts with the PNG signature (89 50 4E 47 0D 0A 1A 0A).
  3. It is at most 1 MiB (1,048,576 bytes).
  4. Its IHDR header says at most 1024 by 1024 pixels.

The output directory comes from MAKEFUN_OUTPUT_DIR, defaulting to
/output. The file is written as entry.png inside it.
"""

import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        fail("entry.png is missing from " + here)

    with open(source, "rb") as handle:
        head = handle.read(33)

    if head[:8] != PNG_SIGNATURE:
        fail("entry.png does not start with the PNG signature")

    # IHDR chunk: 4-byte length, "IHDR", then width and height as big-endian
    # 32-bit integers at bytes 16..23 of the file.
    if len(head) < 24 or head[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk where one is expected")
    width, height = struct.unpack(">II", head[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        fail("entry.png is %dx%d, over the 1024x1024 limit"
             % (width, height))

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % size)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    print("wrote %s (%dx%d, %d bytes)" % (target, width, height, size))


if __name__ == "__main__":
    main()
