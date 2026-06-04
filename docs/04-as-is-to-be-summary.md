# As-Is vs To-Be — plugilo (1 trang)

Dùng slide/phỏng vấn: **trái = hiện tại (giả định)**, **phải = đề xuất**.

**EN executive brief + product screenshots:** [`09-proposed-solution-deep-dive.md`](09-proposed-solution-deep-dive.md)

---

## Side-by-side

| Dimension | As-is (hypothesis) | To-be (proposed) |
|-----------|-------------------|------------------|
| **Ingestion** | CF1 files + ad-hoc scripts; schema khác nhau | Airflow + Bronze; **data contracts** + quarantine |
| **SoT** | PostgreSQL app DB | PG vận hành + **Silver SCD2** trong lake |
| **Freshness** | Batch reindex ES (lag) | **Kafka `card.updated`**; SLO P0 <1h |
| **Search** | ES; có thể lệch AI index | **Same `content_hash`** → ES + vector |
| **AI / RAG** | Direct DB/index reads | Gold chunks + **eval harness** + citations |
| **Lineage** | Manual | **Catalog** + `lineage_id` end-to-end |
| **Governance** | GDPR marketing-level | **PII tags**, erase workflow, SOC 2 path |
| **Analytics** | Ad-hoc exports | **Gold marts** — partner KPI, FinOps |
| **Team** | Data work phân tán | **Data Leader** owns platform roadmap |
| **Cost** | Reactive | **FinOps** dashboards; incremental embed |

---

## Diagram — transformation

```mermaid
flowchart LR
    subgraph ASIS["As-is"]
        A1["CF1 + feeds"] --> A2["App + ES"]
        A2 --> A3["AI<br/>stale risk"]
    end

    subgraph TOBE["To-be"]
        B1["CF1 + feeds"] --> B2["Bronze → Silver"]
        B2 --> B3["Kafka"]
        B3 --> B4["PG + ES + Vector"]
        B4 --> B5["RAG + eval"]
        B2 --> B6["Gold BI"]
    end

    ASIS -->|"evolve"| TOBE
```

---

## 3 talking points (EN)

1. **"We're not replacing plugilo — we're adding a data platform spine so Cards stay truthful at scale."**  
2. **"Content Factory and plugilo become one lineage chain, not two silos."**  
3. **"AI advisor quality is a data freshness problem before it's a model problem."**

---

## Full docs

- As-is: [`02-as-is-architecture.md`](02-as-is-architecture.md)  
- To-be: [`03-to-be-architecture.md`](03-to-be-architecture.md)
