# plugilo — Architecture deliverables

End-to-end data platform design for partner product/content ingestion, Cards, search, and AI services.

---

## Quick start

| Deliverable | GitHub (recommended) | Optional local HTML |
|-------------|----------------------|---------------------|
| **Architecture document** | [`architecture-document.md`](architecture-document.md) | — |
| **6 scenario diagrams** | [`scenarios/README.md`](scenarios/README.md) → `*.md` | [`scenarios/*.html`](scenarios/) |
| **ERD / JSON schemas** | [`schemas/README.md`](schemas/README.md) · [`product-v1.json`](schemas/product-v1.json) | — |
| **Executive deep dive** | [`../docs/09-proposed-solution-deep-dive.md`](../docs/09-proposed-solution-deep-dive.md) | — |
| **API definitions** | [`api-specifications.md`](api-specifications.md) · [`openapi.yaml`](openapi.yaml) | — |

**Scenarios on GitHub:** open [`scenarios/01-end-to-end-architecture.md`](scenarios/01-end-to-end-architecture.md) — Mermaid renders in the repo UI.

**Schemas on GitHub:** open [`schemas/README.md`](schemas/README.md) for ERD + field table; [`product-v1.json`](schemas/product-v1.json) for the ingest contract.

---

## Scenario index

| # | Topic | Markdown |
|---|-------|----------|
| 1 | End-to-end architecture | [`scenarios/01-end-to-end-architecture.md`](scenarios/01-end-to-end-architecture.md) |
| 2 | Data modeling & schema | [`scenarios/02-data-modeling-schema.md`](scenarios/02-data-modeling-schema.md) |
| 3 | Ingestion pipeline | [`scenarios/03-ingestion-pipeline.md`](scenarios/03-ingestion-pipeline.md) |
| 4 | Governance & quality | [`scenarios/04-governance-quality.md`](scenarios/04-governance-quality.md) |
| 5 | Scalability & partitioning | [`scenarios/05-scalability-partitioning.md`](scenarios/05-scalability-partitioning.md) |
| 6 | Sync & change propagation | [`scenarios/06-sync-change-propagation.md`](scenarios/06-sync-change-propagation.md) |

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
9. Based on public [plugilo.com](https://www.plugilo.com), DCI filings, and typical B2B content-network patterns.

---

## Code samples

[`../samples/proposed/`](../samples/proposed/) — pipeline, webhook, DQ, Airflow, Qdrant, RAG chunker.

---

*May 2026*
