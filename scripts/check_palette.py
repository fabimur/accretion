"""Check that every color used by the ports exists in palette.json.

Run from anywhere: python3 scripts/check_palette.py
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEX = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6})\b")
BARE_HEX = re.compile(r'foreground: "([0-9a-fA-F]{6})"')  # Monaco omits the "#"


def main() -> int:
    raw = (ROOT / "palette.json").read_text()
    known = {h.lower() for h in HEX.findall(raw)}
    known.add("000000")  # only as fully transparent #00000000

    unknown = []
    for path in sorted((ROOT / "themes").rglob("*")):
        if not path.is_file():
            continue
        text = path.read_text()
        used = {h[:6].lower() for h in HEX.findall(text) + BARE_HEX.findall(text)}
        if path.match("chrome/manifest.json"):
            colors = json.loads(text)["theme"]["colors"].values()
            used |= {"".join(f"{c:02x}" for c in rgb) for rgb in colors}
        unknown += [f"{path.relative_to(ROOT)}: #{h}" for h in sorted(used - known)]

    print("\n".join(unknown) or "All ports match the palette.")
    return bool(unknown)


if __name__ == "__main__":
    sys.exit(main())
