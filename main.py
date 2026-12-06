#!/usr/bin/env python3
"""news-image-20261206 entrypoint.

Writes the front-page image for Sunday 6 December 2026 to the graded
output file. The image is committed in this repository as entry.png; this
program copies it to the output directory deterministically, so two runs
write byte-identical output. Pure Python 3.13 standard library only.

The output path is $MAKEFUN_OUTPUT_DIR/entry.png when that variable is
set, otherwise ./output/entry.png.
"""

import hashlib
import os
import sys
import zlib

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1048576
MAX_DIMENSION = 1024


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    return os.path.join(out_dir, OUTPUT_NAME)


def read_png_dimensions(data):
    """Return (width, height) of a PNG after checking its structure.

    Verifies the signature, the IHDR chunk, that every chunk's CRC matches,
    and that the file ends with a complete IEND chunk.
    """
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    pos = 8
    seen_iend = False
    width = height = None
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("truncated PNG chunk %r" % ctype)
        stored_crc = int.from_bytes(data[end - 4:end], "big")
        actual_crc = zlib.crc32(ctype + data[pos + 8:pos + 8 + length]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError("bad CRC in PNG chunk %r" % ctype)
        if ctype == b"IHDR":
            if length != 13:
                raise ValueError("bad IHDR length")
            width = int.from_bytes(data[pos + 8:pos + 12], "big")
            height = int.from_bytes(data[pos + 12:pos + 16], "big")
        if ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                raise ValueError("trailing bytes after IEND")
            break
        pos = end
    if width is None:
        raise ValueError("missing IHDR")
    if not seen_iend:
        raise ValueError("missing IEND")
    return width, height


def main():
    # Step 1: read the committed image and gate it before writing anything.
    if not os.path.isfile(SOURCE):
        print("source image missing: %s" % SOURCE, file=sys.stderr)
        return 1
    with open(SOURCE, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        print("image too large: %d bytes" % len(data), file=sys.stderr)
        return 1
    try:
        width, height = read_png_dimensions(data)
    except ValueError as exc:
        print("invalid PNG: %s" % exc, file=sys.stderr)
        return 1
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print("image too big: %dx%d" % (width, height), file=sys.stderr)
        return 1

    # Step 2: write via a temp file in the same directory, then rename, so
    # a reader never sees a partial file. chmod 0644 on both the temp file
    # and the final file (tempfile defaults to 0600, which the grader
    # cannot read).
    dest = output_path()
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    tmp = dest + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o644)
    os.replace(tmp, dest)
    os.chmod(dest, 0o644)

    # Step 3: read the output back and verify it byte-for-byte, plus its
    # mode, before reporting success.
    with open(dest, "rb") as f:
        written = f.read()
    if written != data:
        print("verification failed: output differs from source", file=sys.stderr)
        return 1
    mode = os.stat(dest).st_mode & 0o777
    if mode != 0o644:
        print("verification failed: bad mode %s on output" % oct(mode),
              file=sys.stderr)
        return 1

    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (dest, width, height, len(data),
             hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
