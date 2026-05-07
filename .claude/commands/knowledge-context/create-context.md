---
name: create-context
description: Scaffold a complete knowledge context for a new project from templates and register it
---

# Create Context Command

> Bootstrap the per-project knowledge context. Copies all templates, registers the project in `_registry.yaml`, and optionally sets it as the active project.

## Usage

```bash
/create-context <slug>
/create-context <slug> --name "<Project Name>"
/create-context <slug> --set-active
```

**Examples:**
- `/create-context my-api`
- `/create-context data-platform --name "Data Platform v2" --set-active`
- `/create-context mobile-app --name "Mobile App"`

---

## What Happens

1. **Validate prerequisites**
   - Verify `.claude/knowledge_context/_templates/` exists
   - If `_registry.yaml` is missing, create it with the base structure
   - If the slug already exists, ask before overwriting

2. **Normalize slug**
   - Convert to `kebab-case`
   - Examples: `My Project` → `my-project`, `DATA_PLATFORM` → `data-platform`

3. **Scaffold directory**
   - Create `.claude/knowledge_context/{slug}/`
   - Copy all files from `.claude/knowledge_context/_templates/`
   - Replace `{Project Name}` and `{slug}` placeholders in copied files

4. **Register project**
   - Add an entry to `_registry.yaml` with `slug`, `name`, `created_at`, `context_files`
   - If `--set-active` was passed, update `active_project: {slug}`

5. **Report**
   - List created files
   - Flag the required fields the user must fill in `KNOWLEDGE_CONTEXT.md`

---

## Quality Gates

```
PRE-CREATE CHECK
├─ [ ] Slug is in kebab-case
├─ [ ] Slug does not overwrite an existing context (or user confirmed overwrite)
├─ [ ] All required templates exist in _templates/
└─ [ ] _registry.yaml is updated atomically (don't leave half-state)
```

---

## Output

```text
Knowledge Context Created: .claude/knowledge_context/{slug}/

Files:
  ✅ KNOWLEDGE_CONTEXT.md    ← fill in: deployment_context, business_context
  ✅ architecture.md         ← fill in: stack, components
  ✅ rules.md                ← fill in: conventions, guardrails
  ✅ roadmap.md              ← fill in: milestones, current phase
  ✅ domain-glossary.md      ← fill in: entities, terms
  ✅ integrations.md         ← fill in: external APIs, contracts

Registry: .claude/knowledge_context/_registry.yaml
Active Project: {slug} (if --set-active was used) | unchanged (otherwise)

Next: fill KNOWLEDGE_CONTEXT.md with deployment_context before running /brainstorm
```

---

## Next Step

`/check-context {slug}` — to audit what still needs to be filled in.

---

## See Also

- **Templates**: `.claude/knowledge_context/_templates/`
- **Registry**: `.claude/knowledge_context/_registry.yaml`
- **Skill**: `.claude/skills/knowledge-context/SKILL.md`
