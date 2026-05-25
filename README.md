# plugilo — Smart Content Network Data Platform

**Data solution portfolio** for **plugilo GmbH / DCI AG** — B2B product-content network (Cards, Stacks, AI advisor) scaling from IT-channel subscriptions toward mass-market content + RAG.

| Meta | Value |
|------|-------|
| **Domain** | Product data syndication, DAM, newsletter, embed AI |
| **Group** | DCI AG (DE) · Content Factory 1 (ops) · plugilo Inc. (US platform) |
| **Stack (hypothesis)** | PostgreSQL, MongoDB, Redis, Elasticsearch, Kafka, S3 lake |
| **JD alignment** | Senior Data Engineer — Python/SQL/ETL, lakes, queues, API exchange — see [`docs/05-jd-data-engineer-mapping.md`](docs/05-jd-data-engineer-mapping.md) |

> **Disclaimer:** Educational case study from public filings (EQS/DCI), product pages, and typical SaaS B2B patterns. Not internal plugilo documentation. Validate as-is assumptions in discovery.

---

## Table of contents

1. [Business — current state & pain points](#1-business--current-state--pain-points)
2. [Architecture — as-is vs proposed](#2-architecture--as-is-vs-proposed)
3. [Sample engineering code — as-is vs proposed](#3-sample-engineering-code--as-is-vs-proposed)
4. [JD mapping & interview pitch](#4-jd-mapping--interview-pitch)
5. [Repo map](#5-repo-map)

---

## 1. Business — current state & pain points

### 1.1 Current state

| Dimension | Reality (public / hypothesis) |
|-----------|------------------------------|
| **Product** | **Cards** — versioned content units (product, article, video, event); **Stacks** — curated sets |
| **B2B** | IT distribution: OEM → distributor → reseller; **Prime Partnership** ~€450/mo |
| **Group ops** | **Content Factory 1** captures/normalizes Produktdaten; **plugilo** distributes + AI |
| **Revenue (segment)** | ~**€700K**/year plugilo segment (DCI FY2024–25); group EBITDA negative, CF1 profit-transfer offsets |
| **Growth bet** | US scale, Green Valley investment narrative, **AI product advisor** embed |
| **VN engineering** | Hanoi dev center since 2015; data hire supports platform + CF1 lineage |

### 1.2 Pain points

| Pain | Business impact | Data symptom |
|------|-----------------|--------------|
| **Fragmented feeds** | Wrong SKU on dealer sites | Schema drift per OEM; manual CF1 QC |
| **CF1 ↔ plugilo silo** | Duplicate mapping cost | Two truth paths; no shared `lineage_id` |
| **Stale search / RAG** | AI advisor contradicts catalog | ES batch reindex; vector index lags PG |
| **No data contracts** | Broken Cards on network | Bad rows reach production silently |
| **Weak analytics** | Cannot price API/AI usage | Ad-hoc exports; no Gold marts |
| **Compliance pressure** | Enterprise OEM deals | GDPR erasure across ES + vectors incomplete |
| **Cost opacity** | Margin on €450/mo subs | No FinOps on LLM + cloud pipelines |

**Executive one-liner:**

> *We sell live product truth across a network — but our data path is still batch-heavy and siloed; we need one lineage chain from CF1 feed to Card to search and RAG before we scale mass market and AI.*

Detail: [`docs/01-business-context.md`](docs/01-business-context.md)

---

## 2. Architecture — as-is vs proposed

### 2.1 As-is (hypothesis)

```mermaid
flowchart TB
    subgraph sources["Sources"]
        PIM["PIM / APIs"]
        CF1["CF1 files + QC"]
    end
    subgraph app["plugilo app"]
        API["Services"]
        PG["PostgreSQL"]
        MONGO["MongoDB"]
        ES["Elasticsearch"]
        AI["AI advisor"]
    end
    PIM --> CF1
    CF1 --> API
    API --> PG
    API --> MONGO
    API --> ES
    PG --> AI
    ES --> AI
```

**Problems:** dual CF1/plugilo paths, batch ES refresh, immature lake/warehouse, weak lineage and SLOs.

Full doc: [`docs/02-as-is-architecture.md`](docs/02-as-is-architecture.md)

### 2.2 Proposed — medallion + streaming + dual search

```mermaid
flowchart TB
    CF1["CF1 + PIM feeds"] --> AF["Airflow"]
    AF --> BR["Bronze S3"]
    BR --> SV["Silver DW"]
    PG["PostgreSQL SoT"] --> CDC["CDC"]
    CDC --> KF["Kafka card.updated"]
    SV --> KF
    KF --> ES["Elasticsearch"]
    KF --> VD["Qdrant"]
    SV --> GD["Gold marts"]
    VD --> RAG["RAG + eval"]
    ES --> RAG
```

| Principle | Implementation |
|-----------|----------------|
| **One lineage chain** | CF1 → Bronze → Silver Card → ES + vector |
| **Contract-first** | Quarantine bad rows; dbt/GE tests |
| **Event freshness** | Kafka for tier-1 SKUs |
| **Same content_hash** | ES and embeddings stay aligned |
| **Governance** | Catalog, PII tags, GDPR erase workflow |

Full doc: [`docs/03-to-be-architecture.md`](docs/03-to-be-architecture.md) · Summary: [`docs/04-as-is-to-be-summary.md`](docs/04-as-is-to-be-summary.md)

---

## 3. Sample engineering code — as-is vs proposed

| Layer | As-is (typical) | Proposed (this repo) |
|-------|-----------------|----------------------|
| **Ingest** | Ad-hoc scripts, email CSV | Contract validation + silver upsert → [`samples/proposed/card_pipeline_sample.py`](samples/proposed/card_pipeline_sample.py) |
| **DQ** | Manual firefighting | SQL contract tests → [`samples/proposed/dq_contract.sql`](samples/proposed/dq_contract.sql) |
| **Orchestration** | Cron | Airflow DAG + SLO → [`samples/proposed/airflow_card_freshness_dag.py`](samples/proposed/airflow_card_freshness_dag.py) |
| **Cache** | Direct DB/ES | Redis hot-card TTL → [`samples/proposed/redis_freshness_cache.py`](samples/proposed/redis_freshness_cache.py) |
| **Document store** | App-embedded JSON | Mongo feed snapshots → [`samples/proposed/mongodb_feed_attributes.py`](samples/proposed/mongodb_feed_attributes.py) |
| **API exchange** | Per-partner code paths | Idempotent webhook → [`samples/proposed/api_webhook_ingest.py`](samples/proposed/api_webhook_ingest.py) |
| **RAG** | Ungoverned chunks | Structured chunker → [`samples/proposed/rag_card_chunker.py`](samples/proposed/rag_card_chunker.py) |

Index: [`samples/README.md`](samples/README.md)

---

## 4. JD mapping & interview pitch

| Must-have | Where in repo |
|-----------|---------------|
| Python / SQL / ETL | `samples/proposed/*`, `docs/03-to-be-architecture.md` |
| MongoDB / PostgreSQL / Redis / Elasticsearch | As-is §2; proposed samples |
| Lakes / queues / monitoring | To-be §2; Airflow DAG sensors |
| Data modeling / APIs | Silver dim_card; `api_webhook_ingest.py` |
| Qdrant / knowledge graphs | [`docs/06-qdrant-vector-db-and-knowledge-graphs.md`](docs/06-qdrant-vector-db-and-knowledge-graphs.md) · [`qdrant_card_upsert.py`](samples/proposed/qdrant_card_upsert.py) |
| MLOps / LLM eval | [`docs/07-mlops-llm-evaluation.md`](docs/07-mlops-llm-evaluation.md) · [`llm_eval_harness.py`](samples/proposed/llm_eval_harness.py) |
| AWS Glue / S3 / ADF | Nice-to-have in [`docs/05-jd-data-engineer-mapping.md`](docs/05-jd-data-engineer-mapping.md) |

**Pitch (EN):**

> "plugilo turns fragmented product data into verified, live-updating Cards — I'd build the data spine so CF1 feeds, operational PG, Elasticsearch, and vector search share one lineage and freshness SLO, with contract-first ingestion and observable pipelines."

---

## 5. Repo map

| Path | Purpose |
|------|---------|
| [`docs/01-business-context.md`](docs/01-business-context.md) | Business model, DCI/CF1, revenue, growth |
| [`docs/02-as-is-architecture.md`](docs/02-as-is-architecture.md) | Current landscape (hypothesis) + gaps |
| [`docs/03-to-be-architecture.md`](docs/03-to-be-architecture.md) | Target platform 12–18 months |
| [`docs/04-as-is-to-be-summary.md`](docs/04-as-is-to-be-summary.md) | One-page comparison |
| [`docs/05-jd-data-engineer-mapping.md`](docs/05-jd-data-engineer-mapping.md) | JD ↔ portfolio |
| [`docs/06-qdrant-vector-db-and-knowledge-graphs.md`](docs/06-qdrant-vector-db-and-knowledge-graphs.md) | Qdrant, GraphRAG, hybrid retrieval (color Mermaid) |
| [`docs/07-mlops-llm-evaluation.md`](docs/07-mlops-llm-evaluation.md) | MLOps / LLMOps, golden set, eval metrics (color Mermaid) |
| [`samples/`](samples/) | Engineering samples |
| [`interview/`](interview/) | Optional interview prep (Reco Data Leader pack) |

---

## Sources

- [plugilo.com](https://www.plugilo.com) · [DCI group](https://dci.de/) · [DCI FY2025 EQS](https://www.eqs-news.com/news/media/dci-database-for-commerce-and-industry-ag-dci-ag-veroffentlicht-geschaftszahlen-2025/8b04e0d9-22dd-46fe-adec-bad3b7d00638_de)
