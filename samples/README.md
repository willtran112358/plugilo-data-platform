# Sample engineering code — as-is vs proposed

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

Run Python samples from repo root:

```bash
python samples/proposed/card_pipeline_sample.py
python samples/proposed/rag_card_chunker.py
python samples/proposed/qdrant_card_upsert.py
python samples/proposed/llm_eval_harness.py
```

**Prep docs (colorised Mermaid):** [`docs/06-qdrant-vector-db-and-knowledge-graphs.md`](../docs/06-qdrant-vector-db-and-knowledge-graphs.md) · [`docs/07-mlops-llm-evaluation.md`](../docs/07-mlops-llm-evaluation.md)
```
