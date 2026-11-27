#!/usr/bin/env python3
"""news-image-20261126 entry runner (b152, V149) -- stdlib only.

Copies the pre-rendered entry.png from this repo into MAKEFUN_OUTPUT_DIR.
The grader runs with the standard library only, so this file must never
import PIL, numpy or any third-party package. The image itself is rendered
at build time by gen.py (Pillow) and committed as entry.png next to this file.
V149 re-renders entry.png with map-pin display offsets (leader lines) so all
13 numbered pins stay whole and readable; this file itself only copies it.
"""
import hashlib
import os
import shutil
import sys


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        print("error: entry.png missing next to main.py", file=sys.stderr)
        return 1
    if os.path.abspath(src) == os.path.abspath(dst):
        print("error: source and destination are the same file", file=sys.stderr)
        return 1
    size = os.path.getsize(src)
    if size > 1024 * 1024:
        print("error: entry.png is %d bytes, over the 1 MiB cap" % size, file=sys.stderr)
        return 1
    if size == 0:
        print("error: entry.png is empty", file=sys.stderr)
        return 1
    with open(src, "rb") as f:
        magic = f.read(8)
    # PNG magic: the committed entry.png is the V149 render (map pins offset
    # with leader lines); the copy below is byte-exact, hash-checked after.
    if magic != b"\x89PNG\r\n\x1a\n":
        print("error: entry.png is not a PNG file", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != size:
        print("error: copied file size mismatch", file=sys.stderr)
        return 1
    src_hash, dst_hash = _sha256(src), _sha256(dst)
    if src_hash != dst_hash:
        print("error: copy hash mismatch", file=sys.stderr)
        return 1
    print("copied entry.png (%d bytes) sha256=%s -> %s" % (size, dst_hash, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
