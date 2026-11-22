# System Usability Scale (SUS): questionnaire

Status: template. Use the approved version. The ten items are the standard SUS wording (Brooke, 1996). The original source is still to be checked and added to the reference list (PROJECT_STATE, open issue 5). [TO BE SUPPLIED: reference details checked against the original text]

Participant code: __________   Date: __________

Instruction to the participant (standard): "For each statement, tick the number that best describes your agreement. 1 = strongly disagree, 5 = strongly agree."

| No. | Statement | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | I think that I would like to use this system frequently. | | | | | |
| 2 | I found the system unnecessarily complex. | | | | | |
| 3 | I thought the system was easy to use. | | | | | |
| 4 | I think that I would need the support of a technical person to be able to use this system. | | | | | |
| 5 | I found the various functions in this system were well integrated. | | | | | |
| 6 | I thought there was too much inconsistency in this system. | | | | | |
| 7 | I would imagine that most people would learn to use this system very quickly. | | | | | |
| 8 | I found the system very cumbersome to use. | | | | | |
| 9 | I felt very confident using the system. | | | | | |
| 10 | I needed to learn a lot of things before I could get going with this system. | | | | | |

## Scoring (complete only when all ten items are answered)

- Odd items (1, 3, 5, 7, 9): score = response - 1
- Even items (2, 4, 6, 8, 10): score = 5 - response
- SUS = (sum of the ten item scores) x 2.5, range 0 to 100

Record the total in `scoring_sheet.csv`. The project target of 80 or more (NFR6) is a target, not a finding about users in general.
