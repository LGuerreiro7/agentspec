---
name: validate
description: Run the multi-agent quality gate (Phase 3.5) on an implemented feature before shipping
---

# Validate Command — Phase 3.5 Quality Gate

> Runs between Build and Ship. Spawns parallel juntas to validate requirements traceability,
> design fidelity, code quality, and production readiness. Ship is blocked until score ≥ 90
> with zero CRITICAL findings.

## Usage

```bash
/validate FEATURE_NAME                    # Run full validation
/validate LOCAL_ANALYTICS_STACK           # Example
/validate AUTH_SYSTEM                     # Example
```

---

## What This Command Does

1. **Collects frozen evidence** — reads DEFINE, DESIGN, BUILD_REPORT and scans the code tree
2. **Launches parallel juntas** — Spec and Code juntas run simultaneously as background agents
3. **Runs Delivery junta** — gap analysis between DESIGN manifest and actual implementation
4. **Computes deterministic score** — weighted arithmetic, no LLM involved in scoring
5. **Calls Council** — executive summary and top risks (narrative only, cannot change scores)
6. **Renders artifacts** — VALIDATION_REPORT always; RUNBOOK if PASSED; ROADMAP if WARNING

---

## Prerequisites

Before running `/validate`, you must have:

| File | Location | Created by |
|------|----------|------------|
| `DEFINE_{FEATURE}.md` | `.claude/sdd/features/` | `/define` |
| `DESIGN_{FEATURE}.md` | `.claude/sdd/features/` | `/design` |
| `BUILD_REPORT_{FEATURE}.md` | `.claude/sdd/reports/` | `/build` |
| Implementation files | Project directories | `/build` |

---

## Scoring Formula

```
score = spec_alignment    × 0.30
      + code_quality      × 0.25
      + arch_fidelity     × 0.20
      + security_devops   × 0.15
      + prod_readiness    × 0.10
```

| Dimension | Weight | What It Measures |
|-----------|--------|-----------------|
| Spec Alignment | 30% | Every DEFINE requirement mapped to implementation evidence |
| Code Quality | 25% | Type safety, anti-patterns, test coverage, linting |
| Architecture Fidelity | 20% | Implementation matches DESIGN decisions and diagrams |
| Security & DevOps | 15% | No secrets, CI/CD hygiene, dependency safety |
| Production Readiness | 10% | DESIGN manifest vs actual files, no missing deliverables |

---

## Verdict Thresholds

| Score | CRITICAL findings | Status | Artifact | Ship? |
|-------|-------------------|--------|----------|-------|
| ≥ 90 | 0 | ✅ PASSED | RUNBOOK | Yes |
| 70–89 | 0 | ⚠️ WARNING | ROADMAP | No — remediate |
| < 70 | Any | ❌ FAILED | Report only | No |
| Any | > 0 | ❌ FAILED | Report only | No |

---

## Output Artifacts

All artifacts written to `.claude/sdd/features/{feature}/`:

```
_validate/
├── 01_SPEC_REPORT_{FEATURE}.json      ← Junta de Spec output
├── 02_CODE_REPORT_{FEATURE}.json      ← Junta de Código output
├── 03_DELIVERY_DELTA_{FEATURE}.json   ← Junta de Entrega output
├── 04_COUNCIL_VERDICT_{FEATURE}.json  ← Conselho Final output
└── 05_SCORING_{FEATURE}.json          ← Deterministic score

VALIDATION_REPORT_{FEATURE}.md         ← Always generated
RUNBOOK_{FEATURE}.md                   ← Only when PASSED (score ≥ 90, 0 CRITICAL)
ROADMAP_{FEATURE}.md                   ← Only when WARNING (70–89, 0 CRITICAL)
```

---

## After Validation

**If PASSED:** Run `/ship FEATURE_NAME` — the RUNBOOK is your deployment guide.

**If WARNING or FAILED:** Read the ROADMAP (or VALIDATION_REPORT) for the remediation list.
Fix the highest-severity findings first, re-run `/build`, then re-run `/validate`.

---

## Execution

This command delegates to the `validate-agent`:

```
validate-agent reads:
  - .claude/sdd/features/{feature}/DEFINE_{FEATURE}.md
  - .claude/sdd/features/{feature}/DESIGN_{FEATURE}.md
  - .claude/sdd/reports/BUILD_REPORT_{FEATURE}.md

validate-agent spawns:
  - Junta de Spec     (background Agent)
  - Junta de Código   (background Agent)
  - Junta de Entrega  (foreground Agent, after Spec + Code)
  - Conselho Final    (foreground Agent, after Delivery + Scoring)
```

---

## SDD Workflow Position

```
/brainstorm  →  /define  →  /design  →  /build  →  [/validate]  →  /ship
                                                         ↑
                                                    Phase 3.5
                                               (blocks Ship if FAILED)
```
