# 90-day grow plan — Data Leader @ plugilo

Mục tiêu: **Listen → Stabilize → Scale AI data** — align CTO, Product, AI team. Format giống "day 1 book" outcome: có **metrics**, **roadmap**, **team rituals**.

---

## North-star metrics (đề xuất OKR Q1)

| Metric | Baseline (hypothesis) | Day 90 target |
|--------|----------------------|---------------|
| **Card freshness SLO** (% cards updated <24h of source change) | TBD week 2 | **≥95%** critical SKUs |
| **Pipeline success rate** (daily batch + streaming) | TBD | **≥99.5%** |
| **DQ critical violations** (blocking) | TBD | **<0.1%** rows / day |
| **P95 ingest-to-search latency** (source → ES/Qdrant) | TBD | **<2h** batch; **<15m** priority stream |
| **Cloud data cost / 1M card updates** | TBD | **-15%** via partition + compaction |
| **RAG eval pass rate** (golden Q&A set) | TBD | **≥80%** grounded answers |

---

## Phase 0 — Days 1–14: Discover & quick wins

| Week | Focus | Deliverables |
|------|-------|--------------|
| 1 | Stakeholder map: CTO, SA, PO, AI, DE/DA/DS | Architecture **as-is** diagram; system inventory |
| 1 | Access: cloud, repos, Airflow, ES, Mongo, prod read-only | Runbook onboarding doc |
| 2 | **Top 3 pain interviews** (product, support, AI) | Prioritized pain backlog |
| 2 | Fix **one** chronic failure (flaky DAG / schema drift) | Postmortem + test in CI |

**Questions to ask CTO day 1:**
- System of record cho **product truth**? PIM vs plugilo DB?  
- AWS vs Azure **primary** region? GDPR data residency?  
- AI stack: model host, vector DB choice, eval ownership?  

---

## Phase 1 — Days 15–45: Foundation (governance + observability)

| Initiative | Actions |
|------------|---------|
| **Data catalog** | OpenMetadata / Glue / DataHub — register top 50 datasets |
| **Lineage** | DAG task → dataset; card_id lineage to source feed |
| **Contracts** | JSON schema + **dbt tests** / GE on `card`, `product`, `stack` |
| **PII / GDPR** | Tag fields; RBAC; retention policies; DPIA checklist |
| **Observability** | Freshness monitors, anomaly on row count, PagerDuty routing |
| **SOC 2 prep** | Access reviews, encryption at rest, audit logs for admin |

**Hiring / team:** 1:1 với mỗi DE/DA/DS; skills matrix; định nghĩa **on-call** rotation nhẹ.

---

## Phase 2 — Days 46–75: Platform hardening

| Initiative | Actions |
|------------|---------|
| **Medallion lake** | Bronze raw feeds → Silver conformed `dim_card` / `fact_card_version` → Gold analytics |
| **Streaming** | Kafka (or Kinesis) for **card update events**; CDC from OLTP if Postgres |
| **Search** | ES index lifecycle; reindex strategy; synonym/attribute mapping |
| **Cost** | S3 lifecycle, BQ/Redshift slot tuning, Spark job rightsizing |
| **CI/CD** | IaC for buckets, IAM least-privilege, ephemeral dev stacks |

---

## Phase 3 — Days 76–90: AI-ready & roadmap H2

| Initiative | Actions |
|------------|---------|
| **RAG pipeline v1** | Chunk cards → embeddings → Qdrant/Pinecone; metadata filters (brand, locale) |
| **Eval harness** | Golden questions from product advisors; regression on prompt/model change |
| **Feature store (optional)** | Popularity, click-through, partner tier — feed ranking |
| **Roadmap H2** | Present **3 horizons** to leadership: reliability, intelligence, monetization (API metering) |

---

## Weekly rituals

| Ritual | Cadence | Purpose |
|--------|---------|---------|
| Data platform standup | 3×/week | Blockers, incidents |
| DQ review | Weekly | Trend violations |
| Cost office hours | Biweekly | FinOps with eng |
| Demo to Product/AI | Monthly | Show lineage + RAG quality |

---

## Skills you grow (personal)

| Skill | How |
|-------|-----|
| **German business context** | Đọc DCI investor updates; hiểu Prime Partnership sales motion |
| **LLM ops** | Own eval set; partner with AI lead — không cần train foundation model |
| **Executive communication** | 1-pager/month cho CTO: metrics, risks, asks |

---

## Red lines (đừng hứa day 90)

- Full SOC 2 Type II certification (chỉ **readiness**)  
- Zero-cost cloud — chỉ **optimized**  
- Replace entire stack in 90 days — **evolutionary** architecture  
