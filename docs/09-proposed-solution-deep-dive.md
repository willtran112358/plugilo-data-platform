# Proposed solution — deep dive

Explain *what* we build and *why each step exists* — scannable on GitHub (Mermaid + bundled product images).

> Product screenshots from [plugilo.com](https://www.plugilo.com), stored locally for reliable GitHub rendering.

---

## 1. plugilo product → data platform

| plugilo.com (user) | Data platform (backend) | Why it matters |
|--------------------|-------------------------|----------------|
| **Find it** | **Bronze** ingest (CF1 + partner API/webhook) | Every Card traceable to raw source — *verified source* |
| **plug it** | **Silver** + **PostgreSQL** | One shape for app, search, AI |
| **Stack it** | App **Stacks** + **Gold** marts | UX in app; analytics/RAG from Gold |
| **Cross-device** | **Redis** + PG | Same Card everywhere, no stale cache |
| **Shareable Stacks** | **Elasticsearch** + read APIs | Fast public Stack views |
| **Verified & AI-powered** | **content_hash** + **Qdrant** + eval | AI cites only fresh, contracted Cards |

<p align="center">
  <img src="assets/product/hero-section.webp" alt="plugilo hero" width="640"/>
</p>

---

## 2. User journey (product screenshots)

### Step 1 — Find it

<p align="center">
  <img src="assets/product/step-1-find.webp" alt="Find it" width="480"/>
</p>

**Platform:** Bronze from OEM PIM, CF1 batch, marketplace feeds.  
**Why:** Immutable raw = audit, replay, GDPR evidence.

### Step 2 — plug it (Card)

<p align="center">
  <img src="assets/product/step-2-plug.webp" alt="plug it" width="480"/>
</p>

**Platform:** Contract → Silver → `PRODUCT` + `VERSION_HISTORY` in PostgreSQL.  
**Why:** Card is the unit of commerce; `content_hash` gates search/AI updates.

### Step 3 — Stack it

<p align="center">
  <img src="assets/product/step-3-stack.webp" alt="Stack it" width="480"/>
</p>

**Platform:** Stacks in app; Gold `mart_engagement` + partner KPIs.  
**Why:** Measure which Stacks convert, not SKUs alone.

---

## 3. Differentiators → technical controls

| Feature | Screenshot | Data control |
|---------|------------|--------------|
| Cross-device | ![Cross-device](assets/product/feature-cross-device.webp) | Redis + `card.updated` invalidation |
| Shareable Stacks | ![Shareable](assets/product/feature-shareable.webp) | ES index; optional CDN on public views |
| Verified & AI | ![Verified AI](assets/product/feature-verified-ai.webp) | `source_url` + contract; block stale P0 in RAG |

---

## 4. Eight-step pipeline

```mermaid
flowchart TB
    subgraph row1["Ingest & publish"]
        S1["1 Bronze<br/>CF1 + APIs"]
        S2["2 Contract<br/>product-v1"]
        S3["3 Silver<br/>dim_card SCD2"]
        S4["4 PostgreSQL<br/>app SoT"]
        S1 --> S2 --> S3 --> S4
    end
    subgraph row2["Fan-out & analytics"]
        S5["5 Kafka<br/>card.updated"]
        S6["6 ES + Qdrant<br/>same hash"]
        S7["7 Gold<br/>KPI + RAG"]
        S8["8 Governance<br/>GDPR + SLO"]
        S4 --> S5 --> S6
        S3 --> S7
        S1 --> S8
    end
```

| # | Step | What | Why (one line) | Outcome |
|---|------|------|----------------|---------|
| ① | **Bronze** | Raw land in S3 | Audit & replay | Reprocess any feed |
| ② | **Contract** | Schema + DQ | Verified source | Bad rows quarantined |
| ③ | **Silver** | Unified Card | One truth shape | End CF1/app silo |
| ④ | **PostgreSQL** | Operational publish | Evolutionary SoT | No app rewrite |
| ⑤ | **Kafka** | `card.updated` | Decouple batch from search | P0 &lt;1h |
| ⑥ | **ES + Qdrant** | Index + embed | Same `content_hash` | AI + search aligned |
| ⑦ | **Gold** | Partner KPI, RAG export | Revenue analytics | Prime & embed ROI |
| ⑧ | **Governance** | Lineage, erase, FinOps | Enterprise readiness | SOC 2 path |

**Product mapping:**

```mermaid
flowchart LR
    F["Find it<br/>Bronze"] --> P["plug it<br/>Silver + PG"] --> ST["Stack it<br/>Gold + app"]
```

---

## 5. Change propagation

```mermaid
flowchart TB
    CARD["Card<br/>content_hash"]
    PG["PostgreSQL"]
    KF["Kafka card.updated"]
    ES["Elasticsearch"]
    QD["Qdrant"]
    RD["Redis"]

    CARD --> PG --> KF
    KF --> ES
    KF --> QD
    KF --> RD
```

**Why not index inside Airflow?** Batch SLA would block search. Events let P0 webhooks refresh in minutes; P2 stays nightly.

---

## 6. Why multiple databases

```mermaid
flowchart TB
    classDef pg fill:#dbeafe,stroke:#2563eb
    classDef mongo fill:#dcfce7,stroke:#16a34a
    classDef es fill:#ffedd5,stroke:#ea580c
    classDef qd fill:#f3e8ff,stroke:#9333ea
    classDef redis fill:#fee2e2,stroke:#dc2626
    classDef s3 fill:#fef9c3,stroke:#ca8a04

    PG["PostgreSQL"]:::pg
    MONGO["MongoDB"]:::mongo
    ES["Elasticsearch"]:::es
    QD["Qdrant"]:::qd
    REDIS["Redis"]:::redis
    S3["S3 Bronze"]:::s3

    S3 --> PG
    PG --> ES
    PG --> QD
    PG --> REDIS
    PG -.-> MONGO
```

| Store | Job | If dropped |
|-------|-----|------------|
| PostgreSQL | Cards, ACL, partners | App rewrite |
| MongoDB | OEM attribute blobs | PG schema churn per partner |
| Elasticsearch | Keyword + facets | Weak search / Stacks |
| Qdrant | Semantic / RAG | Ungrounded AI |
| Redis | Hot latency | Sluggish cross-device |
| S3 Bronze | Immutable history | No replay / weak GDPR |

ERD: [`08-database-design.md`](08-database-design.md) · [`../assessment/schemas/README.md`](../assessment/schemas/README.md)

---

## 7. CF1 + plugilo = one lineage

```mermaid
flowchart LR
    CF1["Content Factory 1"] --> BR["Bronze"]
    OEM["Partner API"] --> BR
    BR --> SV["Silver Card"]
    SV --> PG["PostgreSQL"]
    SV --> KF["Kafka"]
    KF --> ES["Elasticsearch"]
    KF --> QD["Qdrant"]
```

**Why one Bronze path:** Avoid two truths between ops feeds and the app. Scale Prime without doubling QC.

> CF1 prepares data; plugilo distributes Cards. Land once in Bronze, publish to PostgreSQL, fan out on `card.updated`.

---

## 8. Freshness tiers

| Tier | Who | SLO (source → ES/vector) | Why |
|------|-----|--------------------------|-----|
| **P0** | Prime (~€450/mo) | **&lt; 1 hour** | Paid real-time catalog promise |
| **P1** | Standard B2B | **&lt; 6 hours** | Cost vs competitiveness |
| **P2** | Long-tail batch | **&lt; 24 hours** | FinOps — nightly enough |

Sample: [`../samples/proposed/airflow_card_freshness_dag.py`](../samples/proposed/airflow_card_freshness_dag.py)

---

## 9. Phased rollout

| Phase | Weeks | Deliverable | Why now |
|-------|-------|-------------|---------|
| **0** | 1–4 | As-is validation + SLO | De-risk spend |
| **1** | 2–4 mo | Bronze + contracts + Silver | Stop bad Cards |
| **2** | 5–8 mo | Kafka P0 + ES incremental | Prime retention |
| **3** | 9–12 mo | Qdrant + RAG eval ≥80% | Safe AI advisor |
| **4** | 12–18 mo | SOC 2 + 50M test + FinOps | Enterprise OEM |

[`03-to-be-architecture.md`](03-to-be-architecture.md) · [`../assessment/architecture-document.md`](../assessment/architecture-document.md)

---

## 10. Discovery topics (by concern area)

| Area | Read first | Validate in discovery |
|------|------------|----------------------|
| **Platform / SoT** | §4–§6 | CDC today? Kafka in prod? |
| **Product / SLO** | §2–§3, §8 | P0 SKU rules? Stack events? |
| **Ops / CF1** | §7 | Feed formats, QC handoff, SLAs |
| **AI / search** | §5–§6 | Vector store? RAG golden set? |

---

## 11. Related artifacts

| Artifact | Path |
|----------|------|
| Architecture | [`../assessment/architecture-document.md`](../assessment/architecture-document.md) |
| Scenarios (GitHub) | [`../assessment/scenarios/README.md`](../assessment/scenarios/README.md) |
| Schemas (GitHub) | [`../assessment/schemas/README.md`](../assessment/schemas/README.md) |
| Samples | [`../samples/proposed/`](../samples/proposed/) |

---

*plugilo data platform · May 2026*
