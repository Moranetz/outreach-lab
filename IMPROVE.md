# ux-audit — outreach-lab
Kind: **web**  ·  Swift files: 0  ·  Web files: 1  ·  LoC: 406

Findings: 0 BLOCKER · 0 HIGH · 2 MEDIUM · 1 LOW

## Findings

- **[MEDIUM] VIBE-2**: Color flood — 1 file(s) with 6+ distinct hex literals
  Pinterest-tutorial card kit. Color should be a thin hairline accent, not a flood. Move palette to one Colors.swift / tokens.css file.
  - dashboard/index.html (13 distinct hex colors)
  Reference: UX/1_DESIGN_SYSTEM_PROMPT §1 + §11 + UX/8_BIOPHILIA

- **[MEDIUM] VIBE-3**: Marketing-scale headlines in app surfaces (2)
  30pt+ headlines belong on landing pages, not in-app screens. Drop straight into content.
  - dashboard/index.html:56 (size 40)
  - dashboard/index.html:191 (size 30)
  Reference: UX/10_TYPOGRAPHY_DAILY_USE

- **[LOW] VIBE-4**: Monospace+caps treatment in 1 file(s)
  Design-system tic. Use one kicker per screen max. Replace remaining instances with sentence-case body.
  - dashboard/index.html
  Reference: UX/vibecoded_ui_smell_test §4
