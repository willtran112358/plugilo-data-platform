# Round 2 — Technical interview (English)

Target: **concise**, **metrics**, **trade-offs**. plugilo = **content/product Cards + AI + GDPR**.

---

## 90-second intro (memorize)

```text
I'm Will — senior data engineer and technical lead, about six years, mostly large-scale pipelines in banking and retail, plus Australia GCP marketing analytics.

I own end-to-end data platforms: ingestion, medallion lakes, warehousing, data quality, and AI-ready curated data. Recent work: AWS Glue and Kafka at Vietnamese banks at million-events-per-day scale; GCP BigQuery and Composer patterns for enterprise migration and multi-channel analytics.

For plugilo I'd focus on making every Card verifiably fresh and searchable — batch and streaming into Elasticsearch and vector indexes — with governance that satisfies GDPR and SOC 2 as you scale the AI product advisor globally.
```

---

## Likely 60-minute agenda

| Block | ~min | What they test |
|-------|------|----------------|
| Intro + role fit | 5–8 | Lead vs IC; hands-on credibility |
| plugilo domain | 10 | Cards, distribution network, AI advisor |
| Architecture whiteboard | 15–20 | Lake, streaming, search, RAG, observability |
| Deep dive project | 15 | Your best **eCommerce or streaming** story |
| Live SQL / Python | 10–15 | DQ, idempotency, SCD2 on `card_id` |
| Your questions | 5 | Cost, AI eval, team shape |

---

## STAR — map your stories to plugilo

### Story A — Techcombank streaming (→ card update events)

| STAR | Say |
|------|-----|
| **S** | Digital banking; core data could not exit perimeter raw |
| **T** | Near-real-time checks + cloud analytics |
| **A** | Kafka ~1–2M events/day; staging validation; idempotent consumers |
| **R** | Pilot success; extended engagement *(add p95 latency, error %)* |

**Bridge:** "Product Cards that auto-refresh when OEM data changes are the same class of problem — event-driven propagation and versioned truth."

### Story B — MSB / AWS marketing (→ analytics & cost)

| STAR | Say |
|------|-----|
| **S** | Marketing needed cloud while core on-prem |
| **T** | Reliable daily marts, PII boundaries |
| **A** | Glue ETL, S3 layers, modeled dimensions, DQ gates |
| **R** | Production pilot for campaign analytics |

**Bridge:** "Partner-facing campaign metrics on plugilo mirror marketing marts — freshness and trust matter for B2B renewals."

### Story C — XPON / GA4 BigQuery (→ multi-source content analytics)

| STAR | Say |
|------|-----|
| **S** | AU clients, GA4 + ads + CRM |
| **T** | Attribution & LTV in BigQuery cost-efficiently |
| **A** | dbt tests, partitioned tables, Looker delivery |
| **R** | Client dashboards adopted |

**Bridge:** "Content engagement and lead attribution on embedded AI widgets need the same disciplined ELT."

---

## Whiteboard (3 minutes) — say aloud while drawing

```text
[OEM PIM / PDF / APIs / Distributor feeds]
        │ batch (Airflow)     │ streaming (Kafka card_updated)
        ▼                     ▼
   S3 Bronze (immutable, source_uri, ingest_ts)
        ▼
   Silver: dim_card SCD2, dim_partner, fact_card_engagement
        ▼  ◄── DQ engine (contracts, quarantine, lineage_id)
   Gold: analytics + ML features + RAG chunks
        ├─► Elasticsearch (keyword + facets)
        └─► Qdrant (embeddings, metadata filters)
        ▼
   AI advisor / semantic search / BI
```

Mention: **tenant_id** on every row, **GDPR** delete cascades card_id, **FinOps** (S3 lifecycle, ES forcemerge).

---

## Case: "AI advisor gives wrong product specs"

**5 layers** (signpost):

1. **Measure** — eval set pass rate; which partners/SKUs fail  
2. **Diagnose** — stale index vs bad chunking vs wrong retrieval filter  
3. **Fix data** — refresh pipeline; block publish if DQ fails  
4. **Fix RAG** — metadata filter `brand`, `locale`; cite `card_id` in prompt  
5. **Govern** — regression eval on every model/index change  

---

## Questions to ask (pick 4)

1. What is **system of record** for product attributes — plugilo DB or external PIM?  
2. Primary cloud (**AWS vs Azure**) and EU data residency today?  
3. Vector stack chosen (**Qdrant, Pinecone, ES dense**)? Who owns eval golden set?  
4. Biggest **freshness pain** — batch nightly vs event-driven?  
5. Team size in VN vs DE/US; what does success look like at **90 days**?  
6. SOC 2 timeline — Type I vs II; which controls already exist?

---

## Red flags to avoid

- "We'll fine-tune an LLM" before fixing **card freshness**  
- Overwriting source truth with AI-generated specs  
- No **lineage** from answer → card_id → feed  
- Ignoring **multi-tenant** isolation in indexes  
