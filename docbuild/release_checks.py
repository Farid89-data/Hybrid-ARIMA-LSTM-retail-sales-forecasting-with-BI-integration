"""Release gate for the final build (audit C-04, H-01, H-06).

Fails (exit code 1) if the chapter sources, the DOCX or the PDF contain any of the banned strings,
if a REF/PAGEREF field or internal hyperlink points to a missing bookmark, if a drawing has no
alternative text, or if the appendix letters in the table of contents differ from those in the body.

Usage (from ``Code``)::

    python docbuild/release_checks.py <docx> [<pdf>]
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
CHAPTERS = CODE_DIR / "docbuild" / "chapters"
BANNED = ("[[PENDING", "Error!", "Reference source not found", "PENDING", "PLACEHOLDER", "Project Proposal")


def source_problems() -> list[str]:
    out = []
    for f in sorted(CHAPTERS.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        if "[[PENDING" in text:
            out.append(f"{f.name}: {text.count('[[PENDING')} [[PENDING marker(s) remain")
    return out


def docx_problems(path: Path) -> list[str]:
    out = []
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    text = re.sub(r"<[^>]+>", "", xml)
    for s in BANNED:
        if s in text:
            out.append(f"DOCX contains {s!r} ({text.count(s)}x)")
    marks = set(re.findall(r'<w:bookmarkStart [^>]*w:name="([^"]+)"', xml))
    refs = set(re.findall(r"(?:REF|PAGEREF)\s+([A-Za-z_]\w*)", xml)) | set(re.findall(r'w:anchor="([^"]+)"', xml))
    missing = sorted(r for r in refs if r not in marks)
    if missing:
        out.append(f"DOCX: {len(missing)} reference target(s) without a bookmark: {missing[:10]}")
    bare = [d for d in re.findall(r"<wp:docPr ([^>]*)>", xml) if not re.search(r'descr="[^"]+"', d)]
    if bare:
        out.append(f"DOCX: {len(bare)} drawing(s) without alternative text")
    return out


def pdf_problems(path: Path) -> list[str]:
    import pymupdf  # noqa: PLC0415

    out = []
    doc = pymupdf.open(path)
    pages = [p.get_text() for p in doc]
    for s in BANNED:
        hits = [i + 1 for i, t in enumerate(pages) if s in t]
        if hits:
            out.append(f"PDF contains {s!r} on pages {hits[:15]}")
    full = "\n".join(pages)
    toc_letters = re.findall(r"Appendix ([A-I]):", "\n".join(pages[:12]))
    body_letters = re.findall(r"^\s*Appendix ([A-I]):", "\n".join(pages[12:]), re.M)
    if toc_letters and sorted(set(toc_letters)) != sorted(set(body_letters)):
        out.append(f"PDF appendix letters differ: contents {sorted(set(toc_letters))}, body {sorted(set(body_letters))}")
    if "Appendix E" not in full:
        out.append("PDF has no Appendix E")
    return out


def main(argv: list[str]) -> int:
    problems = source_problems()
    if len(argv) > 1:
        problems += docx_problems(Path(argv[1]))
    if len(argv) > 2:
        problems += pdf_problems(Path(argv[2]))
    for p in problems:
        print("RELEASE CHECK FAILED:", p)
    if not problems:
        print("Release checks passed.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
