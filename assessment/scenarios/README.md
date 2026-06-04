# Architecture scenarios (view on GitHub)

Six scenario walkthroughs with **Mermaid diagrams** — render directly in GitHub / VS Code (no browser, no CDN).

| # | Topic | Markdown (GitHub) | HTML (optional local) |
|---|-------|-------------------|------------------------|
| 1 | End-to-end architecture | [01-end-to-end-architecture.md](01-end-to-end-architecture.md) | [01-end-to-end-architecture.html](01-end-to-end-architecture.html) |
| 2 | Data modeling & schema | [02-data-modeling-schema.md](02-data-modeling-schema.md) | [02-data-modeling-schema.html](02-data-modeling-schema.html) |
| 3 | Ingestion pipeline | [03-ingestion-pipeline.md](03-ingestion-pipeline.md) | [03-ingestion-pipeline.html](03-ingestion-pipeline.html) |
| 4 | Governance & quality | [04-governance-quality.md](04-governance-quality.md) | [04-governance-quality.html](04-governance-quality.html) |
| 5 | Scalability & partitioning | [05-scalability-partitioning.md](05-scalability-partitioning.md) | [05-scalability-partitioning.html](05-scalability-partitioning.html) |
| 6 | Sync & change propagation | [06-sync-change-propagation.md](06-sync-change-propagation.md) | [06-sync-change-propagation.html](06-sync-change-propagation.html) |

**Start here:** [01-end-to-end-architecture.md](01-end-to-end-architecture.md)

---

## Platform landscape (preview)

```mermaid
flowchart TB
    subgraph sources["Data Sources"]
        OEM["OEM / PIM APIs"]
        CF1["Content Factory 1<br/>feeds & QC"]
        PUB["Publishers / marketplaces"]
        UGC["User Cards & Stacks"]
    end

    subgraph ingest["Ingestion Plane"]
        GW["API Gateway"]
        AF["Airflow"]
        KF["Kafka card.updated"]
    end

    subgraph lake["Medallion"]
        BR["Bronze S3"]
        SV["Silver DW"]
        GD["Gold marts"]
    end

    subgraph serve["Serving"]
        PG["PostgreSQL"]
        MONGO["MongoDB"]
        ES["Elasticsearch"]
        QD["Qdrant"]
    end

    OEM --> GW --> BR
    CF1 --> AF --> BR
    BR --> SV --> GD
    SV --> PG
    SV --> MONGO
    SV --> KF
    KF --> ES
    KF --> QD
```

Full component tables and option comparisons: see each scenario file above.
