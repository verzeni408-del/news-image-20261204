import os
import shutil
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024

base = os.path.dirname(os.path.abspath(__file__))
source = os.path.join(base, "entry.png")

if not os.path.isfile(source):
    sys.exit("error: entry.png is missing next to main.py")

size = os.path.getsize(source)
if size > MAX_BYTES:
    sys.exit("error: entry.png is %d bytes, over the 1 MiB limit" % size)

with open(source, "rb") as handle:
    header = handle.read(len(PNG_MAGIC))
if header != PNG_MAGIC:
    sys.exit("error: entry.png does not start with a PNG signature")

target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(target_dir, exist_ok=True)
shutil.copyfile(source, os.path.join(target_dir, "entry.png"))
print("copied entry.png (%d bytes) to %s" % (size, target_dir))
