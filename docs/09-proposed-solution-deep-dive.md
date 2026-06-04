# Proposed solution — deep dive (CTO / Product / Ops)

**Audience:** Anh Bui (CTO), Tri Nguyen (Product), Quan Pham (Hanoi ops), engineering leads.  
**Goal:** Explain *what* we build and *why each step exists* — scannable in under 10 minutes on GitHub.

> Screenshots are **bundled locally** from [plugilo.com](https://www.plugilo.com) (May 2026) so GitHub renders reliably. Architecture diagrams are **SVG** (ByteByteGo-style, no CDN).

---

## 1. plugilo product → data platform (one picture)

<p align="center">
  <img src="assets/plugilo-hero-banner.svg" alt="plugilo data platform banner" width="720"/>
</p>

| plugilo.com (user) | Data platform (backend) | Why it matters |
|--------------------|-------------------------|----------------|
| **Find it** — discover product/content on web or app | **Bronze** ingest (CF1 files + partner API/webhook) | Every Card traceable to raw source — supports *verified source* promise |
| **plug it** — save as Card in one click | **Silver** Card model + **PostgreSQL** publish | One shape for app, search, and AI; no duplicate “CF1 copy vs app copy” |
| **Stack it** — organise & share collections | App **Stacks** + **Gold** engagement marts | Product UX stays in app; analytics/RAG get curated exports |
| **Cross-device** | **Redis** + PG replication path | Same Card on phone/desktop without stale cache |
| **Shareable Stacks** | **Elasticsearch** + public read APIs | Fast share links; no account needed to *view* |
| **Verified & AI-powered** | **content_hash** + **Qdrant** + eval harness | AI only cites Cards that passed contract + freshness SLO |

<p align="center">
  <img src="assets/product/hero-section.webp" alt="plugilo hero — Save anything, share with anyone" width="640"/>
</p>

---

## 2. User journey (product screenshots)

### Step 1 — Find it

<p align="center">
  <img src="assets/product/step-1-find.webp" alt="plugilo step 1 Find it" width="480"/>
</p>

**Platform step:** Bronze landing from OEM PIM, CF1 batch, marketplace feeds, and optional user capture events.  
**Why:** Immutable raw store = audit for Prime partners, replay after schema change, GDPR proof of what we held.

### Step 2 — plug it (Card)

<p align="center">
  <img src="assets/product/step-2-plug.webp" alt="plugilo step 2 plug it" width="480"/>
</p>

**Platform step:** JSON Schema contract → Silver normalisation → upsert `PRODUCT` + `VERSION_HISTORY` in PostgreSQL.  
**Why:** Card is the commercial unit; versioning by `content_hash` lets us update search/AI only when content actually changed.

### Step 3 — Stack it

<p align="center">
  <img src="assets/product/step-3-stack.webp" alt="plugilo step 3 Stack it" width="480"/>
</p>

**Platform step:** Stacks remain app-layer; Gold marts (`mart_engagement`, partner KPIs) feed product analytics and newsletter/Prime reporting.  
**Why:** Collections drive sharing and retention — data team measures *which Stacks convert*, not only raw SKUs.

---

## 3. Differentiators → technical controls

| Feature (plugilo.com) | Screenshot | Data control |
|----------------------|------------|--------------|
| Cross-device | ![Cross-device](assets/product/feature-cross-device.webp) | Redis hot cache + `card.updated` invalidation; PG SoT |
| Shareable Stacks | ![Shareable](assets/product/feature-shareable.webp) | ES index for fast read; optional CDN on public Stack views |
| Verified & AI-powered | ![Verified AI](assets/product/feature-verified-ai.webp) | `source_url` + `verified_owner_id` in contract; RAG blocked if P0 stale |

---

## 4. Eight-step pipeline (static visual)

<p align="center">
  <img src="assets/data-platform-8-steps.svg" alt="Eight-step data platform pipeline" width="800"/>
</p>

| # | Step | What | Why (one line) | Outcome for plugilo |
|---|------|------|----------------|---------------------|
| ① | **Bronze ingest** | Land raw JSON/CSV/XML from CF1 + partners in S3 | **Audit & replay** — no “lost feed” disputes with OEMs | Legal/ops can reprocess any day |
| ② | **Contract check** | `product-v1` schema + DQ (strict/weak) | **Verified source** — bad rows never silently become Cards | Brand trust on plugilo.com |
| ③ | **Silver Card** | Conformed `dim_card` SCD2, quarantine table | **One truth shape** for app, BI, ML | End CF1 vs plugilo silo |
| ④ | **PostgreSQL publish** | Upsert operational Card + version | **App stays fast** — evolutionary, no big-bang rewrite | CTO risk ↓ |
| ⑤ | **Kafka `card.updated`** | Event per hash change | **Decouple** batch ETL from search/AI latency | P0 Prime &lt;1h achievable |
| ⑥ | **ES + Qdrant sync** | Indexer + hash-gated embed | **Same `content_hash`** → search and AI never drift | Product can ship AI advisor safely |
| ⑦ | **Gold marts** | Partner KPI, search quality, RAG export | **Revenue** — Prime renewal, embed attribution | Tri’s roadmap metrics |
| ⑧ | **Governance** | Lineage, GDPR erasure, FinOps, SLO dashboards | **Enterprise OEM** + SOC 2 path | Quan’s ops + US deals |

---

## 5. Change propagation (one Card → four stores)

<p align="center">
  <img src="assets/card-change-propagation.svg" alt="Card change propagation diagram" width="760"/>
</p>

**Why not write ES/Qdrant inside the Airflow DAG?**  
Batch jobs would couple partner SLA to search rebuilds. Events let P0 webhooks refresh search in minutes while P2 daily feeds stay cheap.

**Link to team narrative:** Solutions Architect work (Patrick Blanks — ~90% process time reduction) aligns with automating **CF1 → Card → cache invalidate** as a single orchestrated chain, not manual handoffs.

---

## 6. Why multiple databases

<p align="center">
  <img src="assets/multi-store-roles.svg" alt="Multi-store roles diagram" width="720"/>
</p>

| Store | Single job | If we dropped it |
|-------|------------|------------------|
| PostgreSQL | Transactional Cards, ACL, partners | App rewrite |
| MongoDB | OEM-specific attribute blobs | PG migrations per partner |
| Elasticsearch | Sub-second keyword + facets | Poor Stack/search UX |
| Qdrant | Semantic retrieval for advisor | Generic LLM hallucination risk |
| Redis | Hot path latency | Cross-device feels sluggish |
| S3 Bronze | Cheap immutable history | No replay, weak GDPR posture |

Full ERD: [`08-database-design.md`](08-database-design.md)

---

## 7. CF1 + plugilo = one lineage (DCI group)

```mermaid
flowchart LR
    CF1["Content Factory 1<br/>feeds + QC"] --> BR["Bronze"]
    OEM["Partner API / webhook"] --> BR
    BR --> SV["Silver Card"]
    SV --> PG["PostgreSQL"]
    SV --> KF["Kafka"]
    KF --> ES["Elasticsearch"]
    KF --> QD["Qdrant"]
```

**Why one Bronze path for CF1 and APIs:** Hanoi ops and US platform currently risk two truths. Unified ingest is the fastest way to scale Prime without doubling QC headcount.

**Talking point (EN, ~30s):**  
> "CF1 prepares the data; plugilo distributes it as Cards. We land both in Bronze, publish once to PostgreSQL, and fan out on `card.updated` so search and AI stay on certified owner data."

---

## 8. Freshness & tiers (product language)

| Tier | Who | SLO (source → ES/vector) | Why |
|------|-----|--------------------------|-----|
| **P0** | Prime Partnership (~€450/mo) | **&lt; 1 hour** | Paid promise: real-time product data on dealer sites |
| **P1** | Standard B2B partners | **&lt; 6 hours** | Balance cost vs competitive catalogs |
| **P2** | Long-tail / batch | **&lt; 24 hours** | FinOps — nightly DAG is enough |

Orchestration sample: [`../samples/proposed/airflow_card_freshness_dag.py`](../samples/proposed/airflow_card_freshness_dag.py)

---

## 9. Phased rollout (what leadership approves when)

| Phase | Weeks | Deliverable | Why now |
|-------|-------|-------------|---------|
| **0** | 1–4 | Validate as-is, fix 1 flaky pipeline, SLO sign-off | De-risk before spend |
| **1** | 2–4 mo | Bronze + contracts + Silver `dim_card` | Stops bad data entering Cards |
| **2** | 5–8 mo | Kafka P0 path + ES incremental | Prime retention metric |
| **3** | 9–12 mo | Qdrant prod + RAG eval ≥80% | Ship AI advisor with citations |
| **4** | 12–18 mo | SOC 2 readiness, 50M scale test, −15% FinOps | Enterprise OEM pipeline |

Detail: [`03-to-be-architecture.md`](03-to-be-architecture.md) · Assessment: [`../assessment/architecture-document.md`](../assessment/architecture-document.md)

---

## 10. Stakeholder cheat sheet

| Role | Read first | Ask us in discovery |
|------|------------|---------------------|
| **CTO (Anh)** | §4–§6, evolutionary PG SoT | Current CDC? Kafka already? |
| **Product (Tri)** | §2–§3, §8 SLOs | P0 SKU rules? Stack analytics events? |
| **Hanoi ops (Quan)** | §7 CF1 path | CF1 file formats, QC handoff, SLA owners |
| **AI / Solutions (Patrick)** | §5–§6, RAG samples | Existing vector store? Eval golden set? |

---

## 11. Related artifacts

| Artifact | Path |
|----------|------|
| Full architecture (assessment) | [`../assessment/architecture-document.md`](../assessment/architecture-document.md) |
| Interactive scenario HTML | [`../assessment/scenarios/`](../assessment/scenarios/) |
| Sample pipelines | [`../samples/proposed/`](../samples/proposed/) |
| Asset attribution | [`assets/README.md`](assets/README.md) |

---

*Will Tran — Data Lead Technical Assessment · May 2026*
