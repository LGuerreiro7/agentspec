---
name: refresh-stale-kbs
description: Audit all KB domains for staleness signals and route each stale domain through /update-kb
---

# Refresh Stale Knowledge Bases Command

> Identify outdated KBs and trigger `/update-kb` for each impacted domain.

## Usage

```bash
/refresh-stale-kbs
/refresh-stale-kbs --domain <DOMAIN>
/refresh-stale-kbs --max-age-days 90
/refresh-stale-kbs --dry-run
```

**Examples:**
- `/refresh-stale-kbs --max-age-days 120`
- `/refresh-stale-kbs --domain lakeflow --dry-run`
- `/refresh-stale-kbs --dry-run` (full audit, no edits)

---

## Staleness Signals

A KB is a candidate for update when **any** of these is true:

| Signal | Default Criterion | Action |
|---|---|---|
| `MCP Validated` is old | > 90 days | Call `/update-kb <domain>` |
| Header has no validation date | Missing line | Call `/update-kb <domain>` |
| Template placeholder leaked | File contains `{{...}}` | Call `/update-kb <domain>` |
| Broken internal link | Any link doesn't resolve | Fix during update |
| Registry mismatch | File exists but isn't in `_index.yaml`, or vice versa | Update registry |
| External source changed | Release notes show breaking changes since last validation | Call `/update-kb <domain> --topic "<change>"` |
| File over size limit | Concept > 150 lines, pattern > 200 lines, quick-reference > 100 lines | Call `/update-kb <domain>` to split or compress |

---

## What Happens

1. **Audit structure** — list all domain directories under `.claude/kb/*/` (skip `_templates/`)
2. **Compute age** — read `MCP Validated` dates from `index.md`, `quick-reference.md`, and topic files
3. **Health check** — scan for placeholders, broken links, registry mismatches, oversized files
4. **External signal scan** — query MCP/web sources for recent releases or breaking changes
5. **Prioritize queue** — order by risk: breaking changes first, then missing validation, then age, then links
6. **Execute updates** — for each stale domain, invoke the `/update-kb` flow
7. **Report** — split results into Updated / Skipped / Blocked with residual risks

---

## Dry Run

With `--dry-run`, do not edit any files. Produce only the audit report:

```text
Stale KBs:
- {domain}: {reason}, recommended `/update-kb {domain} {flags}`

Fresh KBs:
- {domain}: latest MCP date {YYYY-MM-DD}

Blocked:
- {domain}: {missing source | conflict | requires user decision}
```

---

## Quality Gates

```
PRE-REFRESH CHECK
├─ [ ] Audit covers 100% of domains in .claude/kb/ (excluding _templates/)
├─ [ ] Domains with breaking changes are prioritized first
├─ [ ] Conflicts between external sources are recorded, not auto-resolved
├─ [ ] --dry-run never modifies files
└─ [ ] Final report separates Updated / Skipped / Blocked
```

---

## Output

```text
Refresh Complete:

Updated: N domains
  - {domain1}: {what changed}
  - {domain2}: {what changed}

Skipped (fresh): N domains
  - {domain3}: validated {YYYY-MM-DD}, no signals

Blocked (require decision): N domains
  - {domain4}: {reason — conflict / missing source / scope question}

Residual Risks: {anything that needs follow-up}
```

---

## Next Step

- For domains identified as missing during audit: `/create-kb <domain>`
- For specific blocked domains: address the listed issue and re-run

---

## See Also

- **Agent**: `.claude/agents/architect/kb-architect.md`
- **Templates**: `.claude/kb/_templates/`
- **Registry**: `.claude/kb/_index.yaml`
- **Update single domain**: `/update-kb <domain>`
- **Create new domain**: `/create-kb <domain>`
