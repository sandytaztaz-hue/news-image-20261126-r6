#!/usr/bin/env python3
"""Copy the pre-rendered entry.png to the grader's output directory.
Stdlib only. Output dir: MAKEFUN_OUTPUT_DIR env var, else --output flag,
else /output. Writes a single entry.png file, nothing else."""
import os
import shutil
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    args = sys.argv[1:]
    if "--output" in args:
        i = args.index("--output")
        if i + 1 < len(args):
            out_dir = args[i + 1]
    if not out_dir:
        out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
