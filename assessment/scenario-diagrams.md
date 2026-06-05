# Scenario diagrams

Six architecture scenarios — Mermaid renders on GitHub.

---

## Scenario 01

> plugilo multi-tenant content platform — ingestion, medallion lake, search, events & orchestration

---

## Diagram 1

```mermaid
flowchart TB
    subgraph sources["Data Sources"]
        OEM["OEM / PIM APIs"]
        CF1["Content Factory 1<br/>feeds & QC"]
        PUB["Publishers / marketplaces"]
        UGC["User Cards & Stacks"]
    end

    subgraph ingest["Ingestion Plane"]
        GW["API Gateway<br/>REST + webhook + SFTP"]
        VAL["Schema validator<br/>contract v1"]
        AF["Airflow / MWAA<br/>batch orchestration"]
        KF["Kafka / Event Hubs<br/>card.updated"]
    end

    subgraph lake["Medallion Data Platform"]
        BR["Bronze S3/ADLS<br/>immutable raw"]
        SV["Silver DW<br/>conformed Card graph"]
        GD["Gold marts<br/>partner KPI, RAG exports"]
        CAT["Catalog + lineage<br/>OpenMetadata / Glue"]
    end

    subgraph serve["Serving Stores"]
        PG["PostgreSQL<br/>Cards, partners, ACL"]
        MONGO["MongoDB<br/>flex attributes, feeds"]
        ES["Elasticsearch<br/>keyword search"]
        QD["Qdrant<br/>semantic / RAG"]
    end

    subgraph gov["Governance & Ops"]
        DQ["DQ contracts + quarantine"]
        OBS["Freshness SLO + FinOps"]
        GDPR["Erasure orchestrator"]
    end

    OEM --> GW
    CF1 --> AF
    PUB --> GW
    UGC --> GW
    GW --> VAL --> BR
    AF --> BR
    BR --> SV --> GD
    SV --> PG
    SV --> MONGO
    SV --> KF
    KF --> ES
    KF --> QD
    GD --> CAT
    DQ -.-> SV
    OBS -.-> AF
    GDPR -.-> BR
    GDPR -.-> ES
    GDPR -.-> QD
```

---

## Diagram 2

```mermaid
sequenceDiagram
    participant P as Partner / CF1
    participant I as Ingest API
    participant B as Bronze
    participant S as Silver
    participant K as Kafka
    participant PG as PostgreSQL
    participant ES as Elasticsearch
    participant V as Qdrant

    P->>I: certified product payload
    I->>B: land raw + lineage_id
    I->>S: validate contract
    alt contract fail
        S-->>I: quarantine + alert
    else pass
        S->>PG: upsert Card (SoT)
        S->>K: card.updated
        K->>ES: incremental index
        K->>V: re-embed if hash changed
    end
```

---

## Diagram 3

```mermaid
flowchart LR
    subgraph aws["AWS — primary US scale"]
        S3["S3 Bronze/Gold"]
        MSK["MSK Kafka"]
        MWAA["MWAA Airflow"]
        OS["OpenSearch"]
    end
    subgraph azure["Azure — EU / DCI alignment"]
        ADLS["ADLS Gen2"]
        EH["Event Hubs"]
        ADF["Data Factory"]
        CS["Cognitive Search"]
    end
    subgraph portable["Portable layer"]
        DBT["dbt models"]
        OM["OpenMetadata"]
        PG2["PostgreSQL"]
    end
    S3 --- DBT
    ADLS --- DBT
    MSK --- PG2
    EH --- PG2
```

---

---

## Scenario 02

> Unified Card/Product model — ERD, indexing, versioning & multi-tenant isolation

---

## Diagram 1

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
        string locale_default
        jsonb contract_schema_ref
    }

    PRODUCT {
        uuid product_id PK
        uuid partner_id FK
        string external_sku UK
        string card_type
        string content_hash
        boolean is_active
        timestamptz updated_at
    }

    PRODUCT_VARIANT {
        uuid variant_id PK
        uuid product_id FK
        string sku UK
        string locale
        decimal price
        jsonb specs
    }

    PRODUCT_METADATA {
        uuid product_id PK
        string source_url
        string verified_owner_id
        string title
        text description
        jsonb media_refs
    }

    PRODUCT_ATTRIBUTES {
        string _id PK
        uuid product_id FK
        string attribute_namespace
        jsonb attributes
    }

    VERSION_HISTORY {
        uuid version_id PK
        uuid product_id FK
        int version_no
        string content_hash
        timestamptz valid_from
        timestamptz valid_to
        string change_reason
    }

    SEARCH_INDEX_DOCUMENT {
        string doc_id PK
        uuid product_id FK
        string partner_id
        tsvector search_text
        vector embedding
        jsonb facets
    }
```

---

## Diagram 2

```mermaid
stateDiagram-v2
    [*] --> Draft: partner submit
    Draft --> Validated: contract pass
    Validated --> Published: Silver upsert
    Published --> Published: content_hash change
    Published --> Tombstoned: delete / GDPR
    Validated --> Quarantine: contract fail
    Quarantine --> Draft: partner fix + resubmit
```

---

---

## Scenario 03

> Bronze → Silver → Gold → search indexes — idempotency, retries & failure handling

---

## Diagram 1

```mermaid
flowchart TB
    subgraph submit["1. Partner submission"]
        API["REST / webhook push"]
        FILE["SFTP / S3 drop"]
        STREAM["Optional Kafka stream"]
    end

    subgraph bronze["2. Bronze — raw"]
        LAND["Land immutable blob"]
        META["Attach lineage_id, ingest_ts"]
    end

    subgraph validate["3. Validation"]
        SCH["JSON Schema contract"]
        DEDUP["delivery_id dedup"]
        QUAR["quarantine_feed table"]
    end

    subgraph silver["4. Silver — clean"]
        NORM["Normalize to Card model"]
        SCD["SCD2 version upsert"]
        PGW["Publish to PostgreSQL"]
    end

    subgraph gold["5. Gold — curated"]
        KPI["mart_partner_kpi"]
        RAG["mart_rag_training"]
        SQ["mart_search_quality"]
    end

    subgraph index["6. Indexing"]
        EVT["card.updated event"]
        ES["Elasticsearch bulk"]
        QD["Qdrant embed job"]
    end

    API --> LAND
    FILE --> LAND
    STREAM --> LAND
    LAND --> META --> SCH
    SCH -->|fail| QUAR
    SCH -->|pass| DEDUP --> NORM --> SCD
    SCD --> PGW
    SCD --> gold
    PGW --> EVT
    EVT --> ES
    EVT --> QD
```

---

## Diagram 2

```mermaid
flowchart LR
    subgraph batch["Scheduled — Airflow"]
        CRON["Daily full feed<br/>P2 partners"]
        DELTA["Hourly delta<br/>P1 partners"]
    end
    subgraph event["Event-triggered"]
        WH["Webhook card.upsert<br/>P0 Prime"]
        CDC["CDC from PostgreSQL<br/>app edits"]
    end
    batch --> BR2["Bronze"]
    event --> BR2
    BR2 --> SL["Silver DAG"]
```

---

## Diagram 3

```mermaid
sequenceDiagram
    participant W as Webhook
    participant H as Handler
    participant Q as Quarantine
    participant S as Silver
    participant D as DLQ

    W->>H: delivery_id + payload
    H->>H: dedup check
    alt duplicate
        H-->>W: 200 duplicate
    else new
        H->>S: validate + transform
        alt row errors
            S->>Q: quarantine rows + alert
        else infra fail
            S->>D: retry / DLQ
        else success
            S-->>W: 202 accepted
        end
    end
```

---

---

## Scenario 04

> Contracts, lineage, DQ metrics, GDPR & retention for plugilo partner data

---

## Diagram 1

```mermaid
flowchart TB
    subgraph contracts["Contract enforcement"]
        YAML["YAML schema registry"]
        STRICT["Strict — block Gold"]
        WEAK["Weak — warn + tag"]
    end

    subgraph lineage["Lineage tracking"]
        OL["OpenLineage events"]
        COL["Column tags in catalog"]
        PIPE["Pipeline run IDs"]
    end

    subgraph dq["Data quality dimensions"]
        ACC["Accuracy — source match"]
        COMP["Completeness — required fields"]
        TIME["Timeliness — freshness SLO"]
        CONS["Consistency — hash across stores"]
    end

    subgraph obs["Observability"]
        DASH["Grafana dashboards"]
        PD["PagerDuty on P0 miss"]
        AUDIT["Audit log — SOC 2"]
    end

    YAML --> STRICT
    YAML --> WEAK
    STRICT --> dq
    OL --> COL
    dq --> DASH
    DASH --> PD
    AUDIT -.-> lineage
```

---

## Diagram 2

```mermaid
flowchart LR
    subgraph metrics["Key metrics"]
        M1["ingest_rows_total"]
        M2["quarantine_rate"]
        M3["freshness_pct_by_tier"]
        M4["es_lag_seconds"]
        M5["pipeline_sla_miss"]
    end
    subgraph alerts["Alert thresholds"]
        A1["quarantine > 5% — Slack"]
        A2["P0 freshness < 95% — PagerDuty"]
        A3["DLQ depth > 100 — on-call"]
    end
    M2 --> A1
    M3 --> A2
    metrics --> alerts
```

---

---

## Scenario 05

> 50M+ products, high write throughput, read-heavy search — cost-optimised storage

---

## Diagram 1

```mermaid
flowchart TB
    ROOT["product — partitioned table"]
    P0["partition partner_hash_0<br/>~5M rows"]
    P1["partition partner_hash_1"]
    PN["partition partner_hash_N<br/>LIST/HASH by partner_id"]

    ROOT --> P0
    ROOT --> P1
    ROOT --> PN

    VH["version_history<br/>RANGE by valid_from monthly"]
```

---

## Diagram 2

```mermaid
flowchart LR
    MONGOS["mongos router"]
    S1["Shard 1<br/>partner_id A–M"]
    S2["Shard 2<br/>partner_id N–Z"]
    CFG["config servers"]

    MONGOS --> S1
    MONGOS --> S2
    CFG -.-> MONGOS
```

---

## Diagram 3

```mermaid
flowchart TB
    subgraph ilm["Index Lifecycle Management"]
        HOT["Hot — 7d<br/>3 primary shards, 2 replicas"]
        WARM["Warm — 30d<br/>shrink to 1 shard"]
        COLD["Cold — 90d<br/>searchable snapshots"]
        DEL["Delete tombstoned"]
    end
    HOT --> WARM --> COLD --> DEL
```

---

---

## Scenario 06

> Frequent updates, conflict resolution, reindexing & downstream sync

---

## Diagram 1

```mermaid
flowchart TB
    subgraph detect["Change detection"]
        HASH["content_hash diff"]
        CDC["PostgreSQL CDC<br/>Debezium / DMS"]
        WH["Partner webhook"]
    end

    subgraph bus["Event bus — Kafka"]
        CU["card.updated"]
        CD["card.deleted"]
        IR["index.requested"]
    end

    subgraph consumers["Downstream consumers"]
        ES["ES indexer<br/>incremental bulk"]
        QD["Qdrant embedder<br/>hash-gated"]
        API["Read API cache<br/>Redis invalidate"]
        RAG["AI advisor<br/>context refresh"]
    end

    HASH --> CU
    CDC --> CU
    WH --> CU
    CU --> ES
    CU --> QD
    CU --> API
    CU --> RAG
    CD --> ES
    CD --> QD
```

---

## Diagram 2

```mermaid
flowchart TD
    A["Two updates same SKU"] --> B{"Same content_hash?"}
    B -->|yes| C["Idempotent no-op"]
    B -->|no| D{"Compare source_ts + priority"}
    D --> E["Partner certified > user edit"]
    D --> F["Latest timestamp wins<br/>if equal priority"]
    E --> G["Write winner to Silver + PG"]
    F --> G
    G --> H["Emit single card.updated"]
```

---

## Diagram 3

```mermaid
sequenceDiagram
    participant K as Kafka
    participant I as Indexer
    participant ES as Elasticsearch
    participant A as Alias cards-search

    Note over I,ES: Zero-downtime full reindex
    I->>ES: bulk to cards-v2-new
    I->>ES: verify doc count + sample queries
    I->>A: atomic alias swap v1 → v2
    I->>ES: delete old index after 7d
```

---

---
