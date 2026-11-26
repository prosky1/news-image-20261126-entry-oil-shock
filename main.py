"""Entrypoint for the news-image-20261126 entry.

The front page was drawn locally by draw.py and ships in this repository
as entry.png. This program copies it to the output directory the grader
reads, honouring MAKEFUN_OUTPUT_DIR when it is set.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1024 * 1024  # competition cap: 1 MiB
MAX_SIDE = 1024  # competition cap: 1024 px per side
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def output_dir() -> str:
    """Return the directory the entry image must be written to."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def check_image(path: str) -> None:
    """Fail loudly unless path is a PNG within the competition limits."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise SystemExit(f"entry.png is {size} bytes; limit is {MAX_BYTES}")
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or not header.startswith(PNG_MAGIC):
        raise SystemExit("entry.png does not start with the PNG signature")
    width, height = struct.unpack(">II", header[16:24])  # IHDR dimensions
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"entry.png is {width}x{height}; limit is {MAX_SIDE} per side")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    check_image(source)
    target_dir = output_dir()
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    shutil.copyfile(source, target)
    if os.path.getsize(target) != os.path.getsize(source):
        raise SystemExit("copied entry.png does not match the source size")
    return 0


if __name__ == "__main__":
    sys.exit(main())
