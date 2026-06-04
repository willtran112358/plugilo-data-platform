<p align="center">
  <img src="docs/assets/product/hero-section.webp" alt="plugilo" width="720"/>
</p>

# plugilo — Data Platform Architecture

Scalable multi-tenant data platform for partner product/content ingestion, **Cards**, **Stacks**, search, and AI downstream services.

| Meta | Value |
|------|-------|
| **Product** | [plugilo.com](https://www.plugilo.com) — Cards, Stacks, verified source content network |
| **Stack (hypothesis)** | PostgreSQL, MongoDB, Redis, Elasticsearch, Qdrant, Kafka, S3 |

**Deep dive:** [`docs/09-proposed-solution-deep-dive.md`](docs/09-proposed-solution-deep-dive.md) — product screenshots, pipeline *why* per step.

---

## Proposed solution at a glance

```mermaid
flowchart LR
    classDef s1 fill:#fee2e2,stroke:#dc2626,color:#991b1b
    classDef s2 fill:#ffedd5,stroke:#ea580c,color:#9a3412
    classDef s3 fill:#fef9c3,stroke:#ca8a04,color:#854d0e
    classDef s4 fill:#dbeafe,stroke:#2563eb,color:#1e40af
    classDef s5 fill:#e0e7ff,stroke:#4f46e5,color:#3730a3
    classDef s6 fill:#f3e8ff,stroke:#9333ea,color:#6b21a8
    classDef s7 fill:#dcfce7,stroke:#16a34a,color:#166534
    classDef s8 fill:#fce7f3,stroke:#db2777,color:#9d174d

    B1["1 Bronze"]:::s1 --> B2["2 Contract"]:::s2 --> B3["3 Silver"]:::s3 --> B4["4 PostgreSQL"]:::s4
    B4 --> B5["5 Kafka"]:::s5 --> B6["6 ES + Qdrant"]:::s6
    B3 --> B7["7 Gold"]:::s7
    B1 --> B8["8 Governance"]:::s8
```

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

### Card change propagation

```mermaid
flowchart TB
    CARD["Card<br/>content_hash"]
    PG["PostgreSQL<br/>SoT"]
    KF["Kafka<br/>card.updated"]
    ES["Elasticsearch"]
    QD["Qdrant"]
    RD["Redis cache"]

    CARD --> PG
    PG --> KF
    KF --> ES
    KF --> QD
    KF --> RD
```

Full narrative: [`docs/09-proposed-solution-deep-dive.md`](docs/09-proposed-solution-deep-dive.md)

---

## Deliverables

| Deliverable | Link |
|-------------|------|
| Architecture document | [`assessment/architecture-document.md`](assessment/architecture-document.md) |
| **6 scenario diagrams (GitHub Mermaid)** | [`assessment/scenarios/README.md`](assessment/scenarios/README.md) |
| **ERD / JSON schemas (GitHub)** | [`assessment/schemas/README.md`](assessment/schemas/README.md) |
| API specifications + OpenAPI | [`assessment/api-specifications.md`](assessment/api-specifications.md) |
| Assumptions | [`assessment/README.md`](assessment/README.md) |

Optional: open `assessment/scenarios/*.html` locally for colour-themed Mermaid (CDN).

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

### Multi-store roles

```mermaid
flowchart TB
    classDef pg fill:#dbeafe,stroke:#2563eb
    classDef mongo fill:#dcfce7,stroke:#16a34a
    classDef es fill:#ffedd5,stroke:#ea580c
    classDef qd fill:#f3e8ff,stroke:#9333ea
    classDef redis fill:#fee2e2,stroke:#dc2626
    classDef s3 fill:#fef9c3,stroke:#ca8a04

    PG["PostgreSQL<br/>ACID Cards"]:::pg
    MONGO["MongoDB<br/>flex attributes"]:::mongo
    ES["Elasticsearch<br/>keyword search"]:::es
    QD["Qdrant<br/>RAG"]:::qd
    REDIS["Redis<br/>hot cache"]:::redis
    BRZ["S3 Bronze<br/>immutable"]:::s3

    BRZ --> PG
    PG --> ES
    PG --> QD
    PG --> REDIS
    PG -.-> MONGO
```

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

Full ERD: [`docs/08-database-design.md`](docs/08-database-design.md) · [`assessment/schemas/README.md`](assessment/schemas/README.md)

---

## Repository map

| Path | Purpose |
|------|---------|
| [`docs/09-proposed-solution-deep-dive.md`](docs/09-proposed-solution-deep-dive.md) | Product journey + why per pipeline step |
| [`docs/assets/`](docs/assets/) | Product screenshots + reference SVGs |
| [`assessment/scenarios/`](assessment/scenarios/) | **6 scenarios — Markdown + Mermaid on GitHub** |
| [`assessment/schemas/`](assessment/schemas/) | **ERD + product-v1.json on GitHub** |
| [`docs/08-database-design.md`](docs/08-database-design.md) | Full database design |
| [`docs/01-business-context.md`](docs/01-business-context.md) | plugilo / DCI business context |
| [`docs/03-to-be-architecture.md`](docs/03-to-be-architecture.md) | To-be design notes |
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

---

## Sources

- [plugilo.com](https://www.plugilo.com) · [DCI group](https://dci.de/)
- [DCI FY2025 EQS](https://www.eqs-news.com/news/media/dci-database-for-commerce-and-industry-ag-dci-ag-veroffentlicht-geschaftszahlen-2025/8b04e0d9-22dd-46fe-adec-bad3b7d00638_de)
- Product screenshots: [`docs/assets/product/`](docs/assets/product/)

---

*plugilo data platform case study · May 2026*
