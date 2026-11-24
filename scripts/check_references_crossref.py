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
import urllib.error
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


import datetime as _dt
RUN_DATE = f"{_dt.date.today().day} {_dt.date.today():%B %Y}"


def check_url(url: str) -> tuple[int | str, str]:
    """HTTP status and HTML title of a web reference (no DOI)."""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read(400_000).decode("utf-8", "replace")
            m = re.search(r"<title>([^<]*)", html)
            return r.status, (m.group(1).strip() if m else "")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception as exc:  # noqa: BLE001
        return type(exc).__name__, ""


def main() -> None:
    refs = json.loads(REFS.read_text(encoding="utf-8"))
    rows = []
    for ref in refs:
        key, doi = ref.get("id"), (ref.get("DOI") or "").strip()
        if not doi:
            url = (ref.get("URL") or "").strip()
            if not url:
                rows.append({"key": key, "doi": "", "resolves": "n/a", "match": "n/a",
                             "action": "No DOI and no URL (software or AI tool, guide 5.8.3/5.8.4): nothing to resolve"})
                continue
            status, title = check_url(url)
            time.sleep(0.4)
            ok_url = status == 200 and bool(title)
            rows.append({"key": key, "doi": "", "resolves": "Y" if ok_url else "N", "match": "n/a",
                         "action": (f"No DOI; URL returned HTTP 200 with page title '{title}' (run {RUN_DATE}); access date in the reference: {ref.get('accessed_text', 'none')}"
                                    if ok_url else f"MANUAL CHECK: URL returned HTTP {status}"), "url": url})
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
        print_year = None
        if y_local and y_cr and int(y_local) != y_cr:
            pp = ((cr.get("published-print") or cr.get("journal-issue", {}).get("published-print") or {}).get("date-parts") or [[None]])[0][0]
            if pp and int(pp) == int(y_local):
                print_year = (int(pp), y_cr)  # local year is the print-issue year (guide's year of the issue)
            else:
                diffs.append(f"year: local {y_local} / Crossref {y_cr}")
        a_local = norm(((ref.get("author") or [{}])[0]).get("family", ""))
        a_cr = norm(((cr.get("author") or [{}])[0]).get("family", ""))
        if a_local and a_cr and a_local != a_cr:
            diffs.append(f"first author: local '{a_local}' / Crossref '{a_cr}'")
        c_local = norm(ref.get("container-title", ""))
        c_cr = norm((cr.get("container-title") or [""])[0])
        if c_local and c_cr and c_local != c_cr and c_cr not in c_local and c_local not in c_cr:
            diffs.append(f"container: local '{ref.get('container-title', '')[:50]}' / Crossref '{(cr.get('container-title') or [''])[0][:50]}'")
        action = ("Review: " + "; ".join(diffs)) if diffs else "None needed"
        if print_year and not diffs:
            action = f"None: {print_year[0]} is the Crossref print-issue year; the online-first date is {print_year[1]}"
        rows.append({"key": key, "doi": doi, "resolves": "Y", "match": "N" if diffs else ("Y (print year)" if print_year else "Y"),
                     "action": action, "crossref_year": y_cr})
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = sum(str(r["match"]).startswith("Y") for r in rows)
    n_print = sum(r["match"] == "Y (print year)" for r in rows)
    manual = [r["key"] for r in rows if r["action"].startswith("MANUAL CHECK") or r["match"] == "N"]
    lines = ["# Reference check against Crossref (audit M-07)", "",
             f"Run: {RUN_DATE}, {len(rows)} entries in `Refrence/references.json`; {ok} DOIs resolve with matching metadata ({n_print} of them with the print-issue year, which needs no change); "
             f"web references without a DOI were checked by URL; MANUAL CHECK: {', '.join(manual) or 'none'}. No bibliographic data were changed; only the access dates of the four web references were set to the date their URLs were first checked (23 November 2026).", "",
             "| Key | DOI resolves (Y/N) | Metadata match (Y/N) | Action taken |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['key']} | {r['resolves']} | {r['match']} | {r['action'].replace('|', '/')} |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} entries; {ok} match; written {OUT_MD}")


if __name__ == "__main__":
    main()
