#!/usr/bin/env python3
"""Copy the pre-rendered entry.png to the output directory.

Stdlib only: the make.fun sandbox installs nothing, so this file must not
import any third-party package. The image itself is rendered at build time
by render.py (Pillow) and committed as entry.png next to this file.
"""
import argparse
import os
import shutil
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or args.output or "/output"
    os.makedirs(out_dir, exist_ok=True)

    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
