Siheon — polished seven-slide section

Delivered files
/home/siheon/projects/OneDrive/Microeconomics 2/source/project/Siheon-Final - Polished.pptx
/home/siheon/projects/OneDrive/Microeconomics 2/source/project/Siheon-Final - Polished.pdf

Scope
Exactly seven slides, in the same order and with the same stable slide identities as Siheon-Final - 7 Slides.pptx. Only this standalone section was redesigned. The original Siheon files, Ethan deck and combined main deck are unchanged.

Design changes
One message-led headline and one takeaway per slide. Consistent typography, spacing, colour and aligned figure cards. Assumed weights, conditional thresholds, historical benchmarks, lifetime values, monthly prices and period changes have explicit, different labels.

Mathematics
Every projected formula is compiled from LaTeX using strict local KaTeX, including proper fractions, subscripts and Greek symbols. Transparent high-resolution graphics are embedded in the PowerPoint; ordinary slide text and number labels remain native/editable. These graphics are not editable native Office equations. LaTeX source is in each relevant slide's notes and support/equations.json. Corresponding vector SVG, PNG and PDF assets are in assets/.

Evidence and numerical boundaries
The original source chart is embedded unchanged, with all axes, legend and source retained. No chart observations were inferred or redrawn. The 50% assumed weight, 71% conditional net-benefit threshold and 70% teaching example remain distinct. The 71% interpretation was checked against retained Chapter 5 footnote 19. The 9%, 9.4% and 4.8% figures remain tied to different source roles. The 10% / 20% outside-pay-TV assumptions are not DIRECTV diversion. $1,324 / $821 remain lifetime values, not monthly contribution.

The financial slide retains exact same-filing $bn values. New +9.6% and −31.0% labels are 100 × (2021 / 2019 − 1), rounded to one decimal: two-year accounting changes, not annual growth or causal merger estimates. No statistical uncertainty interval or variance was estimated.

Verification
25 structural/content/package/rendering checks passed. All 123 native text frames were matched to actual rendered PDF word positions with no remaining overflow flags. All seven rendered slides were visually inspected. All original notes and references remain verbatim behind a new current preparation section. Native PowerPoint playback and timed rehearsal were not performed.

Rebuild
Use the existing complete-pack/pptx-build/.venv/bin/python interpreter, then run in order:
  support/render_math.py
  support/build_polished.py
  support/render_verify.py
  support/verify_text_fit.py
The measured font-frame minima are retained in support/font-frame-minima.json; they reserve actual rendered text extents without shrinking the wording or type.
