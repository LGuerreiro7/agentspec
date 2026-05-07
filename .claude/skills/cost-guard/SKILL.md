---
name: cost-guard
description: |
  Warns before triggering expensive Opus-model agents or multi-agent chains in AgentSpec.
  Use PROACTIVELY when the user is about to invoke a high-cost agent or chain multiple Opus agents together.
---

# Cost Guard

AgentSpec has 10 agents assigned to the Opus model. Opus is significantly more expensive than Sonnet. This skill helps you make intentional decisions before triggering them.

## Opus Agents (10)

| Agent | Category | Invoke When |
|-------|----------|-------------|
| `the-planner` | architect | Multi-week feature with complex unknowns — not exploratory questions |
| `design-agent` | workflow | SDD Phase 2 for features you will actually build |
| `build-agent` | workflow | SDD Phase 3 full implementation with agent delegation |
| `genai-architect` | architect | Designing a real production multi-agent system |
| `supabase-specialist` | cloud | Live Supabase operations: migrations, RLS, Edge Functions |
| `fabric-architect` | platform | End-to-end Fabric solution design |
| `fabric-security-specialist` | platform | Security policy design, compliance, encryption decisions |
| `llm-specialist` | python | Advanced prompt chains, chain-of-thought optimization |
| `spark-specialist` | data-engineering | Spark architecture decisions (not debugging) |
| `qdrant-specialist` | data-engineering | Production Qdrant setup, complex vector search tuning |

## Sonnet Alternatives

Before triggering Opus, check if a Sonnet agent covers your need:

| If you need... | Opus agent | Sonnet alternative |
|----------------|------------|--------------------|
| Quick architecture sketch | `the-planner` | `pipeline-architect` or `schema-designer` |
| Debug a Spark job | `spark-specialist` | `spark-troubleshooter` (T1) |
| Tune Spark performance | `spark-specialist` | `spark-performance-analyzer` (T1) |
| Basic Supabase SQL help | `supabase-specialist` | `sql-optimizer` + `schema-designer` |
| Simple Fabric question | `fabric-architect` | `fabric-pipeline-developer` |
| Prompt review | `llm-specialist` | `ai-prompt-specialist` (T1) |
| Exploratory planning | `build-agent` | `/brainstorm` + `/define` only |

## High-Cost Command Chains

These command sequences trigger multiple Opus agents in sequence:

| Chain | Agents (Opus) | Cost Level |
|-------|--------------|------------|
| `/design` → `/build` | design-agent + build-agent | HIGH |
| `/define` → `/design` → `/build` | 2× Opus | HIGH |
| `/brainstorm` → `/define` → `/design` → `/build` | 2× Opus | HIGH |
| `the-planner` + `genai-architect` | 2× Opus | HIGH |

**Before starting a full SDD cycle:** confirm you need all four phases. For smaller features, `/define` + manual implementation is often enough.

## When Opus IS the Right Call

Don't avoid Opus when the task genuinely needs it:

- **`/design`** for a feature you will implement this week (not "someday")
- **`supabase-specialist`** when you need live migration execution, not just SQL advice
- **`qdrant-specialist`** for production vector search with complex payload filters
- **`genai-architect`** when you're designing a real multi-agent system, not asking a question about one
- **`spark-specialist`** for architectural decisions on a multi-TB cluster

The goal is **intentional use**, not avoidance.

## Budget Visibility

AgentSpec doesn't track agent costs automatically. For visibility:

```bash
# Check /judge ledger (tracks OpenRouter calls, not agent calls)
/judge --ledger

# For Anthropic API costs, see:
# console.anthropic.com → Usage → by model
```

If you're running many Opus agents in a session and want to cut costs mid-session, switch to `/brainstorm` (Sonnet) for exploration and save `/design` + `/build` (Opus) for the implementation phase.
