---
name: update-kb
description: Update an existing KB domain with validated changes — preserves local content, refreshes metadata, runs the kb-architect health score
---

# Update Knowledge Base Command

> Update an existing KB domain while preserving structure, links, and valid local content.

## Usage

```bash
/update-kb <DOMAIN>
/update-kb <DOMAIN> --topic "<TOPIC>"
/update-kb <DOMAIN> --source <library-or-doc-id>
/update-kb <DOMAIN> --since YYYY-MM-DD
```

**Examples:**
- `/update-kb dbt --topic "Fusion engine"`
- `/update-kb gcp --since 2026-01-01`
- `/update-kb spark --source spark-docs`

---

## What Happens

1. **Read current state** — load `index.md`, `quick-reference.md`, files related to the topic, and the registry entry in `_index.yaml`
2. **Detect gaps** — find placeholders, broken links, oversized files (vs limits in `_index.yaml`), and stale `MCP Validated` dates
3. **Query external sources** — prefer `context7`/`ref` MCP servers when available; use `exa`/`tavily` for recent changes, release notes, and production examples
4. **Apply incremental update** — edit only the files that need changes; never rewrite an entire domain when a topic update suffices
5. **Update metadata** — refresh `MCP Validated`, confidence scores, and the registry entry
6. **Validate health** — run the same health score the `kb-architect` uses; report final score

---

## Update Rules

- Do not rewrite an entire KB when a topic-scoped update would resolve the gap.
- Preserve local examples and decisions unless an external source proves they are obsolete.
- When removing obsolete content, record the replacement or reason in the report.
- If a command or API changed version, record both old and new when useful for the reader.
- If the update reveals a need for major restructuring, propose a plan **before** editing multiple domains.

---

## Quality Gates

```
PRE-UPDATE CHECK
├─ [ ] KB domain exists at .claude/kb/{domain}/ — if not, redirect to /create-kb
├─ [ ] At least 2 external sources consulted when changes affect APIs, commands, or syntax
├─ [ ] Local content preserved unless obsolescence proven by external source
├─ [ ] Every touched file has a current `> **MCP Validated:** YYYY-MM-DD` line
├─ [ ] Registry entry in `_index.yaml` reflects the new state
└─ [ ] Health score recorded in the final report
```

---

## Output

```text
KB Domain Updated: .claude/kb/{domain}/

Changed Files:
  - {file1}: {summary of change}
  - {file2}: {summary of change}

Stale Items Fixed:
  - {placeholder|broken-link|date}: {action taken}

External Sources:
  - {source 1}: {what was validated}
  - {source 2}: {what was validated}

Validation Score: NN/100
Residual Risks: {anything not resolved by this update}
```

---

## Next Step

Run `/refresh-stale-kbs` to audit all domains and find any other KBs that need attention.

---

## See Also

- **Agent**: `.claude/agents/architect/kb-architect.md`
- **Templates**: `.claude/kb/_templates/`
- **Registry**: `.claude/kb/_index.yaml`
- **Create new KB**: `/create-kb <domain>`
