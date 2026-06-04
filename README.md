<p align="center">
  <img src="docs/assets/plugilo-hero-banner.svg" alt="plugilo — Data Platform Architecture" width="720"/>
</p>

# plugilo — Data Platform Architecture (Data Lead Assessment)

**Technical assessment submission** for plugilo Data Lead role — scalable multi-tenant data platform for partner product/content ingestion, Cards, search, and AI downstream services.

| Meta | Value |
|------|-------|
| **Product** | [plugilo.com](https://www.plugilo.com) — Cards, Stacks, verified source content network |
| **Assessment** | Data Lead Technical Assessment (8–10h) |
| **Stack (hypothesis)** | PostgreSQL, MongoDB, Redis, Elasticsearch, Qdrant, Kafka, S3 |

<p align="center">
  <img src="docs/assets/product/hero-section.webp" alt="plugilo product — Save anything, share with anyone" width="640"/>
</p>

> **For CTO / Product / Ops:** Start with [`docs/09-proposed-solution-deep-dive.md`](docs/09-proposed-solution-deep-dive.md) — product screenshots, static diagrams, and **why** for each pipeline step (GitHub-safe assets, no hotlinks).

---

## Proposed solution at a glance

<p align="center">
  <img src="docs/assets/data-platform-8-steps.svg" alt="Eight-step proposed data platform" width="800"/>
</p>

| # | Step | Why (one line) |
|---|------|----------------|
| ① | Bronze ingest | Audit & replay — CF1 + partners one path |
| ② | Contract check | Verified source — bad data quarantined |
| ③ | Silver Card | One Card shape for app, search, AI |
| ④ | PostgreSQL | Evolutionary SoT — app stays fast |
| ⑤ | Kafka `card.updated` | Async freshness — P0 &lt;1h without blocking batch |
| ⑥ | ES + Qdrant | Same `content_hash` — search and AI do not drift |
| ⑦ | Gold marts | Prime KPIs, embed attribution, RAG exports |
| ⑧ | Governance | GDPR + SLO + FinOps for enterprise OEM |

<p align="center">
  <img src="docs/assets/card-change-propagation.svg" alt="Card change propagation" width="720"/>
</p>

Full narrative + plugilo.com journey mapping: [`docs/09-proposed-solution-deep-dive.md`](docs/09-proposed-solution-deep-dive.md)

---

## Assessment deliverables

All primary submission artifacts live in [`assessment/`](assessment/):

| Deliverable | Link |
|-------------|------|
| Architecture document (6–10 pages) | [`assessment/architecture-document.md`](assessment/architecture-document.md) |
| 6 scenario diagrams (HTML + Mermaid) | [`assessment/scenarios/`](assessment/scenarios/) |
| ERD / JSON schemas | [`assessment/schemas/`](assessment/schemas/) |
| API specifications + OpenAPI | [`assessment/api-specifications.md`](assessment/api-specifications.md) |
| Assessment README & assumptions | [`assessment/README.md`](assessment/README.md) |

**View diagrams:** Open any `assessment/scenarios/*.html` file in a browser (mobile-friendly, colour-coded Mermaid). **GitHub-safe static visuals:** [`docs/assets/`](docs/assets/) (SVG + bundled product images).

---

## Executive summary

plugilo aggregates certified product and content data from OEM partners, publishers, marketplaces, and users into **Cards** — versioned, source-linked units organised into **Stacks**. The proposed platform:

1. **Ingests** via API, webhook, and batch (CF1 + partners) into immutable **Bronze**
2. **Normalises** to a unified Card/Product model in **Silver** with contract enforcement
3. **Curates** **Gold** marts for partner KPIs, search quality, and RAG exports
4. **Propagates** changes via **Kafka** (`card.updated`) to PostgreSQL, Elasticsearch, and Qdrant
5. **Scales** to 50M+ products with tenant-aware partitioning and cost controls
6. **Governs** with DQ contracts, lineage, GDPR erasure, and freshness SLOs

```mermaid
flowchart LR
    IN["Partner ingest"] --> BR["Bronze"]
    BR --> SV["Silver"]
    SV --> GD["Gold"]
    SV --> PG["PostgreSQL SoT"]
    SV --> KF["Kafka"]
    KF --> ES["Elasticsearch"]
    KF --> QD["Qdrant"]
```

Detail: [`assessment/architecture-document.md`](assessment/architecture-document.md) · Deep dive: [`docs/09-proposed-solution-deep-dive.md`](docs/09-proposed-solution-deep-dive.md)

---

## Product → platform (plugilo.com)

| User step | Platform layer |
|-----------|----------------|
| **Find it** | Bronze — CF1 files + partner APIs |
| **plug it** | Silver Card + PostgreSQL |
| **Stack it** | Stacks (app) + Gold engagement marts |

<p align="center">
  <img src="docs/assets/product/step-1-find.webp" alt="Find it" width="280"/>
  <img src="docs/assets/product/step-2-plug.webp" alt="plug it" width="280"/>
  <img src="docs/assets/product/step-3-stack.webp" alt="Stack it" width="280"/>
</p>

<p align="center">
  <img src="docs/assets/multi-store-roles.svg" alt="Multi-store roles" width="700"/>
</p>

---

## Key assumptions

- PostgreSQL remains operational system of record — evolutionary architecture
- Content Factory 1 (DCI group) and partner APIs share one Bronze ingestion path
- Freshness SLOs: P0 &lt; 1h · P1 &lt; 6h · P2 &lt; 24h
- Scale horizon: 50M products, 10K upserts/min peak within 18 months
- Based on public plugilo.com product and typical B2B patterns — validate in discovery

Full list: [`assessment/README.md#assumptions`](assessment/README.md#assumptions)

---

## Database design

Multi-store schema: PostgreSQL (SoT), MongoDB (flex attributes), Elasticsearch + Qdrant (search/RAG), Redis (cache).

```mermaid
flowchart TB
    classDef pg fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef mongo fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef es fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef qd fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef redis fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    PG["PostgreSQL<br/>Partner · Product · Variant<br/>Metadata · VersionHistory"]:::pg
    MONGO["MongoDB<br/>ProductAttributes"]:::mongo
    ES["Elasticsearch<br/>SearchIndexDocument"]:::es
    QD["Qdrant<br/>chunk embeddings"]:::qd
    REDIS["Redis<br/>hot card cache"]:::redis

    PG -->|"card.updated"| ES
    PG -->|"hash changed"| QD
    PG --> REDIS
    PG -.-> MONGO
```

Full ERD, partitioning & tenant isolation: [`docs/08-database-design.md`](docs/08-database-design.md)

---

## Repository map

| Path | Purpose |
|------|---------|
| [`docs/09-proposed-solution-deep-dive.md`](docs/09-proposed-solution-deep-dive.md) | **CTO/Product deep dive** — screenshots, why per step, stakeholder map |
| [`docs/assets/`](docs/assets/) | SVG diagrams + plugilo.com product images (GitHub-safe) |
| [`assessment/`](assessment/) | **Primary submission** — architecture doc, scenarios, API, schemas |
| [`docs/08-database-design.md`](docs/08-database-design.md) | Database design — ERD, multi-store, partitioning (color Mermaid) |
| [`docs/01-business-context.md`](docs/01-business-context.md) | plugilo / DCI business context |
| [`docs/02-as-is-architecture.md`](docs/02-as-is-architecture.md) | Current landscape (hypothesis) |
| [`docs/03-to-be-architecture.md`](docs/03-to-be-architecture.md) | Extended to-be design notes |
| [`docs/04-as-is-to-be-summary.md`](docs/04-as-is-to-be-summary.md) | One-page comparison |
| [`docs/06-qdrant-vector-db-and-knowledge-graphs.md`](docs/06-qdrant-vector-db-and-knowledge-graphs.md) | Vector / GraphRAG deep dive |
| [`docs/07-mlops-llm-evaluation.md`](docs/07-mlops-llm-evaluation.md) | MLOps / LLM eval framework |
| [`samples/proposed/`](samples/proposed/) | Reference pipeline code |

---

## Sample engineering code

```mermaid
flowchart LR
    classDef ingest fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef transform fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef store fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef ai fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e

    WH["api_webhook_ingest"]:::ingest
    PIPE["card_pipeline_sample"]:::transform
    DQ["dq_contract.sql"]:::transform
    MONGO["mongodb_feed_attributes"]:::store
    QD["qdrant_card_upsert"]:::ai
    CHUNK["rag_card_chunker"]:::ai

    WH --> PIPE --> MONGO
    PIPE --> DQ
    PIPE --> QD --> CHUNK
```

| Layer | Sample |
|-------|--------|
| Ingest + Silver upsert | [`samples/proposed/card_pipeline_sample.py`](samples/proposed/card_pipeline_sample.py) |
| Webhook idempotency | [`samples/proposed/api_webhook_ingest.py`](samples/proposed/api_webhook_ingest.py) |
| DQ contracts | [`samples/proposed/dq_contract.sql`](samples/proposed/dq_contract.sql) |
| Airflow freshness DAG | [`samples/proposed/airflow_card_freshness_dag.py`](samples/proposed/airflow_card_freshness_dag.py) |
| Qdrant sync | [`samples/proposed/qdrant_card_upsert.py`](samples/proposed/qdrant_card_upsert.py) |
| RAG chunker | [`samples/proposed/rag_card_chunker.py`](samples/proposed/rag_card_chunker.py) |

Pipeline diagrams & sequence: [`samples/README.md`](samples/README.md)

---

## Sources

- [plugilo.com](https://www.plugilo.com) · [DCI group](https://dci.de/)
- [DCI FY2025 EQS](https://www.eqs-news.com/news/media/dci-database-for-commerce-and-industry-ag-dci-ag-veroffentlicht-geschaftszahlen-2025/8b04e0d9-22dd-46fe-adec-bad3b7d00638_de)
- Product screenshots: bundled under [`docs/assets/product/`](docs/assets/product/) — see [`docs/assets/README.md`](docs/assets/README.md)

---

*Will Tran — Data Lead Technical Assessment · May 2026*
