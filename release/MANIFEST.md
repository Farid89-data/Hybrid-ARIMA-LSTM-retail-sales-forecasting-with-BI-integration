# Release manifest

Status: **final build complete (24 November 2026).** Final hashes are in the last section.

## Phase 0: safety backup

| Item | Value |
|---|---|
| Backup archive | `6- Final Project/Backup/pre_release_2026-11-23.zip` (outside the project folder) |
| Contents | `Code/docbuild/chapters/`, `Code/docbuild/build/`, `Doc/` (18 files) |
| SHA-256 | `5fe1925f1a899f9aeccc2027309a65be22dcd1892063f6ed3c18e8161015a063` |
| Canonical source | `Code/docbuild/chapters/*.md` (appendices A to I in `90_appendices.md`) |
| Superseded | `Doc/superseded/Dissertation_Hybrid_ARIMA-LSTM.docx` and `.pdf` (moved, not deleted) |

## State on 23 November 2026 (final build not yet run)

| Item | Value |
|---|---|
| Automated tests | 105 collected, 105 passed (`outputs/tests/pytest_results.xml`) |
| Main body | 11,900 words (draft build, `docbuild/build/build_info.json`) |
| Raw data | `scripts/check_raw_data.py --verify`: all nine Kaggle files match `data/checksums.sha256` |
| verify_all | 19 PASS, 4 FAIL explained: P1a (figure timestamps, existed before), P3a and P5b (the delivered Word file is in `Doc/superseded/` until the final build), P6d (local commits not pushed; Farid pushes) |
| Release gate on the draft | Fails only on the 6 PENDING markers and "Project Proposal" (cover), which wait for Farid |
| Canonical PBIX | `PowerBI/Dashboard.pbix` SHA-256 `72274a875a15f96cd5d4090154db87eb584b9f8e415ed83a04ad48cb62703bbd` (not committed; 77 of 77 visuals have alt text) |
| Superseded PBIX | `archive/superseded_2026-11-13/Dashboard.pbix` SHA-256 `19b831c99797f12a453c4493fcbed2194b06ec5776b6b778735cc2194d6a5797` |
| Dashboard PDF | `Code/reports/PowerBI/Dashboard.pdf` SHA-256 `cc450859ad06e2c943e6275e73a83ab2b6a5bc3e83509ed7a2d59b555deded6d` |
| Defence deck | `Presentation/COM7014_Defence_Presentation.pptx` SHA-256 `eb2ac557f9365bfb9156a5f3bb8d48b85481e5a324334d494eef35b3a52fe02f`; PDF `998f05722df5d79b2105047eeb6f55a3b5a5e3c1b743ea16fd8d281653d74f02` |
| Final DOCX and PDF | Not built yet (waits for `release/DECISIONS_FOR_FARID.md`) |

## Final release (24 November 2026)

| Item | Value |
|---|---|
| Build | `python docbuild/build_docx.py --final` (Word field update and PDF export); 891 fields, 0 field errors |
| Release gate | `docbuild/release_checks.py`: **passed** (no PENDING, Error!, Reference source not found, PLACEHOLDER or Project Proposal; every REF/PAGEREF/hyperlink anchor has a bookmark; 39 of 39 drawings have alt text; appendix letters A-I identical in contents and body; Appendix E present) |
| Pages | 129; every page rendered to PNG and inspected (cover, contents with Appendix E, earlier error pages, header logo inside the page on all pages, last page) |
| Main body | 11,900 words (`docbuild/build/build_info.json`), shown on the title page |
| Automated tests | 105 passed (`outputs/tests/pytest_results.xml`) |
| Raw data | `scripts/check_raw_data.py`: all nine Kaggle files OK, hashes unchanged |
| Citation audit | `Doc/citation_audit_report.md`: overall PASS (53 entries, 220 citation links, 191 REF fields, 0 missing bookmarks) |
| References | `release/REFERENCE_CHECK.md`: 48 DOIs match Crossref (5 with the print-issue year), 4 web URLs resolve, 1 AI-tool entry (no URL); MANUAL CHECK: none |

| File | SHA-256 |
|---|---|
| `Doc/Dissertation_Hybrid_ARIMA-LSTM.docx` | `5c939b85445a3fc719933ac97f0495607cab734dae51522827a030508733ff99` |
| `Doc/Dissertation_Hybrid_ARIMA-LSTM.pdf` | `bcf4a1c97da7ceff2b365567bcd72debc34d5bc7aa4a954ba177e92ca8b247fa` |
| `Presentation/COM7014_Defence_Presentation.pptx` | `c3372e7c29d88aee4b7b151932f778bb0426e126598220ac3f7f91d6fd4d9ffe` |
| `Presentation/COM7014_Defence_Presentation.pdf` | `574c5a18ccb56b2f7d0e7edf31eee857194a79efa54f1d6f29d8192749eece48` |
| `PowerBI/Dashboard.pbix` (canonical, never committed) | `72274a875a15f96cd5d4090154db87eb584b9f8e415ed83a04ad48cb62703bbd` |
| `archive/superseded_2026-11-13/Dashboard.pbix` (superseded) | `19b831c99797f12a453c4493fcbed2194b06ec5776b6b778735cc2194d6a5797` |
| `Code/reports/PowerBI/Dashboard.pdf` | `cc450859ad06e2c943e6275e73a83ab2b6a5bc3e83509ed7a2d59b555deded6d` |
| `outputs/figures/dashboard_p1_forecast.png` | `98ac45a55d3a861155a427b3060afeb52cacf54c7823514d4ce9f881ac27f8b5` |
| `outputs/figures/dashboard_p2_models.png` | `550852b54b594060c9f29d1deb5f6d9ef5478503ba2586a1eebfc47a8367f1e1` |
| `outputs/figures/dashboard_p3_planning.png` | `3d49a3e41dd9a642b70c72543c8ec823941c7c3aa0047a155ab65e5b4d129741` |
| `release/chapters_final_2026-11-24.zip` (chapter sources, `build_info.json`, `identity.json`, `Refrence/references.json`; git-ignored) | `0a58983e17f9b55eecb8e34ad0a9ef64e2e934f4f7b1a4395b1ef8126a4ebcf0` |

Release sets (copies of the files above, same hashes):

- `release/private_submission/` (git-ignored): DOCX, PDF, PPTX, PBIX. The PBIX holds Kaggle-derived data and goes only through Arden's private submission channel.
- `release/public/`: dissertation PDF (git-ignored until marking is finished), defence PDF, dashboard PDF, three page images. No PBIX.
