# News-image entry for make.fun: a single pre-rendered infographic that sums up
# the world's news of Friday 4 December 2026. The picture lives beside this
# file as entry.png (drawn by build.py with PIL); the program just places a
# copy of it in the output folder the grader hands it. Python 3.13, standard
# library only, no network.
#
# Local run:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# Regenerate the picture (needs Pillow, build-time only):
#   python3 build.py

import os
import shutil
import struct
import sys

LIMIT_BYTES = 1048576
LIMIT_SIDE = 1024


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    picture_path = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")

    with open(picture_path, "rb") as f:
        data = f.read()

    problems = check_picture(data)
    size = read_picture_size(data)
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(picture_path, out_path)
    size_txt = f", {size[0]}x{size[1]} px" if size else ""
    print(f"Copied entry.png ({len(data)} bytes{size_txt}) to {out_path}.")
    for problem in problems:
        print(problem, file=sys.stderr)
    return 0


# Look at the picture's first bytes and report every contest limit it breaks:
# over the 1 MiB cap, wider or taller than 1024 px, or not a PNG/JPEG at all.
# The copy above still happens; this only warns so a bad picture is spotted
# locally instead of being refused by the gate after submission.
def check_picture(data):
    issues = []
    if len(data) > LIMIT_BYTES:
        issues.append(
            f"too big: entry.png is {len(data)} bytes, over the {LIMIT_BYTES} byte cap"
        )
    size = read_picture_size(data)
    if size is None:
        issues.append("not a picture: entry.png starts with neither PNG nor JPEG bytes")
    elif size[0] > LIMIT_SIDE or size[1] > LIMIT_SIDE:
        issues.append(
            f"too large: entry.png is {size[0]}x{size[1]} px, over the "
            f"{LIMIT_SIDE}x{LIMIT_SIDE} cap"
        )
    return issues


# Width and height from a PNG header (IHDR) or a JPEG frame header, or None
# when the bytes are neither format. Only the first bytes are read, so this
# stays fast even on a picture near the size cap.
def read_picture_size(data):
    png_magic = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
    if len(data) >= 24 and data[:8] == png_magic and data[12:16] == b"IHDR":
        width, height = struct.unpack(">II", data[16:24])
        return (width, height)
    if len(data) < 3 or data[0] != 0xFF or data[1] != 0xD8 or data[2] != 0xFF:
        return None
    pos = 2
    while pos + 9 <= len(data) and data[pos] == 0xFF:
        marker = data[pos + 1]
        if marker == 0xFF:
            pos += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            pos += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return (width, height)
        elif marker == 0xD9 or marker == 0xDA:
            return None
        else:
            pos += 2 + struct.unpack(">H", data[pos + 2:pos + 4])[0]
    return None


if __name__ == "__main__":
    raise SystemExit(main())
