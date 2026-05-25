# JD mapping — Senior Data Engineer (plugilo / DCI)

Portfolio alignment for roles requiring **4+ years** data engineering / data platform development.

---

## Required skills

| JD requirement | Repo evidence |
|----------------|---------------|
| **Python, SQL, ETL** (Airflow, Prefect, dbt) | [`samples/proposed/card_pipeline_sample.py`](../samples/proposed/card_pipeline_sample.py), [`airflow_card_freshness_dag.py`](../samples/proposed/airflow_card_freshness_dag.py), [`dq_contract.sql`](../samples/proposed/dq_contract.sql) |
| **MongoDB, PostgreSQL, Redis, Elasticsearch** | As-is in [`02-as-is-architecture.md`](02-as-is-architecture.md); proposed in [`03-to-be-architecture.md`](03-to-be-architecture.md); [`mongodb_feed_attributes.py`](../samples/proposed/mongodb_feed_attributes.py), [`redis_freshness_cache.py`](../samples/proposed/redis_freshness_cache.py), ES bulk in card pipeline |
| **Data lakes, message queues, monitoring** | Medallion + Kafka in to-be arch; [`airflow_card_freshness_dag.py`](../samples/proposed/airflow_card_freshness_dag.py) SLO sensors |
| **Data modeling & API-based exchange** | Silver SCD2 / dim_card in to-be; [`api_webhook_ingest.py`](../samples/proposed/api_webhook_ingest.py) |

---

## Nice-to-have

| JD | Repo evidence |
|----|---------------|
| **Vector DB (Qdrant)** | [`06-qdrant-vector-db-and-knowledge-graphs.md`](06-qdrant-vector-db-and-knowledge-graphs.md) · [`rag_card_chunker.py`](../samples/proposed/rag_card_chunker.py) · [`qdrant_card_upsert.py`](../samples/proposed/qdrant_card_upsert.py) |
| **Knowledge graphs** | [`06-qdrant-vector-db-and-knowledge-graphs.md`](06-qdrant-vector-db-and-knowledge-graphs.md) §3 GraphRAG |
| **MLOps / LLM eval** | [`07-mlops-llm-evaluation.md`](07-mlops-llm-evaluation.md) · [`llm_eval_harness.py`](../samples/proposed/llm_eval_harness.py) |
| **AWS Glue, S3, Azure Data Factory** | To-be: Bronze on S3/ADLS, Glue catalog; Airflow DAG uses S3 paths (portable to ADF) |

---

## Interview pitch (90s, EN)

> "plugilo turns fragmented OEM and distributor product data into live Cards on an IT channel network. I'd treat Content Factory feeds and plugilo's card graph as one lineage chain: contract-first ingestion into a medallion lake, event-driven freshness into PostgreSQL, Elasticsearch, and a vector index, with Redis for hot SKUs and Airflow-owned SLOs — so AI search and analytics share the same content hash, not stale silos."

---

## Discovery questions (week 1)

1. Which orchestrator is in prod — Airflow, Composer, Prefect, or cron only?  
2. Is Kafka already on `card.updated`? Who owns topic schema?  
3. Vector store: Qdrant self-hosted vs managed? Embedding model version pinned?  
4. CF1 → plugilo handoff: API, SFTP, or shared DB?  
5. Cloud primary region (EU vs US) for GDPR residency?
