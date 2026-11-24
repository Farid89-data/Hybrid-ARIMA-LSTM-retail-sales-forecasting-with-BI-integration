# Project State

**Read this file first at the start of every session**, then `DECISIONS_LOG.md`, `EXPERIMENT_LOG.csv` and `..\Refrence\reference_ledger.csv`.

| Field | Value |
|---|---|
| Project | A Hybrid ARIMA-LSTM Framework for Retail Sales Forecasting with Business Intelligence Integration (COM7014) |
| Current phase | **Release built (24 November 2026): final Word/PDF in `Doc/`, release sets in `release/`; Appendix A approved by Farid Negahbani, 24 Nov 2026; `audit-fixes` pushed** |
| Last updated | 24 November 2026 |

## Identity

| Field | Value |
|---|---|
| Student name | Farid Negahbani |
| Student number | 24154844 |
| University | Arden University |
| Programme | Master of Science Data Science (M.Sc. Data Science) |
| Module | COM7014 - Advanced Computing Project |
| Tutor name | Mohammad Amin Mohammadibanadaki |
| Title | A Hybrid ARIMA-LSTM Framework for Retail Sales Forecasting with Business Intelligence Integration |

Single source of truth for the build: `docbuild/identity.json`.

## Gate A answers (9 Nov 2026)

Literature through scholarly APIs (OpenAlex, Crossref) with publisher verification; Kaggle files supplied by the student in `Dataset\` (no other downloads); handbook format with the template's look; ethics approved including participants (study not yet run); report to replace everything after the title page.

## Completed

| Area | Item | Output |
|---|---|---|
| Data | Integrity check of all nine Kaggle files; checksums | `outputs/data_check/`; `data/checksums.sha256` |
| Data | Prepared panels (M5: 10 stores; Rossmann: 20 sampled stores) and EDA | `outputs/interim/*_prepared.pkl`; `outputs/figures/eda_*` |
| Literature | 47 verified journal articles (2023-2026) and dataset pages; 53 reference entries checked (Crossref for DOIs, URL check for the four web references; none needs a manual check) | `..\Refrence\`; `release/REFERENCE_CHECK.md` |
| Experiments | Statistical and neural stages, both datasets, five seeds per network | `outputs/forecasts/`, `outputs/tables/`, `EXPERIMENT_LOG.csv` |
| Evaluation | Test metrics, DM tests, intervals, cost; post-audit sensitivity analyses (exploratory) | `outputs/tables/`, `outputs/sensitivity/` |
| Code | Package `src/`, scripts, 105 automated tests (all passed on 23 Nov 2026; count read from the JUnit file) | `src/`, `scripts/`, `tests/`, `outputs/tests/pytest_results.xml` |
| Report | Final build of 24 Nov 2026: 129 pages, main body 11,900 words, release gate passed (no PENDING, no Error!, all bookmarks, appendix letters A-I identical in contents and body) | `..\Doc\Dissertation_Hybrid_ARIMA-LSTM.docx` and `.pdf`; sources in `docbuild/chapters/` (git-ignored; hashed archive in `release/`) |
| Dashboard | Built in Power BI Desktop; guard measures; DAX validation of all 16 dataset and model rows (23 Nov 2026); PDF export and page images | `..\PowerBI\` (not committed), `reports/PowerBI/Dashboard.pdf`, `outputs/figures/dashboard_p*.png` |
| Defence deck | 30 slides (19 main, 11 backup), rebuilt 24 Nov 2026 | `..\Presentation\` |
| Repository | requirements (pinned), environment.yml, CI workflow, LICENSE (MIT), CITATION.cff, data README | repository root |

## Pending

| Item | Status |
|---|---|
| Accessibility checks A5, A6, A8 (keyboard, high contrast) | No recorded result; need a person in Power BI Desktop (`docs/evaluation/ACCESSIBILITY_TEST_SCRIPT.md`). A1-A3: simulated check by script, 24 Nov 2026 (`docs/evaluation/accessibility_results.md`) |
| User study | Approved, not conducted (needs real participants) |

## Open issues for the student

| # | Issue |
|---|---|
| 1 | AI use: the Harvard guide (section 3.7) does not permit AI to write any part of an assignment; the records show extensive AI assistance, which Appendix A declares. The declaration cites section 3.7 and claims no module-team ruling (Farid's decision, 23 November 2026) |
| 2 | Appendix A (A13, A14, A16, A17 and Table A.1): Approved by Farid Negahbani, 24 Nov 2026 |
| 3 | Word-count policy not supplied; the main body is kept at or under 11,900 words |
| 4 | Title page: done in the final build; no module-prescribed assessment title was found in `Input\`, so the dissertation title is used; word count 11,900 |
| 5 | Exception Register for pre-2023 sources not approved: no pre-2023 source is cited (SUS original source pending) |
| 6 | Accessibility: simulated check by script (24 Nov 2026) found one chart that depends partly on colour (MASE by days ahead: two pairs of models share a marker shape); no font below 10 points; keyboard and high-contrast checks not yet run |
| 7 | LICENSE and CITATION.cff use Farid Negahbani: confirmed (identity facts, 10 November 2026) |
| 8 | The repository is public; `docbuild/chapters/` stays git-ignored and the final sources are kept as a hashed archive (`release/chapters_final_2026-11-24.zip`, decision Q9 option c) |
