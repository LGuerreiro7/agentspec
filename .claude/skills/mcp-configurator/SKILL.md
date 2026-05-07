---
name: mcp-configurator
description: |
  MCP server setup guide for AgentSpec T3 agents — Supabase, Exa, Upstash Context7, and Qdrant.
  Use PROACTIVELY when the user activates a T3 agent, asks about live instance access, or sees mcp__ tool calls failing.
---

# MCP Configurator

AgentSpec T3 agents use MCP servers for live instance access — real SQL execution, live docs, web search for code examples. Without MCP, T3 agents fall back to KB-only with lower confidence scores.

## Which Agents Need Which Servers

| MCP Server | Agents That Use It |
|------------|--------------------|
| `exa` | airflow-specialist, aws-deployer, aws-lambda-architect, lambda-builder, ci-cd-specialist, ai-data-engineer-cloud, ai-prompt-specialist-gcp, lakeflow-architect, lakeflow-expert, lakeflow-pipeline-builder, spark-streaming-architect, fabric-architect, all fabric-* agents |
| `upstash-context-7-mcp` | supabase-specialist, fabric-architect, all fabric-* agents |
| `claude_ai_Supabase` | supabase-specialist |
| `qdrant` (community) | qdrant-specialist |

**Start with `exa`** — it's used by 15+ agents and has the highest ROI.

## Setup: Exa (Web Search & Code Examples)

Used for live documentation lookups and production code examples.

```json
{
  "mcpServers": {
    "exa": {
      "command": "npx",
      "args": ["-y", "exa-mcp-server"],
      "env": {
        "EXA_API_KEY": "your-exa-api-key"
      }
    }
  }
}
```

Get a key at: https://exa.ai — free tier available.

## Setup: Upstash Context7 (Live Documentation)

Provides up-to-date SDK and library documentation to agents.

```json
{
  "mcpServers": {
    "upstash-context-7-mcp": {
      "command": "npx",
      "args": ["-y", "@upstash/context7-mcp"]
    }
  }
}
```

No API key required.

## Setup: Supabase (Live Instance Access)

Enables `supabase-specialist` to execute SQL, apply migrations, and deploy Edge Functions directly.

```json
{
  "mcpServers": {
    "claude_ai_Supabase": {
      "command": "npx",
      "args": [
        "-y",
        "@supabase/mcp-server-supabase@latest",
        "--access-token", "your-supabase-pat"
      ]
    }
  }
}
```

Get a personal access token: Supabase Dashboard → Account → Access Tokens.

## Setup: Qdrant (for qdrant-specialist)

```json
{
  "mcpServers": {
    "qdrant": {
      "command": "npx",
      "args": ["-y", "qdrant-mcp-server"],
      "env": {
        "QDRANT_URL": "http://localhost:6333",
        "QDRANT_API_KEY": "optional-if-local"
      }
    }
  }
}
```

## Config File Locations

| Scope | Path | Notes |
|-------|------|-------|
| Global (all projects) | `~/.claude/claude_desktop_config.json` | Available everywhere |
| Project-level | `.mcp.json` in project root | Overrides global for this project |

Project-level takes precedence.

## Full Example (all servers)

```json
{
  "mcpServers": {
    "exa": {
      "command": "npx",
      "args": ["-y", "exa-mcp-server"],
      "env": { "EXA_API_KEY": "your-key" }
    },
    "upstash-context-7-mcp": {
      "command": "npx",
      "args": ["-y", "@upstash/context7-mcp"]
    },
    "claude_ai_Supabase": {
      "command": "npx",
      "args": ["-y", "@supabase/mcp-server-supabase@latest", "--access-token", "your-pat"]
    }
  }
}
```

## Verification

After adding config, restart Claude Code, then test:

```
# Ask Claude to use exa directly:
"Use exa to find examples of DLT pipeline CDC patterns in Databricks"

# You should see mcp__exa__* tool calls in the response.
# If you see an error instead, check: npx is on PATH, API key is set.
```

## T3 Agents Without MCP

T3 agents degrade gracefully — they still work using KB patterns only. The confidence score will be lower (KB-only = 0.75 vs KB+MCP = 0.95), and agents will add a caveat to their responses. For advisory tasks this is fine; for CRITICAL-tier tasks (production DDL, IAM policies) the agent may refuse until MCP is available.
