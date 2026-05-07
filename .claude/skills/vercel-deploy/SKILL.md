---
name: vercel-deploy
description: |
  Deploy static HTML files to Vercel instantly via CLI — no auth required for preview deployments.
  Use PROACTIVELY when the user runs /share or asks to publish, host, or share an HTML page.
---

# Vercel Deploy

Deploy a single HTML file as a Vercel preview deployment. Returns a live URL and an optional claim URL for transferring to a Vercel account.

## Prerequisites

```bash
npm install -g vercel
```

If not installed, tell the user to run the above before proceeding.

## Workflow

1. Copy the target HTML file to a temp directory as `index.html`
2. Run `vercel --yes` from that directory (skips the auth prompt for preview deployments)
3. Parse stdout for the preview URL
4. Report the URL and claim URL

## Using the Bundled Script

The visual-explainer skill ships a `share.sh` helper. Use it when available:

```bash
# Project-level (when inside agentspec/)
bash .claude/skills/visual-explainer/scripts/share.sh <path-to-html-file>

# Global install
bash ~/.claude/skills/visual-explainer/scripts/share.sh <path-to-html-file>
```

## Manual Fallback

If the script is unavailable, run these steps directly:

```bash
TMPDIR=$(mktemp -d)
cp "$HTML_FILE" "$TMPDIR/index.html"
cd "$TMPDIR"
vercel --yes 2>&1
rm -rf "$TMPDIR"
```

## Output Format

After a successful deploy, report:

```
Shared successfully!

Live URL:  https://xxxxx.vercel.app
Claim URL: https://vercel.com/claim-deployment?code=...
```

The claim URL is optional — it lets the user transfer ownership to their Vercel account.

## Notes

- Preview deployments are **public** — warn the user if the HTML contains sensitive data
- Default retention is ~30 days per Vercel's policy
- Each `/share` creates a new unique URL; old ones remain valid until they expire
- No Vercel account, API key, or login is required for preview deployments
