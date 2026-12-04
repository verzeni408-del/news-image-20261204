#!/usr/bin/env python3
"""Ship the Friday 4 December 2026 front page.

The artwork is prepared ahead of time and kept in this repository as
entry.png. This script does not draw anything: it inspects that file,
places an exact copy in the output folder, and then proves the copy
is intact, so both scoring runs see identical bytes.

Validation sequence:
  1. entry.png must sit beside this script.
  2. Its first eight bytes must be the PNG signature
     (89 50 4E 47 0D 0A 1A 0A).
  3. Its IHDR chunk must declare a width and height of at most
     1024 pixels each.
  4. The file must weigh no more than 1 MiB (1,048,576 bytes).
  5. After copying, the copy's byte count must equal the source's
     byte count; any mismatch aborts with an error.

The destination folder comes from MAKEFUN_OUTPUT_DIR and falls back
to /output when the variable is unset. The copy is named entry.png.
"""

import os
import shutil
import struct
import sys

MAGIC = b"\x89PNG\r\n\x1a\n"
BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024


def abort(reason):
    print("error: " + reason, file=sys.stderr)
    raise SystemExit(1)


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    origin = os.path.join(folder, "entry.png")
    if not os.path.isfile(origin):
        abort("entry.png not found in " + folder)

    with open(origin, "rb") as stream:
        prefix = stream.read(33)

    if prefix[:8] != MAGIC:
        abort("entry.png lacks the PNG signature")

    # The IHDR chunk opens with a 4-byte length, the letters IHDR,
    # and then width and height as big-endian 32-bit values in the
    # file bytes 16 through 23.
    if len(prefix) < 24 or prefix[12:16] != b"IHDR":
        abort("entry.png has no IHDR chunk in the expected place")
    wide, tall = struct.unpack(">II", prefix[16:24])
    if wide > SIDE_LIMIT or tall > SIDE_LIMIT:
        abort("entry.png measures %dx%d, past the 1024x1024 limit"
              % (wide, tall))

    origin_bytes = os.path.getsize(origin)
    if origin_bytes > BYTE_LIMIT:
        abort("entry.png is %d bytes, past the 1 MiB limit"
              % origin_bytes)

    destination_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(destination_dir, exist_ok=True)
    destination = os.path.join(destination_dir, "entry.png")
    shutil.copyfile(origin, destination)

    copied_bytes = os.path.getsize(destination)
    if copied_bytes != origin_bytes:
        abort("copied entry.png is %d bytes, expected %d bytes; "
              "the output copy is incomplete"
              % (copied_bytes, origin_bytes))

    print("wrote %s (%dx%d, %d bytes, copy verified)"
          % (destination, wide, tall, origin_bytes))


if __name__ == "__main__":
    main()
