# Scenario 03 — Ingestion Pipeline &amp; Workflow

> Bronze → Silver → Gold → search indexes — idempotency, retries & failure handling

Also available: [interactive HTML](03-ingestion-pipeline.html) (browser + Mermaid CDN).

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
