Machine Learning — Week 1 notes

Start here

Machine_Learning_Week_1.pdf
  Combined citation-free study edition: 93 pages.
Machine_Learning_Week_1_FULL.pdf
  Combined source-cited review edition: 96 pages.

Separate components

lecture/Machine_Learning_Week_1_Lecture.pdf (14 pages)
lecture/Machine_Learning_Week_1_Lecture_FULL.pdf (16 pages)
tutorial/Machine_Learning_Week_1_Tutorial.pdf (81 pages)
tutorial/Machine_Learning_Week_1_Tutorial_FULL.pdf (82 pages)

The combined PDF reassembles the two component bodies with one cover and contents page; it does not duplicate their covers. The tutorial/master includes 65 preserved original question pages, so the page count is not 93 pages of new prose. Appendix question pages are rendered images; zoom to read small code screenshots, or open the source PDFs in snapshot/.

Scope and provenance

Lecture 1: 5 October 2026; all 44 slide-PDF pages and both supplied transcript streams were considered, with repeated explanations consolidated. Five useful original lecture slide figures are embedded. Exact coverage decisions are in lecture/coverage.json.
Tutorial 1: 8 October 2026; preparatory Problem Set 0, not Problem Set 1. Worked explanations cover all 18 PS0 exercises and bonuses, all 43 poll pages, and the NumPy cheatsheet. All 22 PS0 and 43 poll original pages are preserved in order in both editions and the masters. Tutorial coverage is in tutorial/coverage.json.
Dates follow uploaded event folders; no independent dated course schedule was supplied.

The six selected source files remain unchanged. Sources outside the first lecture/tutorial are excluded explicitly in input-inventory.json. Original source/ folders and earlier generated runs were not edited. These are local-clone artifacts; no cloud upload is claimed.

Authorship and limits

Notes were authored by the agents from the staged sources, then rendered with module-knowledge's manifest-based LaTeX renderer. Ollama was unavailable and was not used. This is not a validation of the unattended Ollama synthesis path.
No separate official PS0 answer file was supplied. All independently worked answers are visibly labelled “Worked practice answer — not an official solution”. Zero poll scores are not treated as an answer key. Poll 9 has multiple valid options; poll 13 has no valid offered expression. Other ambiguities and corrections are retained explicitly rather than silently changing the originals.
The assessment weight conflicts: transcript 1 says 20% for the midterm; the slide and transcript 2 say 30%. Notes use 30% with the discrepancy flagged in the full edition. Confirm the official course announcement before relying on assessment details.
New plotting exercises are explained and numerically checked, but no new plots were generated. The million-element merge sort ran; the million-element bubble sort was deliberately not attempted. See tutorial/README.md for execution limits.

Verification and review

final-verification.json: all six PDFs compiled; no overfull boxes; navigable contents; dates and non-official labels checked; clean editions checked for leaked source/review metadata; all 65 original appendix images decoded from each tutorial/master PDF and pixel-matched in order; six original sources verified unchanged.
Representative pages from every PDF were visually inspected, including covers, contents, notes, equations, figures, appendix pages and final pages. Contact sheets are under pdf-review/. This is sampled visual QA, not a page-by-page human content sign-off.
Repository tests: 98 passed. Tutorial numerical/practice checks: 36 passed. Tutorial structure and displayed-code checks: 29 passed.
review-queue.json: source issues and exact physical PDF-page locations. Page numbers there count the cover as page 1, rather than using printed page labels. Human source review remains required; unavailable official solutions are still a source gap.

Rebuild the current authored notes

From /home/siheon/projects/module-knowledge:
  .venv/bin/python '/home/siheon/projects/OneDrive/Machine Learning/generated/runs/week-1-20261105/build_week1.py'
  .venv/bin/python '/home/siheon/projects/OneDrive/Machine Learning/generated/runs/week-1-20261105/verify_final.py'

This rebuilds the existing run from its snapshots and authored body fragments; it does not resynthesise source content. It requires the current project environment and scripts/build-pdf.sh toolchain. Preserve this complete directory: TeX assets and manifests currently use absolute paths. After content/layout changes, rebuild all editions and repeat visual review before relying on the recorded visual-QA result. Future source uploads should use a fresh named run, not overwrite this one.
