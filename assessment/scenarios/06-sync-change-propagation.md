# Scenario 06 — Data Synchronization &amp; Change Propagation

> Frequent updates, conflict resolution, reindexing & downstream sync

Also available: [interactive HTML](06-sync-change-propagation.html) (browser + Mermaid CDN).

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
