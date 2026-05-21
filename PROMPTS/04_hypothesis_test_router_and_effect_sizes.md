# 04 — Hypothesis Test Router and Effect Sizes

## Goal
Choose statistically valid tests from question design.

## Tasks
- Extend method router to handle:
  - one-sample continuous
  - paired continuous
  - two independent groups
  - multiple groups
  - binary outcomes
  - categorical outcomes
  - time-to-event outcomes
- Add effect sizes:
  - Cohen d
  - paired Cohen d
  - rank-biserial / Cliff delta
  - odds ratio
- Return required assumptions and robust alternatives.

## Done when
- tests cover every outcome type.
- router returns warnings for small samples and non-normality.
