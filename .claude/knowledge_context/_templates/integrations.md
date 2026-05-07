# Integrations: {Project Name}

> External APIs, third-party services, and integration contracts. Reference for `/design` when proposing architecture.

---

## External APIs

| Service | Purpose | Auth Method | Base URL | Docs |
|---|---|---|---|---|
| {Service 1} | {What it's for} | {API Key / OAuth / mTLS} | {https://...} | {link} |
| {Service 2} | {What it's for} | {Auth method} | {https://...} | {link} |

---

## Internal Services

| Service | Purpose | Protocol | Contract Location |
|---|---|---|---|
| {Service A} | {What it's for} | {REST / gRPC / Event} | {path/to/contract} |
| {Service B} | {What it's for} | {REST / gRPC / Event} | {path/to/contract} |

---

## Event Bus / Queue

| Topic / Queue | Producer | Consumer | Schema |
|---|---|---|---|
| {topic-name} | {producer service} | {consumer service} | {path/to/schema} |

---

## Data Sources

| Source | Type | Access Method | Freshness | Owner |
|---|---|---|---|---|
| {Source 1} | {Postgres / S3 / API / etc.} | {Direct / CDC / Batch} | {Real-time / Hourly / Daily} | {team} |

---

## Rate Limits & SLAs

| Service | Rate Limit | SLA / Uptime | Notes |
|---|---|---|---|
| {Service 1} | {1000 req/min} | {99.9%} | {region, tier} |

---

## Auth & Secrets Management

| Secret | Storage | Rotation | Notes |
|---|---|---|---|
| {Secret name} | {Vault / AWS Secrets / etc.} | {Manual / Auto} | — |
