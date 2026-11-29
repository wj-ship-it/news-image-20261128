#!/usr/bin/env python3
"""news-image-20261128 entry point (standard library only).

Copies the pre-rendered front page (news-frontpage.png, shipped in this
repository) to the output location:

- $MAKEFUN_OUTPUT_DIR/entry.png when MAKEFUN_OUTPUT_DIR is set, else
- output.png next to this script.

The source image is located relative to this file, never via the
current working directory, so the script works from any cwd and
against a read-only repository.
"""

import os
import shutil
import sys

SOURCE_NAME = "news-frontpage.png"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(src):
        print(f"error: source image not found: {src}", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        dst = os.path.join(out_dir, "entry.png")
    else:
        dst = os.path.join(here, "output.png")

    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
