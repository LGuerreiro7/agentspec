---
name: check-context
description: Audit a project's knowledge context — completeness, gaps, and deterministic health score
---

# Check Context Command

> Audit the knowledge context for a project. Reports which files exist, which fields are filled, and produces a health score with concrete action items.

## Usage

```bash
/check-context
/check-context <slug>
/check-context --all
```

**Examples:**
- `/check-context` (audits the active project)
- `/check-context data-platform`
- `/check-context --all` (audits every registered project)

---

## What Happens

1. **Resolve target**
   - No argument: use `active_project` from `_registry.yaml`
   - With `<slug>`: audit that specific project
   - With `--all`: audit every registered project

2. **Registry check**
   - Does `_registry.yaml` exist?
   - Does `active_project` point to a valid slug?
   - Does the project have an entry in the registry?

3. **File check** — for each project file:

   | File | Required | Check |
   |---|---|---|
   | `KNOWLEDGE_CONTEXT.md` | ✅ Yes | `deployment_context` filled? `business_context` filled? `Last Updated` recent? |
   | `architecture.md` | Recommended | Stack defined? Component map present? |
   | `rules.md` | Recommended | Conventions listed? Anti-patterns defined? |
   | `roadmap.md` | Optional | Current phase defined? Milestones listed? |
   | `domain-glossary.md` | Optional | Core entities defined? |
   | `integrations.md` | Optional | External APIs documented? |

4. **Health score** — deterministic calculation (0–100):

   | Item | Weight |
   |---|---|
   | `KNOWLEDGE_CONTEXT.md` exists and is complete | 30 |
   | `architecture.md` exists and is filled | 25 |
   | `rules.md` exists and is filled | 20 |
   | `roadmap.md` exists | 10 |
   | `domain-glossary.md` exists | 8 |
   | `integrations.md` exists | 7 |

   A field is "filled" if it does not contain `{placeholder}` markers and is not empty.

5. **Gap report** — list every field with `{placeholder}` or empty as a concrete action item

6. **Cascade warning** — if `active_project` was changed recently, flag that in-progress features may need re-grounding

---

## Quality Gates

```
PRE-AUDIT CHECK
├─ [ ] If _registry.yaml is missing → report as critical gap, suggest /create-context
├─ [ ] If active_project points to a non-existent directory → critical gap
├─ [ ] Never infer data — only report what literally exists in the files
└─ [ ] Health score is deterministic from rules above (do not adjust by feel)
```

---

## Output

```text
╔══════════════════════════════════════════════════╗
║  Knowledge Context Audit: {slug}                ║
║  Active: {"yes" | "no"}                          ║
╚══════════════════════════════════════════════════╝

Registry
  ✅ _registry.yaml exists
  ✅ active_project: {slug}

Files
  ✅ KNOWLEDGE_CONTEXT.md    — complete
  ✅ architecture.md         — complete
  ⚠️  rules.md               — exists but anti-patterns section empty
  ⬜ roadmap.md              — missing
  ⬜ domain-glossary.md      — missing
  ⬜ integrations.md         — missing

Field Gaps (KNOWLEDGE_CONTEXT.md)
  ⚠️  deployment_context.entry_points — still placeholder
  ✅ deployment_context.stack         — filled
  ✅ business_context                 — filled

Health Score: 72/100  🟡 MEDIUM

Action Items
  1. Fill deployment_context.entry_points in KNOWLEDGE_CONTEXT.md
  2. Complete rules.md anti-patterns section
  3. Create roadmap.md — run: /update-context {slug} --file roadmap.md

Next /brainstorm will inject: stack, entry_points, business_context automatically.
```

### Health Score Bands

| Score | Band | Meaning |
|---|---|---|
| 90-100 | 🟢 HIGH | Context is comprehensive and current |
| 70-89 | 🟡 MEDIUM | Usable but has gaps; address action items |
| 0-69 | 🔴 LOW | Missing critical context; `/brainstorm` and `/define` will be less effective |

---

## Next Steps

- Gaps found → `/update-context {slug} --file <filename>`
- Project does not exist yet → `/create-context {slug}`

---

## See Also

- **Registry**: `.claude/knowledge_context/_registry.yaml`
- **Create command**: `/create-context`
- **Update command**: `/update-context`
- **Skill**: `.claude/skills/knowledge-context/SKILL.md`
