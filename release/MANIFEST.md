# Release manifest

Status: in progress (phase 0 complete, 23 November 2026). Final hashes are added in phase 9.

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
