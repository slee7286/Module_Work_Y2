# Independent review — frozen later-economic-aftermath supplement

**Verdict: PASS for the 14 exact input hashes recorded in `independent-review.json`.** No substantive reproducible blocking or non-blocking defect was identified. This is a bounded economic/source-support verdict, not a causal replication or approval of unknown facts.

## Verified scope

- Read the full 5,938-word main manuscript and full later-study note, plus the gap note.
- Independently checked all 14 frozen SHA-256 values against `inputs.json`; copied those values exactly into the JSON report.
- Reran the unmodified `verify_extension.py --draft` logic under Python 3: **310 checks completed; exit 0**, including 37 parent and 32 literature exact passages. Its sole final draft-report write was intercepted in memory to obey the two-file-only write restriction. The citation gate returned `citations OK`; unused ledger registrations were warnings, not source mismatches.
- Inspected retained public-source passages and original PDF tables, rather than relying only on citation presence. Direct extraction of AT&T 2021 physical p19, WBD 2025 physical p54 and WBD 2024 physical p62 (printed p51) confirmed the financial values, column assignments and metric distinctions.
- Visually checked Carlton Figures 7–8 (printed S491): descriptive Turner fees, fitted 2010–2018 quadratic and indexed comparator series; 2020 decline; no confidence bands or displayed causal AT&T coefficient. Adjacent text, not the legend alone, establishes exclusion of NBCU.

## Substantive review findings

**Blocking findings:** none.

**Non-blocking findings:** none.

The following are check dispositions, not new defects:

| Check | Reviewed text | Retained source evidence and disposition |
|---|---|---|
| Ownership and transaction status | Main L17–47, L81–86, L185–193, L268–269 | 2021 filing A08–A09 distinguishes equity-method accounting, joint governance and retained 70%; 2022 closing body LF23–32 distinguishes shareholder shares from AT&T corporate ownership; 2025 completion A04 and 2025 annual-report A28 distinguish the final DIRECTV exit, a proposed split and the terminated Netflix route. October 2026 body LF45–64 is correctly treated as an issuer completion announcement, not independent regulatory or welfare analysis. |
| Finance versus welfare | Main L53–105, L149–152, L168–183, L259–264 | Original annual-report tables confirm the comparative numbers, Streaming adjusted EBITDA versus operating loss, and non-cash impairment. A25–A27/A36–A37 preserve ARPU/subscriber/segment scope. No firm loss, transfer, charge or EBITDA measure is converted into household damage or GAAP group profit. |
| Consumer menus and substitution | Main L109–173 | A12–A19 establish launch/access announcements, different price/feature menus, restored Amazon availability and announced Charter inclusions. Menu differences remain nominal, product-dependent observations; global subscriptions are not treated as US unique households or Turner-specific diversion. |
| Actual AT&T evidence versus Comcast estimates | Main L201–228; note L29–77 | Carlton original body LF1094–1164 and LF1237–1330 identifies NBCU as the treatment in Tables 1–4 and assumed contract exposure. LF1339–1441 supports the limits on margins, departure evidence, national shares and Turner plots. The manuscript does not relabel Comcast regressions as AT&T estimates or insignificance as proof of zero effect. |
| Causal inference and divestment rhetoric | Main L214–239, L253–277; note L83–100 | Carlton LF1252–1273 explicitly makes the strong business-divestment inference being criticised. The supplement properly labels its objection as economic reasoning, not a newly estimated finding; financial disappointment and consumer welfare remain different objects. |
| Arbitration and post-horizon claims | Main L185–195, L241–249; note L102–138 | Retained appeal physical pp19, 23, 33–34 supports the adjudication, historical seven-year qualification and savings distinction. The text does not invent an operative expiry date, successor survival, perpetual coverage or post-horizon harm. Policy excerpts E25–E30 remain a non-binding analytical framework, not an AT&T outcome estimate. |
| Source remap | Main L207, L232–248 | All six local-to-main mappings independently match retained source paths/URLs: 2→112, 3→113, 6→114, 9→115, 10→116, 11→117; exact remapped quotes also pass the verifier. |
| Taught versus supplementary concepts | Main L44, L56, L120, L195, L257–277, L293–306 | Verified module map M01, M03–M04, M10–M14, M17 and M25–M26 supports the claimed course connections. The existing topic guide explicitly separates Nash bargaining, formal EDM and formal DiD from directly taught reasoning. No private course originals were reread. |

## Limitations

- **No causal replication:** no underlying econometric code, licensed Kagan data, confidential margins or contract-level renewal panel was run. This review does not independently estimate an AT&T treatment effect or overall consumer welfare.
- Source inspection was selective. The full manuscript and note were read, but neither every annual-report page nor the full 2022 paper was newly read cover to cover. Exact quotation checks do not establish the truth of every issuer or author assertion.
- October 2026 completion remains a dated issuer assertion retained through syndication. No new web search, endpoint call or independent regulatory authentication was performed.
- The original dossier was not substantively re-reviewed. The course comparison reused only the verified map/topic guide. Unknown contractual rights, post-horizon outcomes and other declared gaps are not graded as verified.
- The verifier ran through `runpy` with `--draft`; only its final `draft-verification.json` write was suppressed. Reviewed files were not edited. PyMuPDF was unavailable in the execute-code interpreter; installed `pdftotext` successfully supplied the independent original-PDF table checks.

The exact frozen hash set, detailed checks and source locators are in `independent-review.json`. Only these two review reports were authored by this review.
