"""Check every DOI in ../Refrence/references.json against Crossref (audit M-07).

Writes release/REFERENCE_CHECK.md and release/reference_check.json. Read-only for the reference file.
Compares title (normalised), year, first author's family name and container title.

Usage (from ``Code``)::

    python scripts/check_references_crossref.py
"""

from __future__ import annotations

import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
REFS = CODE.parent / "Refrence" / "references.json"
OUT_MD = CODE / "release" / "REFERENCE_CHECK.md"
OUT_JSON = CODE / "release" / "reference_check.json"
HEADERS = {"User-Agent": "reference-check/1.0 (academic project; no contact supplied)"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def year_of(item: dict) -> int | None:
    for key in ("issued", "published-print", "published-online", "published"):
        parts = (item.get(key) or {}).get("date-parts") or [[None]]
        if parts and parts[0] and parts[0][0]:
            return int(parts[0][0])
    return None


def fetch(doi: str) -> dict | None:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))["message"]
    except Exception as exc:  # noqa: BLE001
        return {"_error": str(exc)}


def main() -> None:
    refs = json.loads(REFS.read_text(encoding="utf-8"))
    rows = []
    for ref in refs:
        key, doi = ref.get("id"), (ref.get("DOI") or "").strip()
        if not doi:
            rows.append({"key": key, "doi": "", "resolves": "n/a", "match": "n/a",
                         "action": "No DOI (web page or dataset): MANUAL CHECK of the URL and access date"})
            continue
        cr = fetch(doi)
        time.sleep(0.4)
        if not cr or "_error" in cr:
            rows.append({"key": key, "doi": doi, "resolves": "N", "match": "N",
                         "action": f"MANUAL CHECK: Crossref lookup failed ({(cr or {}).get('_error', 'no response')[:60]})"})
            continue
        diffs = []
        t_local, t_cr = norm(ref.get("title", "")), norm((cr.get("title") or [""])[0])
        if t_local != t_cr and not (t_local.startswith(t_cr) or t_cr.startswith(t_local)):
            diffs.append(f"title: local '{ref.get('title', '')[:60]}' / Crossref '{(cr.get('title') or [''])[0][:60]}'")
        y_local = ((ref.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        y_cr = year_of(cr)
        if y_local and y_cr and int(y_local) != y_cr:
            diffs.append(f"year: local {y_local} / Crossref {y_cr}")
        a_local = norm(((ref.get("author") or [{}])[0]).get("family", ""))
        a_cr = norm(((cr.get("author") or [{}])[0]).get("family", ""))
        if a_local and a_cr and a_local != a_cr:
            diffs.append(f"first author: local '{a_local}' / Crossref '{a_cr}'")
        c_local = norm(ref.get("container-title", ""))
        c_cr = norm((cr.get("container-title") or [""])[0])
        if c_local and c_cr and c_local != c_cr and c_cr not in c_local and c_local not in c_cr:
            diffs.append(f"container: local '{ref.get('container-title', '')[:50]}' / Crossref '{(cr.get('container-title') or [''])[0][:50]}'")
        rows.append({"key": key, "doi": doi, "resolves": "Y", "match": "N" if diffs else "Y",
                     "action": ("Review: " + "; ".join(diffs)) if diffs else "None needed", "crossref_year": y_cr})
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = sum(r["match"] == "Y" for r in rows)
    lines = ["# Reference check against Crossref (audit M-07)", "",
             f"Run: 23 November 2026, {len(rows)} entries in `Refrence/references.json`; {ok} DOIs resolve with matching metadata.", "",
             "| Key | DOI resolves (Y/N) | Metadata match (Y/N) | Action taken |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['key']} | {r['resolves']} | {r['match']} | {r['action'].replace('|', '/')} |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} entries; {ok} match; written {OUT_MD}")


if __name__ == "__main__":
    main()
