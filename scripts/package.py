#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///

import argparse
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "BetterStaff/Settings/PlayerLevel.tab",
    "BetterStaff/icon.png",
    "BetterStaff/info.ini",
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the standalone BetterStaff Mod archive."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "cache" / "BetterStaff.zip",
        help="ZIP output path",
    )
    output = parser.parse_args().output
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w") as archive:
        for name in FILES:
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (ROOT / name).read_bytes())
    print(f"Built {output}", file=sys.stderr)


if __name__ == "__main__":
    main()
