---
name: git-workflow
description: |
  Conventional commits, branch naming, GitHub PR creation via gh CLI, and CodeRabbit review integration.
  Use PROACTIVELY when the user asks to commit, push, create a PR, or runs /create-pr.
---

# Git Workflow

Enforces consistent git hygiene for AgentSpec projects. Always uses conventional commits and `gh pr create`.

## Conventional Commit Format

```
<type>(<scope>): <short description — 72 chars max>

<body — what changed and why, bullet points>

Co-Authored-By: Claude <noreply@anthropic.com>
```

### Types

| Type | When |
|------|------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `refactor` | Restructure with no behavior change |
| `docs` | Documentation only |
| `test` | Tests added or changed |
| `chore` | Build, deps, CI/CD |
| `perf` | Performance improvement |
| `ci` | CI/CD pipeline changes |

### AgentSpec Scopes

| Scope | Path |
|-------|------|
| `agents` | `.claude/agents/**` |
| `commands` | `.claude/commands/**` |
| `skills` | `.claude/skills/**` |
| `kb` | `.claude/kb/**` |
| `sdd` | `.claude/sdd/**` |
| `plugin` | `plugin/**` |
| `scripts` | `scripts/**` |
| `tests` | `tests/**` |
| `infra` | `terraform/**` |
| `ci` | `.github/**` |

## Branch Naming

```
<type>/<short-description-in-kebab-case>
```

Examples:
- `feat/mcp-configurator-skill`
- `fix/agent-router-drift`
- `docs/kb-supabase-domain`
- `refactor/agents-standardize-t3`

**Never commit directly to `main`.**

## Step-by-Step PR Flow

### 1. Understand the change

```bash
git status
git diff --stat
git log origin/main..HEAD --oneline
```

### 2. Stage files explicitly

```bash
# Stage specific files — never blindly stage everything
git add .claude/skills/vercel-deploy/SKILL.md
git add .claude/skills/git-workflow/SKILL.md
```

Check `git status` confirms no sensitive files (.env, keys, credentials) are staged.

### 3. Commit with conventional format

```bash
git commit -m "$(cat <<'EOF'
feat(skills): add vercel-deploy and git-workflow skills

- vercel-deploy unblocks the /share command (no-auth preview deployments)
- git-workflow enforces conventional commits and gh pr create flow

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

### 4. Push branch

```bash
git push -u origin <branch-name>
```

### 5. Create PR

```bash
gh pr create \
  --title "feat(skills): add vercel-deploy and git-workflow" \
  --body "$(cat <<'EOF'
## Summary
- Add vercel-deploy skill to unblock the /share command
- Add git-workflow skill to enforce consistent PR hygiene

## Test Plan
- [ ] Run /share on a generated HTML file, verify live URL returned
- [ ] Run /create-pr on a feature branch, verify description structure

## Breaking Changes
None
EOF
)"
```

For draft PRs: add `--draft` flag.

## Pre-PR Review (`--review` flag)

When `/create-pr --review` is invoked:

```bash
source ~/.zshrc && coderabbit review --plain 2>&1
```

| Result | Action |
|--------|--------|
| Critical issues | STOP — show issues, do not create PR |
| Errors | Warn user, ask to continue or fix first |
| Warnings only | Proceed, include warnings in PR body |
| Clean | Proceed immediately |

## Pre-flight Checklist

```
[ ] Branch is not main
[ ] git status shows no untracked sensitive files
[ ] Commit message uses conventional format
[ ] PR title is under 72 chars
[ ] PR body explains WHY, not just WHAT
[ ] Test plan has at least 2 actionable steps
[ ] Breaking changes documented or marked "None"
```

## Anti-Patterns

| Never | Instead |
|-------|---------|
| `git add -A` without reviewing status | Stage files explicitly by name |
| Commit directly to `main` | Create a feature branch first |
| Vague message like "update stuff" | Use conventional format with scope |
| Empty test plan in PR body | At least 2 specific, actionable steps |
| Force-push to `main` | Never — create a PR instead |
