"""Finalise tutorial-only artifacts; original sources remain read-only."""
import hashlib
import json
from pathlib import Path
import pymupdf

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
BASE = "source/tutorials/2026-10-15_02/"
body_path = HERE / "body.tex"
body = body_path.read_text()
code = (HERE / "solutions.py").read_text()
chat = code.split("\n\ndef classification_losses", 1)[0]
chat = "\n".join(chat.splitlines()[1:]).strip() + "\n\nrun_chatbot()"
loss = "def classification_losses" + code.split("def classification_losses", 1)[1]
loss = loss.split('\n\nif __name__', 1)[0].strip()
body = body.replace("% INSERT_LOSS_CODE", loss)
body = body.replace("% INSERT_CHATBOT_CODE", chat)
# Refresh independently authored blocks on later reruns as well.
import re
blocks = list(re.finditer(r"\\begin\{verbatim\}(.*?)\\end\{verbatim\}", body, re.S))
if len(blocks) != 3:
    raise ValueError("Expected loss, supplied basic, and independent chatbot blocks")
for index, replacement in [(2, chat), (0, loss)]:
    match = blocks[index]
    body = body[:match.start(1)] + "\n" + replacement + "\n" + body[match.end(1):]
body_path.write_text(body)
items = []


def add(id, question_page, solution_page, topic, authority="provided-official-solution", **extra):
    items.append({"id": id, "topic": topic,
                  "question": {"source": BASE + "PS1.pdf", "physical_page": question_page},
                  "solution": ({"source": BASE + "PS1_sol.pdf", "physical_page": solution_page}
                               if solution_page else None),
                  "answer_authority": authority, "status": "explained-in-body",
                  "exact_original": "parent-owned 15-page appendix, both editions",
                  **extra})


for n, topic in enumerate(["spam E/T/P and unequal costs", "movie E/T/P", "lane E/T/P"], 1):
    add(f"P1.{n}", 1, 1, topic)
for n, topic in enumerate(["diagnosis supervised", "customer clusters unsupervised", "maze reinforcement", "digits supervised", "news primarily unsupervised"], 1):
    add(f"P2.{n}", 2, 2, topic)
add("P2.bonus", 2, None, "single hybrid system with three learning signals", "independent-non-official", official_gap=True)
for n, topic in enumerate(["date sorting rule-based", "spam supervised data", "importance ranking labelled daily sets", "calendar validation rule-based", "eclipse astronomical rules and ten-event supervised alternative"], 1):
    add(f"P3.{n}", 3, 3, topic, key_item={3: 4, 4: 3}.get(n, n))
for n, topic in enumerate(["greetings", "name and status questions", "unknown input fallback"], 1):
    add(f"P4.{n}", 4, 4, topic, own_code="solutions.py")
for letter, page, topic in [("a", 4, "persona and first-message announcement"),
                             ("b", 4, "stored user name and recall"),
                             ("c", 4, "time-based greetings"),
                             ("d", 4, "random replies"),
                             ("e", 5, "whole-word keyword responses"),
                             ("f", 5, "numbered menu and loop"),
                             ("g", 5, "case punctuation and limited typo robustness")]:
    add("P4.bonus." + letter, page, 4 if letter in "bcd" else 5,
        topic, "independent-non-official-with-separate-provided-sketch",
        own_code="solutions.py", supplied_extension_preserved=True)
for n, answer in enumerate([1, 1, 2, 1, 4], 1):
    items.append({"id": f"poll.{n}", "source": BASE + "Tutorial_w_c_12_10_26_problem_sheet_1.pdf",
                  "physical_page": n, "answer_option": answer,
                  "authority": "independent-non-official", "all_options_evaluated": True,
                  "official_solution_available": False, "zero_scores_are_answer_key": False,
                  "visual_inspection": True, "status": "explained-in-body",
                  "exact_original": "parent-owned appendix"})
coverage = {"scope": "Week 2 tutorial only", "main_problem_count": 4,
            "separate_loss_coding_problem_present": False,
            "optional_loss_application": "own worked implementation grounded in PS1_sol p.1, not an extra PS1 problem",
            "preferences": "../preferences-snapshot.json", "items": items,
            "source_pages": [], "original_page_appendix_owner": "parent agent"}
for filename in ["PS1.pdf", "PS1_sol.pdf", "Tutorial_w_c_12_10_26_problem_sheet_1.pdf"]:
    path = RUN / "snapshot" / BASE / filename
    doc = pymupdf.open(path)
    for number in range(1, len(doc) + 1):
        image = HERE / "figures" / f"{path.stem}-p{number}.png"
        coverage["source_pages"].append({"source": BASE + filename,
            "physical_page": number, "text_inspected": True, "render_inspected": True,
            "local_render": str(image.relative_to(HERE)),
            "render_sha256": hashlib.sha256(image.read_bytes()).hexdigest(),
            "prose_status": "all pedagogical content explained; exact originals delegated to appendix"})
(HERE / "coverage.json").write_text(json.dumps(coverage, indent=2) + "\n")

gaps = []


def gap(id, file, pages, quote, issue, anchor, decision):
    gaps.append({"id": id, "source": BASE + file, "physical_source_pages": pages,
                 "locator_quote": quote, "issue": issue, "body_locator": anchor,
                 "suggested_review_action": decision, "status": "open-source-review",
                 "output_pdf_physical_pages": None,
                 "output_page_mapping": "Parent must populate after final build; locate body_locator in each edition.",
                 "original_preservation": "parent-owned appendix; both editions"})


gap("edition-year", "PS1_sol.pdf", [1], "EFDS 2025", "Questions say EFDS 2026; answer key says EFDS 2025.", "Problem Set 1: source and answer boundaries", "Confirm this is the intended supplied key; do not rename it.")
gap("tutorial-date", "PS1.pdf", [1], "Discussed in tutorials in week 2", "15 October 2026 is folder-derived, not printed; poll filename gives week commencing 12 October.", "15 October 2026", "Confirm teaching date from timetable; keep unconfirmed label meanwhile.")
gap("p3-numbering", "PS1_sol.pdf", [3], "3. Determining whether a string of text is a valid date", "Question item 3 is importance; solution item 3 is date validation. Items 3 and 4 reversed.", "Edition/ordering warning", "Review task-based mapping; preserve original numbering in appendix.")
gap("date-sorting-rationale", "PS1_sol.pdf", [3], "write a regular expression or use string parsing to validate", "Key item 1 discusses validation rather than chronological sorting.", "sort emails by date", "Check separate clarification; retain original key text.")
gap("hybrid-bonus-official", "PS1.pdf", [2], "Bonus: Can a machine learning application involve multiple paradigms?", "No dedicated official bonus answer on PS1_sol p.2; own answer is non-official.", "Bonus --- independently worked", "Accept missing-official-source gap or supply an official answer.")
gap("clipped-official-code", "PS1_sol.pdf", [5], "print(\"Bot: Why did the chicken join a band? Because it had the drumsticks!\"", "Two print lines overflow right edge (chicken and scientists/atoms jokes); endings unavailable. Not established as intentionally broken teaching examples.", "Two long joke-print lines", "Request unclipped source if exact executable official extension is needed. Do not infer hidden endings.")
gap("case-not-punctuation", "PS1_sol.pdf", [5], "By using .lower(), it automatically is robust to capitalization errors.", "Correct for case only; hI! lowercases to hi!, which fails exact greeting membership.", "Lowercasing", "Retain separate case/punctuation distinction and own robust implementation.")
gap("persona-and-basic-branches", "PS1_sol.pdf", [4, 5], "Optional Extensions (Combined Example):", "Combined example omits persona announcement and basic name/status branches; invalid menu choice has no explicit reply.", "The combined extension does not include", "Do not imply supplied combined sketch implements all bonuses or the entire basic version.")
gap("poll-official-key", "Tutorial_w_c_12_10_26_problem_sheet_1.pdf", [1, 2, 3, 4, 5], "Total number of pins", "No supplied official poll key; all-zero results cannot establish correctness. Independently derived options 1,1,2,1,4.", "Five classroom polls", "Accept non-official worked answers with official-source gap, or obtain official poll solutions.")
gap("eclipse-reformulation", "PS1_sol.pdf", [3], "predicting the next solar eclipse given the dates of the last 10 solar eclipses", "Supplied model layout reformulates specified date/place query as next-event forecasting; not a demonstrated accurate visibility model.", "Independent qualification", "Retain proposed data layout and explicit qualification.")
(HERE / "review-gaps.json").write_text(json.dumps({"scope": "tutorial", "entries": gaps}, indent=2) + "\n")
source = RUN / "snapshot" / BASE / "PS1_sol.pdf"
doc = pymupdf.open(source)
# Retain extracted visible fragments separately, including clipping; never execute.
visible = [line for line in doc[4].get_text().splitlines()
           if "chicken" in line or "scientists" in line]
(HERE / "supplied-code-limitations.json").write_text(json.dumps({
    "source": BASE + "PS1_sol.pdf", "physical_page": 5,
    "visible_extracted_fragments": visible,
    "interpretation": "Visible right-edge source clipping, not permission to invent a complete official line; intent unknown",
    "executed": False, "corrected_official_version_created": False,
    "separate_own_implementation": "solutions.py",
    "render": "figures/PS1_sol-p5.png"}, indent=2) + "\n")
print(json.dumps({"coverage_items": len(items), "source_pages_inspected": len(coverage["source_pages"]),
                  "review_gaps": len(gaps), "body_verbatim_blocks": body.count('\\begin{verbatim}')}, indent=2))
