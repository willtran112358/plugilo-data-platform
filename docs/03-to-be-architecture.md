# To-Be Architecture — plugilo data platform (proposed)

> **Đề xuất** cho **Senior Data Engineer / Data Platform** — evolutionary từ as-is ([`02-as-is-architecture.md`](02-as-is-architecture.md)), align JD (lake, streaming, governance, RAG, FinOps).

**Horizon:** 12–18 tháng · **Phased:** 0–90d foundation → 6m hardening → 12m AI-scale

**Executive deep dive (EN, screenshots + why per step):** [`09-proposed-solution-deep-dive.md`](09-proposed-solution-deep-dive.md)  
**Static diagrams (GitHub-safe SVG):** [`assets/data-platform-8-steps.svg`](assets/data-platform-8-steps.svg) · [`assets/card-change-propagation.svg`](assets/card-change-propagation.svg)

<p align="center">
  <img src="assets/data-platform-8-steps.svg" alt="Proposed eight-step pipeline" width="800"/>
</p>

---

## 1. Target principles

| Principle | Meaning |
|-----------|---------|
| **One lineage chain** | CF1 feed → Bronze → Silver Card → ES + Vector → RAG |
| **Contract-first** | Bad data quarantined; never silent fail to Gold |
| **Event-driven freshness** | `card.updated` for priority SKUs |
| **Dual search, single truth** | Same `content_hash` drives ES + embeddings |
| **Tenant isolation** | `partner_id` / `tenant_id` everywhere |
| **Evolutionary** | Keep PostgreSQL SoT; add lake — no big-bang rewrite |

---

## 2. To-be landscape

```mermaid
flowchart TB
    subgraph sources["Sources"]
        PIM["PIM / APIs"]
        CF1["CF1 feeds<br/>files + QC"]
        WEB["Web / embed events"]
    end

    subgraph ingest["Ingestion plane"]
        AF["Airflow / Composer"]
        KF["Kafka<br/>card.updated"]
        CDC["CDC from PostgreSQL<br/>optional"]
    end

    subgraph lake["Data platform — medallion"]
        BR["Bronze S3 / ADLS<br/>immutable"]
        SV["Silver DW<br/>dim_card SCD2"]
        GD["Gold marts<br/>partner, engagement"]
        CAT["Catalog + lineage<br/>OpenMetadata / Glue"]
    end

    subgraph serve["Serving plane"]
        PG["PostgreSQL<br/>operational SoT"]
        ES["Elasticsearch"]
        VD["Qdrant / Pinecone"]
    end

    subgraph ai["AI plane"]
        CHUNK["Chunk + embed jobs"]
        RAG["RAG orchestrator"]
        EVAL["Eval harness + golden set"]
    end

    subgraph gov["Governance"]
        DQ["Contracts + GE/dbt tests"]
        OBS["Freshness SLO + cost"]
        GDPR["Erasure orchestrator"]
    end

    PIM --> AF
    CF1 --> AF
    AF --> BR --> SV --> GD
    PG --> CDC --> KF
    SV --> KF
    KF --> ES
    KF --> CHUNK --> VD
    GD --> RAG
    VD --> RAG
    ES --> RAG
    RAG --> EVAL
    WEB --> KF
    DQ -.-> SV
    OBS -.-> AF
    GDPR -.-> BR
    GDPR -.-> ES
    GDPR -.-> VD
    CAT -.-> BR
```

---

## 3. Layer detail

### 3.1 Bronze

| Attribute | Spec |
|-----------|------|
| **Format** | Parquet / JSONL, partitioned `source_system/ingest_date` |
| **Retention** | 24–36 months (GDPR + audit) |
| **Metadata** | `ingest_ts`, `source_uri`, `lineage_id`, raw payload hash |

### 3.2 Silver (conformed)

| Model | Grain | Notes |
|-------|-------|-------|
| `dim_partner` | partner_id | Tier, locale, contract |
| `dim_card` | card_id | SCD2 on `content_hash` |
| `fact_card_version` | version_id | Full history |
| `fact_engagement` | event_id | Clicks, embed, newsletter |
| `quarantine_feed` | row_id | Failed contract |

### 3.3 Gold (consumption)

| Mart | Consumers |
|------|-----------|
| `mart_partner_kpi` | Sales, CS, Prime renewal |
| `mart_search_quality` | Search team, freshness SLO |
| `mart_rag_training` | AI — chunk exports with labels |
| `mart_finops` | Leadership — $/partner, $/1M cards |

---

## 4. Critical flow — to-be Card update

```mermaid
sequenceDiagram
    participant CF1 as CF1 / OEM
    participant AF as Airflow
    participant BR as Bronze
    participant SV as Silver
    participant K as Kafka
    participant PG as PostgreSQL
    participant ES as Elasticsearch
    participant V as Vector DB
    participant AI as AI advisor

    CF1->>AF: validated feed
    AF->>BR: land raw
    AF->>SV: contract check + upsert
    alt contract fail
        SV-->>AF: quarantine alert
    else pass
        SV->>PG: publish card (API/CDC)
        SV->>K: card.updated
        K->>ES: incremental index
        K->>V: re-embed if hash changed
        K->>AI: cache invalidate
    end
```

**SLO (proposed):**

| Tier | Freshness (source → ES/vector) |
|------|--------------------------------|
| **P0** (top SKUs / Prime) | **< 1 hour** |
| **P1** | **< 6 hours** |
| **P2** | **< 24 hours** |

---

## 5. RAG to-be

```mermaid
flowchart LR
    Q["User question"] --> ORCH["Orchestrator"]
    ORCH --> RET["Retrieve<br/>vector + keyword"]
    RET --> FILT["Metadata filter<br/>partner, locale, active"]
    FILT --> CTX["Grounded context<br/>card_id citations"]
    CTX --> LLM["LLM"]
    LLM --> ANS["Answer + sources"]
    ANS --> LOG["Log for eval"]
```

| Control | Implementation |
|---------|----------------|
| **No stale P0** | Block retrieve if `updated_at` > SLO |
| **Grounding** | Require `card_id` in context; eval checks citation |
| **Regression** | Golden Q&A on every index/model change |
| **Cost** | Embed only on `content_hash` change |

Code sample: [`../samples/rag_card_chunker.py`](../samples/rag_card_chunker.py)

---

## 6. Governance & compliance (to-be)

| Capability | Tool pattern |
|------------|--------------|
| **Catalog** | OpenMetadata / AWS Glue / Data Catalog |
| **Lineage** | OpenLineage from Airflow + dbt |
| **Contracts** | YAML + dbt tests + quarantine table |
| **PII tags** | Column tags → mask in Gold |
| **GDPR erase** | Workflow: tombstone → purge BR retention → ES delete → vector delete |
| **SOC 2** | Access reviews, change management via CI/CD, audit logs |

---

## 7. Observability & FinOps

| Metric | Alert |
|--------|-------|
| Pipeline SLA miss | PagerDuty |
| DQ critical fail | Block gold publish |
| Freshness % by tier | Dashboard |
| ES/vector lag | > SLO threshold |
| Daily cloud $ | Anomaly > 20% WoW |

**FinOps targets (12m):** -15% $/1M card updates via incremental embed + S3 lifecycle + ES ILM.

---

## 8. As-is → To-be gap matrix

| Gap (as-is) | To-be capability | Phase |
|-------------|------------------|-------|
| CF1/plugilo silo | Unified Bronze ingestion | 0–90d |
| No contracts | `card_product_v1` + quarantine | 0–90d |
| ES lag | Kafka `card.updated` | 90–180d |
| No lake | S3 medallion + Silver DW | 90–180d |
| RAG stale | Hash-gated embed + eval | 90–180d |
| No catalog | OpenMetadata rollout | 180d+ |
| SOC 2 gaps | Control mapping + automation | 12m |

---

## 9. Phased roadmap

```mermaid
gantt
    title To-be rollout (indicative)
    dateFormat YYYY-MM
    section Phase 0
    Discovery + quick win DAG     :2026-06, 1M
    section Phase 1
    Bronze + contracts + catalog  :2026-07, 3M
    section Phase 2
    Kafka + ES incremental        :2026-10, 3M
    section Phase 3
    RAG eval + vector production  :2027-01, 4M
    section Phase 4
    SOC2 readiness + FinOps       :2027-05, 3M
```

| Phase | Duration | Outcomes |
|-------|----------|----------|
| **0** | Days 1–30 | As-is validated; 1 flaky pipeline fixed; SLO defined |
| **1** | Mo 2–4 | Bronze live; Silver `dim_card`; DQ blocking |
| **2** | Mo 5–8 | Kafka path P0; ES/vector sync |
| **3** | Mo 9–12 | RAG eval ≥80%; partner analytics marts |
| **4** | Mo 12–18 | SOC 2 readiness; multi-region if needed |

Chi tiết 90 ngày: [`assessment/architecture-document.md`](../assessment/architecture-document.md) §10

---

## 10. Cloud reference (AWS variant — adjust if Azure)

| Concern | AWS service |
|---------|-------------|
| Lake | S3 |
| ETL | Glue / EMR Serverless |
| Orchestration | MWAA (Airflow) |
| Stream | MSK (Kafka) |
| WH | Redshift or Athena + Iceberg |
| OLTP sync | DMS CDC → Kafka |
| Search | OpenSearch (ES-compatible) |
| Vector | OpenSearch k-NN or Qdrant managed |
| Catalog | Glue Data Catalog + Lake Formation |
| Secrets | Secrets Manager |

**Azure variant:** ADLS Gen2, Synapse, Event Hubs, Azure Data Factory, Cognitive Search.

---

## 11. Team & operating model

| Role | Responsibility |
|------|----------------|
| **Data Leader (you)** | Strategy, architecture, prioritization, hands-on critical paths |
| **DE x2–4** | Pipelines, IaC, on-call rotation |
| **DA x1** | Partner KPI marts, BI |
| **DS x1** | RAG eval, ranking features (dotted to AI) |
| **AI lead** | Models, prompts — **consumer** of Gold/RAG exports |

**Rituals:** Weekly DQ review; biweekly FinOps; monthly demo to Product.

---

## 12. Interview whiteboard (3 min to-be, EN)

> "To-be, Content Factory and OEM feeds land in Bronze with contracts, Silver holds the versioned card graph, and every approved change emits card.updated to refresh PostgreSQL, Elasticsearch, and vectors in one lineage chain. RAG only retrieves cards that pass freshness and grounding evals. That's how we scale Prime partners and the free embed advisor without breaking GDPR or margin."

---

## 13. Related files

| File | Content |
|------|---------|
| [`04-as-is-to-be-summary.md`](04-as-is-to-be-summary.md) | 1-page compare + talking points |
| [`../samples/proposed/card_pipeline_sample.py`](../samples/proposed/card_pipeline_sample.py) | Silver upsert + ES bulk |
| [`../assessment/architecture-document.md`](../assessment/architecture-document.md) | Data Lead assessment — full architecture |
