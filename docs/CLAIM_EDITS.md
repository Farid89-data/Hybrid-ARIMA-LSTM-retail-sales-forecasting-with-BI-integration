# Claim edits (dissertation wording; text only, no authorship changes)

Updated 23 November 2026. This file replaces the 17 November version. Word and PDF builds were not edited. Appendix A (including line 12, "Supervisor approval of the proposal", and the AI-use statement) was not touched.

## 1. Ethics wording: restored

The student confirmed on 23 November 2026 that ethics approval was granted (Gate A answer "Approved, including participants") and takes responsibility for the statement. All 22 `[PENDING: ethics approval reference ...]` replacements made on 17 November were reversed. The pre-round wording is back, including "the study is approved but not yet conducted" in Chapter 4 and "study not yet conducted" in Chapter 5 and Appendix G. No reference number, date or protocol version was added.

- Tracked files (`DECISIONS_LOG.md`, `PROJECT_STATE.md`, `reports/author_items_and_powerbi.md`, `reports/doc_code_gap_analysis.md`): restored from git HEAD. The Gate A lines in `DECISIONS_LOG.md` and `PROJECT_STATE.md` are as they were.
- Chapter sources (`docbuild/chapters/02_fact_finding.md`, `04_evaluation.md`, `05_conclusion.md`, `90_appendices.md`; git-ignored, so not in git history): each replaced phrase reversed from the exact old/new log.
- Open-items lists: the ethics item was removed from `docs/HUMAN_ACTION_ITEMS.md`. In `reports/review_queue.md`, the question "which ethics approval reference and date applies?" was removed from Q-3 and the rest renumbered. `PROJECT_STATE.md` had no ethics item in its open issues. AUTHOR-5 (align Appendix G tasks and data handling with the protocol) stays, because it concerns the instruments, not the approval.

## 2. Significance wording: rewritten (markers removed)

| File | Before (with marker) | After |
|---|---|---|
| docbuild/chapters/00_abstract.md | Its mean absolute scaled error (MASE) was 11.0% below ARIMA (0.746 against 0.838), and significantly better than all seven alternatives in every seed. [PENDING: qualify ...] | Its mean absolute scaled error (MASE) was 11.0% below ARIMA (0.746 against 0.838). Over 28 days it was significantly more accurate than all seven alternatives in every seed, but its advantage over ARIMA was significant only for days 1 to 7. |
| docbuild/chapters/04_evaluation.md (results, RQ2) | On M5, the recursive hybrid was significantly more accurate than each of the seven other models, under both losses and in all five seeds (median adjusted p 0.0011 or less). [PENDING: qualify ...] | On M5, over the full 28-day horizon, the recursive hybrid was significantly more accurate than each of the seven other models, under both losses and in all five seeds (median adjusted p 0.0011 or less). By horizon band, its advantage over ARIMA was significant only for days 1 to 7. In the later bands at most one seed was significant, although the mean loss difference was not smaller; the differences vary more from day to day at longer horizons ({sec:apphorizon} in {app:D}, exploratory). |
| docbuild/chapters/04_evaluation.md (scope of the primary family) | ... are secondary, exploratory analyses ({sec:appsecondary} in {app:D}). | ... and the tests by horizon band are secondary, exploratory analyses ({sec:appsecondary}, {sec:apphorizon} in {app:D}). |
| docbuild/chapters/04_evaluation.md (RQ2 answer) | On M5, the hybrid's advantage was significant against all seven alternatives, under both losses and in all five seeds. [PENDING: qualify ...] | On M5, the hybrid's advantage was significant against all seven alternatives over the full horizon, under both losses and in all five seeds; against ARIMA, by horizon, it was significant only for days 1 to 7. |
| docbuild/chapters/05_conclusion.md (findings) | There hyb_z beat all seven alternatives significantly in every seed and under both losses. [PENDING: qualify ...] | Over 28 days, hyb_z beat all seven alternatives significantly in every seed and under both losses; by horizon, its advantage over ARIMA was significant only for days 1 to 7. |
| docbuild/chapters/05_conclusion.md (objectives table, row 4) | the M5 hybrid significantly better than all seven alternatives in all five seeds; | the M5 hybrid significantly better than all seven alternatives over the full horizon in all five seeds, and against ARIMA by horizon only for days 1 to 7; |

Rossmann wording is unchanged (not robust against ARIMA, the FFNN, the LSTM or the other hybrids). A new Appendix D subsection "Horizon bands (exploratory)" (`{#sec:apphorizon}`, table `tbl:m5horizon`) holds the detail: method, the HLN horizon used for each band, Holm over three bands, and the M5 results for ARIMA, FFNN and LSTM under both losses. It also says that no Rossmann band was significant in all five seeds. Source: `outputs/sensitivity/horizon_dm/`.

Evidence behind the wording (M5, hyb_z; Holm-adjusted p over the three bands; five seeds). Against ARIMA, days 1 to 7: significant in 5 of 5 seeds under both losses. Days 8 to 14: 0 of 5 under both losses. Days 15 to 28: 0 of 5 (squared), 1 of 5 (absolute). Mean loss differences are not smaller in the later bands (squared: -0.161, -0.303, -0.357). The day-to-day standard deviation of the squared-loss difference rises with horizon (0.51, 0.95, 1.06; seed 1).

## 3. Words removed to keep the main body at or below 11,900 words

Main body (Chapters 1 to 5, text only): 11,898 words before, 11,899 after. Abstract: 249 words (was 250). Text removed or shortened, besides the rewrites in section 2:

| File | Removed or shortened text |
|---|---|
| docbuild/chapters/04_evaluation.md | Ten series is a small sample, so this result concerns these ten stores and may not carry over to other retailers. -> (removed) |
| docbuild/chapters/04_evaluation.md | The residual diagnostics that test the hybrid premise are in {app:D} ({tbl:m5resid}, {tbl:rmresid}). -> (removed) |
| docbuild/chapters/05_conclusion.md | These statements rest on the primary family defined in {sec:development} (the primary hybrid against the seven other models, Holm over seven). -> (removed) |
| docbuild/chapters/05_conclusion.md | A service could take a retailer's sales history, run the benchmark, recommend the simplest model that performs well, and deliver the forecasts through a dashboard. -> (removed) |
| docbuild/chapters/05_conclusion.md | " (74.7% for the multi-step hybrid at horizon 22 on Rossmann)" removed (the figure stays in Chapter 4); "and it fell well below 95%" -> "and fell well below 95%" |
| docbuild/chapters/04_evaluation.md | "Two explanations fit these results, although neither was tested." -> "Two explanations fit these results; neither was tested." |
| docbuild/chapters/00_abstract.md | "M5 has only ten series." removed; "using five seeds, Holm-corrected Diebold-Mariano tests of the primary hybrid against the seven other models, and split conformal 95% intervals" -> "using five seeds, Holm-corrected Diebold-Mariano tests and split conformal 95% intervals"; "below 95% for all eight models on M5" -> "all models"; "several weeks ahead" -> "weeks ahead"; "it should be validated locally against simpler, cheaper models" -> "validate it locally against simpler models" |

The ten-series caveat stays in the RQ2 answer, the Chapter 5 findings and the limitations. The count was measured with the build's own word counter on a scratch copy; no file under `Doc/` was written.

## 4. Safety Stock Proxy and old planning names (listed, NOT renamed)

| File | Line | Section | Text (old name) |
|---|---|---|---|
| docbuild/chapters/03_development.md | 317 | Chapter 3, Dashboard Design | **safety stock proxy**, the gap between the upper bound... |
| docbuild/chapters/03_development.md | 318 | Chapter 3, Dashboard Design | **stock-out risk days** and **overstock risk days** |
| docbuild/chapters/90_appendices.md | 270 | Appendix E, TP-13 | Safety stock proxy equals upper bound minus forecast; stock-out and overstock risk days |
| docbuild/chapters/90_appendices.md | 297 | Appendix F, Built dashboard (wireframe alt text) | cards for forecast sales, safety stock proxy, stock-out risk days and overstock risk days |
| docbuild/chapters/90_appendices.md | 319 | Appendix F, Built dashboard (screenshot alt text) | cards for ... safety stock proxy, stock-out risk days and overstock risk days |
| docbuild/chapters/90_appendices.md | 326 | Appendix F, Built dashboard | a table of stores by stock-out risk |
| docbuild/chapters/90_appendices.md | 372 | Appendix F, Measures (DAX) | Safety Stock Proxy = |
| docbuild/chapters/90_appendices.md | 375 | Appendix F, Measures (DAX) | Overstock Risk Days = |
| docbuild/chapters/90_appendices.md | 380 | Appendix F, Measures | complete set of measures (refers to old names) |
| docbuild/chapters/90_appendices.md | 415 | Appendix E/G-adjacent exercise (Appendix E, dashboard checks) | Read the safety stock proxy and explain... |

Generic uses of "safety stock" in the sense of inventory policy (not the proxy) were not listed: `01_framing.md:19`, `02_fact_finding.md:96`, `03_development.md:312`. Line 380 was matched by the search; check its full text when renaming.


## 5. Approval claims not edited

Appendix A line 12 ("Supervisor approval of the proposal") is correct (the proposal was approved) and is unchanged. Other "approved" wording (proposal, Gate A format and route decisions) is unchanged.

## 6. Dashboard text updated for the 23 November 2026 export

Chapters 3 and 4 and Appendices E and F now describe the new dashboard. Chapter and appendix sources are git-ignored, so they are not in git history. Main body: 11,899 words (limit 11,900); abstract 249.

| Where | Change |
|---|---|
| Chapter 3, Dashboard Design | "safety stock proxy" is now "forecast buffer above point forecast", described as a planning aid and not an optimised inventory policy. "stock-out risk days" and "overstock risk days" are now "days above the upper 95% bound" and "days below the lower 95% bound" |
| Chapter 4, Decision support (RQ4) | New description: the forecast and planning pages show one 28-day origin; the model page covers all origins and names the recursive hybrid best (MASE 0.746); DAX queries of the live model matched the acceptance values for all 16 dataset and model rows. Accessibility sentence: Okabe-Ito colour measures, single-select model and origin slicers (forecast and planning pages), planning measures blank unless one model and one dataset are selected, and the static-PDF limitation. The old sentence "the colour-vision and greyscale checks passed" was removed (those checks were recorded for the earlier palette) |
| Appendix E | The paragraph on screenshot checks now also records the 23 November 2026 DAX query of the live model. Row TP-13 is rewritten with the new names, the DAX result (M5 Hybrid-Z: 15,346,343.45; 159.6; 64.8) and the note that the earlier all-models screenshot values mixed models |
| Appendix F, Built dashboard | Rewritten: new figure files (`dashboard_p1_forecast.png`, `dashboard_p2_models.png`, `dashboard_p3_planning.png`), captions with the selection, a description of each page using only the PDF values and the DAX validation values, the one-origin statement, the limitation sentence, updated list of differences, and the corrected export counts (219,520 forecast rows, 840 metric rows, all seeds, planning table of 16 rows; the old text said seed 1, 62,720 and 240) |
| Appendix F, Design decisions | Palette bullet: colour measures use Okabe-Ito (#0072B2, #009E73, #D55E00, #E69F00, #CC79A7); the report theme still carries the earlier series colours (#1F4E79, #548235, #C55A11, #7030A0) and the earlier colour-vision and greyscale checks have no new record. "Single-dataset guard" became "Guard measures", and a "Slicers" bullet was added |
| Appendix F, Measures | The DAX listing is replaced by the guarded definitions (Model Scope OK, Planning Scope OK, Seeds, forecast, upper bound, forecast buffer, days above and below, MASE store average, coverage) |

Words removed from the main body to make room (besides the dashboard text):

| File | Removed |
|---|---|
| 04_evaluation.md | " Large differences, such as ARIMA against the FFNN, are robust to this; small ones are not." |
| 05_conclusion.md | " The code, tests and star-schema export form an artefact that can be re-run on the public data." |
| 05_conclusion.md | " It runs on ordinary laptop hardware without a graphics processor." ("Three features" became "Two features" to match) |

Not changed: the wireframe of the planning page (`dash_wireframe_planning.png`) and its alt text still show the old names; it is a design drawing. Appendix F's font-size bullet and checklist A7 are unchanged because the text-size change is not recorded.
