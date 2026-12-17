"""Verify independent implementations only; never execute downloaded code."""
import ast
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from solutions import StudyBot, classification_losses, greeting, normalise

ROOT = Path(__file__).resolve().parent
checks = []


def check(name, condition, detail=None):
    checks.append({"name": name, "passed": bool(condition), "detail": detail})
    if not condition:
        raise AssertionError(name)


def rejects(name, function):
    try:
        function()
    except ValueError:
        check(name, True)
    else:
        check(name, False)


check("normalisation handles capitalisation/punctuation/whitespace",
      normalise("  hI!  ") == "hi")
for hour, expected in [(0, "morning"), (11, "morning"), (12, "afternoon"),
                       (17, "afternoon"), (18, "evening"), (23, "evening")]:
    check(f"time boundary {hour}", expected in greeting(hour))
rejects("reject invalid hour", lambda: greeting(24))
for hour in range(24):
    bot = StudyBot(choose=lambda values: values[-1])
    text, stop = bot.reply("hI!", now=datetime(2026, 10, 15, hour, 30))
    check(f"greeting actual branch hour {hour}",
          greeting(hour) in text and "Hello there!" in text and not stop)
now = datetime(2026, 10, 15, 14, 30)
bot = StudyBot(choose=lambda values: values[0])
check("persona introduction", "music-practice chatbot" in bot.intro)
check("unknown name", "not know" in bot.reply("What is my name?", now)[0])
check("remember original case", bot.reply("My name is Ada!", now)[0]
      == "Nice to meet you, Ada!")
check("name recall", bot.reply("What is my name?", now)[0] == "Your name is Ada.")
check("basic own-name question", "Coda" in bot.reply("what is your name?", now)[0])
check("basic how-are-you question", "practise" in bot.reply("how are you?", now)[0])
check("unknown input default", bot.reply("Do you like pizza?", now)
      == ("I do not understand.", False))
check("empty name rejected", "non-empty" in bot.reply("My name is", now)[0])
check("limited typo matching", "Good afternoon" in bot.reply("helo", now)[0])
check("keyword joke", "drumsticks" in bot.reply("tell me a joke", now)[0])
check("whole word not substring", bot.reply("sometimes", now)[0]
      == "I do not understand.")
check("clock reply", bot.reply("check time", now)[0] == "The time is 14:30.")
for word in ("weather", "news"):
    check(f"no invented live {word}", "no live" in bot.reply(word, now)[0])
for choice, expected, stop in [("1", "drumsticks", False),
                               ("2", "14:30", False),
                               ("3", "Goodbye", True),
                               ("9", "choose 1, 2 or 3", False),
                               ("quit", "Goodbye", True)]:
    b = StudyBot()
    check(f"menu shown before {choice}", "3. Exit" in b.reply("menu", now)[0])
    answer = b.reply(choice, now)
    check(f"menu selection {choice}", expected in answer[0] and answer[1] == stop)
check("direct exit", bot.reply("exit", now) == ("Goodbye!", True))
# Exercise the actual independent console driver, including its stop condition.
proc = subprocess.run([sys.executable, str(ROOT / "solutions.py")],
                      input="My name is Ada\nWhat is my name?\nmenu\n1\nexit\n",
                      text=True, capture_output=True, timeout=10)
check("console loop end-to-end", proc.returncode == 0
      and "Your name is Ada." in proc.stdout
      and "drumsticks" in proc.stdout and proc.stdout.rstrip().endswith("Goodbye!"),
      proc.stdout)
truth = [0, 0, 1, 1]
a = classification_losses(truth, [1, 0, 1, 1], 10, 1)
b = classification_losses(truth, [0, 0, 0, 0], 10, 1)
check("spam A exact empirical losses", a == (0.25, 2.5), a)
check("spam B exact empirical losses", b == (0.5, 0.5), b)
check("cost reverses model ranking", a[0] < b[0] and a[1] > b[1])
check("zero costs and perfect predictions", classification_losses([0, 1], [0, 1], 0, 0)
      == (0.0, 0.0))
check("unit costs equal error rate", classification_losses([0, 1], [1, 0]) == (1, 1))
for name, args in [("empty", ([], [])), ("short prediction", ([0, 1], [0])),
                   ("long prediction", ([0], [0, 1])),
                   ("invalid label", ([2], [0])),
                   ("negative cost", ([0], [1], -1, 1))]:
    rejects("loss validation " + name, lambda args=args: classification_losses(*args))
check("lane Euclidean example", math.dist((0, 0), (3, 4)) == 5
      and sum([5, 0]) / 2 == 2.5)
# Calendar/date sorting examples are independent clarifications, not official code.
valid = lambda s: datetime.strptime(s, "%d/%m/%Y")
check("calendar leap year", valid("29/02/2024").day == 29)
for date in ("29/02/2026", "31/02/2026"):
    rejects("calendar rejects " + date, lambda date=date: valid(date))
dates = ["01/02/2026", "31/01/2026"]
check("chronological rather than lexicographic order",
      sorted(dates, key=valid) == dates[::-1] and sorted(dates) == dates)
# Independently classified alternatives; every option is evaluated by role.
poll_roles = {
    "1": {1: "task", 2: "experience", 3: "performance-change", 4: "performance"},
    "2": {1: "performance", 2: "task", 3: "experience", 4: "experience"},
    "3": {1: "unlabelled", 2: "labelled-target", 3: "hand-written", 4: "action-reward"},
    "4": {1: "unlabelled", 2: "labelled-target", 3: "hand-written", 4: "action-reward"},
    "5": {1: "unlabelled", 2: "labelled-target", 3: "hand-written", 4: "action-reward"},
}
targets = ["task", "performance", "labelled-target", "unlabelled", "action-reward"]
answers = []
for (poll, roles), target in zip(poll_roles.items(), targets):
    selected = [option for option, role in roles.items() if role == target]
    check("poll " + poll + " unique supported option", len(selected) == 1,
          {"options_by_semantic_role": roles, "required_role": target,
           "answer": selected[0]})
    answers.append(selected[0])
check("all five poll answers", answers == [1, 1, 2, 1, 4], answers)
check("fraud sensitivity vs specificity", 8 / (8 + 2) == 0.8
      and 18 / (18 + 2) == 0.9)
body = (ROOT / "body.tex").read_text()
check("no unresolved authoring markers", "% INSERT_" not in body)
check("body has no wrapper", "\\documentclass" not in body
      and "\\begin{document}" not in body and "\\section{" not in body)
check("official label present", "PROVIDED OFFICIAL SOLUTION" in body)
check("nonofficial poll label present", "All answers below are non-official" in body)
code_blocks = []
for block in body.split("\\begin{verbatim}")[1:]:
    code_blocks.append(block.split("\\end{verbatim}")[0].strip())
for i, code in enumerate(code_blocks):
    ast.parse(code)  # Syntax only for transcribed official basic block; no execution.
    check(f"printed code block {i + 1} parses", True)
    check(f"printed code block {i + 1} line width", max(map(len, code.splitlines())) <= 79,
          max(map(len, code.splitlines())))
coverage = json.loads((ROOT / "coverage.json").read_text())
check("coverage obligation count", len(coverage["items"]) == 29,
      len(coverage["items"]))
check("coverage IDs unique", len({x["id"] for x in coverage["items"]}) == 29)
report = {
    "status": "passed", "passed": len(checks), "failed": 0,
    "python": sys.version, "scope": "Independent own code/maths and semantic poll reasoning; not official answer authority",
    "raw_downloaded_code_executed": False,
    "supplied_clipped_extension": "Preserved separately; not repaired or executed",
    "checks": checks,
    "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (ROOT / "body.tex", ROOT / "solutions.py", ROOT / "coverage.json")},
    "parent_owned_checks": ["clean/full PDF compilation and visual inspection", "15 original appendix pages pixel verification", "combined/master builds", "output physical page mapping for review queue"],
}
(ROOT / "verification-results.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: report[k] for k in ("status", "passed", "failed")}, indent=2))
