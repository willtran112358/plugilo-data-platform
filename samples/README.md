# Sample engineering code — as-is vs proposed

Reference pipeline code for the plugilo data platform. Each sample maps to a layer in the target architecture.

---

## Pipeline overview (how samples connect)

```mermaid
flowchart TB
    classDef ingest fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef transform fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef store fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef search fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef orch fill:#e0f7fa,stroke:#00838f,stroke-width:2px,color:#006064
    classDef gov fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef cache fill:#fff8e1,stroke:#f9a825,stroke-width:2px,color:#e65100
    classDef ai fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e

    WH["api_webhook_ingest.py<br/>idempotent delivery_id"]:::ingest
    PIPE["card_pipeline_sample.py<br/>Bronze → Silver → ES bulk"]:::transform
    MONGO["mongodb_feed_attributes.py<br/>flex attribute upsert"]:::store
    DQ["dq_contract.sql<br/>freshness + referential tests"]:::gov
    AF["airflow_card_freshness_dag.py<br/>medallion + SLO sensors"]:::orch
    REDIS["redis_freshness_cache.py<br/>hot card TTL"]:::cache
    CHUNK["rag_card_chunker.py<br/>structured chunks"]:::ai
    QD["qdrant_card_upsert.py<br/>hash-gated embed"]:::search
    EVAL["llm_eval_harness.py<br/>golden set + grounding"]:::ai

    WH --> PIPE
    PIPE --> MONGO
    PIPE --> DQ
    AF --> PIPE
    PIPE --> REDIS
    PIPE --> CHUNK --> QD
    QD --> EVAL
    CHUNK --> EVAL
```

---

## Sample map by layer

```mermaid
flowchart LR
    classDef ingest fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef silver fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef serve fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef ai fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e

    subgraph ingest_layer["Ingest"]
        A["api_webhook_ingest.py"]:::ingest
    end

    subgraph silver_layer["Transform &amp; DQ"]
        B["card_pipeline_sample.py"]:::silver
        C["dq_contract.sql"]:::silver
        D["airflow_card_freshness_dag.py"]:::silver
    end

    subgraph serve_layer["Serve &amp; cache"]
        E["mongodb_feed_attributes.py"]:::serve
        F["redis_freshness_cache.py"]:::serve
        G["qdrant_card_upsert.py"]:::serve
    end

    subgraph ai_layer["AI / RAG"]
        H["rag_card_chunker.py"]:::ai
        I["llm_eval_harness.py"]:::ai
    end

    A --> B --> E
    B --> G
    B --> F
    G --> H --> I
    D --> B
    C -.-> B
```

| Pattern | As-is (typical) | Proposed sample |
|---------|-----------------|-----------------|
| **Card ingest** | CF1 file drops + ad-hoc Python; manual QC | [`proposed/card_pipeline_sample.py`](proposed/card_pipeline_sample.py) — contract, idempotent silver, ES bulk |
| **DQ / SQL** | Reactive SQL in prod DB | [`proposed/dq_contract.sql`](proposed/dq_contract.sql) — freshness, referential, volume anomaly |
| **RAG / vectors** | Batch embed; index drift vs ES | [`proposed/rag_card_chunker.py`](proposed/rag_card_chunker.py) · [`proposed/qdrant_card_upsert.py`](proposed/qdrant_card_upsert.py) |
| **LLM evaluation** | Ad-hoc manual checks | [`proposed/llm_eval_harness.py`](proposed/llm_eval_harness.py) — golden set, grounding, recall@k |
| **Orchestration** | Cron / partial Airflow | [`proposed/airflow_card_freshness_dag.py`](proposed/airflow_card_freshness_dag.py) — medallion + SLO sensors |
| **Hot read path** | App hits PG/ES every time | [`proposed/redis_freshness_cache.py`](proposed/redis_freshness_cache.py) — tier-1 SKU cache + TTL |
| **Semi-structured attrs** | Mixed JSON in app | [`proposed/mongodb_feed_attributes.py`](proposed/mongodb_feed_attributes.py) — feed snapshot store |
| **API exchange** | Partner-specific REST handlers | [`proposed/api_webhook_ingest.py`](proposed/api_webhook_ingest.py) — idempotent webhook + lineage |

---

## Card update sequence (samples in context)

```mermaid
sequenceDiagram
    participant P as Partner
    participant W as api_webhook_ingest.py
    participant C as card_pipeline_sample.py
    participant Q as dq_contract.sql
    participant M as mongodb_feed_attributes.py
    participant R as redis_freshness_cache.py
    participant K as qdrant_card_upsert.py

    P->>W: webhook delivery_id + payload
    W->>C: accepted + lineage_id
    C->>Q: run contract tests
    alt DQ pass
        C->>M: upsert flex attributes
        C->>R: invalidate / refresh cache
        C->>K: embed if content_hash changed
    else DQ fail
        C-->>P: quarantine + alert
    end
```

Run Python samples from repo root:

```bash
python samples/proposed/card_pipeline_sample.py
python samples/proposed/rag_card_chunker.py
python samples/proposed/qdrant_card_upsert.py
python samples/proposed/llm_eval_harness.py
```

**Related docs (colorised Mermaid):**

- [`docs/08-database-design.md`](../docs/08-database-design.md) — ERD, multi-store map, partitioning
- [`docs/06-qdrant-vector-db-and-knowledge-graphs.md`](../docs/06-qdrant-vector-db-and-knowledge-graphs.md) — vector + graph RAG
- [`docs/07-mlops-llm-evaluation.md`](../docs/07-mlops-llm-evaluation.md) — LLM eval framework
