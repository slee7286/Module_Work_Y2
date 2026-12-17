# Evidence and revision decisions

- **Assessment** — Lecture 7, physical PDF pp. 5–18: explain the question, models and conclusions, translate the result for a policy audience, present in about 10 minutes with approximately equal contributions, and hand in commented, runnable R code separately. Confirm the exact submission time and Tutorial F slot against the LMS; the staged schedule’s December weekdays and dates conflict. The two municipal outputs and proposed presenters are identified in the supplied A6 first-cut plan, five-person split and 4 December meeting recap. The deck is a proposed final group show, not evidence of group signoff.
- **What changed** — Used the actual content of Jack’s integrated draft and meeting cuts, not the meeting’s historical page numbers. The latest recap takes precedence for the handoff and closing example; not every outline suggestion is an agreed decision. The Microeconomics 2 materials are a read-only precedent for navigation, slide previews, offline equations/downloads and speaker-specific rehearsal, not evidence for this paper.

| Integrated draft physical slides | Disposition |
|---|---|
| 1–4: cover, puzzle, literature contribution, case | Rebuilt as 1–2; keep the paper’s motivating contrast and map, omit imported headline statistics and external electoral claims. |
| 5–10: methods, identification and duplicate/image-led variants | Replaced by 3–4: one worked two-by-two, one fixed-effects equation and one legible hypothetical DAG. Use spoken pointing cues, not software-dependent animations. |
| 11: panel/code tour | Moved to hidden B3 and reader. |
| 12–14: municipal figure, published comparison, group means | Combined into 5 as a fresh data rebuild; detailed values in reader. |
| 15–17: counterfactual, Table 1 and SE check | Combined into 6 as a published-vs-independent comparison, with SE caveats and alternate column in B1/reader. |
| 18–19: distance, first stage and reduced form | Rebuilt as 7–8; keep the outcome windows and first-stage/IV distinction. |
| 20–22: nonresident voters, sensitivity, distance restriction | Summarised in B1–B2 and the guide, not in the live script. |
| 23–24: critique and policies | Rebuilt as 9–10, with Siheon’s two hypothetical paths and explicit jurisdiction/evaluation caveat. |
| 25: full published Table 1 reference | Replaced on-screen by selected comparison rows in B1, with original locators in B4 and reader. |

Matteo’s intro variant supplied the comparative framing; Joel’s methods variant supplied the model structure. Ethan’s Speaker 3 guide informed the arithmetic and graph teaching order; his reported R output is not described as a clean run by us. Published empirical facts follow the article and supplement, not the draft’s compressed wording. The dose-model numerical discrepancy between Table 1 and prose is described in B1 and the reader rather than silently reconciled. The municipal figure and coefficient/clustered SE were computed independently from the supplied authors’ archive, not digitised from slides and not claimed as the group’s R deliverable.

In `support/`: `story.py` and `slide-map.json` define the slide/script map, `reproduce.py` and `numeric-checks.json` document the data rebuild, and `verification.json` records the delivery checks. `reader-template.html`, `concepts.html`, `reader.css` and `reader.js` are editable sources; use the root `index.html` when reading.
