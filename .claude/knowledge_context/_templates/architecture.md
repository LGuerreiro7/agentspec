# Architecture: {Project Name}

## Stack

| Layer | Technology | Version | Notes |
|---|---|---|---|
| Language | {Python / Node / Go} | {x.x} | — |
| Framework | {FastAPI / Express / etc.} | {x.x} | {API layer} |
| Database | {PostgreSQL / MongoDB / etc.} | {x.x} | {primary store} |
| Queue / Stream | {Kafka / SQS / Pub/Sub} | — | {if applicable} |
| Infra / IaC | {Terraform / CDK / Pulumi} | {x.x} | {cloud provider} |
| Observability | {Datadog / CloudWatch / etc.} | — | — |

---

## Component Map

```text
[Component A] → [Component B] → [DB]
                     ↓
                [Queue] → [Worker] → [Storage]
```

---

## Key Architecture Decisions

| Decision | Choice | Reason |
|---|---|---|
| {Decision 1} | {Choice} | {Reason} |
| {Decision 2} | {Choice} | {Reason} |

---

## Deployment Topology

| Environment | Region | Notes |
|---|---|---|
| dev | {region} | {details} |
| staging | {region} | {details} |
| prod | {region} | {details} |

---

## Forbidden Patterns

> What NOT to do in this project.

- {Anti-pattern 1 — e.g. don't use ORM for analytical queries}
- {Anti-pattern 2}
