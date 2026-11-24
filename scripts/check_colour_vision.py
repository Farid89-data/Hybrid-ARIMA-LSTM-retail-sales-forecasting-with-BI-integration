"""Simulated colour-vision, greyscale and text-contrast checks of the dashboard pages (audit H-05).

Inputs: the three exported page images in ``outputs/figures/dashboard_p*.png``.

1. Simulates deuteranopia, protanopia and tritanopia (Machado, Oliveira and Fernandes, 2009,
   severity 1.0, applied in linear RGB) and greyscale (CIE luminance), and saves the simulated
   images to ``outputs/accessibility/``.
2. Computes CIEDE2000 colour differences between the palette colours under each simulation and
   flags pairs below 10 that the dashboard uses to tell two categories apart.
3. Computes the WCAG 2.1 contrast ratio of the text colours, sampled from the rendered pages,
   against their backgrounds.

Writes ``docs/evaluation/accessibility_results.md`` and ``outputs/accessibility/results.json``.
These are simulated checks by script; they do not replace a check by a person with a
colour-vision deficiency, and keyboard and high-contrast use are not covered.

Usage (from ``Code``)::

    python scripts/check_colour_vision.py
"""

from __future__ import annotations

import datetime as dt
import itertools
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

CODE = Path(__file__).resolve().parents[1]
FIG = CODE / "outputs" / "figures"
OUT = CODE / "outputs" / "accessibility"
REPORT = CODE / "docs" / "evaluation" / "accessibility_results.md"
PAGES = {"p1_forecast": "Forecast", "p2_models": "Models", "p3_planning": "Planning"}
THRESHOLD = 10.0

# Machado et al. (2009), severity 1.0, linear RGB.
MACHADO = {
    "protanopia": np.array([[0.152286, 1.052583, -0.204868],
                            [0.114503, 0.786281, 0.099216],
                            [-0.003882, -0.048116, 1.051998]]),
    "deuteranopia": np.array([[0.367322, 0.860646, -0.227968],
                              [0.280085, 0.672501, 0.047413],
                              [-0.011820, 0.042940, 0.968881]]),
    "tritanopia": np.array([[1.255528, -0.076749, -0.178779],
                            [-0.078411, 0.930809, 0.147602],
                            [0.004733, 0.691367, 0.303900]]),
}
CONDITIONS = ["normal", "deuteranopia", "protanopia", "tritanopia", "greyscale"]

# Palette colours used for meaning. The grey is sampled from the rendered "other models" bars.
PALETTE = {
    "blue #0072B2": "#0072B2",
    "bluish green #009E73": "#009E73",
    "vermilion #D55E00": "#D55E00",
    "orange #E69F00": "#E69F00",
    "reddish purple #CC79A7": "#CC79A7",
    "dark blue #1F4E79": "#1F4E79",
}
GREY_SAMPLE = ("p2_models", (975, 535, 1255, 549))  # inside the "Hybrid-D" grey bar (image pixels)

# Pairs that tell two categories apart on the pages, with where they do so (from the exported pages).
SEMANTIC_PAIRS = [
    ("blue #0072B2", "orange #E69F00", "Models page, interval coverage by model: inside vs outside the 93-97% band",
     "value labels (percentages), the band named in the subtitle and dotted lines at 93% and 97%"),
    ("dark blue #1F4E79", "grey", "Models page, store-average MASE by model: best model vs others",
     "sort order (best at the top) and the value labels"),
    ("reddish purple #CC79A7", "orange #E69F00", "Planning page, bias by store: under- vs over-forecast",
     "bar direction left or right of 0 and the axis labels"),
    ("vermilion #D55E00", "dark blue #1F4E79", "Forecast page, daily chart: points outside the band vs the forecast line",
     "marker (dot) vs dashed line, and the legend"),
]

# Text samples: (page, label, box in image pixels x0, y0, x1, y1, text size class).
TEXT_BOXES = [
    ("p1_forecast", "Header title (white on navy)", (75, 72, 505, 118), "large"),
    ("p1_forecast", "Header subtitle", (75, 124, 1135, 155), "normal"),
    ("p1_forecast", "Chart subtitle (grey)", (127, 403, 1463, 436), "normal"),
    ("p1_forecast", "Card title MASE (dark blue)", (1906, 352, 2013, 394), "large"),
    ("p1_forecast", "Card title INTERVAL COVERAGE (green)", (2348, 350, 2643, 385), "large"),
    ("p1_forecast", "Card title BIAS (orange)", (2349, 712, 2438, 754), "large"),
    ("p1_forecast", "Bias value -0.7% (red)", (2382, 823, 2566, 899), "large"),
    ("p1_forecast", "Card note 'Seasonal naive 1.196'", (1923, 588, 2151, 616), "normal"),
    ("p1_forecast", "Daily detail cell on light green", (2462, 1252, 2498, 1287), "normal"),
    ("p1_forecast", "Coverage card note '(target band 93-97%)'", (2359, 606, 2640, 634), "normal"),
    ("p1_forecast", "Footer", (550, 1496, 2215, 1526), "normal"),
    ("p2_models", "Coverage chart subtitle", (127, 1014, 603, 1042), "normal"),
    ("p2_models", "Card title BEST MODEL (dark blue)", (210, 355, 592, 394), "large"),
    ("p2_models", "Metric button MASE (white on dark grey)", (242, 740, 311, 768), "normal"),
    ("p2_models", "Bar value label (grey)", (1273, 477, 1335, 505), "normal"),
    ("p2_models", "Heatmap cell 2.991 (on mid blue)", (1888, 1148, 1958, 1183), "normal"),
    ("p2_models", "Navigation button 'Models' (white on navy)", (2162, 97, 2259, 127), "normal"),
    ("p3_planning", "Card title FORECAST SALES (dark blue)", (221, 355, 535, 394), "large"),
    ("p3_planning", "Card title FORECAST BUFFER (green)", (849, 355, 1191, 394), "large"),
    ("p3_planning", "Card title DAYS ABOVE BAND (orange)", (1498, 355, 1858, 394), "large"),
    ("p3_planning", "Card title DAYS BELOW BAND (purple)", (2148, 355, 2512, 394), "large"),
    ("p3_planning", "Card note '23.8% of forecast sales'", (943, 585, 1192, 613), "normal"),
]


# Notes from looking at the simulated images (outputs/accessibility/), recorded by the reviewer of the run.
# Report of 24 November 2026 (coverage bars blue/orange with dotted 93% and 97% lines; line styles and markers).
INSPECTION = [
    "Models page, interval coverage by model: inside or outside the 93-97% band is shown by bar colour (blue or "
    "orange), and also by the printed percentages, the band named in the subtitle and dotted lines at 93% and 97%. "
    "Blue and orange stay apart under every simulation (22.2 or more). The two dotted lines sit close together at "
    "this scale. Meaning does not depend on colour alone.",
    "Models page, MASE by days ahead: every model has its own combination of line style and marker, but FFNN and "
    "Hybrid-MS both use a triangle and seasonal naive and Hybrid-Z both use a circle (they differ by line style: "
    "dotted against solid). The legend shows markers only, so in greyscale the FFNN and Hybrid-MS legend entries look "
    "the same, and the Hybrid-Z entry is behind the legend's scroll arrow. **Matching those lines to the legend "
    "depends partly on colour.**",
    "Planning page, bias by store: reddish purple and orange differ by 7.8 in greyscale, but under- and over-forecast "
    "are also shown by the bar direction left or right of 0, so meaning does not depend on colour alone.",
    "Forecast page: points outside the band are dots, the forecast is dashed and the actual is solid, so the chart "
    "survives every simulation. The daily-detail table shows 1 or 0 in the 'Inside' column as well as the cell "
    "colour. The coverage card note now reads '(target band 93-97%)'.",
    "Cards on all pages: the accent bars change colour under every simulation, but every card has a text title, so no "
    "meaning is lost.",
]

CHECKLIST = [
    ("A1 Text contrast", "Simulated check by script: WCAG 2.1 ratio of sampled text colours",
     "Meets WCAG 2.1: 22 of 22 samples; normal text 6.2:1 to 13.9:1; orange card titles 4.4:1, below 4.5:1 but above 3:1 for large bold text"),
    ("A2 Readable in greyscale and under colour-vision deficiency",
     "Simulated check by script: Machado et al. (2009) deuteranopia, protanopia, tritanopia; greyscale; CIEDE2000",
     "Partly met: colour-vision simulations keep every meaningful pair at 10.9 or more; in greyscale the coverage "
     "bars differ by 22.2 and the bias bars by 7.8 (direction also differs); the FFNN and Hybrid-MS legend entries "
     "look the same in greyscale"),
    ("A3 No information by colour alone", "Inspection of the simulated pages",
     "Partly met: coverage bars now have other cues; in MASE by days ahead two pairs of models share a marker shape "
     "and the legend shows markers only"),
    ("A4 Alt text", "Static check of the report file by script (`scripts/check_pbix_static.py`)", "Met: 77 of 77 visuals"),
    ("A5 Tab order", "Needs a person in Power BI Desktop (tab-order values are set for 77 of 77 visuals)", "No recorded result"),
    ("A6 Slicers by keyboard", "Needs a person in Power BI Desktop", "No recorded result"),
    ("A7 Font sizes", "Static check of the report file by script (`scripts/check_pbix_static.py`)",
     "Partly met: no setting below 10 pt; 62 of 108 settings at 10 or 10.5 pt (meets 10 pt for axis labels, not 12 pt for text)"),
    ("A8 High-contrast theme", "Needs a person in Power BI Desktop", "No recorded result"),
]


# ---------------------------------------------------------------- colour maths
def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


def to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(rgb: np.ndarray, condition: str) -> np.ndarray:
    """rgb: (..., 3) sRGB in 0..1. Returns simulated sRGB in 0..1."""
    if condition == "normal":
        return rgb
    lin = to_linear(rgb)
    if condition == "greyscale":
        y = lin @ np.array([0.2126, 0.7152, 0.0722])
        return to_srgb(np.repeat(y[..., None], 3, axis=-1))
    return to_srgb(lin @ MACHADO[condition].T)


def to_lab(rgb: np.ndarray) -> np.ndarray:
    lin = to_linear(rgb)
    m = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def ciede2000(lab1, lab2) -> float:
    l1, a1, b1 = lab1
    l2, a2, b2 = lab2
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    cbar = (c1 + c2) / 2
    g = 0.5 * (1 - math.sqrt(cbar ** 7 / (cbar ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dlp, dcp = l2 - l1, c2p - c1p
    if c1p * c2p == 0:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    elif h2p - h1p > 180:
        dhp = h2p - h1p - 360
    else:
        dhp = h2p - h1p + 360
    dHp = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dhp / 2))
    lbar, cbarp = (l1 + l2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        hbarp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbarp = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hbarp = (h1p + h2p + 360) / 2
    else:
        hbarp = (h1p + h2p - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(hbarp - 30)) + 0.24 * math.cos(math.radians(2 * hbarp))
         + 0.32 * math.cos(math.radians(3 * hbarp + 6)) - 0.20 * math.cos(math.radians(4 * hbarp - 63)))
    dtheta = 30 * math.exp(-(((hbarp - 275) / 25) ** 2))
    rc = 2 * math.sqrt(cbarp ** 7 / (cbarp ** 7 + 25 ** 7))
    sl = 1 + 0.015 * (lbar - 50) ** 2 / math.sqrt(20 + (lbar - 50) ** 2)
    sc = 1 + 0.045 * cbarp
    sh = 1 + 0.015 * cbarp * t
    rt = -math.sin(math.radians(2 * dtheta)) * rc
    return math.sqrt((dlp / sl) ** 2 + (dcp / sc) ** 2 + (dHp / sh) ** 2 + rt * (dcp / sc) * (dHp / sh))


def rel_luminance(rgb: np.ndarray) -> float:
    return float(to_linear(rgb) @ np.array([0.2126, 0.7152, 0.0722]))


def contrast(c1: np.ndarray, c2: np.ndarray) -> float:
    l1, l2 = sorted([rel_luminance(c1), rel_luminance(c2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def rgb_hex(c: np.ndarray) -> str:
    return "#" + "".join(f"{int(round(v * 255)):02X}" for v in c)


# ---------------------------------------------------------------- sampling
def load(page: str) -> np.ndarray:
    return np.asarray(Image.open(FIG / f"dashboard_{page}.png").convert("RGB"), dtype=float) / 255.0


def sample_text(img: np.ndarray, box) -> tuple[np.ndarray, np.ndarray]:
    """Background = most common colour in the box; text = median of the 5% of pixels farthest from it."""
    x0, y0, x1, y1 = box
    px = img[y0:y1, x0:x1].reshape(-1, 3)
    q = np.round(px * 255).astype(int)
    keys, counts = np.unique(q, axis=0, return_counts=True)
    bg = keys[counts.argmax()] / 255.0
    dist = np.linalg.norm(px - bg, axis=1)
    far = px[dist >= np.quantile(dist, 0.95)]
    return np.median(far, axis=0), bg


def sample_fill(img: np.ndarray, box) -> np.ndarray:
    x0, y0, x1, y1 = box
    return np.median(img[y0:y1, x0:x1].reshape(-1, 3), axis=0)


# ---------------------------------------------------------------- main
def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    imgs = {p: load(p) for p in PAGES}

    for page, img in imgs.items():
        for cond in CONDITIONS[1:]:
            sim = simulate(img, cond)
            Image.fromarray(np.round(sim * 255).astype(np.uint8)).save(OUT / f"dashboard_{page}_{cond}.png")

    palette = {k: hex_rgb(v) for k, v in PALETTE.items()}
    palette["grey"] = sample_fill(imgs[GREY_SAMPLE[0]], GREY_SAMPLE[1])
    names = list(palette)

    pairs = []
    for a, b in itertools.combinations(names, 2):
        row = {"a": a, "b": b}
        for cond in CONDITIONS:
            la = to_lab(simulate(palette[a], cond))
            lb = to_lab(simulate(palette[b], cond))
            row[cond] = round(ciede2000(la, lb), 1)
        sem = next((s for s in SEMANTIC_PAIRS if {s[0], s[1]} == {a, b}), None)
        row["used_for"] = sem[2] if sem else ""
        row["other_cue"] = sem[3] if sem else ""
        row["min"] = min(row[c] for c in CONDITIONS)
        row["flag"] = bool(sem) and row["min"] < THRESHOLD
        pairs.append(row)

    texts = []
    for page, label, box, size in TEXT_BOXES:
        fg, bg = sample_text(imgs[page], box)
        ratio = contrast(fg, bg)
        need = 3.0 if size == "large" else 4.5
        texts.append({"page": PAGES[page], "text": label, "fg": rgb_hex(fg), "bg": rgb_hex(bg),
                      "ratio": round(ratio, 2), "size": size, "required": need, "pass": ratio >= need})

    today = dt.date.today()
    run = f"{today.day} {today:%B %Y}"
    res = {"run": run, "threshold": THRESHOLD, "palette": {k: rgb_hex(v) for k, v in palette.items()},
           "pairs": pairs, "text": texts}
    (OUT / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_report(res)
    flagged = [p for p in pairs if p["flag"]]
    fails = [t for t in texts if not t["pass"]]
    print(f"pairs {len(pairs)}, semantic pairs flagged below {THRESHOLD}: {len(flagged)}; "
          f"text samples {len(texts)}, below WCAG: {len(fails)}")
    return res


def write_report(res: dict) -> None:
    sem = [p for p in res["pairs"] if p["used_for"]]
    other = [p for p in res["pairs"] if not p["used_for"]]
    head = "| Pair | Normal | Deuteranopia | Protanopia | Tritanopia | Greyscale | Below 10? |"
    sep = "|---|---|---|---|---|---|---|"

    def line(p):
        conds = [c for c in CONDITIONS if p[c] < THRESHOLD]
        return (f"| {p['a']} / {p['b']} | " + " | ".join(str(p[c]) for c in CONDITIONS)
                + f" | {', '.join(conds) if conds else 'no'} |")

    L = [
        "# Accessibility results: simulated checks by script",
        "",
        f"Run: {res['run']}, `scripts/check_colour_vision.py`, on the exported page images "
        "`outputs/figures/dashboard_p1_forecast.png`, `dashboard_p2_models.png` and `dashboard_p3_planning.png` "
        "(export of 24 November 2026). Simulated images: `outputs/accessibility/`.",
        "",
        "Method: colour-vision deficiency simulated with the matrices of Machado, Oliveira and Fernandes (2009) at "
        "severity 1.0 in linear RGB; greyscale as CIE relative luminance. Colour differences are CIEDE2000; a "
        f"pair used to tell two categories apart is flagged below {res['threshold']:.0f}. Text contrast is the "
        "WCAG 2.1 ratio of colours sampled from the rendered pages (anti-aliased text, so the sampled colour can "
        "be slightly lighter than the colour set in the report). These are simulations: they do not replace a "
        "check by people with colour-vision deficiencies, and they do not cover keyboard or high-contrast use "
        "(A5, A6, A8: no recorded result).",
        "",
        "## Colour pairs that tell categories apart",
        "",
        head, sep, *[line(p) for p in sem],
        "",
        "| Pair | Where it carries meaning | Other cue on the page |",
        "|---|---|---|",
        *[f"| {p['a']} / {p['b']} | {p['used_for']} | {p['other_cue']} |" for p in sem],
        "",
        "## Other palette pairs (card accents; each card also has a text title)",
        "",
        head, sep, *[line(p) for p in other],
        "",
        f"Grey sampled from the rendered bars: {res['palette']['grey']}.",
        "",
        "## Text contrast (WCAG 2.1)",
        "",
        "| Page | Text | Text colour | Background | Ratio | Size | Required | Result |",
        "|---|---|---|---|---|---|---|---|",
        *[f"| {t['page']} | {t['text']} | {t['fg']} | {t['bg']} | {t['ratio']}:1 | {t['size']} | {t['required']}:1 | "
          f"{'pass' if t['pass'] else 'FAIL'} |" for t in res["text"]],
        "",
        "## Inspection of the simulated pages (24 November 2026)",
        "",
        *[f"- {note}" for note in INSPECTION],
        "",
        "## Results by checklist item",
        "",
        "| Check | Method | Result |",
        "|---|---|---|",
        *[f"| {c} | {m} | {r} |" for c, m, r in CHECKLIST],
        "",
    ]
    REPORT.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
