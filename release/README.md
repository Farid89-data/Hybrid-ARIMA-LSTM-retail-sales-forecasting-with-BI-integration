# Release sets (audit M-08)

| Folder | Contents | Committed to git? | Channel |
|---|---|---|---|
| `release/private_submission/` | Final DOCX, PDF, defence PPTX and `Dashboard.pbix` | **No** (`.gitignore`) | Arden's private submission channel only |
| `release/public/` | Final dissertation PDF, defence PDF, dashboard PDF and page images; no PBIX, no row-level data | Yes, except the dissertation PDF (`.gitignore`; the dissertation text stays out of the public repository until marking is finished, decision Q9) | Public repository |

**The PBIX contains Kaggle-derived daily sales data.** It goes only through Arden's private submission channel. It must not be uploaded to GitHub or any public location (Kaggle competition rules; DECISIONS_LOG D-031).

Both folders were filled on 24 November 2026 from the final build. The final chapter sources are archived in `release/chapters_final_2026-11-24.zip` (git-ignored). Hashes are in `release/MANIFEST.md`.
