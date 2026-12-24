#!/usr/bin/env python3
"""Export the website screenshots from an Xcode test result.

Keeps the attachments named <language>-<state> whose <device>-<state> is listed
in site.json, and writes assets/screenshots/<device>-<language>-<state>.webp.
Usage: screenshots.py path/to/result.xcresult
Needs Xcode and cwebp.
"""

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "assets/screenshots"
SHOTS = json.loads((ROOT / "site.json").read_text("utf-8"))["screenshots"]
WIDTHS = {"iphone": 780, "ipad": 1200}


def main() -> None:
    """Export, resize and rename the screenshots."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path, help="xcresult bundle")
    result = parser.parse_args().result
    states = "|".join({re.escape(shot.split("-", 1)[1]) for shot in SHOTS})
    OUTPUT.mkdir(parents=True, exist_ok=True)
    count = 0
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(
            ["xcrun", "xcresulttool", "export", "attachments"]
            + ["--path", result, "--output-path", folder],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        manifest = json.loads((Path(folder) / "manifest.json").read_text())
        for item in (item for test in manifest for item in test["attachments"]):
            name = re.match(
                rf"([A-Za-z]{{2,3}}(?:-\w+)*?)-({states})_",
                item["suggestedHumanReadableName"],
            )
            device = "ipad" if "iPad" in item["deviceName"] else "iphone"
            if not name or f"{device}-{name[2]}" not in SHOTS:
                continue
            subprocess.run(
                ["cwebp", "-quiet", "-q", "86", "-resize", str(WIDTHS[device]), "0"]
                + [Path(folder) / item["exportedFileName"]]
                + ["-o", OUTPUT / f"{device}-{name[1]}-{name[2]}.webp"],
                check=True,
            )
            count += 1
    if not count:
        raise SystemExit(f"No website screenshot in {result}")
    print(f"Exported {count} screenshots from {result.name}")


if __name__ == "__main__":
    main()
