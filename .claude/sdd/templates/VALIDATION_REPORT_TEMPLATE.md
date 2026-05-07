# Validation Report — {FEATURE_NAME}

**Date:** {YYYY-MM-DD}
**Score:** {SCORE} / 100
**Verdict:** {VERDICT}
**Recommended Artifact:** {RECOMMENDED_ARTIFACT}

---

## Executive Summary

{EXECUTIVE_SUMMARY}

---

## Scoring Breakdown

| Dimension | Raw Score | Weight | Weighted |
|-----------|-----------|--------|---------|
| Spec Alignment | {SPEC_ALIGNMENT_RAW} | 30% | {SPEC_ALIGNMENT_WEIGHTED} |
| Code Quality | {CODE_QUALITY_RAW} | 25% | {CODE_QUALITY_WEIGHTED} |
| Architecture Fidelity | {ARCH_FIDELITY_RAW} | 20% | {ARCH_FIDELITY_WEIGHTED} |
| Security & DevOps | {DEVOPS_RAW} | 15% | {DEVOPS_WEIGHTED} |
| Production Readiness | {PROD_READINESS_RAW} | 10% | {PROD_READINESS_WEIGHTED} |
| **TOTAL** | | | **{SCORE}** |

---

## Gate Results

| Gate | Score | Status |
|------|-------|--------|
| Spec Alignment | {SPEC_ALIGNMENT_RAW} | {SPEC_GATE_RESULT} |
| Architecture Fidelity | {ARCH_FIDELITY_RAW} | {ARCH_GATE_RESULT} |
| Code Quality | {CODE_QUALITY_RAW} | {CODE_GATE_RESULT} |
| Security & DevOps | {DEVOPS_RAW} | {DEVOPS_GATE_RESULT} |
| Production Readiness | {PROD_READINESS_RAW} | {READINESS_GATE_RESULT} |

**Blocking Issues:** {BLOCKING_ISSUE_COUNT} CRITICAL finding(s)

---

## Critical Findings

{CRITICAL_ISSUE_ROWS}

*(No CRITICAL findings — feature is eligible for Ship)* ← remove if criticals exist

---

## Delivery Gaps

{GAP_ROWS}

*(No delivery gaps detected)* ← remove if gaps exist

---

## Top Risks

{TOP_RISKS}

---

## Production Readiness

{PRODUCTION_READINESS_DECISION}

---

## Artifact Eligibility

| Artifact | Eligible? |
|----------|-----------|
| RUNBOOK (Ship allowed) | {RUNBOOK_ELIGIBILITY} |
| ROADMAP (Remediate first) | {ROADMAP_ELIGIBILITY} |

---

## Intermediate Evidence

All junta outputs saved to `.claude/sdd/features/{FEATURE_NAME}/_validate/`:

```
01_SPEC_REPORT_{FEATURE_NAME}.json      ← Junta de Spec
02_CODE_REPORT_{FEATURE_NAME}.json      ← Junta de Código
03_DELIVERY_DELTA_{FEATURE_NAME}.json   ← Junta de Entrega
04_COUNCIL_VERDICT_{FEATURE_NAME}.json  ← Conselho Final
05_SCORING_{FEATURE_NAME}.json          ← Deterministic scoring
```

---

## Next Step

**If PASSED:** Run `/ship {FEATURE_NAME}` — use the RUNBOOK as your deployment guide.

**If WARNING or FAILED:** Address findings above. Re-run `/build`, then `/validate`.
