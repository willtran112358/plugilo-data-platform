# plugilo Data Lead — Technical Assessment Deliverables

Submission for the **Data Lead Technical Assessment** (8–10 hours).  
Designs the end-to-end data platform for plugilo's partner product/content ingestion system.

---

## Quick start

**CTO / Product fast path:** [`../docs/09-proposed-solution-deep-dive.md`](../docs/09-proposed-solution-deep-dive.md) — plugilo.com screenshots, 8-step *why* table, stakeholder cheat sheet (bundled images + SVG, no CDN).

| Deliverable | Location |
|-------------|----------|
| **Architecture document (6–10 pages)** | [`architecture-document.md`](architecture-document.md) |
| **ERD / schema diagrams** | [Scenario 2 HTML](scenarios/02-data-modeling-schema.html) · [`schemas/product-v1.json`](schemas/product-v1.json) · [`../docs/08-database-design.md`](../docs/08-database-design.md) |
| **Ingestion workflow diagram** | [Scenario 3 HTML](scenarios/03-ingestion-pipeline.html) |
| **Search indexing plan** | Architecture doc §5 · [Scenario 1 HTML](scenarios/01-end-to-end-architecture.html) |
| **Scalability & partitioning** | [Scenario 5 HTML](scenarios/05-scalability-partitioning.html) |
| **Governance & data quality** | [Scenario 4 HTML](scenarios/04-governance-quality.html) |
| **API definitions** | [`api-specifications.md`](api-specifications.md) · [`openapi.yaml`](openapi.yaml) |
| **Change propagation** | [Scenario 6 HTML](scenarios/06-sync-change-propagation.html) |

### Viewing HTML diagrams

Open any file in `scenarios/` in a browser (Chrome, Edge, Safari). Diagrams use [Mermaid.js](https://mermaid.js.org) via CDN — requires internet on first load. Layout is mobile-responsive.

```bash
# Example — Windows
start assessment/scenarios/01-end-to-end-architecture.html
```

---

## Scenario index (6 scenarios)

| # | Topic | Time | HTML |
|---|-------|------|------|
| 1 | End-to-End Data Architecture | 2h | [`01-end-to-end-architecture.html`](scenarios/01-end-to-end-architecture.html) |
| 2 | Data Modeling & Schema Design | 1.5–2h | [`02-data-modeling-schema.html`](scenarios/02-data-modeling-schema.html) |
| 3 | Ingestion Pipeline & Workflow | 1.5–2h | [`03-ingestion-pipeline.html`](scenarios/03-ingestion-pipeline.html) |
| 4 | Quality, Governance & Observability | 1–1.5h | [`04-governance-quality.html`](scenarios/04-governance-quality.html) |
| 5 | Scalability, Partitioning & Storage | 1h | [`05-scalability-partitioning.html`](scenarios/05-scalability-partitioning.html) |
| 6 | Data Synchronization & Change Propagation | 45–60m | [`06-sync-change-propagation.html`](scenarios/06-sync-change-propagation.html) |

API requirements (Scenario 7 in brief) are covered in [`api-specifications.md`](api-specifications.md).

---

## Assumptions

1. **plugilo domain:** Product = Card; Partner = OEM/distributor/publisher tenant; Stacks are app-layer collections over Cards.
2. **PostgreSQL** is operational SoT — architecture is evolutionary, not a greenfield rewrite.
3. **Content Factory 1** (DCI group) feeds converge with direct partner APIs into one Bronze path.
4. **Stack (hypothesis):** PostgreSQL, MongoDB, Redis, Elasticsearch, Qdrant, Kafka, S3 — validated in discovery week 1.
5. **Scale target:** 50M+ products, 10K peak upserts/min, 5K+ search QPS within 18 months.
6. **Freshness SLOs:** P0 Prime &lt; 1h · P1 &lt; 6h · P2 &lt; 24h (source → search/vector).
7. **Multi-cloud:** AWS primary (US); Azure reference for EU/DCI — portable dbt + OpenMetadata.
8. **Compliance:** GDPR erasure across Bronze, ES, Qdrant; SOC 2 readiness for enterprise OEMs.
9. **Not internal docs:** Based on public plugilo.com product, DCI filings, and typical B2B content-network patterns.

---

## Supporting code samples

Reference implementations in [`../samples/proposed/`](../samples/proposed/):

- `card_pipeline_sample.py` — Silver upsert + ES bulk
- `api_webhook_ingest.py` — Idempotent partner webhook
- `dq_contract.sql` — Data quality contract tests
- `airflow_card_freshness_dag.py` — Orchestration + SLO sensors
- `qdrant_card_upsert.py` — Vector index sync

---

## Evaluation alignment

| Criterion | Weight | Primary artifacts |
|-----------|--------|-------------------|
| Data Architecture | 30% | Scenario 1, architecture doc §2 |
| ETL & Pipeline Design | 20% | Scenario 3, samples |
| Data Modeling | 20% | Scenario 2, schemas |
| Performance & Scaling | 15% | Scenario 5 |
| Governance & Quality | 10% | Scenario 4, dq_contract.sql |
| Communication | 5% | HTML diagrams, this README |

---

*Submitted by Will Tran — May 2026*
