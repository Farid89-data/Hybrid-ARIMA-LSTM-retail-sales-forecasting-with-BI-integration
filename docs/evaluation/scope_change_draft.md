# DRAFT: objective 5 (usability evaluation) and scope decision

**DRAFT. Not approved. For supervisor decision. Do not submit this text as it stands.**

Prepared: 16 November 2026. Student: Farid Negahbani (student number 24154844). Module: COM7014. Tutor: Mohammad Amin Mohammadibanadaki.

## 1. Position

Objective 5 of the project (Chapter 1, objective 5 and the conclusion table) promises: "to evaluate the dashboard's usability with at least three potential business users using a structured feedback protocol". **Objective 5 is not completed.** No participant has been recruited or tested, and no SUS or interview data exist. Chapter 4 already says so.

Read with `ethics_and_protocol_status.md`. The student confirms that ethics approval was granted. The study itself has not been run.

## 2. Options for the supervisor

### Option (a): run the evaluation as promised

A task-based evaluation with at least three business users, followed by the System Usability Scale (SUS) and a semi-structured interview.

| Element | Plan |
|---|---|
| Participants | At least three, from the approved criteria. Recruitment: [TO BE SUPPLIED] |
| Prerequisites | Approved protocol and consent form (as approved); corrected dashboard (`dashboard/CHANGELOG_planning_fix.md`, section 6: the `.pbix` DAX changes must be applied first) |
| Instruments | `docs/evaluation/user_study_template/task_script.md`; `sus_questionnaire.md`; interview guide (to be written from the approved protocol) |
| Records | Anonymised: participant codes P01 onward; per-user scoring sheet `scoring_sheet.csv`; no names or contact details in the repository |
| Analysis | Task completion, errors and time (if approved); SUS score per participant using the standard method; themes from interviews. Findings reported with the sample size (3 to 5 users), with no generalisation to the population |
| Time | About 8 to 16 hours of working time plus recruitment (audit estimate) |
| Risk | Recruitment and approval timing may not allow completion before submission |

### Option (b): formally documented scope revision

Objective 5 is revised, not met, with a rationale recorded in the dissertation and the decisions log.

| Element | Text |
|---|---|
| Revised objective 5 | "To evaluate the dashboard's decision-support design through a documented heuristic and functional review, and to specify a usability protocol (task script, SUS instrument, consent placeholder and anonymised scoring sheet) for future use with business users." |
| Rationale | [Student to state, from the record. Examples to check against the facts: the approval record was not available within the project timetable; the dashboard's planning measures needed correction first (audit A06); recruitment of three business users was not possible within the time available.] |
| What is reported | Functional tests (TP-01 to TP-16, with each status stated as author-reported or independently observed), accessibility checks (keyboard and high-contrast checks have no recorded result), and the protocol templates in this folder |
| Limitation | The dashboard's usability with business users is untested. Chapter 4 and the conclusion must say so |
| Change record | Entry in `DECISIONS_LOG.md` with the date and the supervisor's decision; the revised objective is stated in Chapter 1 and the conclusion table |
| Caution | A scope revision must be agreed with the supervisor and must follow Arden's rules for changing an assessed objective. The rules are not in the repository. [TO BE SUPPLIED: Arden guidance] |

## 3. Supervisor decision

| Item | Entry |
|---|---|
| Option chosen | [ ] (a) run the evaluation   [ ] (b) documented scope revision   [ ] other: |
| Conditions set by the supervisor | [TO BE SUPPLIED] |
| Date of decision | [TO BE SUPPLIED] |
| Supervisor name and signature | [TO BE SUPPLIED] |
| Student acknowledgement | [TO BE SUPPLIED] |

## 4. What must not happen whichever option is chosen

- No participant data, consent form or SUS response is created or filled in by the student or an AI tool for the purposes of this objective. Any SUS value must come from a real participant.
- The dissertation must not say that three or more users evaluated the dashboard unless that happened under an approved protocol.
- The conclusion must not state that usability was "confirmed" or "validated" without participant evidence.
