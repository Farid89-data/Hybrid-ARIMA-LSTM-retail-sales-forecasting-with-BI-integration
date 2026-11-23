# Decisions for Farid (release preparation, 23 November 2026)

**Answered by Farid on 23 November 2026 and applied in the final build of 24 November 2026** (see `release/MANIFEST.md`). Q1: A1-A12 and A15 inserted; A13, A14, A16 and A17 written from the records. Appendix A (A13, A14, A16, A17 and the whole of Table A.1, as built on 24 Nov 2026): Approved by Farid Negahbani, 24 Nov 2026. Q2: Claude Opus 5.5 and Claude Sonnet 5.5. Q3: section 3.7 sentence. Q4: ethics sentence in Appendix G (no date, signature or reference fields existed). Q5: accepted. Q6: no prescribed title in `Input\`; dissertation title used. Q7: Chapter 4. Q8: none restored. Q9: option (c). Q10: all four URLs resolved. Q11: no results yet. The text below is the question set as asked.

## Q1. Appendix A: AI-use declaration (C-01, C-02)

**Read this first.** Arden's referencing guide (`Input/AU_Harvard_Complete_Guide.pdf`, section 3.7, printed page 21) says: "Using AI to write any part of an assignment is not permitted and is considered unfair practice." The project records (current Appendix A, `DECISIONS_LOG.md`, `docs/CLAIM_EDITS.md`, the changelogs) show that the AI assistant wrote the code and tests, ran the experiments and drafted report text. An accurate declaration therefore discloses use that the guide does not permit. The declaration below does not reduce that use. Whether the work can be submitted in this form is a question for the module team (audit A01), not for wording.

Draft, sentence by sentence (approve, correct or delete each one):

| # | Draft sentence | Source in the records |
|---|---|---|
| A1 | I used generative AI extensively in this project, and its use went beyond checking and proofreading. | Current Appendix A ("used extensively"); CLAIM_EDITS |
| A2 | The tool was Claude Code, an AI coding assistant from Anthropic (Anthropic, 2026), running inside Visual Studio Code on my computer, within the project folders and under my instructions. | Current Appendix A |
| A3 | The project records name the Claude Opus 5.5 model. [See Q2 for the other models.] | Current Appendix A |
| A4 | It searched OpenAlex and Crossref, screened records, read full texts on publisher pages, wrote reading notes, and checked every reference against its Crossref record. | Appendix A table; `release/REFERENCE_CHECK.md` |
| A5 | It checked the integrity of the Kaggle files and prepared the series. | Appendix A table |
| A6 | It wrote the program code and the 105 automated tests, ran the experiments, and later corrected defects it found, such as a dashboard total that mixed models. | Appendix A table; `dashboard/CHANGELOG_planning_fix.md` |
| A7 | It checked program outputs against the result files, measured the gap to project targets (word count, test count, interval coverage), and ran sensitivity analyses after an internal audit. | CHANGELOG files; `outputs/sensitivity/` |
| A8 | It drafted the text, tables and figures of this report, rewrote passages on request, and checked grammar and spelling. | Appendix A table; CLAIM_EDITS |
| A9 | It wrote the DAX measure definitions and the export for the Power BI dashboard, and generated the defence slides by script. | `dashboard/dax_measures.md`; `Presentation/build/` |
| A10 | It proposed options with justifications at each decision point. | DECISIONS_LOG |
| A11 | I wrote the approved proposal, downloaded the datasets, and took every decision at the review points: data, literature route, format, ethics and scope. | Appendix A table; Gate A |
| A12 | I built the dashboard in Power BI Desktop, applied the corrected measures and validated them with DAX queries on 23 November 2026. | Your statement of 23 November 2026 |
| A13 | **[Your words needed]** How you reviewed the code (Appendix A PENDING marker, line 15). | Not in the records |
| A14 | **[Your words needed]** How you reviewed and edited the report text (PENDING, line 16). | Not in the records |
| A15 | Every reported number was produced by executed code and is checked by automated tests and verification scripts. | Appendix A table (safeguards) |
| A16 | **[Your words needed]** I have reviewed the report and the code and take responsibility for their content. (PENDING, line 20; only you can confirm this.) | Not in the records |
| A17 | **[Your words needed]** Any AI use in writing the proposal (PENDING, line 12). | Not in the records |

Reference-list entry, in the format of the guide (section 5.8.4: company, year, title [type], version, place, publisher):

> Anthropic, (2026). Claude Code [AI coding assistant]. Claude Opus 5.5. San Francisco: Anthropic.

The brief asks for research design, choice of methods, running and verifying experiments, and checking results and sources under your role. The records show the AI ran the experiments and checked the sources, and show you approving routes and taking decisions. I have not written those roles for you; add them in A13 to A16 only where they are true.

## Q2. Model names (C-01)

The project records name only Claude Opus 5.5. The correction sessions of 16 to 23 November 2026 ran on Claude Haiku 5.5, Claude Sonnet 5.5 and Claude Opus 5.5 (from this session's own record).

1. List all three models (recommended: it is complete and checkable).
2. List Opus 5.5 only, as in the current records.
3. Name the tool without models.

## Q3. Arden policy marker (PENDING, Appendix A line 3)

The marker asks for a check against Arden's current AI policy and any official declaration form.

1. You obtain the module team's written answer, and the sentence states its outcome (recommended; see Q1).
2. Replace it with: "This declaration follows section 3.7 of the Arden University Harvard Referencing guide (August 2025)." This does not resolve the conflict in Q1.
3. Another wording you supply.

## Q4. Ethics statement (Phase 2.3)

The current source has **no date or signature fields**; they were probably in the old hand-edited Word file, which is now in `Doc/superseded/`. Appendix G says: "Status: ethical approval granted; study not yet conducted."

1. Give me your exact sentence that ethics approval is recorded in Arden's system, and I will put it in Appendix G in place of the status line (recommended).
2. Keep the current status line unchanged.

## Q5. Appendix G marker (PENDING, line 453)

Proposed replacement: "The user study was designed under the approved protocol and was not conducted."

1. Accept (recommended, if it is exact).
2. Correct it (for example, if the tasks or the storage differ from the approved protocol).

## Q6. Cover page (C-03)

The final build will produce:

| Field | Value |
|---|---|
| Awarding Body | Arden University |
| Programme Name | Master of Science Data Science |
| Module Name | COM7014 - Advanced Computing Project ("(Project Proposal)" removed) |
| Assessment Title | A Hybrid ARIMA-LSTM Framework for Retail Sales Forecasting with Business Intelligence Integration |
| Student Number | 24154844 |
| Tutor Name | Mohammad Amin Mohammadibanadaki |
| Word Count | 11,900 (main body, Chapters 1 to 5, text only, from `build_info.json`) |

1. Use as shown (recommended, if the module page does not prescribe another assessment title).
2. Use the assessment title from the module page (please give it exactly, for example "Final Project Report").

## Q7. Limitations (M-01 to M-04)

The brief asks for a Chapter 5 limitations section. The dissertation has its limitations in Chapter 4 (section "Limitations"), and Chapter 5 has none. I updated the Chapter 4 section in place, without adding words: M-01 (no user study, Objective 5 partly met), M-03 ("Interval guarantees" renamed "Interval calibration"; "guarantee" replaced by empirical test-period coverage), M-04 (indicative estimates from a shared two-core processor, not controlled benchmarks). M-02 was already covered ("Scope of the data", "One test period per dataset").

1. Keep the limitations in Chapter 4 (recommended: no words added, no duplication).
2. Move them to a new Chapter 5 section (word-neutral move; the cross-references change).

## Q8. Word limit (11,900)

The main body is exactly 11,900. No addition is waiting, so no cut is needed now. If you want any of the three sentences removed on 23 November 2026 restored, an equal cut is needed:

| Removed sentence | Possible equal cut (the build's counter confirms the exact balance) |
|---|---|
| Ch 4: "Large differences, such as ARIMA against the FFNN, are robust to this; small ones are not." (about 16 words) | Ch 4 coverage: "The conformal method's value is that every model, including the networks, receives an interval built in the same way." (about 19 words) |
| Ch 5: "The code, tests and star-schema export form an artefact that can be re-run on the public data." (about 17 words) | Ch 5 further work: "Measured energy" bullet (about 16 words) |
| Ch 5: "It runs on ordinary laptop hardware without a graphics processor." (about 10 words; "Two features" would go back to "Three features") | Ch 4: "All final experiments took 25,649 seconds (7.1 hours), or about 0.11 kWh." (about 12 words) |

1. Restore none (recommended).
2. Restore some (name them and the cuts).

## Q9. Repository visibility (H-07)

The GitHub repository is **public** (the unauthenticated GitHub API returns it), and `docbuild/chapters/` is git-ignored, so the dissertation sources are not version-controlled.

1. Make the repository private until marking is finished, then commit the chapters (recommended).
2. Keep the chapters in a separate private repository.
3. Keep only a hashed archive (the backup zip and `release/MANIFEST.md`).

Note: `origin/main` contains commit 003c77c, which added a 10 MB `reports/PowerBI/Dashboard.pbix` with Kaggle-derived data. The local copy is archived in `archive/superseded_2026-11-13/`. Removing it from the public history needs a history rewrite, which this release does not do; making the repository private (option 1) limits the exposure.

## Q10. References without a DOI (M-07)

`kaggle2020m5`, `kaggle2015rossmann`, `negahbani2026` and `negahbani2026kaggle` have no DOI. Please confirm their URLs and access dates. All other 48 entries match Crossref; 5 use the print-issue year, which is correct.

## Q11. Accessibility checks (H-05)

Run `docs/evaluation/ACCESSIBILITY_TEST_SCRIPT.md` and return the table. Until then, the report and README say these checks have no recorded result.
