---
name: update-context
description: Update one or more context files for an existing project — full file or targeted section
---

# Update Context Command

> Update existing project context files. Supports full-file edits or targeted section changes, with cascade detection for in-progress SDD features.

## Usage

```bash
/update-context <slug>
/update-context <slug> --file <filename>
/update-context <slug> --file architecture.md
/update-context <slug> --set-active
```

**Examples:**
- `/update-context my-api`
- `/update-context data-platform --file architecture.md`
- `/update-context mobile-app --file rules.md`
- `/update-context my-api --set-active`

---

## What Happens

1. **Load current state**
   - Read `_registry.yaml` and verify the slug exists
   - If `--file` was specified: load only that file
   - If not specified: load `KNOWLEDGE_CONTEXT.md` and ask which file to update

2. **Identify changes**
   - Show current content of the file(s)
   - Ask what needs to be updated (field, section, or full file)
   - Classify impact:
     - **Additive** — adds a new field, no downstream effect
     - **Modifying** — changes an existing field, may affect interpretation
     - **Architectural** — changes stack, structure, or core decisions

3. **Apply update**
   - Edit the specified fields/sections
   - Update the `Last Updated: YYYY-MM-DD` line in `KNOWLEDGE_CONTEXT.md`
   - If `--set-active` was passed, update `active_project` in `_registry.yaml`

4. **Cascade check**
   - If `deployment_context` or stack changed: warn that in-progress features (BRAINSTORM/DEFINE/DESIGN) may need `/iterate`

5. **Report**
   - List modified fields
   - Flag whether a cascade was detected

---

## Quality Gates

```
PRE-UPDATE CHECK
├─ [ ] Slug exists in _registry.yaml
├─ [ ] Architectural changes confirmed by user before applying
├─ [ ] Last Updated field bumped on every edit to KNOWLEDGE_CONTEXT.md
└─ [ ] Cascade warning emitted when deployment_context changes
```

---

## Output

```text
Knowledge Context Updated: .claude/knowledge_context/{slug}/

Changes:
  ✅ {filename} — {changed fields}

Last Updated: YYYY-MM-DD

Cascade Warning (if applicable):
  ⚠️  deployment_context changed — review in-progress BRAINSTORM/DEFINE/DESIGN with /iterate
```

---

## Next Step

`/check-context {slug}` — to confirm the context is complete after the update.

---

## See Also

- **Registry**: `.claude/knowledge_context/_registry.yaml`
- **Iterate command**: `.claude/commands/workflow/iterate.md`
- **Skill**: `.claude/skills/knowledge-context/SKILL.md`
