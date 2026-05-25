# MLOps pipelines & data for LLM evaluation — plugilo prep

> **Scope:** Nice-to-have JD — MLOps for **AI product advisor** (RAG + embed widget). Colorised Mermaid for interview whiteboards.

**Code samples:** [`samples/proposed/rag_card_chunker.py`](../samples/proposed/rag_card_chunker.py) · [`samples/proposed/llm_eval_harness.py`](../samples/proposed/llm_eval_harness.py)

---

## 1. MLOps vs LLMOps — what changes for plugilo

```mermaid
flowchart TB
    classDef classic fill:#eceff1,stroke:#546e7a,stroke-width:2px,color:#263238
    classDef llm fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e
    classDef data fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20

    subgraph mlops["Classic MLOps"]
        FEAT["Feature store<br/>ranking / recommend"]:::classic
        TRAIN["Train sklearn / LGBM"]:::classic
        REG["Model registry"]:::classic
        BATCH["Batch scoring"]:::classic
    end

    subgraph llmops["LLMOps — AI advisor"]
        CHUNK["Chunk + embed pipeline"]:::data
        RAG["RAG prompt + retrieval"]:::llm
        EVAL["Eval harness<br/>golden Q&A set"]:::llm
        PROMPT["Prompt registry<br/>versioned"]:::llm
        OBS["Tracing + cost + safety"]:::llm
    end

    FEAT --> TRAIN --> REG --> BATCH
    CHUNK --> RAG --> EVAL
    RAG --> OBS
    PROMPT -.-> RAG
```

| Dimension | Classic ML | LLM / RAG at plugilo |
|-----------|------------|----------------------|
| **Artifact** | `.pkl` / ONNX model | Prompt template + embedding model ID |
| **Input** | Feature vector | Retrieved Card chunks + user question |
| **Failure mode** | Wrong score | Hallucination, stale card, PII leak |
| **Eval metric** | AUC, RMSE | Grounding, citation rate, latency, cost |
| **Rollback** | Pin model version | Pin prompt + embedding + retrieval threshold |

---

## 2. End-to-end LLMOps pipeline (proposed)

```mermaid
flowchart TB
    classDef ingest fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef build fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef index fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e
    classDef serve fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef eval fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef gate fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20

    SILVER["Silver dim_card<br/>+ content_hash"]:::ingest
    CHUNK["Chunk export job"]:::build
    EMB["Embed batch<br/>Airflow task"]:::build
    QD["Qdrant upsert"]:::index
    PROMPT["Prompt v3.2<br/>in registry"]:::serve
    RAG["RAG API<br/>embed widget"]:::serve
    GOLD["mart_rag_training<br/>+ golden set"]:::eval
    HARNESS["Eval harness<br/>CI nightly"]:::eval
    GATE{"Pass thresholds?<br/>grounding ≥ 95%"}:::gate

    SILVER --> CHUNK --> EMB --> QD
    QD --> RAG
    PROMPT --> RAG
    GOLD --> HARNESS
    RAG --> HARNESS
    HARNESS --> GATE
    GATE -->|yes| RAG
    GATE -->|no| PROMPT
```

---

## 3. Data for LLM evaluation — golden set design

Evaluation data is **not** random production logs — it is a **curated contract** between product, data, and AI teams.

```mermaid
flowchart LR
    classDef human fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f
    classDef auto fill:#fff8e1,stroke:#f9a825,stroke-width:2px,color:#e65100
    classDef store fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1

    SME["Product / CS<br/>writes expected answer"]:::human
    DE["Data eng<br/>freezes card snapshot"]:::human
    SYN["Synthetic augment<br/>paraphrase questions"]:::auto
    REG["Golden set registry<br/>versioned JSONL"]:::store
    RUN["Eval harness run"]:::auto

    SME --> REG
    DE --> REG
    SYN --> REG
    REG --> RUN
```

### 3.1 Golden record schema (plugilo)

| Field | Example | Why |
|-------|---------|-----|
| `eval_id` | `eval-0042` | Traceability |
| `question` | "Does ThinkPad X1 have 32GB RAM?" | User phrasing |
| `locale` | `de` | Filter retrieval |
| `partner_id` | `oem_lenovo` | Tenant scope |
| `expected_card_ids` | `["card-1001"]` | Grounding target |
| `forbidden_card_ids` | `["card-0999"]` | Must not cite retired SKU |
| `expected_facts` | `["32GB RAM", "Gen 12"]` | Optional substring checks |
| `snapshot_hash` | `content_hash` at freeze | Detect stale eval |
| `tier` | `P0` / `regression` | CI gate vs weekly |

### 3.2 Golden set categories

```mermaid
pie showData
    title Golden set mix (target ~200 cases)
    "SKU fact lookup" : 35
    "Compare / alternative" : 25
    "Multi-card stack" : 15
    "Stale card trap" : 15
    "Wrong locale / brand" : 10
    "GDPR / no PII" : 10
    "Adversarial / jailbreak" : 10
    "Long context stress" : 10
```

---

## 4. Eval metrics — what to measure

```mermaid
flowchart TB
    classDef retrieval fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e
    classDef generation fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef ops fill:#e0f7fa,stroke:#00838f,stroke-width:2px,color:#006064

    subgraph ret["Retrieval quality"]
        R1["Recall@k<br/>expected card in top-k"]:::retrieval
        R2["MRR / nDCG"]:::retrieval
        R3["Filter violation rate<br/>wrong partner_id"]:::retrieval
    end

    subgraph gen["Generation quality"]
        G1["Grounding rate<br/>cited card_id ∈ context"]:::generation
        G2["Factuality / LLM-judge<br/>on expected_facts"]:::generation
        G3["Hallucination rate<br/>cited card not in context"]:::generation
        G4["Refusal rate<br/>when no context"]:::generation
    end

    subgraph op["Production SLOs"]
        O1["P95 latency < 3s"]:::ops
        O2["Cost per 1k queries"]:::ops
        O3["Safety: PII leak = 0"]:::ops
    end
```

| Metric | Formula / rule | CI gate (example) |
|--------|----------------|-------------------|
| **Recall@8** | `expected_card_ids ∩ retrieved_ids ≠ ∅` | ≥ 92% on P0 set |
| **Grounding rate** | Answer cites only IDs from retrieval context | ≥ 95% |
| **Stale trap pass** | Question on superseded `content_hash` → correct new card | 100% on stale suite |
| **Citation required** | No answer without `card_id` reference | 100% |
| **Latency P95** | End-to-end RAG | < 3000 ms |
| **Cost** | Tokens in + out per query | Alert if +20% vs baseline |

---

## 5. Eval harness workflow (CI + pre-prod)

```mermaid
sequenceDiagram
    participant CI as GitHub CI / Airflow
    participant H as Eval harness
    participant R as RAG staging
    participant Q as Qdrant staging
    participant REG as Golden registry v1.4

    CI->>H: trigger on prompt/embedding PR
    H->>REG: load golden set
    loop each eval case
        H->>R: question + partner_id
        R->>Q: retrieve
        Q-->>R: chunks
        R-->>H: answer + citations + latency
        H->>H: score grounding + recall
    end
    H-->>CI: report.json + pass/fail
    alt fail grounding
        CI-->>CI: block merge
    end
```

### 5.1 Regression tiers

| Tier | When | Cases | Action on fail |
|------|------|-------|----------------|
| **Smoke** | Every PR | 20 P0 | Block merge |
| **Nightly** | 02:00 UTC | Full 200+ | Slack + ticket |
| **Pre-release** | Before widget rollout | + adversarial | CTO sign-off |
| **Post-deploy** | Canary 5% traffic | Live sample + golden shadow | Auto rollback |

---

## 6. Experiment tracking (MLflow-style for LLM)

```mermaid
flowchart LR
    classDef exp fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef track fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20

    E1["Exp A<br/>embed bge-large<br/>chunk 800"]:::exp
    E2["Exp B<br/>embed openai v3<br/>chunk 1200"]:::exp
    LOG["Experiment log<br/>params + metrics + artifact"]:::track
    WIN["Promote winner<br/>to prod registry"]:::track

    E1 --> LOG
    E2 --> LOG
    LOG --> WIN
```

**Log per experiment run:**

- `embedding_model`, `chunk_size`, `top_k`, `score_threshold`, `prompt_version`
- Metrics: Recall@8, grounding %, P95 latency, $/1k queries
- Artifact: `report.html`, failed case IDs

---

## 7. plugilo-specific failure modes & data fixes

```mermaid
flowchart TB
    classDef problem fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef fix fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20

    P1["Stale vector index"]:::problem
    F1["Kafka card.updated<br/>re-embed on hash change"]:::fix
    P2["ES hit but vector miss"]:::problem
    F2["Hybrid retrieval<br/>union + rerank"]:::fix
    P3["Wrong partner catalog"]:::problem
    F3["Mandatory partner_id filter"]:::fix
    P4["LLM cites pretty URL not card_id"]:::problem
    F4["Prompt: must cite card_id<br/>regex validate in harness"]:::fix
    P5["Eval set drift"]:::problem
    F5["snapshot_hash per case<br/>re-freeze quarterly"]:::fix

    P1 --> F1
    P2 --> F2
    P3 --> F3
    P4 --> F4
    P5 --> F5
```

---

## 8. Interview talking points (EN)

1. **"LLM quality is a data pipeline problem first."** — Fresh `content_hash`, chunk contract, and golden set before tuning temperature.

2. **"We gate releases on grounding, not BLEU."** — Business cares that answers cite the right Card, not fluent prose.

3. **"Eval data is a product artifact."** — SMEs own expected answers; data eng freezes snapshots; CI blocks regressions.

4. **"MLOps observability extends to dollars."** — Token cost per partner tier feeds FinOps mart.

---

## 9. Repo cross-links

| Topic | Doc / code |
|-------|------------|
| Vector / Qdrant | [`06-qdrant-vector-db-and-knowledge-graphs.md`](06-qdrant-vector-db-and-knowledge-graphs.md) |
| To-be AI plane | [`03-to-be-architecture.md`](03-to-be-architecture.md) |
| Chunking | [`../samples/proposed/rag_card_chunker.py`](../samples/proposed/rag_card_chunker.py) |
| Eval harness | [`../samples/proposed/llm_eval_harness.py`](../samples/proposed/llm_eval_harness.py) |
| JD mapping | [`05-jd-data-engineer-mapping.md`](05-jd-data-engineer-mapping.md) |
