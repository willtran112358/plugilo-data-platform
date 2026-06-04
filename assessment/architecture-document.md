# plugilo Data Platform — Architecture Document

**Author:** Will Tran · **Role:** Data Lead Technical Assessment  
**Version:** 1.0 · **Date:** May 2026  
**Scope:** Partner product/content ingestion, medallion lake, multi-tenant storage, search & sync

---

## Executive summary

plugilo is a global content infrastructure platform where partners push certified product and content data that becomes **Cards** — versioned, source-linked units organised into **Stacks** for discovery, sharing, and AI-powered recommendations. This document proposes an end-to-end data platform that:

1. Lands all partner data in an **immutable Bronze** layer with full lineage  
2. Normalises to a **unified Card/Product model** in Silver with contract enforcement  
3. Publishes **Gold marts** for analytics, partner KPIs, and RAG training  
4. Propagates changes via **Kafka** to PostgreSQL (SoT), Elasticsearch, and Qdrant  
5. Scales to **50M+ products** with tenant-aware partitioning and cost controls  
6. Enforces **governance** (GDPR erasure, SOC 2, freshness SLOs) from day one  

The design is **evolutionary**: it preserves PostgreSQL as the operational system of record while adding a modern lake, event bus, and dual search — aligned with plugilo's verified-source value proposition and Content Factory 1 (CF1) operational feeds.

**Visual executive brief:** [`../docs/09-proposed-solution-deep-dive.md`](../docs/09-proposed-solution-deep-dive.md) (product screenshots from plugilo.com + ByteByteGo-style SVG diagrams for GitHub).

<p align="center">
  <img src="../docs/assets/data-platform-8-steps.svg" alt="Eight-step pipeline overview" width="760"/>
</p>

---

## 1. Business context & assumptions

### 1.1 Product domain

| plugilo concept | Data platform entity | Notes |
|-----------------|---------------------|-------|
| Card (product) | Product | Versioned content unit with verified source |
| Stack | Collection / curated set | Gold mart + app layer |
| Partner / OEM | Partner (tenant) | Multi-tenant isolation |
| Prime Partnership | P0 tier | &lt; 1h freshness SLO |
| AI advisor / RAG | Downstream consumer | Hash-gated embeddings |

### 1.2 Key assumptions

- **PostgreSQL** remains operational SoT for Cards, users, partners, ACL — no big-bang rewrite  
- **Content Factory 1** feeds and direct partner APIs converge on the same Bronze ingestion path  
- **Stack (hypothesis):** PostgreSQL, MongoDB (flex attributes), Redis (cache), Elasticsearch, Qdrant, Kafka, S3  
- **Cloud:** AWS primary for US scale; Azure viable for EU/DCI — portable dbt + OpenMetadata layer  
- **Scale horizon:** 50M active products, 10K peak upserts/min, 5K+ search QPS within 18 months  
- **Compliance:** GDPR erasure across all stores; SOC 2 readiness for enterprise OEM deals  

### 1.3 Non-goals (assessment scope)

- Application UI/UX redesign  
- LLM model selection (consumer of Gold RAG exports only)  
- Exact internal plugilo schema — this is a **target architecture** for discovery validation  

---

## 2. End-to-end data architecture

### 2.1 Platform landscape

```mermaid
flowchart TB
    subgraph sources["Sources"]
        OEM["OEM / PIM APIs"]
        CF1["Content Factory 1"]
        PUB["Publishers / marketplaces"]
        UGC["User Cards"]
    end
    subgraph ingest["Ingestion"]
        GW["API Gateway"]
        AF["Airflow"]
        KF["Kafka"]
    end
    subgraph lake["Medallion"]
        BR["Bronze S3"]
        SV["Silver DW"]
        GD["Gold marts"]
    end
    subgraph serve["Serving"]
        PG["PostgreSQL"]
        MONGO["MongoDB"]
        ES["Elasticsearch"]
        QD["Qdrant"]
    end
    OEM --> GW --> BR
    CF1 --> AF --> BR
    BR --> SV --> GD
    SV --> PG
    SV --> MONGO
    SV --> KF
    KF --> ES
    KF --> QD
```

### 2.2 Component catalogue

| Layer | Component | Responsibility | Technology |
|-------|-----------|----------------|------------|
| Ingest | REST/webhook API | Partner push, idempotent delivery_id | API Gateway + Lambda |
| Ingest | SFTP / S3 drop | Batch file landing | S3 event → Airflow |
| Ingest | Schema validator | Contract v1 enforcement | JSON Schema + Great Expectations |
| Lake | Bronze | Immutable raw, 24–36m retention | S3 Parquet/JSONL |
| Lake | Silver | Conformed Card graph, SCD2 | dbt + Spark/Glue |
| Lake | Gold | Partner KPI, search quality, RAG exports | Redshift / Iceberg |
| Metadata | Catalog + lineage | Schema registry, PII tags | OpenMetadata + Glue |
| Events | Event bus | card.updated, card.deleted | Kafka (MSK) |
| SoT | PostgreSQL | Cards, partners, versions | RDS / Aurora |
| Document | MongoDB | Flexible ProductAttributes | Atlas sharded |
| Search | Elasticsearch | Keyword, facets, filters | OpenSearch |
| Vector | Qdrant | Semantic search, RAG chunks | Qdrant Cloud / self-hosted |
| Cache | Redis | Hot card TTL, API cache | ElastiCache |
| Orchestration | Airflow | Batch DAGs, SLA sensors | MWAA |
| Governance | DQ + erasure | Quarantine, GDPR workflow | dbt tests + orchestrator |

### 2.3 Design trade-offs

**Pros:** Medallion auditability; event-driven search freshness; contract-first quality; evolutionary PostgreSQL SoT; dual-cloud portability.

**Cons:** Multi-store operational complexity (mitigated by phased rollout); eventual search consistency (mitigated by tier SLOs); storage cost (mitigated by lifecycle + hash-gated embed).

---

## 3. Data modeling & schema design

### 3.1 Entity-relationship diagram

```mermaid
erDiagram
    PARTNER ||--o{ PRODUCT : owns
    PRODUCT ||--o{ PRODUCT_VARIANT : has
    PRODUCT ||--|| PRODUCT_METADATA : describes
    PRODUCT ||--o{ PRODUCT_ATTRIBUTES : extends
    PRODUCT ||--o{ VERSION_HISTORY : versions
    PRODUCT ||--o| SEARCH_INDEX_DOCUMENT : projects_to

    PARTNER {
        uuid partner_id PK
        string tenant_id UK
        string tier
    }
    PRODUCT {
        uuid product_id PK
        uuid partner_id FK
        string external_sku UK
        string content_hash
        timestamptz updated_at
    }
    PRODUCT_VARIANT {
        uuid variant_id PK
        uuid product_id FK
        string sku
        string locale
    }
    PRODUCT_METADATA {
        uuid product_id PK
        string source_url
        string verified_owner_id
        string title
    }
    PRODUCT_ATTRIBUTES {
        string _id PK
        uuid product_id FK
        jsonb attributes
    }
    VERSION_HISTORY {
        uuid version_id PK
        uuid product_id FK
        int version_no
        string content_hash
        timestamptz valid_from
        timestamptz valid_to
    }
    SEARCH_INDEX_DOCUMENT {
        string doc_id PK
        uuid product_id FK
        tsvector search_text
        vector embedding
    }
```

### 3.2 Indexing strategy

**PostgreSQL:** UNIQUE (partner_id, external_sku); INDEX (partner_id, updated_at DESC); INDEX content_hash; HASH partition on partner_id (64 partitions).

**MongoDB:** Shard key { partner_id: 1, product_id: 1 }; compound index on (product_id, attribute_namespace).

### 3.3 Versioning & schema evolution

- **Versioning:** SCD2 driven by `content_hash`; monotonic `version_no` per product  
- **Schema evolution:** YAML contracts per partner; additive = weak (warn); breaking = strict (quarantine) + contract version bump  
- **Multi-tenant isolation:** Row-level partner_id; JWT scope; enterprise option for dedicated MongoDB shard  

Full JSON schemas: [`schemas/product-v1.json`](schemas/product-v1.json)

---

## 4. Ingestion pipeline & workflow

### 4.1 Flow overview

```mermaid
flowchart LR
    A["Partner submit"] --> B["Bronze land"]
    B --> C["Validate contract"]
    C -->|fail| Q["Quarantine"]
    C -->|pass| D["Silver normalize"]
    D --> E["PostgreSQL publish"]
    D --> F["Gold marts"]
    E --> G["card.updated"]
    G --> H["ES + Qdrant index"]
```

### 4.2 Trigger matrix

| Trigger | Tier | SLA to search |
|---------|------|---------------|
| Webhook / stream | P0 Prime | &lt; 1 hour |
| Hourly delta DAG | P1 | &lt; 6 hours |
| Daily batch | P2 | &lt; 24 hours |

### 4.3 Reliability patterns

- **Idempotency:** (partner_id, delivery_id) for webhooks; (partner_id, external_sku, content_hash) for upserts  
- **Retry:** 3× exponential backoff; DLQ after max attempts  
- **Partial failure:** Row-level quarantine; good rows commit  
- **Recovery:** Replay from Bronze by lineage_id  

Reference code: [`samples/proposed/card_pipeline_sample.py`](../samples/proposed/card_pipeline_sample.py), [`api_webhook_ingest.py`](../samples/proposed/api_webhook_ingest.py)

---

## 5. Search indexing plan

### 5.1 Dual search architecture

| Store | Purpose | Update trigger | Key fields |
|-------|---------|----------------|------------|
| Elasticsearch | Keyword, facets, filters | card.updated consumer | title, description, sku, partner_id, facets |
| Qdrant | Semantic / RAG retrieval | hash-changed only | embedding, card_id, partner_id, locale |

**Alignment rule:** Same `content_hash` drives both ES doc and vector — prevents AI/search drift.

### 5.2 Elasticsearch mapping (summary)

```json
{
  "mappings": {
    "properties": {
      "product_id": { "type": "keyword" },
      "partner_id": { "type": "keyword" },
      "title": { "type": "text", "analyzer": "standard" },
      "description": { "type": "text" },
      "sku": { "type": "keyword" },
      "facets": { "type": "object", "enabled": true },
      "updated_at": { "type": "date" },
      "content_hash": { "type": "keyword" }
    }
  }
}
```

### 5.3 ILM policy

- **Hot (7d):** 3 primary shards, 2 replicas, routing by partner_id  
- **Warm (30d):** shrink to 1 shard  
- **Cold (90d):** searchable snapshots  
- **Delete:** tombstoned products after grace period  

Index pattern: `cards-v1-{tier}-{yyyy.MM}` · Aliases: `cards-search-read`, `cards-search-write`

---

## 6. Scalability & partitioning strategy

### 6.1 Scale targets

| Dimension | 18-month target | Strategy |
|-----------|-----------------|----------|
| Products | 50M+ | HASH partition PG; ES routing |
| Write | 10K upserts/min | Kafka buffer + bulk index |
| Read | 5K+ QPS | ES replicas + Redis hot cache |

### 6.2 PostgreSQL

- `product`: HASH(partner_id) → 64 partitions  
- `version_history`: RANGE(valid_from) monthly; archive &gt; 24m  
- PgBouncer + read replicas for analytics  

### 6.3 MongoDB

- Shard key: `{ partner_id: 1, product_id: 1 }`  
- Dedicated shard for OEMs &gt; 5M SKUs  

### 6.4 Cost optimisation

- S3 Intelligent-Tiering on Bronze; Parquet + Snappy  
- Embed only on content_hash change (−70% vector cost)  
- FinOps target: −15% $/1M card updates in 12m  

---

## 7. Governance & data quality plan

### 7.1 Contract enforcement

| Mode | Behaviour | Example |
|------|-----------|---------|
| Strict | Block Silver/Gold publish | Missing required SKU |
| Weak | Tag + alert, allow publish | Optional marketing copy missing |

### 7.2 DQ dimensions & metrics

| Dimension | Metric | Threshold |
|-----------|--------|-----------|
| Completeness | required_field_null_rate | &lt; 0.1% |
| Accuracy | source_url_valid_rate | &gt; 99% |
| Timeliness | freshness_pct P0 | &gt; 95% |
| Consistency | hash_mismatch_pg_es | 0 |

### 7.3 Lineage

OpenLineage events from Airflow + dbt; column-level PII tags in OpenMetadata; pipeline run ID on every Bronze object.

### 7.4 GDPR & retention

| Layer | Retention | Erasure |
|-------|-----------|---------|
| Bronze | 24–36 months | Purge after tombstone + window |
| Silver history | 7 years (B2B) | Anonymise PII columns |
| Quarantine | 90 days | Auto-purge |
| ES / Qdrant | ILM / TTL | Delete-by-query / point delete |

Erasure orchestrator: tombstone PG → schedule Bronze purge → ES delete → Qdrant delete → audit log.

Reference: [`samples/proposed/dq_contract.sql`](../samples/proposed/dq_contract.sql)

---

## 8. Change propagation & synchronization

### 8.1 Event-driven flow

```mermaid
flowchart LR
    DET["content_hash diff"] --> K["Kafka card.updated"]
    K --> ES["ES indexer"]
    K --> QD["Qdrant embedder"]
    K --> RD["Redis invalidate"]
    K --> AI["RAG context refresh"]
```

### 8.2 Conflict resolution

1. Duplicate delivery_id → no-op  
2. Same content_hash → idempotent skip  
3. Concurrent edit → optimistic lock on version_no; certified source priority  
4. Delete vs update → tombstone wins if delete_ts &gt; update_ts  

### 8.3 Reindexing

- **Incremental:** default — single doc upsert per event  
- **Partial:** partner-scoped alias swap on mapping change  
- **Full:** cards-v2 index + reindex API + atomic alias cutover  

---

## 9. API definitions

Internal Data Access APIs (REST, JSON). Full spec: [`api-specifications.md`](api-specifications.md) · OpenAPI: [`openapi.yaml`](openapi.yaml)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/v1/products/{product_id}` | Product metadata retrieval |
| GET | `/v1/products/{product_id}/versions` | Version history (paginated) |
| GET | `/v1/products/{product_id}/attributes` | Attribute lookup by namespace |
| GET | `/v1/products/{product_id}/index-status` | ES/Qdrant indexing status |
| GET | `/v1/partners/{partner_id}/products` | Partner catalog (filtered, paginated) |

Auth: Bearer JWT with `partner_id` scope · Rate limit: 1000 req/min per tenant.

---

## 10. Phased implementation roadmap

```mermaid
gantt
    title Implementation phases
    dateFormat YYYY-MM
    section Phase 0
    Discovery + SLO definition     :2026-06, 1M
    section Phase 1
    Bronze + contracts + Silver      :2026-07, 3M
    section Phase 2
    Kafka + ES incremental           :2026-10, 3M
    section Phase 3
    Qdrant + RAG eval + Gold marts   :2027-01, 4M
    section Phase 4
    SOC2 + FinOps + 50M scale test   :2027-05, 3M
```

| Phase | Duration | Outcomes |
|-------|----------|----------|
| 0 | Days 1–30 | Validate as-is; fix 1 flaky pipeline; define SLOs |
| 1 | Mo 2–4 | Bronze live; Silver dim_card; DQ blocking |
| 2 | Mo 5–8 | Kafka P0 path; ES incremental sync |
| 3 | Mo 9–12 | Qdrant production; RAG eval ≥80%; partner marts |
| 4 | Mo 12–18 | SOC 2 readiness; scale test 50M; FinOps −15% |

---

## 11. Cloud reference architecture

| Concern | AWS | Azure |
|---------|-----|-------|
| Lake | S3 | ADLS Gen2 |
| Orchestration | MWAA | Data Factory + Airflow |
| Stream | MSK | Event Hubs |
| WH | Redshift / Athena+Iceberg | Synapse |
| Search | OpenSearch | Cognitive Search |
| Vector | OpenSearch k-NN or Qdrant | Qdrant / Azure AI Search |
| CDC | DMS → Kafka | Debezium / ADF |

---

## 12. Related deliverables

| Artifact | Location |
|----------|----------|
| Scenario 1 — Architecture | [`scenarios/01-end-to-end-architecture.html`](scenarios/01-end-to-end-architecture.html) |
| Scenario 2 — Data modeling | [`scenarios/02-data-modeling-schema.html`](scenarios/02-data-modeling-schema.html) |
| Scenario 3 — Ingestion | [`scenarios/03-ingestion-pipeline.html`](scenarios/03-ingestion-pipeline.html) |
| Scenario 4 — Governance | [`scenarios/04-governance-quality.html`](scenarios/04-governance-quality.html) |
| Scenario 5 — Scalability | [`scenarios/05-scalability-partitioning.html`](scenarios/05-scalability-partitioning.html) |
| Scenario 6 — Sync | [`scenarios/06-sync-change-propagation.html`](scenarios/06-sync-change-propagation.html) |
| API specifications | [`api-specifications.md`](api-specifications.md) |
| Sample pipelines | [`../samples/proposed/`](../samples/proposed/) |

---

*This document satisfies the Data Lead Technical Assessment deliverables: architecture (6–10 pages), ERD, ingestion workflow, search indexing, scalability, governance, and API definitions.*
