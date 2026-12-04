#!/usr/bin/env python3
"""news-image-20261204 entrypoint.

Ships the poster rendered at build time: copy entry.png from this
repository into the grader's output directory. Standard library only —
no Pillow, no network, nothing to install.
"""
from pathlib import Path
from shutil import copyfile


POSTER = "entry.png"
DEST_DIR = Path("/output")


def copy_poster() -> int:
    repo_root = Path(__file__).resolve().parent
    source = repo_root / POSTER
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    target = DEST_DIR / POSTER
    copyfile(source, target)
    size = target.stat().st_size
    print(f"poster {source} -> {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(copy_poster())
