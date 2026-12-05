#!/usr/bin/env python3
"""news-image-20261205 — stdlib-only porter (rewrite, 5 Dec 2026).

The finished 1024x1024 image — 27 stories from 5 December 2026 world news
(1 hero + 3 medium + 16 grid + 7 ticker) — is committed in this repository
as entry.png. This porter moves those exact bytes into the harness output
directory, checking them first, so the entry reproduces byte-for-byte on any
machine: no PIL at run time, no network, no dependence on the working
directory.

Run: python3 main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png (or entry.png next to this file when
the variable is unset).
"""
import hashlib
import os
import sys

IMAGE_NAME = "entry.png"
EXPECTED_SHA256 = "21e6a1ce3d7cef0c4e3d9a787d99d91ed7eecc6d85f7e130fdf011ceb9ad3200"


def _repo_dir():
    return os.path.dirname(os.path.abspath(__file__))


def _output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or _repo_dir()


def _load_image_bytes():
    source = os.path.join(_repo_dir(), IMAGE_NAME)
    with open(source, "rb") as handle:
        return handle.read()


def _check_bytes(data):
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(
            "sha256 mismatch: got %s, want %s" % (digest, EXPECTED_SHA256)
        )
    return digest


def _publish(data):
    out_dir = _output_dir()
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, IMAGE_NAME)
    with open(target, "wb") as handle:
        handle.write(data)
    os.chmod(target, 0o644)
    return target


def main():
    data = _load_image_bytes()
    digest = _check_bytes(data)
    target = _publish(data)
    print("wrote %s (%d bytes, sha256 %s)" % (target, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
