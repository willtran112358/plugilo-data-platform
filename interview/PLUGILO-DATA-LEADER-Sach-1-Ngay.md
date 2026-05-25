# SÁCH MỘT NGÀY: plugilo Data Platform Technical Leader
## Business pain → Architecture → Engineering → Phỏng vấn 3 vòng

**Phiên bản:** 1.0 · **Thời gian đọc:** 8–10 giờ (1 ngày)  
**Mục tiêu:** Sau khi đọc xong, bạn (1) kể được plugilo business + pain bằng tiếng Anh, (2) vẽ to-be data platform + RAG, (3) trình bày code sample & 90-day plan, (4) trả lời ~80% câu hỏi Round 2.

> *Pack:* `interview/plugilo-reco-data-leader` — đọc kèm `00-quick-analysis-business.md`, `CV-WillTran-Plugilo-Data-Leader.md`, `samples/`.

---

## MỤC LỤC

| # | Phần | Anchor |
|---|------|--------|
| 0 | Cách đọc trong 1 ngày | [phan-0](#phan-0) |
| 1 | Vai trò & JD mapping | [phan-1](#phan-1) |
| 2 | plugilo business & pain points | [phan-2](#phan-2) |
| 3 | Data platform fundamentals | [phan-3](#phan-3) |
| 4 | Solution architecture (to-be) | [phan-4](#phan-4) |
| 5 | Case study end-to-end | [phan-5](#phan-5) |
| 6 | Governance: GDPR, SOC 2, contracts | [phan-6](#phan-6) |
| 7 | Hands-on & sample code | [phan-7](#phan-7) |
| 8 | 90-day grow plan (leader) | [phan-8](#phan-8) |
| 9 | 3 vòng phỏng vấn | [phan-9](#phan-9) |
| 10 | 25 câu hỏi (VN + EN) | [phan-10](#phan-10) |
| 11 | Cheat sheet | [phan-11](#phan-11) |

---

<a id="phan-0"></a>

# PHẦN 0: Cách đọc sách trong 1 ngày

```mermaid
gantt
    title Lộ trình 1 ngày — plugilo Data Leader
    dateFormat HH:mm
    axisFormat %H:%M
    section Sáng
    Business 00-quick-analysis     :08:00, 45m
    Phần 1-2 JD + pain             :08:45, 75m
    Case study Phần 5              :10:00, 90m
    Architecture Phần 4            :11:30, 60m
    section Chiều
    Governance Phần 6              :13:00, 60m
    Code samples Phần 7            :14:00, 90m
    Interview Phần 9-10            :15:30, 90m
    CV + 90-day plan               :17:00, 60m
```

| Khung giờ | Việc |
|-----------|------|
| 08:00 | Đọc `00-quick-analysis-business.md` |
| 09:00 | Phần 2 + 5 — tự kể case **stale product card** |
| 11:00 | Phần 4 — vẽ whiteboard 3 lần |
| 14:00 | Chạy `samples/card_pipeline_sample.py` |
| 16:00 | `01-round2-technical-prep.md` — nói to 90s intro |
| 17:00 | Chỉnh `CV-WillTran-Plugilo-Data-Leader.md` |

**Quy tắc vàng:** **Business pain → Data contract → Pipeline → Search/AI → Governance**

---

<a id="phan-1"></a>

# PHẦN 1: Vai trò & JD mapping

## 1.1 Technical Leader (Data) tại plugilo là gì?

Bạn **không** chỉ chạy ETL. Bạn **own**:

| Trụ | Nội dung |
|-----|----------|
| **Strategy** | Lake/warehouse/ML/RAG roadmap 12–18 tháng |
| **Architecture** | Batch + streaming, ES + vector, multi-tenant |
| **Execution** | Hands-on pipeline, review code, unblock team |
| **People** | Mentor DE / DA / DS; hiring; prioritization |
| **Trust** | DQ, lineage, GDPR, SOC 2 readiness |
| **Money** | FinOps — storage, compute, query cost |

```mermaid
flowchart TB
    CTO["CTO"]
    YOU["Data Leader — YOU"]
    PO["Product Owners"]
    AI["AI / LLM team"]
    DE["Data Engineers"]
    DA["Analysts"]
    DS["Data Scientists"]

    CTO --> YOU
    YOU --> DE
    YOU --> DA
    YOU --> DS
    PO --> YOU
    AI --> YOU
    YOU --> PO
    YOU --> AI
```

## 1.2 JD → bằng chứng của bạn (điền số từ CV gốc)

| JD bullet | Câu chuyện của bạn |
|-----------|-------------------|
| Data lake, warehouse, ML | MSB S3+Glue; ANZ GCS+BQ; banking medallion |
| Batch & streaming | Airflow; Kafka 1–2M/day Techcombank |
| DQ, governance, metadata | DQ layers banking; ANZ lineage/Data Catalog |
| Storage, indexing, query | BigQuery partitioning; ES pattern (học thêm nếu gap) |
| Observability, SLO | CloudWatch; freshness SQL (`samples/dq_contract.sql`) |
| Mentor team | 2–4 engineers; reviews, playbooks |
| SOC 2, GDPR | Banking PII; EU parent → nhấn compliance mindset |
| RAG, vector DB | `samples/rag_card_chunker.py` + eval grounding |
| Cost optimization | BQ clustering; S3 lifecycle — nói FinOps framework |
| Nice: feature store, SaaS | eCommerce repo; multi-tenant `partner_id` model |

## 1.3 Gap honesty (phỏng vấn thích người biết gap)

| Gap | Cách nói |
|-----|----------|
| Chưa prod **Qdrant** | "I've designed metadata-filtered retrieval; I'll ramp on your chosen vector store week 1." |
| plugilo domain mới | "I've syndicated product-like data in retail/banking dimensions — same freshness problem." |
| SOC 2 chưa lead audit | "I've implemented controls mapping to SOC 2 in regulated data — ready to partner with security lead." |

---

<a id="phan-2"></a>

# PHẦN 2: plugilo business & pain points

## 2.1 Mô hình kinh doanh (tóm tắt)

- **Card** = đơn vị truth có cấu trúc (product, article, video…)  
- **Network** = manufacturer → distributor → reseller → end user  
- **Revenue** ≈ **€700K/năm** (segment plugilo, DCI FY2024) + dịch vụ campaign  
- **Growth bet** = AI advisor embed + mass market + US (plugilo Inc.)  

Chi tiết số liệu: `00-quick-analysis-business.md`.

## 2.2 Pain points → data problems

| Pain (business) | Data symptom | Platform response |
|-----------------|--------------|-------------------|
| Specs sai trên web đối tác | Stale ES index / missed CDC | Streaming `card.updated` + SLO |
| OEM feed 50 format | Schema chaos | Bronze + contract + quarantine |
| AI advisor hallucinate | Bad chunks / no citation | RAG metadata + eval harness |
| GDPR audit | PII in logs/index | Tagging, mask, delete cascade |
| Cost tăng khi scale AI | Re-embed all cards daily | Incremental hash, selective index |
| Không tin ROI campaign | No gold mart | `fact_engagement`, partner dashboards |
| M&A investor due diligence | No lineage | Catalog + lineage_id on every publish |

## 2.3 Stakeholder language (dùng trong phỏng vấn)

| Role | Quan tâm |
|------|----------|
| **CEO / Mohr** | Network growth, "best product advisor", no ads clutter |
| **CTO** | Scale, security, team velocity |
| **Product** | Time-to-publish card, embed widget |
| **Partners (Prime)** | Fresh specs, measurable reach |
| **AI team** | Quality retrieval, eval metrics |
| **Legal** | GDPR, consent, DPA |

---

<a id="phan-3"></a>

# PHẦN 3: Data platform fundamentals (content SaaS)

## 3.1 Entity model (logical)

```mermaid
erDiagram
    PARTNER ||--o{ CARD : publishes
    CARD ||--o{ CARD_VERSION : versions
    CARD }o--o{ STACK : contains
    CARD ||--o{ ENGAGEMENT_EVENT : generates
    SOURCE_FEED ||--o{ CARD_VERSION : ingests

    PARTNER {
        string partner_id
        string tier
        string locale
    }
    CARD {
        string card_id
        string content_type
        string source_uri
    }
    CARD_VERSION {
        string version_id
        timestamp updated_at
        string content_hash
    }
```

## 3.2 Medallion layers

| Layer | Ví dụ path | Nguyên tắc |
|-------|------------|------------|
| **Bronze** | `s3://raw/pim_acme/2026/05/22/` | Immutable, append-only |
| **Silver** | `dim_card`, `fact_card_version` | Conformed, DQ passed |
| **Gold** | `mart_partner_engagement`, `mart_search_feed` | BI + ML + RAG export |

## 3.3 Batch vs streaming

| Pattern | Khi dùng |
|---------|----------|
| **Batch nightly** | Full catalog reload, cheap, OK for low-priority SKUs |
| **Micro-batch** | 15-min Spark on changed files |
| **Streaming** | Price/stock changes, AI index freshness |

## 3.4 Search dual-path

| Engine | Role |
|--------|------|
| **Elasticsearch** | Keyword, facets, autocomplete |
| **Vector (Qdrant/Pinecone)** | Semantic "advisor" questions |

**Sync rule:** cùng `card_id`, cùng `content_hash` trigger — tránh lệch ES vs vector.

---

<a id="phan-4"></a>

# PHẦN 4: Solution architecture (to-be)

> **File đầy đủ:** As-is [`docs/01-as-is-architecture.md`](docs/01-as-is-architecture.md) · To-be [`docs/02-to-be-architecture.md`](docs/02-to-be-architecture.md) · Tóm tắt [`docs/03-as-is-to-be-summary.md`](docs/03-as-is-to-be-summary.md)

## 4.1 Reference architecture

```mermaid
flowchart TB
    subgraph sources["Sources"]
        PIM["PIM / ERP APIs"]
        PDF["PDF / scrapers"]
        DIST["Distributor CSV"]
        WEB["Web events"]
    end

    subgraph ingest["Ingestion"]
        AF["Airflow / Composer"]
        KF["Kafka: card.updated"]
    end

    subgraph lake["Lake & WH"]
        BR["Bronze S3"]
        SV["Silver DW"]
        GD["Gold marts"]
    end

    subgraph serve["Serving"]
        ES["Elasticsearch"]
        VD["Vector DB"]
        BI["BI / metrics"]
    end

    subgraph ai["AI"]
        RAG["RAG orchestrator"]
        EVAL["Eval harness"]
    end

    PIM --> AF --> BR
    PDF --> AF
    DIST --> AF
    AF --> SV --> GD
    SV --> KF
    KF --> ES
    KF --> VD
    GD --> BI
    GD --> RAG
    VD --> RAG
    ES --> RAG
    RAG --> EVAL
    WEB --> KF
```

## 4.2 Multi-tenant & security

- Mọi bảng có **`tenant_id` / `partner_id`**  
- **RBAC**: row-level hoặc dataset-level (Lake Formation / BQ policy tags)  
- **Encryption**: SSE-KMS S3; TLS in transit  
- **Delete**: GDPR erasure job → tombstone `card_id` → purge ES/Qdrant/Bronze retention policy  

## 4.3 Observability stack

| Signal | Tool pattern |
|--------|--------------|
| Pipeline success | Airflow + alert |
| Freshness | SQL monitor + SLA dashboard |
| DQ violations | Great Expectations / dbt test fail → block gold |
| Lineage | OpenLineage / Data Catalog |
| Cost | Daily $/TB, ES storage, embedding $ |

## 4.4 FinOps (JD nhấn mạnh)

1. **S3** lifecycle → IA/Glacier cho bronze cũ  
2. **Incremental** embedding chỉ khi `content_hash` đổi  
3. **ES** index lifecycle rollover  
4. **Warehouse** partition by `event_date`, cluster `partner_id`  
5. **Right-size** Spark/Databricks jobs  

---

<a id="phan-5"></a>

# PHẦN 5: Case study end-to-end

## 5.1 Case: "Dealer site shows discontinued SKU still buyable"

### Bối cảnh (STAR — Situation)

- OEM đổi status **discontinued** trong PIM 6h trước  
- Card trên plugilo vẫn **active**; ES index chưa nhận  
- AI advisor vẫn recommend SKU → lead sai, brand risk  

### Task

- Root cause trong **48h**; fix permanent trong **2 sprint**  
- SLO: critical SKU **<1h** propagate  

### Analysis (5 layers — nói như CTO round)

1. **Measure** — % cards stale >24h by `partner_id`, `content_type=product`  
2. **Diagnose** — batch DAG trễ? Kafka lag? consumer ES fail? manual override?  
3. **Source** — PIM webhook missing vs batch only  
4. **Remediate** — replay từ bronze; block gold publish if `status` conflict  
5. **Govern** — contract test `active` requires `source_status in ('sellable','preview')`  

### To-be flow

```mermaid
sequenceDiagram
    participant PIM as OEM PIM
    participant Ing as Ingestion
    participant K as Kafka
    participant S as Silver
    participant ES as Elasticsearch
    participant AI as AI Advisor

    PIM->>Ing: webhook product.updated
    Ing->>S: validate + upsert card
    S->>K: card.updated event
    K->>ES: incremental index
    K->>AI: invalidate cache / re-embed
```

### Result (điền metric giả định hợp lý khi kể)

- Stale SKUs **12% → 2%** in 30 days  
- P95 propagation **36h → 45m** for priority tier  
- Zero **Severity-1** brand incidents month 2  

---

<a id="phan-6"></a>

# PHẦN 6: Governance — GDPR, SOC 2, data contracts

## 6.1 GDPR checklist (data leader owns with Legal)

| Requirement | Implementation |
|-------------|----------------|
| Lawful basis | Contract with partner; consent for B2C newsletter |
| Data minimization | Only index fields needed for search |
| Right to erasure | `erase_card(card_id)` orchestration |
| DPIA for AI | Document advisor logging & retention |
| Cross-border | EU data residency if required |

## 6.2 SOC 2 Type II (readiness, not cert in 90 days)

| Control area | Data platform action |
|--------------|---------------------|
| Access | SSO, MFA, least privilege IAM |
| Change mgmt | PR + CI + prod deploy approval |
| Monitoring | Audit log admin reads |
| Availability | SLO, incident response runbook |

## 6.3 Data contract example

```yaml
# card_product_v1.yaml (illustrative)
entity: card
version: 1
required: [card_id, source_system, content_type, title, source_uri, updated_at]
rules:
  - name: sku_present_when_product
    sql: "content_type != 'product' OR attributes.sku IS NOT NULL"
  - name: freshness_warning
    sql: "updated_at >= current_timestamp - interval '7 days'"
on_failure: quarantine
```

---

<a id="phan-7"></a>

# PHẦN 7: Hands-on & sample engineering code

## 7.1 Files trong `samples/`

| File | Chứng minh |
|------|------------|
| `card_pipeline_sample.py` | Contract validate, hash idempotency, ES bulk |
| `rag_card_chunker.py` | Chunk + metadata filter + grounding check |
| `dq_contract.sql` | Freshness, referential, anomaly SQL |

## 7.2 Chạy local

```bash
cd interview/plugilo-reco-data-leader/samples
python card_pipeline_sample.py
python rag_card_chunker.py
```

## 7.3 Nói trong phỏng vấn khi show code

> "Silver layer only emits when content hash changes — that saves ES and embedding cost. Quarantine rows never reach gold. Every publish carries lineage_id for audit."

## 7.4 dbt model sketch (nói miệng)

- `stg_card_feed` → `int_card_deduped` → `dim_card` (SCD2) → `mart_card_search`  
- Tests: `unique(card_id)`, `relationships(partner_id)`, freshness  

---

<a id="phan-8"></a>

# PHẦN 8: 90-day grow plan

Chi tiết file: [`90-day-grow-plan.md`](90-day-grow-plan.md).

**Tóm tắt 3 phase:**

| Phase | Days | Theme |
|-------|------|-------|
| Discover | 1–14 | As-is, quick win flaky DAG |
| Foundation | 15–45 | Catalog, contracts, observability |
| AI-ready | 46–90 | RAG v1, eval, H2 roadmap |

---

<a id="phan-9"></a>

# PHẦN 9: Ba vòng phỏng vấn

| Round | File | Focus |
|-------|------|-------|
| 1 Test | `02-round1-assessment-prep.md` | SQL, Python, design |
| 2 Technical EN | `01-round2-technical-prep.md` | Architecture, STAR, whiteboard |
| 3 Culture + salary | `03-round3-culture-salary.md` | NET USD, WLB, core member |

---

<a id="phan-10"></a>

# PHẦN 10: 25 câu hỏi phỏng vấn (VN + EN)

## Leadership & strategy

1. **VN:** Làm sao bạn ưu tiên roadmap khi Product và AI cùng đòi resource?  
   **EN:** How do you prioritize the data roadmap when Product and AI compete for the same engineers?

2. **VN:** KPI nào bạn đặt cho team DE trong 90 ngày đầu?  
   **EN:** What KPIs would you set for the data engineering team in the first 90 days?

## Architecture

3. **EN:** When would you choose batch over streaming for card updates?  
4. **EN:** How do you keep Elasticsearch and vector indexes consistent?  
5. **EN:** Design multi-tenant isolation for a B2B content SaaS.

## DQ & governance

6. **EN:** What is a data contract and when should it block production?  
7. **EN:** How do you implement GDPR right-to-erasure across the lake and search indexes?  
8. **EN:** Explain lineage from an AI answer back to source PIM.

## AI / RAG

9. **EN:** How do you prevent hallucinated product specs in a RAG advisor?  
10. **EN:** What goes into a golden evaluation set for retrieval?  

## Hands-on

11. **EN:** Write logic to skip unchanged card publishes (hash). → `card_pipeline_sample.py`  
12. **EN:** SQL: find cards not updated in 48 hours but still active. → `dq_contract.sql`  

## Banking stories (bridge)

13. **EN:** Tell me about a high-volume Kafka pipeline you operated.  
14. **EN:** How did you handle PII in a regulated environment?  

## Company-specific

15. **EN:** Why plugilo? Why now?  
16. **EN:** What do you know about our business model and growth stage? → €725K segment, investment  
17. **EN:** How would you reduce cloud data cost 15% without hurting freshness?  

## Behavioral

18. **EN:** Tell me about a production incident you led.  
19. **EN:** Disagreement with CTO on technology choice — example?  
20. **EN:** Mentoring someone junior who kept breaking pipelines.  

## Culture

21. **VN:** Làm việc team quốc tế, múi giờ EU/US?  
22. **EN:** What does work-life balance mean for you as a lead with on-call?  

## Salary (round 3)

23. **VN:** Kỳ vọng NET USD của bạn?  
24. **EN:** What benefits matter besides base — equity, travel, core member path?  

## Your questions

25. **EN:** What is the single biggest data pain today — freshness, quality, or cost?  

---

<a id="phan-11"></a>

# PHẦN 11: Cheat sheet (1 trang)

## Numbers to remember

| Fact | Value |
|------|-------|
| plugilo segment revenue FY24 | **€725K** |
| FY25 segment | **€683K** |
| Prime price | **€450/mo** |
| Investment narrative | **$50M pre**, up to **$10M** Green Valley |
| DCI group EBITDA FY25 | **€-127K** |

## Architecture one-liner

**Bronze immutable → Silver contracted → Gold marts → ES + Vector → RAG with eval**

## Intro 90s

→ `01-round2-technical-prep.md`

## Code to mention

→ `card_pipeline_sample.py` — hash, quarantine, ES bulk

## Docs export

- CV: `CV-WillTran-Plugilo-Data-Leader.md` → PDF  
- Business: `00-quick-analysis-business.md`  
- Day book: file này  

## Checklist trước giờ G

- [ ] 90s intro recorded once  
- [ ] Whiteboard 3×  
- [ ] Run Python samples  
- [ ] 4 questions for interviewer  
- [ ] Salary band + anchor number  
- [ ] Đọc EQS headline FY25 (segment merge 2026)  

---

**Chúc bạn phỏng vấn tốt — bạn đang nhắm đúng inflection point của plugilo: data platform = moat cho AI advisor.**
