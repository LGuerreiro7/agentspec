---
name: validate-juntas
description: |
  Junta reference prompts for the /validate quality gate (Phase 3.5).
  Loaded by validate-agent when spawning sub-agents for spec, code, delivery, and council juntas.
  Use PROACTIVELY when validate-agent is running and needs junta prompt content.
---

# Validate Juntas

Reference prompts for the four-junta validation pipeline. Each file in `references/` is
the prompt passed to a sub-agent by the validate-agent orchestrator.

## Junta Reference Files

| File | Junta | Role | Output |
|------|-------|------|--------|
| `references/spec-junta.md` | Junta de Spec | Requirements traceability + architecture alignment | `01_SPEC_REPORT.json` |
| `references/code-junta.md` | Junta de Código | Code quality + DevOps hygiene | `02_CODE_REPORT.json` |
| `references/delivery-junta.md` | Junta de Entrega | Gap analysis — manifest vs actual | `03_DELIVERY_DELTA.json` |
| `references/council-junta.md` | Conselho Final | Executive summary + operational notes | `04_COUNCIL_VERDICT.json` |

## Architecture Contract

Full pipeline specification: `.claude/sdd/architecture/VALIDATE_JUNTAS_CONTRACT.yaml`

## Scoring (Deterministic — No LLM)

```
score = alignment_score    × 0.30
      + quality_score      × 0.25
      + architecture_score × 0.20
      + devops_score       × 0.15
      + delta_score        × 0.10

PASSED  → score >= 90 AND critical_count == 0  → RUNBOOK
WARNING → 70 <= score < 90 AND critical_count == 0  → ROADMAP
FAILED  → score < 70 OR critical_count > 0  → Report only
```
