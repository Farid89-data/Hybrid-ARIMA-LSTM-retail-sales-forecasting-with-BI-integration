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

## Final release (24 November 2026, rebuilt after the dashboard update of 24 November 2026)

| Item | Value |
|---|---|
| Appendix A | A13, A14, A16, A17 and the whole of Table A.1 as built on 24 Nov 2026: Approved by Farid Negahbani, 24 Nov 2026 |
| Build | `python docbuild/build_docx.py --final` (Word field update and PDF export); 891 fields, 0 field errors |
| Release gate | `docbuild/release_checks.py`: **passed** (no PENDING, Error!, Reference source not found, PLACEHOLDER or Project Proposal; every REF/PAGEREF/hyperlink anchor has a bookmark; 39 of 39 drawings have alt text; appendix letters A-I identical in contents and body; Appendix E present) |
| Pages | 130; every page rendered to PNG and inspected (cover, contents, Appendix A on pp. 77-78, Appendices E and F, header logo inside the page on all pages, last page) |
| Main body | 11,899 words (`docbuild/build/build_info.json`), shown on the title page |
| Accessibility | Simulated check by script, 24 Nov 2026 (`scripts/check_colour_vision.py`, `docs/evaluation/accessibility_results.md`): A1 meets WCAG; A2 and A3 partly met (one chart depends partly on colour). Static check of the report file by script (`scripts/check_pbix_static.py`): A4 met (77 of 77), A7 partly met (no setting below 10 pt). A5, A6, A8 no recorded result |
| Automated tests | 105 passed (`outputs/tests/pytest_results.xml`) |
| Raw data | `scripts/check_raw_data.py`: all nine Kaggle files OK, hashes unchanged |
| Citation audit | `Doc/citation_audit_report.md`: overall PASS |
| References | `release/REFERENCE_CHECK.md`: 48 DOIs match Crossref (5 with the print-issue year), 4 web URLs resolve, 1 AI-tool entry (no URL); MANUAL CHECK: none |

| File | SHA-256 |
|---|---|
| `Doc/Dissertation_Hybrid_ARIMA-LSTM.docx` | `ac20794d68bee32c3096bca68c2a80b3e4b8a6a2a0e9a2eb9818d80eab975a30` |
| `Doc/Dissertation_Hybrid_ARIMA-LSTM.pdf` | `4e461998ae68d0dc154f7d82a7082d75df0031bc80a105d1687ffc7422febb81` |
| `Presentation/COM7014_Defence_Presentation.pptx` | `cdb52c4bf0517ee56197f7eb041d745645abf95035d5d42a91f3b359f8c30d58` |
| `Presentation/COM7014_Defence_Presentation.pdf` | `2f70ea7d31e6b0a4b02e3b7c2dbefa066a7bf4c88faba1aa693847c9669477df` |
| `PowerBI/Dashboard.pbix` (canonical, never committed) | `eb3adbdf99ad2ab3fd291933f9a87d54231cbc2ee8d14544a0cae3e42bfbd4ae` |
| `PowerBI/Dashboard_backup_2026-11-24.pbix` (backup before the dashboard update, never committed) | `72274a875a15f96cd5d4090154db87eb584b9f8e415ed83a04ad48cb62703bbd` |
| `archive/superseded_2026-11-13/Dashboard.pbix` (superseded) | `19b831c99797f12a453c4493fcbed2194b06ec5776b6b778735cc2194d6a5797` |
| `Code/reports/PowerBI/Dashboard.pdf` | `7ad5b85320aa5868960d7f7a3756ea26c41c6efe1dc0df028c34c32998594c86` |
| `outputs/figures/dashboard_p1_forecast.png` | `3b58a2f3cbf795478dde12bef6ef25ef796ceb1708c7559f44137d2a668cb7a1` |
| `outputs/figures/dashboard_p2_models.png` | `a209cc3932f4e880dbe7ad44e3fd83bb57a5fb78a2d20519b410dd8ed0c3049b` |
| `outputs/figures/dashboard_p3_planning.png` | `29e0796ea8d60e24c1f4b560d9f1a15ae62f199682be0dce2c494cebe8d4de55` |
| `release/chapters_final_2026-11-24.zip` (chapter sources, `build_info.json`, `identity.json`, `Refrence/references.json`; git-ignored) | `47c92837eda3029ebd7993c6e604f283cbbc8e0a5d3ba9e3640b5477cc9e2a47` |

Release sets (copies of the files above, same hashes):

- `release/private_submission/` (git-ignored): DOCX, PDF, PPTX, PBIX. The PBIX holds Kaggle-derived data and goes only through Arden's private submission channel.
- `release/public/`: dissertation PDF (git-ignored until marking is finished), defence PDF, dashboard PDF, three page images. No PBIX.
