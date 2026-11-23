# Word and PDF release plan (PLAN ONLY, A22 to A25)

Status (24 November 2026): **built.** Steps 1 to 10 are done; step 11 (push) is Farid's.

| Step | State on 23 November 2026 |
|---|---|
| 1 Freeze inputs | Done: backup `Backup/pre_release_2026-11-23.zip` (SHA-256 in `release/MANIFEST.md`); old Word/PDF moved to `Doc/superseded/` |
| 2 Settle content | Done: Farid's decisions of 23 November 2026 applied (Appendix A, ethics, Appendix G, cover); 0 PENDING markers |
| 3 Appendix map | Done in the source: appendices A to I; the source build has 191 REF/PAGEREF fields, all resolve |
| 4 Statuses and counts | Done: 219,520 forecast rows, 840 metric rows, all seeds; 105 tests from the JUnit file |
| 5 Word count and title page | Done: main body 11,900 words on the title page; "(Project Proposal)" removed |
| 6 Source checks | Done: test count consistent; caption layout passes in the build; release gate `docbuild/release_checks.py` added |
| 7 to 9 Build, Word, PDF, verify | Done: `build_docx.py --final`, 129 pages, 891 fields, 0 field errors, release gate passed; every page rendered and inspected; appendix sub-headings now numbered B.1, D.3 and so on |
| 10 Index and supersede | Done: `Doc/superseded/`; `release/MANIFEST.md` with hashes |
| 11 Promote to `Doc/` and push | Final files are in `Doc/`; Farid reviews and pushes `audit-fixes` |

Original status line (17 November 2026): plan only, nothing built.

## 1. Defects to close

| ID | Severity | Defect (audit evidence) | Closed when |
|---|---|---|---|
| A22 | High | Title page still says "Project Proposal" and "1767". Build metadata gives 11,898 narrative words, which is not a count of the edited final document. The module's counting policy is not supplied. | Title page has the correct assessment type and date; a dated word-count record states the inclusions used; the final build replaces the placeholders |
| A23 | High | 18 of 190 Word REF fields point to missing `app_B`, `app_D` or `app_E` targets. The PDF has literal reference errors on 13 pages. Contents keeps the removed declaration and old letters. The body has datasets as A, tests as D, dashboard as F, and no E heading. Appendix sections continue numbering from Chapter 5 (5.7 and so on). | One appendix map in `90_appendices.md`; every REF resolves; contents and captions match; no "Error!" text in the built files |
| A24 | High | Chapter 1 scope and the abstract say the dashboard is not assembled; later text and the built dashboard say it is. Appendix F says seed 1, 62,720 forecast rows and 240 metric rows. Current tables hold all seeds: 219,520 forecast rows and 840 metric rows. The Word file was modified after the PDF and their contents differ. | One source defines every status and count. Word and PDF are rebuilt from it together. A manifest records the hashes |
| A25 | Medium | `Doc/citation_audit_report.md` says 124 pages and no missing REF bookmarks. The current PDF has 123 pages and errors. `PROJECT_STATE.md` still describes experiments as pending. | Old reports are marked superseded in a release index. New checks carry the exact file hashes and explicit fail criteria |

Related items from the human list must be settled first: A01 and A02 (authorship and declaration in Appendix A), objective 5 (scope decision), and the planning-measure names (Appendix E TP-13, Appendix F, Chapter 3).

## 2. Release source

**Single source: `docbuild/chapters/*.md` (eight files: `00_abstract.md`, `00b_abbreviations.md`, `01_framing.md`, `02_fact_finding.md`, `03_development.md`, `04_evaluation.md`, `05_conclusion.md`, `90_appendices.md`), built by `docbuild/build_docx.py`.**

Reasons:
- `build_docx.py` reads these files directly (`load_chapters`). The `.docx` and the PDF are derived outputs.
- `docbuild/chapters/` is **git-ignored** (`.gitignore`: "Dissertation text and built files: not part of the repository"). The source is therefore not version-controlled. A frozen copy with hashes is required (see step 1 below).
- The title page comes from the Arden template in `Input/` through `identity.json` (the student's identity facts). These also form part of the release manifest.

Do not edit the `.docx` or PDF by hand. Do not edit `Doc/` originals. Every change goes into the source and is rebuilt.

## 3. Build order

1. **Freeze the inputs.** Copy `docbuild/chapters/`, `docbuild/identity.json`, `docbuild/build_docx.py`, `docbuild/word_automation.py`, the Arden template in `Input/`, and `Refrence/references.json` into `docbuild/release_<date>/`. Record a SHA-256 manifest. (A24, A25)
2. **Settle content first.** Complete the human items: objective 5, authorship and declaration (A01, A02), planning names. Remove each `[PENDING: ...]` marker once resolved, or leave it and state it as open in the document. (A24)
3. **Fix the appendix map (A23).** Choose one scheme: letters A to G with unnumbered subheadings, or numbered subheads restarted per appendix. Add the missing E body heading or renumber to match the contents. Stop Chapter 5 numbering inside appendices. Update the Appendix A declaration after step 2.
4. **Reconcile statuses and counts (A24).** Replace "dashboard not assembled" with the true status. Use 219,520 forecast rows, 840 metric rows, and all five seeds, taken from `outputs/tables` and `dashboard/data_planning_fix/`. Check each count against the file it cites.
5. **Count words and set the title page (A22).** Write the count record: policy, inclusions, date. Only then run the final build (`build_docx.py --final`), which replaces "(Project Proposal)" and "1767". Confirm the title page shows the correct assessment type.
6. **Run the source checks** before any build: `check_captions.py`, `check_test_count.py`, `citation_audit.py`, `style_check.py`. Keep their output in `docbuild/release_<date>/checks/`.
7. **Draft build to a new location** (not `Doc/`): `build_docx.py --no-word` for a plain python-docx build, then the full build with field update. Output goes to `docbuild/release_<date>/` with a new name.
8. **Word automation and PDF.** Run `word_automation.py` (Windows Word) on the step-7 file to update fields and export the PDF with bookmarks. Check that the PDF metadata matches the docx.
9. **Verify the release.** No `Error!` text in the Word or PDF text. Every REF and internal link lands on the intended heading. Contents and caption lists match the body. Page count recorded. Hash of the source, docx and PDF written to `release_manifest.json`.
10. **Index and supersede.** Write `docs/RELEASE_INDEX.md` listing the release, its hashes, and the historical reports (`Doc/citation_audit_report.md`, `Doc/viva_preparation_pack.md` and others) marked as superseded. Do not delete historical files.
11. **Promote to `Doc/` only by a human decision**, after review of the step-9 result. This is the only step that overwrites a delivered file.

## 4. Stop conditions

- Any `[PENDING: ...]` marker left in the final build.
- A REF or link that does not resolve.
- A count that differs from the file it cites.
- Word and PDF page or text differences not explained in the release index.
