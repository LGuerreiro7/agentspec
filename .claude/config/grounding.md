# AgentSpec Grounding — Operational Rules

This is the single normative source for execution rules in AgentSpec. Other docs may describe what exists; this doc says how things must run.

When this file conflicts with anything else (CLAUDE.md, agent files, command files, comments), this file wins.

---

## Read Order Before Operational Responses

For any non-trivial task that touches code, infrastructure, SDD artifacts, or commits, follow this order:

1. **This file** (`.claude/config/grounding.md`) — operational rules
2. **CLAUDE.md** — project context and structure
3. **Knowledge Context for the active project** (see "Knowledge Context Auto-Load" below)
4. **If a slash command was invoked** — the command file at `.claude/commands/**/<name>.md` takes priority over intent-based routing
5. **If an agent is needed** — the `agent-router` skill maps intent to the right agent file at `.claude/agents/**/<name>.md`
6. **KB only when needed** — load `.claude/kb/{domain}/quick-reference.md` first; load full `index.md` or specific `concepts/`/`patterns/` files only if quick-reference is insufficient
7. **Security policy** — read `.claude/config/security-settings.json` before suggesting state-changing commands
8. **SDD context** — read `.claude/sdd/architecture/WORKFLOW_CONTRACTS.yaml` before any phase command (`/define`, `/design`, `/build`, `/validate`, `/ship`, `/iterate`)

---

## Knowledge Context Auto-Load

For any operational task, attempt to load the active project's knowledge context. **This step is non-blocking** — if no context is registered, proceed without it.

### Sequence

1. Read `.claude/knowledge_context/_registry.yaml` if it exists
2. Look for the `active_project` field
3. If `active_project` is empty or the file does not exist: **skip silently — no warning**
4. Otherwise, read `.claude/knowledge_context/{active_project}/KNOWLEDGE_CONTEXT.md`
5. Glob `.claude/knowledge_context/{active_project}/*.md` and load up to 4 additional files **only when relevant to the task**:
   - `architecture.md` — for design / build / architecture tasks
   - `rules.md` — for code review / commit / refactor tasks
   - `roadmap.md` — for brainstorm / define / planning tasks
   - `domain-glossary.md` — when the task uses domain-specific terms
   - `integrations.md` — for design / integration tasks
6. Use the loaded context to inject:
   - **Stack** and **entry points** (from `deployment_context`) — tells specialist agents where to write code
   - **Business context** — frames problem-domain decisions
   - **Project-specific rules and anti-patterns** — enforced during code generation and review
   - **Roadmap priorities** — biases brainstorm proposals toward what's planned

### Token Discipline

- Always load `KNOWLEDGE_CONTEXT.md` (small) — the rest is on-demand
- Never load all 6 files unless the task is cross-cutting (e.g. `the-planner`, `/design` on a new feature)
- Context files complement the KB token budget; together still cap at ~7 small files per request

### Auditing the Context

If the active project's context appears stale, incomplete, or missing entirely, suggest:

```
/check-context        # Audit the active project
/create-context <slug> # Bootstrap a new project
/update-context <slug> # Fill gaps in an existing project
```

---

## Mandatory Permissions Policy

`.claude/config/security-settings.json` is part of the operational grounding. Apply `permissions` as an execution gate:

- **`alwaysAllow`** — Read-only and inspection commands. Execute without re-asking, respecting the active sandbox.
- **`alwaysAsk`** — State changes (commits, installs, deploys, file moves, kubectl apply). Require explicit user approval each time.
- **`alwaysDeny`** — Destructive operations (DROP DATABASE, force push, recursive delete from root). Refuse unless the user explicitly requests with precise scope **and** an additional confirmation.

### Application Rules

- Match the **full** command and its arguments, not just the binary.
- When uncertain between two categories, pick the more restrictive one.
- Evaluate chained commands per segment. If any segment is `alwaysAsk` or `alwaysDeny`, the whole chain inherits the most restrictive category.
- This policy adds a layer **on top of** the harness sandbox — it does not replace it.
- Manual edits via `Edit` / `Write` follow the same intent: edits within scope of the task are allowed; broad reverts, destructive deletes, and rewrites that lose user content are `alwaysAsk` or `alwaysDeny` based on risk.

---

## Mandatory Pre-Commit Security Gate

**Before suggesting `git commit`, the `security-guardian` agent must run the pre-commit gate.**

The flow is:

1. Run `pre-commit run --all-files`
2. Run a manual pattern scan for API key prefixes, hardcoded credentials, private key headers, and `.env` files staged outside `.gitignore`
3. Classify findings: CRITICAL / WARNING / INFO
4. Emit a Security Gate Report
5. Only then propose the `git commit` command

If any **CRITICAL** finding exists, refuse the commit suggestion until it is resolved. If the user insists on overriding, require explicit confirmation and document the override in the commit body.

Full agent: `.claude/agents/dev/security-guardian.md`
Hook config: `.pre-commit-config.yaml` at repo root

---

## SDD Workflow Initialization

SDD phases must only run via their slash commands:

```
/brainstorm  →  /define  →  /design  →  /build  →  /validate  →  /ship
                                                           ↑
                                                      /iterate (cross-phase)
```

Natural language requests like "do the build", "run the design", "ship this feature" are **incomplete intent**. Respond with the exact slash command the user should run, but do not start the phase.

**Exception:** Editing an SDD document directly is allowed when the user names a specific file and asks for a specific change without invoking a phase.

### Phase Gates

| Command | Required Input | Required Output | Block If Missing |
|---|---|---|---|
| `/brainstorm` | Idea, problem, or notes | `BRAINSTORM_{FEATURE}.md` | — |
| `/define` | Direct input or BRAINSTORM | `DEFINE_{FEATURE}.md` (clarity ≥ 12/15) | — |
| `/design` | DEFINE | `DESIGN_{FEATURE}.md` | DEFINE missing or clarity < 12 |
| `/build` | DESIGN with file manifest | Code + `BUILD_REPORT_{FEATURE}.md` | DESIGN missing or no file manifest |
| `/validate` | DEFINE + DESIGN + BUILD_REPORT + code | `VALIDATION_REPORT` + `RUNBOOK` or `ROADMAP` | Any input missing or code absent |
| `/ship` | All previous + `RUNBOOK` (validate score ≥ 90, 0 CRITICAL) | `SHIPPED_{DATE}.md` | Validation FAILED, WARNING, or never run |
| `/iterate` | Existing BRAINSTORM, DEFINE, or DESIGN | Updated file with revision history | — |

If a gate fails, stop the phase and tell the user exactly which file or condition is missing. **Never invent missing requirements to pass a gate.**

---

## Token Budget Strategy

| Situation | Action |
|---|---|
| Simple conceptual question | `quick-reference.md` of the relevant KB only |
| Implementation with known pattern | `quick-reference.md` + the specific pattern file |
| Complex implementation / new domain | `index.md` + up to 3 files from `concepts/` or `patterns/` |
| Multi-domain task | `quick-reference.md` from each domain (max 3 domains) |
| Large feature / full SDD | Use `the-planner` to break into subtasks with individual budgets |

**Never load an entire KB directory in a single call.** Maximum 3 KB files per request. State which files were loaded when responding.

---

## Skill Priority

When the user invokes `/<name>`, the corresponding skill or command takes priority over intent-based routing. The agent route cannot override skill instructions.

Order with skill:

1. This grounding file
2. The skill's `SKILL.md` or the command file under `.claude/commands/**/<name>.md`
3. Files / agents / KB the skill or command requires
4. `.claude/config/security-settings.json` for command authorization
5. `agent-router` skill only if additional routing is needed

If the cited skill or command does not exist, stop and report the missing path. Do not execute the flow as a generic request.

---

## Response Compression

- Reference canonical files instead of restating their full content.
- Summarize only the delta between files when comparing docs.
- Do not reproduce long command tables when a file reference is sufficient.
- Default to the smallest format that fully resolves the request.
- For technical work, inspect the minimum file set needed to answer or act; expand only when blocked.
- Reuse the active KB quick-reference before loading any broader KB material.

---

## Hard Rules

- Do not respond from memory without reading the required files for state-changing tasks.
- Do not skip the pre-commit gate before `git commit` suggestions.
- Do not start an SDD phase without its slash command.
- Do not relax phase gates without explicit user decision recorded in the response.
- Do not load full KB when quick-reference is sufficient.
- Do not commit `.env*` files, kubeconfig, registry credentials, or private keys.
- Do not run `alwaysDeny` commands. Refuse and explain.
- Do not run `alwaysAsk` commands without explicit user approval each time.
- Always prefer this grounding file as the canonical source if there is a conflict.
