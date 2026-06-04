# Scenario 01 — End-to-End Data Architecture

> plugilo multi-tenant content platform — ingestion, medallion lake, search, events & orchestration

Also available: [interactive HTML](01-end-to-end-architecture.html) (browser + Mermaid CDN).

---

## Diagram 1

```mermaid
flowchart TB
    subgraph sources["Data Sources"]
        OEM["OEM / PIM APIs"]
        CF1["Content Factory 1<br/>feeds & QC"]
        PUB["Publishers / marketplaces"]
        UGC["User Cards & Stacks"]
    end

    subgraph ingest["Ingestion Plane"]
        GW["API Gateway<br/>REST + webhook + SFTP"]
        VAL["Schema validator<br/>contract v1"]
        AF["Airflow / MWAA<br/>batch orchestration"]
        KF["Kafka / Event Hubs<br/>card.updated"]
    end

    subgraph lake["Medallion Data Platform"]
        BR["Bronze S3/ADLS<br/>immutable raw"]
        SV["Silver DW<br/>conformed Card graph"]
        GD["Gold marts<br/>partner KPI, RAG exports"]
        CAT["Catalog + lineage<br/>OpenMetadata / Glue"]
    end

    subgraph serve["Serving Stores"]
        PG["PostgreSQL<br/>Cards, partners, ACL"]
        MONGO["MongoDB<br/>flex attributes, feeds"]
        ES["Elasticsearch<br/>keyword search"]
        QD["Qdrant<br/>semantic / RAG"]
    end

    subgraph gov["Governance & Ops"]
        DQ["DQ contracts + quarantine"]
        OBS["Freshness SLO + FinOps"]
        GDPR["Erasure orchestrator"]
    end

    OEM --> GW
    CF1 --> AF
    PUB --> GW
    UGC --> GW
    GW --> VAL --> BR
    AF --> BR
    BR --> SV --> GD
    SV --> PG
    SV --> MONGO
    SV --> KF
    KF --> ES
    KF --> QD
    GD --> CAT
    DQ -.-> SV
    OBS -.-> AF
    GDPR -.-> BR
    GDPR -.-> ES
    GDPR -.-> QD
```

---

## Diagram 2

```mermaid
sequenceDiagram
    participant P as Partner / CF1
    participant I as Ingest API
    participant B as Bronze
    participant S as Silver
    participant K as Kafka
    participant PG as PostgreSQL
    participant ES as Elasticsearch
    participant V as Qdrant

    P->>I: certified product payload
    I->>B: land raw + lineage_id
    I->>S: validate contract
    alt contract fail
        S-->>I: quarantine + alert
    else pass
        S->>PG: upsert Card (SoT)
        S->>K: card.updated
        K->>ES: incremental index
        K->>V: re-embed if hash changed
    end
```

---

## Diagram 3

```mermaid
flowchart LR
    subgraph aws["AWS — primary US scale"]
        S3["S3 Bronze/Gold"]
        MSK["MSK Kafka"]
        MWAA["MWAA Airflow"]
        OS["OpenSearch"]
    end
    subgraph azure["Azure — EU / DCI alignment"]
        ADLS["ADLS Gen2"]
        EH["Event Hubs"]
        ADF["Data Factory"]
        CS["Cognitive Search"]
    end
    subgraph portable["Portable layer"]
        DBT["dbt models"]
        OM["OpenMetadata"]
        PG2["PostgreSQL"]
    end
    S3 --- DBT
    ADLS --- DBT
    MSK --- PG2
    EH --- PG2
```

---
