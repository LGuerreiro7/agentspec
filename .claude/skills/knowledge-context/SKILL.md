---
name: knowledge-context
description: |
  Per-project knowledge context — auto-loads the active project's stack, entry points, business context, rules, architecture, roadmap, glossary, and integrations into every agent's grounding step.
  Use PROACTIVELY at the start of any operational response to inject project-specific context, and when the user asks to create, update, or audit a project's knowledge context.
---

# Knowledge Context

Persistent, per-project ambient context that every agent loads before responding.

Without this, every conversation re-derives "what stack are we using, what are the entry points, what are the business rules." With this, agents start from the project's canonical context — no re-explanation each time.

## Architecture

```
.claude/knowledge_context/
├── _registry.yaml          ← active_project pointer + project list
├── _templates/             ← 6 templates copied when scaffolding a new project
│   ├── KNOWLEDGE_CONTEXT.md   (required)
│   ├── architecture.md        (recommended)
│   ├── rules.md               (recommended)
│   ├── roadmap.md             (optional)
│   ├── domain-glossary.md     (optional)
│   └── integrations.md        (optional)
└── {slug}/                 ← one directory per registered project
    ├── KNOWLEDGE_CONTEXT.md   (required)
    └── ...
```

## Auto-Load Sequence (executed in agent grounding step)

1. Read `.claude/knowledge_context/_registry.yaml`
2. Read the `active_project` slug — if empty or file missing, **skip without blocking**
3. Read `.claude/knowledge_context/{active_project}/KNOWLEDGE_CONTEXT.md`
4. Glob `.claude/knowledge_context/{active_project}/*.md` — load up to 4 additional files
5. Inject `deployment_context` and `business_context` into the response as **Detected Project**

## Available Commands

| Command | What it does |
|---|---|
| `/create-context <slug>` | Scaffold a complete knowledge context for a new project |
| `/update-context <slug>` | Update one or more files for an existing project |
| `/check-context [<slug>]` | Audit completeness, report gaps, produce health score |

Use `--set-active` on `/create-context` or `/update-context` to switch the active project.

## Field Mapping (auto-injected fields)

When the active project's `KNOWLEDGE_CONTEXT.md` is loaded, agents auto-inject:

| Source field | Used by |
|---|---|
| `deployment_context.stack` | All agents — tells them the primary language and framework |
| `deployment_context.entry_points` | `build-agent` + specialists — knows where to write code |
| `deployment_context.cloud` | Cloud agents — picks the right specialist (AWS / GCP / Fabric) |
| `business_context` | `brainstorm-agent`, `define-agent` — frames the problem domain |
| `architecture.md` decisions | `design-agent`, `the-planner` — respects existing decisions |
| `rules.md` anti-patterns | `code-reviewer`, `python-developer` — enforces project conventions |
| `roadmap.md` priorities | `brainstorm-agent` — biases proposals toward roadmap |
| `domain-glossary.md` terms | All agents — uses canonical vocabulary |
| `integrations.md` contracts | `design-agent` — respects existing integration contracts |

## Token Budget

The full context can be substantial. Agents must respect the token budget rules in `grounding.md`:

- Always load `KNOWLEDGE_CONTEXT.md` (small, ~30 lines)
- Load up to 4 additional files only when the task touches their scope
- Never load all 6 files unless the task is cross-cutting (e.g. `/design`, `/the-planner`)

## When to Skip

If `active_project` is empty or the `_registry.yaml` does not exist, agents proceed without project context — they do not block the response. Knowledge Context is **opt-in per project**.
