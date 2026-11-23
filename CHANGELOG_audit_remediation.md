# Changelog: audit remediation (POST-AUDIT)

POST-AUDIT EXPLORATORY where the analysis is new. Date: 16 to 17 November 2026. Audit reports read: `Audit_Report/06_Priority_Action_Plan.md`, `07_Issue_Tracker.md` (A04, A06 to A11, A14, A16, A31, A34), `09_Recommended_Experiments.md`, and `DECISIONS_LOG.md`.

**Not committed or pushed to git.** Nothing in `Audit_Report/` or `Doc/` was modified. No model was retrained, the frozen test-set selection is unchanged, and no existing result table was overwritten. The check is in section 6.

Human actions still required are in `docs/HUMAN_ACTION_ITEMS.md`.

## 1. Summary of results

| Task | Result | Status |
|---|---|---|
| 1 Usability scope | Ethics and protocol status recorded with reference **[TO BE SUPPLIED]**; scope-change draft for supervisor decision; user-study templates with empty data fields | Done as documents. Objective 5 remains not completed |
| 2 Planning totals (A06, A08, A31) | Combined cross-model total removed; per-model planning totals exported; DAX definitions rewritten. The `.pbix` still needs manual DAX edits | Code and export done; `.pbix` pending (human) |
| 3 Statistical claims (A10, A11, A09) | Origin-level paired MASE with origin bootstrap; horizon-stratified DM; interval coverage with calibration note | Done; results are exploratory and narrow the headline claim (section 3) |
| 4 Hygiene (A14, A16, A34, A26) | Manifest-based cache validity with mutation tests; full test suite run with log and JUnit XML; QA outputs | Done. Legacy caches are reused unverified (section 4) |

Test counts (`outputs/tests/pytest_full_suite.log`, `outputs/tests/junit_full_suite.xml`): **105 passed, 0 failed, 0 skipped**. Before this work the suite had 71 tests. New: 8 in `tests/test_export_powerbi.py`, 16 in `tests/test_sensitivity_origin.py`, 10 in `tests/test_cache_manifest.py`.

## 2. Changed and created files

### Modified

| File | Change | Reason |
|---|---|---|
| `src/export_powerbi.py` | Added `planning_totals()` (one row per dataset and model, divided by that model's seed count), `assert_no_combined_total()`, `planning_totals.csv` in the export, and `out_dir` on `export()` (default unchanged) | A06 |
| `scripts/export_dashboard.py` | Added `--out` to write to a new folder. Without it the script behaves as before | Re-run without overwriting |
| `tests/test_export_powerbi.py` | 8 new tests (section 4) | A06 acceptance |
| `dashboard/dax_measures.md` | Rewritten: planning measures need one model and one dataset; `Seeds` counts seeds for one model; renamed interval-exceedance and buffer measures; "Recorded sales" label | A06, A08, A31 |
| `dashboard/MEASURE_CHECKLIST.md` | Rewritten: section A (old reconciliation kept), section B (manual `.pbix` steps), section C (re-test table), section D (old values explained) | A06 |
| `src/experiment.py` | `prepare()` and `run_statistical()` check a manifest sidecar before reusing a cache file; write the sidecar when they create one | A16 |
| `scripts/run_neural.py` | `final()` checks and writes a manifest sidecar per seed; `tune()` records the manifest on the Optuna study and refuses to resume a study created under a different manifest | A16 |
| `.gitignore` | Added `dashboard/data_planning_fix/` (contains Kaggle-derived sales data) | Privacy of raw-derived data |

### Created

| File | Purpose |
|---|---|
| `dashboard/CHANGELOG_planning_fix.md` | Before and after values for the planning fix (required by 2e) |
| `dashboard/superseded_pre_audit/` | Copies of the pre-audit `dax_measures.md`, `MEASURE_CHECKLIST.md` and `acceptance_values.json` |
| `dashboard/data_planning_fix/` | Re-run export: the six existing tables (byte-identical to `dashboard/data/`) and `planning_totals.csv` |
| `src/sensitivity_origin.py` | Origin-level paired MASE, origin bootstrap, sign counts, horizon-stratified DM, interval coverage |
| `tests/test_sensitivity_origin.py` | 16 tests on a synthetic fixture |
| `outputs/sensitivity/` | Results: `origin_paired/`, `horizon_dm/`, `coverage/`, and `SUMMARY_POST_AUDIT.md`. Each file has the POST-AUDIT EXPLORATORY header |
| `src/cache_manifest.py` | Manifest hash (data checksums, dataset config and protocol constants, stage parameters, stage source hash), sidecar read and write, cache status |
| `tests/test_cache_manifest.py` | 10 tests, including mutation tests: changing one config value, one checksum or one parameter changes the hash; a changed config makes the cache a miss; an end-to-end `prepare()` reloads only when its manifest changes |
| `docs/evaluation/ethics_and_protocol_status.md` | Evidence on ethics and protocol; reference **[TO BE SUPPLIED]**; no approval claimed |
| `docs/evaluation/scope_change_draft.md` | DRAFT scope note: objective 5 not completed; options (a) run the study or (b) documented scope revision; supervisor decision block left blank |
| `docs/evaluation/user_study_template/` | `README.md`, `task_script.md`, `sus_questionnaire.md` (standard ten items and scoring rule), `consent_placeholder.md` (not a consent form), `scoring_sheet.csv` (participant codes only, all data fields empty) |
| `scripts/qa_audit_remediation.py` | QA checks; writes only to `outputs/qa/` |
| `outputs/qa/` | `qa_audit_remediation.json`, `existing_outputs_sha256.csv` (112 existing files hashed), `legacy_cache_inventory.csv` (228 legacy cache files) |
| `outputs/tests/` | `pytest_full_suite.log`, `junit_full_suite.xml` |
| `CHANGELOG_audit_remediation.md` | This file |
| `docs/HUMAN_ACTION_ITEMS.md` | Items that need a person |

## 3. Before and after numbers

### 3.1 Planning totals (Task 2; M5; `dashboard/CHANGELOG_planning_fix.md` has the full table)

| Measure | Before (old formula, all eight models, divided by 6) | After (one model, its own seed count) |
|---|---|---|
| Forecast sales (scored) | 70,733,425.87 (screenshot 70,733,426) | Per model, e.g. hyb_z 15,346,343.45; ARIMA 15,329,327.56 |
| Days above upper 95% bound | 1,044.67 (screenshot 1,044.7) | Per model, e.g. hyb_z 159.6; LSTM 358.8 |
| Days below lower 95% bound | 261.67 (screenshot 261.7) | Per model, e.g. hyb_z 64.8; LSTM 20.6 |
| Combined total across models | Shown | **Removed** (blank in the DAX, absent from the export) |

The old value was reproduced exactly from `dashboard/data/fact_forecast.csv`. The divisor was the number of seed labels (6), not any model's seed count, and the numerator summed all eight models.

### 3.2 Origin-level paired MASE (Task 3a; primary hybrid minus comparator; negative favours the hybrid)

| Dataset (primary) | Comparator | Origins | Mean diff | Origin bootstrap 95% CI | Primary better / worse | Sign test p |
|---|---|---|---|---|---|---|
| M5 (hyb_z) | ARIMA | 14 | -0.0924 | [-0.1274, -0.0602] | 14 / 0 | 0.0001 |
| M5 (hyb_z) | FFNN | 14 | -0.1178 | [-0.1478, -0.0844] | 13 / 1 | 0.0018 |
| M5 (hyb_z) | LSTM | 14 | -0.3355 | [-0.4369, -0.2376] | 14 / 0 | 0.0001 |
| Rossmann (hyb_ms) | ARIMA | 7 | -0.0394 | [-0.0675, -0.0099] | 5 / 2 | 0.4531 |
| Rossmann (hyb_ms) | FFNN | 7 | -0.0066 | [-0.0293, 0.0151] | 4 / 3 | 1.0000 |
| Rossmann (hyb_ms) | LSTM | 7 | -0.0427 | [-0.0666, -0.0227] | 7 / 0 | 0.0156 |

The primary hybrid is the one the existing evaluation selected on validation MASE (`outputs/metrics/evaluation_summary.json`). Fourteen M5 origins and seven Rossmann origins are few, so the bootstrap intervals are coarse.

### 3.3 Horizon-stratified DM (Task 3b; squared loss; five hybrid seeds; Holm across three buckets)

Seeds with Holm-adjusted p < 0.05 (of 5):

| Dataset | Comparator | h1-7 | h8-14 | h15-28 |
|---|---|---|---|---|
| M5 | ARIMA | **5** | 0 | 0 |
| M5 | FFNN | **5** | **5** | **5** |
| M5 | LSTM | **5** | **5** | **5** |
| Rossmann | ARIMA | 0 | 0 | 1 |
| Rossmann | FFNN | 0 | 0 | 0 |
| Rossmann | LSTM | 2 | 3 | 1 |

**Interpretation for the dissertation (not written into the prose):** on M5, the hybrid's advantage over ARIMA at the short horizons (days 1 to 7) is clear. It is not significant at days 8 to 28 under this procedure, so the abstract's "significantly better than all seven alternatives in every seed" rests on the pooled h = 28 test. The horizon-stratified test is a descriptive check with a subsequence of days and is exploratory. On Rossmann, the hybrid's significance against ARIMA and FFNN is weak. These results do not overturn the original analysis but narrow its claims.

### 3.4 Interval coverage (Task 3c; nominal 0.95; calibration note applies)

| Model (M5) | All horizons | h1-7 | h8-14 | h15-28 |
|---|---|---|---|---|
| hyb_z | 0.9426 | 0.9633 | 0.9310 | 0.9381 |
| hyb_d | 0.9358 | 0.9778 | 0.9365 | 0.9144 |
| ARIMA | 0.9358 | 0.9663 | 0.9184 | 0.9292 |
| LSTM | 0.9030 | 0.9480 | 0.8845 | 0.8896 |

Rossmann hyb_ms: 0.9400 overall (h1-7 0.9758, h8-14 0.9788, h15-28 0.9011). Full tables in `outputs/sensitivity/coverage/`.

**Calibration note (A09):** the saved intervals use quantiles from validation forecasts of each model. For the network models those forecasts come from the tuning run (seed 1 only), and the intervals are applied to five refitted seeds. The calibration predictor and seed therefore differ from the evaluated ones. Coverage is reported as observed and carries no finite-sample guarantee. Not changed in the pipeline.

## 4. Cache manifests (Task 4a) and their limits

**Design.** Each cache file gets a sidecar `<file>.manifest.json` holding the manifest hash and the manifest. The manifest has: raw data checksums for the dataset (from `data/checksums.sha256`), the dataset config and protocol constants, stage parameters, and the SHA-256 of the source modules that compute the stage. An unrelated edit (for example the dashboard export) does not change the key.

**Why sidecars, not renamed cache files.** Renaming the existing caches would have forced the statistical and neural stages to recompute, which means retraining. The task forbids retraining, so existing files keep their names.

**Status values.** `hit` (sidecar matches, reused); `miss` (sidecar differs or file absent, recomputed); `legacy` (no sidecar, reused with a logged warning).

**Limits, stated plainly.**
- The 228 legacy cache files listed in `outputs/qa/legacy_cache_inventory.csv` were made before this change. They are reused **unverified**. A later change to their data or config will not be detected for them until they are regenerated.
- Optuna studies: a study created after this change records its manifest, and a different manifest stops a resume with an error. Studies created before the change are resumed with a warning.
- The stage source hash covers the listed modules only. A change elsewhere in the source does not invalidate caches.
- No clean reproduction was run (A26 remains open).

**Mutation tests.** Changing one dataset config value, one protocol constant, one data checksum or one parameter changes the manifest hash. A cache written under the old manifest is a miss under the new one. An end-to-end `prepare()` call on a synthetic panel reloads only when its manifest changes.

## 5. Not done, and why

- **Clean reproduction of the training layer (A26).** Needs compute time and a fresh environment. Not started.
- **Early-stopping and Rossmann eligibility sensitivity (A17, A18), convergence record (A15), D0/D1 ARIMA comparison (A14).** These need refits. Not started; the task did not ask for them.
- **Calibration rerun with a separate calibration block (A09 in full).** Needs new forecasts. Only the coverage note was done, as the task asked.
- **Dissertation prose.** Not changed. The points in `docs/HUMAN_ACTION_ITEMS.md` need the student's decision.
- **PBIX DAX.** Not applied. Manual steps in `dashboard/MEASURE_CHECKLIST.md` section B.

## 6. Constraints check

- `Audit_Report/` and `Doc/`: not modified (checked by the QA script's inventory; no write calls in any change).
- Existing result tables: `dashboard/data/`, `outputs/tables/`, `outputs/forecasts/`, `outputs/metrics/`, `outputs/model_comparisons/`, `outputs/data_check/`. All 112 files hashed in `outputs/qa/existing_outputs_sha256.csv`. None has a modification time on or after 16 November 2026. The newest is 13 November 2026.
- Git: no commit, no push. `git status` shows the changes for review.
- Participant data: none created. The user-study files contain labels and empty fields only.

## 7. Update, 23 November 2026

- **Ethics wording restored.** The student confirmed that ethics approval was granted (Gate A answer) and takes responsibility for the statement. The 17 November `[PENDING: ethics approval reference ...]` replacements were reversed. Tracked files were restored from git; chapter sources from the exact old/new log. No reference number, date or protocol version was added. `docs/evaluation/ethics_and_protocol_status.md` now records the confirmation. The ethics item was removed from `docs/HUMAN_ACTION_ITEMS.md` and from `reports/review_queue.md` (Q-3). Details: `docs/CLAIM_EDITS.md`.
- **Significance wording rewritten** in the abstract, Chapter 4 and Chapter 5 (markers removed). Full-horizon significance against all seven alternatives (M5, five seeds) and the horizon result (against ARIMA, significant only for days 1 to 7) are both stated. New Appendix D subsection with the band table. Main body 11,899 words (limit 11,900); abstract 249 words.
- **Power BI:** not applied. The Modeling tools and screen-control tools were not available. See `docs/PBIX_STATUS.md` (update section).
- `docs/HUMAN_ACTION_ITEMS.md` rewritten without the ethics and significance items and without any mention of attribution lines.
- The chapter sources under `docbuild/chapters/` are git-ignored, so those edits are not part of the commit.

## 8. Update, 23 November 2026 (dashboard export)

- New `PowerBI/Dashboard.pdf` (three pages, exported 23 November 2026) copied to `reports/PowerBI/Dashboard.pdf`. Page images rendered at 200 dpi (2767 x 1600 px each): `outputs/figures/dashboard_p1_forecast.png`, `dashboard_p2_models.png`, `dashboard_p3_planning.png`. They replace `dash_built_*.png`. The `.pbix` was only read to check its theme and was not copied or committed.
- Chapter 3, Chapter 4, Appendix E (TP-13) and Appendix F updated; details in `docs/CLAIM_EDITS.md`, section 6.
- `dashboard/MEASURE_CHECKLIST.md` section C records the DAX validation (all 16 dataset and model rows matched) and the PDF values, each labelled by source. `docs/PBIX_STATUS.md`: B1 to B11 marked done.
- `README.md` and `scripts/make_readme.py`: new image names, new planning wording, no claim about the colour checks. `scripts/verify_all.py`: new image names; the theme lookup now accepts the numbered theme resource name used by the new `.pbix`. `DECISIONS_LOG.md`: entry D-036.
- Report rebuilt to `docbuild/build/Dissertation_rebuild_2026-11-23.docx` (git-ignored; `Doc/` not touched). Main body 11,899 words. `verify_all`: the four failures that existed before (P1a, P3a, P3b, P5b) remain; they read the delivered Word file in `Doc/` and the old audit report.
