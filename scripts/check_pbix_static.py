"""Read-only static checks of the Power BI report file (accessibility items A4, A5 and A7).

Opens ``../PowerBI/Dashboard.pbix`` as a zip archive (read-only; nothing is written to it) and reads
the report definition (PBIR ``visual.json`` files and the registered theme). Counts:

- font-size settings (``fontSize``/``textSize`` in visuals and the custom theme), the smallest size,
  and settings below 10 pt and below 12 pt (text runs that hold only a space are ignored);
- visuals with alternative text and with a tab-order value.

The Fluent base theme shipped by Power BI is not counted: its sizes are overridden by the custom theme
and the visual settings. Writes ``outputs/accessibility/pbix_static.json`` and prints a summary.

Usage (from ``Code``)::

    python scripts/check_pbix_static.py [path/to/Dashboard.pbix]
"""

from __future__ import annotations

import collections
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
DEFAULT = CODE.parent / "PowerBI" / "Dashboard.pbix"
OUT = CODE / "outputs" / "accessibility" / "pbix_static.json"

LITERAL = re.compile(r'"(fontSize|textSize)"\s*:\s*\{\s*"expr"\s*:\s*\{\s*"Literal"\s*:\s*\{\s*"Value"\s*:\s*"([0-9.]+)D"')
PT = re.compile(r'"value"\s*:\s*"((?:[^"\\]|\\.)*)"\s*,\s*"textStyle"\s*:\s*\{[^{}]*?"fontSize"\s*:\s*"([0-9.]+)pt"')
PT_ANY = re.compile(r'"fontSize"\s*:\s*"([0-9.]+)pt"')
THEME = re.compile(r'"fontSize"\s*:\s*([0-9.]+)')


def sizes_in_visual(text: str) -> list[float]:
    out = [float(v) for _, v in LITERAL.findall(text)]
    runs = PT.findall(text)
    blank = sum(1 for value, _ in runs if not value.strip())
    pts = [float(v) for v in PT_ANY.findall(text)]
    # drop the sizes of runs that hold only a space (layout shapes), keep every other run
    for value, size in runs:
        if not value.strip():
            pts.remove(float(size))
    del blank
    return out + pts


def main(path: Path) -> dict:
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    sizes: list[tuple[str, float]] = []
    alt = tab = visuals = 0
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not name.endswith(".json"):
                continue
            text = z.read(name).decode("utf-8", "replace")
            if "/visuals/" in name and name.endswith("visual.json"):
                visuals += 1
                alt += bool(re.search(r'"altText"\s*:\s*\{\s*"expr"\s*:\s*\{\s*"Literal"\s*:\s*\{\s*"Value"\s*:\s*"\'[^\']+', text))
                tab += bool(re.search(r'"tabOrder"\s*:\s*\d+', text))
                sizes += [(name.split("/visuals/")[1].split("/")[0], s) for s in sizes_in_visual(text)]
            elif "RegisteredResources" in name:
                sizes += [("theme", float(v)) for v in THEME.findall(text)]
    counts = collections.Counter(s for _, s in sizes)
    res = {
        "file": str(path), "sha256": sha, "visuals": visuals, "alt_text": alt, "tab_order": tab,
        "font_settings": len(sizes), "min_pt": min(counts), "by_size": {str(k): v for k, v in sorted(counts.items())},
        "below_10": sorted({v for v, s in sizes if s < 10}), "n_below_10": sum(1 for _, s in sizes if s < 10),
        "n_below_12": sum(1 for _, s in sizes if s < 12),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "file"}, indent=1))
    return res


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
