# As-Is Architecture — plugilo / DCI data platform (hypothesis)

> **Trạng thái:** Suy luận từ JD, sản phẩm công khai (plugilo.com, dci.de), báo cáo DCI, và pattern SaaS content B2B. **Chưa phải** kiến trúc nội bộ thật — dùng cho phỏng vấn & **discovery week 1** (đánh dấu ✅/❌ sau khi vào công ty).

**Liên quan:** [`01-business-context.md`](01-business-context.md) · To-be: [`03-to-be-architecture.md`](03-to-be-architecture.md)

---

## 1. Landscape overview (as-is — hypothesis)

```mermaid
flowchart TB
    subgraph org["DCI Group"]
        DCI["DCI AG"]
        CF1["Content Factory 1<br/>Produktdaten ops"]
        PLU["plugilo Inc.<br/>Platform + AI"]
        MED["DCI Medien<br/>Newsletter / reach"]
        VN["Hanoi dev center"]
    end

    subgraph clients["B2B clients"]
        OEM["OEM / manufacturers"]
        DIST["Distributors"]
        PUB["Publishers / channels"]
    end

    subgraph sources["Data sources (fragmented)"]
        PIM["PIM / ERP / APIs"]
        FILES["CSV, Excel, PDF"]
        DAM["DAM uploads"]
        SCRAPE["Web / scrapers"]
    end

    subgraph cf1_ops["CF1 operational layer"]
        MANUAL["Manual QC / data entry"]
        ETL1["Ad-hoc ETL scripts"]
        WTC["Legacy Webtradecenter<br/>patterns?"]
    end

    subgraph plugilo_app["plugilo application layer"]
        API["App API / services"]
        PG["PostgreSQL<br/>cards, users, partners"]
        MONGO["MongoDB<br/>documents / flexible attrs?"]
        ES["Elasticsearch<br/>search"]
        AI0["AI advisor / WAI<br/>early RAG"]
    end

    subgraph analytics_as_is["Analytics (immature?)"]
        BATCH["Nightly batch jobs"]
        BI0["Ad-hoc SQL / exports"]
    end

    OEM --> sources
    DIST --> sources
    sources --> CF1
    CF1 --> MANUAL --> ETL1
    ETL1 --> API
    CF1 --> API
    API --> PG
    API --> MONGO
    API --> ES
    API --> AI0
    PG --> BATCH
    BATCH --> BI0
    MED --> PUB
    PLU --> API
    DCI --> CF1
    DCI --> PLU
    VN -.-> API
```

**Một câu as-is:** Dữ liệu vào từ **nhiều kênh + CF1 ops**, được đẩy vào **OLTP plugilo** và **ES**; **lake/warehouse thống nhất** và **streaming contract** có thể chưa mature; **AI** gắn trực tiếp DB/index hơn là platform data riêng.

---

## 2. Logical component map

| Layer | Component (as-is) | Vai trò | Confidence |
|-------|-------------------|---------|------------|
| **Ingestion** | CF1 workflows, file drops, API connectors | Thu thập & chuẩn hóa thủ công/bán tự động | High |
| **Core app** | plugilo services (microservices?) | Card CRUD, Stacks, partner network | High |
| **OLTP** | PostgreSQL | System of record Cards/partners | Medium (JD) |
| **Document** | MongoDB | Semi-structured attrs, feeds | Medium (JD) |
| **Search** | Elasticsearch | Keyword / catalog search | High (JD) |
| **AI** | WAI / LLM + embed widget | Product advisor, semantic Q&A | High (public) |
| **Batch** | Cron / Airflow (partial?) | Nightly sync, reports | Medium |
| **Streaming** | Kafka (limited?) | Real-time card update | Low–Medium |
| **Lake/DWH** | S3 + ad-hoc OR none unified | Historical, ML features | Low |
| **Governance** | Basic auth; GDPR tools marketing | PII, consent | Medium |
| **Observability** | App logs; pipeline alerts weak | Incidents discovered late | Hypothesis |

---

## 3. Data flow — Card publish (as-is critical path)

```mermaid
sequenceDiagram
    participant OEM as OEM feed / CF1
    participant Ing as Ingestion (batch)
    participant API as plugilo API
    participant PG as PostgreSQL
    participant ES as Elasticsearch
    participant AI as AI advisor

    OEM->>Ing: file / API (async)
    Note over Ing: Schema varies by partner<br/>Manual QC possible
    Ing->>API: POST /cards (sync)
    API->>PG: upsert card
    API->>ES: index (sync or delayed job)
    Note over ES: Lag if batch-only reindex
    PG-->>AI: read for RAG (stale risk)
    ES-->>AI: keyword retrieval
```

**As-is gaps (typical — validate in interview):**

| Gap | Symptom | Business impact |
|-----|---------|-----------------|
| **No single lineage_id** | Không trace answer → source feed | Audit / brand trust |
| **Batch-heavy ES refresh** | Dealer thấy SKU cũ | Wrong orders, AI hallucination context |
| **CF1 vs plugilo silo** | Duplicate mapping logic | Cost, inconsistency |
| **No data contract** | Bad row vào production | Broken cards on network |
| **AI index ≠ ES index** | Advisor khác search UI | User confusion |
| **Limited cost telemetry** | Cloud bill surprise | Margin pressure |

---

## 4. Integration inventory (as-is template)

| Source | Target | Protocol | Frequency | Issue (hypothesis) |
|--------|--------|----------|-----------|-------------------|
| OEM PIM API | CF1 / plugilo | REST | Daily / on-demand | Schema drift |
| Distributor CSV | CF1 | SFTP / email | Weekly | Encoding, duplicates |
| DAM (drag-drop) | plugilo | HTTPS | Ad-hoc | No versioning |
| plugilo OLTP | Elasticsearch | App job | Hourly? | Freshness SLO miss |
| plugilo OLTP | Vector index | Batch embed | Daily? | Stale RAG |
| Web events (embed) | Analytics | JS beacon | Real-time | Not in warehouse |
| DCI Medien | Newsletter | Internal | Campaign | Attribution weak |

*Điền cột **Issue** sau discovery.*

---

## 5. Org & ownership (data)

```text
┌─────────────────────────────────────────────────────────┐
│ CTO / Solution Architects                                │
├──────────────────────┬──────────────────────────────────┤
│ Product (Cards, AI)  │ CF1 ops (content factory)         │
├──────────────────────┼──────────────────────────────────┤
│ Eng (app, FE, BE)    │ DE/DA/DS (small, distributed?)  │
│ Hanoi + DE/US        │                                   │
└──────────────────────┴──────────────────────────────────┘
```

**As-is risk:** Data platform **không có single owner** → JD tuyển **Data Leader** để gom strategy.

---

## 6. Security & compliance (as-is)

| Area | State (hypothesis) | Gap vs enterprise OEM |
|------|-------------------|------------------------|
| **GDPR** | Marketing claims compliant analytics | DPIA for AI logging? |
| **SOC 2** | Roadmap / partial | Type II not complete |
| **Multi-tenant** | `partner_id` in app | Row-level in lake/index? |
| **Secrets** | Cloud IAM | Rotation, audit trail |
| **PII** | User accounts, newsletter | Erasure across ES + vectors |

---

## 7. Non-functional as-is

| Area | State |
|------|-------|
| **Freshness** | No published SLO; partner complaints drive fixes |
| **Scale** | ~€700K segment revenue — moderate data volume; **spike risk** if mass market |
| **DR** | Unknown RPO/RTO |
| **Catalog** | No enterprise data catalog |
| **Lineage** | Manual documentation |
| **Cost** | Not FinOps-mature |

---

## 8. Decisions likely already locked (don’t fight day 1)

| Decision | Implication |
|----------|-------------|
| **Card** as core domain object | Model everything around `card_id` + versions |
| **CF1 + plugilo** both stay | Integrate pipelines, don’t merge companies |
| **Elasticsearch** in stack | Evolve, don’t rip out on day 1 |
| **EU/US entities** | Data residency questions early |
| **Investment in AI advisor** | RAG path is strategic, not optional |

---

## 9. Discovery checklist (week 1 — turn hypothesis into fact)

| # | Question | As-is answer |
|---|----------|--------------|
| 1 | SoT for product attributes — PG or external PIM? | |
| 2 | How does CF1 hand off to plugilo — API, DB, files? | |
| 3 | ES update: sync API, CDC, or nightly? | |
| 4 | Kafka already in prod? Topics? | |
| 5 | Cloud: AWS primary or Azure? Regions? | |
| 6 | Vector DB chosen? Who runs embeddings? | |
| 7 | Existing Airflow/Composer? Where hosted? | |
| 8 | Biggest incident last 90 days? | |

---

## 10. Whiteboard script (2 min, EN)

> "As-is, I'd expect a dual path: Content Factory handles heavy product-data capture, plugilo's app database and Elasticsearch serve the live network, and AI may read indexes that lag the source. The gap I'd close first is unified lineage from OEM feed to card to search and RAG, with event-driven freshness for tier-one SKUs."
