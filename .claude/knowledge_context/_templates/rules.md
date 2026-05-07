# Rules: {Project Name}

## Code Conventions

- {Convention 1 — e.g. snake_case for variables and functions}
- {Convention 2 — e.g. PascalCase for classes}
- {Convention 3 — e.g. type hints required in Python}
- {Convention 4 — e.g. no magic numbers, always use named constants}

---

## File & Module Organization

- {Rule 1 — e.g. one file per responsibility}
- {Rule 2 — e.g. models in `src/models/`, handlers in `src/handlers/`}

---

## Branch & PR Rules

- {Rule 1 — e.g. `feat/*` for new features}
- {Rule 2 — e.g. `fix/*` for fixes}
- {Rule 3 — e.g. PR requires at least 1 reviewer before merge}
- {Rule 4 — e.g. squash merge to keep history clean}

---

## Testing Requirements

- {Rule 1 — e.g. minimum 80% coverage on business modules}
- {Rule 2 — e.g. unit tests required for transformation functions}
- {Rule 3 — e.g. integration tests for every HTTP route}

---

## Security Guardrails

- {Rule 1 — e.g. no secrets in code, use Vault / Secret Manager}
- {Rule 2 — e.g. no logging of sensitive data (PII)}
- {Rule 3 — e.g. validate input at every external boundary}

---

## Anti-Patterns (forbidden in this project)

| Anti-Pattern | Reason | Alternative |
|---|---|---|
| {Forbidden pattern 1} | {Why it's a problem} | {What to use instead} |
| {Forbidden pattern 2} | {Why it's a problem} | {What to use instead} |

---

## Tooling Standards

| Tool | Purpose | Config File |
|---|---|---|
| {linter} | {formatting / lint} | {.pylintrc / .eslintrc} |
| {formatter} | {formatting} | {pyproject.toml / .prettierrc} |
| {test runner} | {tests} | {pytest.ini / jest.config.js} |
