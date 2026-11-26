#!/usr/bin/env python3
"""Ship letter.png as entry.png for the make.fun image entry.

Locates letter.png next to this file, copies it to the output directory
given by MAKEFUN_OUTPUT_DIR (default /output) as entry.png, then verifies
the copy is a 1024x1024 PNG of at most 1 MiB and byte-identical to the
source. Nothing is trusted blindly: the copy is re-read and checked after
it lands. Standard library only; works from any working directory.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

SOURCE_NAME = "letter.png"
OUTPUT_NAME = "entry.png"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from the PNG IHDR chunk."""
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    # IHDR chunk: length (4) + type (4) + width (4) + height (4) + ...
    length, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or length != 13:
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / OUTPUT_NAME

    if not source.is_file():
        print(f"error: source image not found: {source}", file=sys.stderr)
        return 1

    shutil.copyfile(source, destination)

    copied = destination.read_bytes()
    width, height = png_dimensions(copied)
    size = len(copied)

    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(
            f"error: entry.png is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}",
            file=sys.stderr,
        )
        return 1
    if size > MAX_BYTES:
        print(
            f"error: entry.png is {size} bytes, over the 1 MiB limit",
            file=sys.stderr,
        )
        return 1
    if sha256_of(source) != sha256_of(destination):
        print("error: entry.png is not byte-identical to letter.png",
              file=sys.stderr)
        return 1

    print(f"source:      {source}")
    print(f"destination: {destination}")
    print(f"dimensions:  {width}x{height}")
    print(f"size:        {size} bytes (limit 1 MiB)")
    print(f"sha256:      {sha256_of(destination)}")
    print("status:      OK — entry.png is a byte-identical 1024x1024 PNG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
