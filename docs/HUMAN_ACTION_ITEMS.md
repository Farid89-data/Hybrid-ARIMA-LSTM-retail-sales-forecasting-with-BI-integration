# Items that require human action

Updated 23 November 2026. Ethics confirmation and the significance wording are done and are no longer listed. The assistant cannot complete the items below: each needs a decision, a person or Power BI Desktop.

## 1. Power BI (audit A06, A08, A31, A07)

The Power BI Modeling tools and screen-control tools were not available in the session, so the `.pbix` is unchanged. Apply by hand:

- [ ] Open `PowerBI/Dashboard.pbix` (back up the original first). Apply `docs/PBIX_STATUS.md`, steps B1 to B11, with the DAX exactly as written.
- [ ] Apply `dashboard/theme.json`. Set the model and origin slicers to single select on the Forecast and Planning pages. Set all text to at least 10 pt.
- [ ] Validate each measure with DAX queries (or on screen) against `dashboard/data_planning_fix/planning_totals.csv` and `dashboard/data/acceptance_values.json`. Fill in section C of `dashboard/MEASURE_CHECKLIST.md` and state for each value whether it came from a DAX query or from the PDF.
- [ ] Save the `.pbix`, export a new `PowerBI/Dashboard.pdf` with the same name, re-extract the page images (`outputs/figures/dash_built_*.png`), and update Chapter 4 (decision support) and Appendix F.
- [ ] Rename "Safety stock proxy", "Stock-out risk days" and "Overstock risk days" in Appendix E (TP-13), Appendix F and Chapter 3 once the new names are in the report.

## 2. User study and objective 5

- [ ] Supervisor decision: option (a) run the evaluation with at least three business users, SUS and interview, or option (b) a documented scope revision (`docs/evaluation/scope_change_draft.md`, section 3). Record the decision in `DECISIONS_LOG.md`.
- [ ] If option (a): recruit within the approved protocol and complete `docs/evaluation/user_study_template/` from real sessions only. No SUS value may be entered from an assumed or generated response.
- [ ] If option (b): obtain Arden's guidance on changing an assessed objective, then rewrite Chapter 1, the conclusion table and Chapter 4.
- [ ] Find the original SUS source (Brooke, 1996) and add its details to `sus_questionnaire.md` and the reference list.
- [ ] Compare Appendix G with the approved protocol and remove its alignment marker (`reports/review_queue.md`, AUTHOR-5).

## 3. Authorship clarification with Arden (audit A01, A02)

- [ ] Obtain written clarification from the module team on whether AI assistance for code, tests and report writing is permitted for this assessment (`Input/AU_Harvard_Complete_Guide.pdf`, section 3.7).
- [ ] Write an account of which parts were written with assistance and which independently. Keep the provenance record.
- [ ] Decide how the Appendix A declaration must read under the clarified rule, and explain why it is absent from the Word and PDF bodies (A02).

## 4. Release (audit A22 to A25)

- [ ] Follow `docs/RELEASE_PLAN.md`. Remaining `[PENDING: ...]` markers in the sources (Appendix A author items, Appendix G alignment, dashboard evidence, project plan) must be resolved or stated as open before the final build.
- [ ] Freeze the chapter sources (they are not under version control) and record hashes before building.

## 5. Reporting of the sensitivity results (audit A09, A10)

- [ ] State the interval calibration note (validation forecasts from a different predictor and seed) where coverage is discussed. Do not describe the intervals as having guaranteed coverage.
- [ ] The origin-level results rest on 14 (M5) and 7 (Rossmann) origins. State this where effect sizes are reported.
- [ ] The horizon-band analysis is exploratory (Appendix D, horizon bands). The saved test set was examined before it was run.

## 6. Cache and reproducibility limits (audit A16, A26)

- [ ] Decide whether to regenerate the 228 legacy cache files so that their manifests can be verified (`outputs/qa/legacy_cache_inventory.csv`). This retrains models and must be planned as a compute task.
- [ ] Schedule a clean reproduction run (audit A26) if the dissertation is to claim training-layer reproducibility.
