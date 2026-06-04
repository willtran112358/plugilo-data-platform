# Database design — plugilo data platform

> **Scope:** Multi-store schema for Cards/Products — PostgreSQL (SoT), MongoDB (flex attrs), Elasticsearch, Qdrant, Redis.  
> Colorised Mermaid renders in GitHub / VS Code / Cursor.

**Related:** [`assessment/architecture-document.md`](../assessment/architecture-document.md) §3 · [`assessment/schemas/product-v1.json`](../assessment/schemas/product-v1.json)

---

## 1. Multi-store logical map

```mermaid
flowchart TB
    classDef pg fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef mongo fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef es fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef qd fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef redis fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef lake fill:#e0f7fa,stroke:#00838f,stroke-width:2px,color:#006064

    LAKE["Silver DW<br/>dim_card SCD2"]:::lake

    PG["PostgreSQL<br/>partner · product · variant<br/>metadata · version_history"]:::pg
    MONGO["MongoDB<br/>product_attributes<br/>feed snapshots"]:::mongo
    ES["Elasticsearch<br/>search_index_document<br/>keyword + facets"]:::es
    QD["Qdrant<br/>chunk embeddings<br/>RAG retrieval"]:::qd
    REDIS["Redis<br/>hot card cache<br/>index-status TTL"]:::redis

    LAKE --> PG
    LAKE --> MONGO
    PG -->|"card.updated"| ES
    PG -->|"hash changed"| QD
    PG --> REDIS
```

| Store | Entities | Grain | Why here |
|-------|----------|-------|----------|
| **PostgreSQL** | Partner, Product, ProductVariant, ProductMetadata, VersionHistory | Normalised, ACID | Operational SoT, joins, versioning |
| **MongoDB** | ProductAttributes | Document per namespace | Schema-flex OEM feeds |
| **Elasticsearch** | SearchIndexDocument | 1 doc per product | Full-text, facets, filters |
| **Qdrant** | Vector chunks | N chunks per product | Semantic search, RAG |
| **Redis** | Cached product + index status | Key per product_id | Hot read path, freshness gate |

---

## 2. Entity-relationship diagram (PostgreSQL core)

```mermaid
erDiagram
    PARTNER ||--o{ PRODUCT : owns
    PRODUCT ||--o{ PRODUCT_VARIANT : has
    PRODUCT ||--|| PRODUCT_METADATA : describes
    PRODUCT ||--o{ VERSION_HISTORY : versions
    PRODUCT ||--o{ STACK_CARD : "in stack"
    STACK ||--o{ STACK_CARD : contains

    PARTNER {
        uuid partner_id PK
        string tenant_id UK
        string tier "P0|P1|P2"
        string locale_default
        jsonb contract_schema_ref
    }

    PRODUCT {
        uuid product_id PK
        uuid partner_id FK
        string external_sku UK
        string card_type
        string content_hash
        boolean is_active
        timestamptz updated_at
    }

    PRODUCT_VARIANT {
        uuid variant_id PK
        uuid product_id FK
        string sku UK
        string locale
        decimal price
        jsonb specs
    }

    PRODUCT_METADATA {
        uuid product_id PK
        string source_url
        string verified_owner_id
        string title
        text description
        jsonb media_refs
    }

    VERSION_HISTORY {
        uuid version_id PK
        uuid product_id FK
        int version_no
        string content_hash
        timestamptz valid_from
        timestamptz valid_to
        string change_reason
    }

    STACK {
        uuid stack_id PK
        uuid owner_user_id FK
        string title
        boolean is_shared
    }

    STACK_CARD {
        uuid stack_id FK
        uuid product_id FK
        int sort_order
    }
```

---

## 3. MongoDB document model (ProductAttributes)

```mermaid
flowchart LR
    classDef doc fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef idx fill:#fff8e1,stroke:#f9a825,stroke-width:2px,color:#e65100

    ROOT["product_attributes<br/>collection"]:::doc
    NS1["namespace: electronics<br/>ean, warranty, ports"]:::doc
    NS2["namespace: it_distribution<br/>mpn, category_path"]:::doc
    SHARD["shard key<br/>partner_id + product_id"]:::idx
    IDX["index<br/>product_id + namespace"]:::idx

    ROOT --> NS1
    ROOT --> NS2
    ROOT --> SHARD
    ROOT --> IDX
```

**Sample document:**

```json
{
  "_id": "partner_acme:550e8400:electronics",
  "partner_id": "partner_acme",
  "product_id": "550e8400-e29b-41d4-a716-446655440000",
  "attribute_namespace": "electronics",
  "attributes": {
    "ean": "4006381333931",
    "warranty_months": 24,
    "ports": { "ethernet": 48, "sfp": 4 }
  },
  "updated_at": "2026-05-30T14:22:00Z"
}
```

---

## 4. Search & vector projections

```mermaid
flowchart TB
    classDef src fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef es fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef qd fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef key fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f

    PG["PostgreSQL product<br/>content_hash"]:::src

    PG --> ES_DOC["ES SearchIndexDocument<br/>title, sku, facets<br/>routing: partner_id"]:::es
    PG --> QD_PT["Qdrant points<br/>embedding + payload<br/>filter: partner_id, locale"]:::qd

    HASH["content_hash<br/>single change detector"]:::key
    HASH -.-> PG
    HASH -.-> ES_DOC
    HASH -.-> QD_PT
```

| Projection | Key fields | Sync trigger |
|------------|------------|--------------|
| **SearchIndexDocument** | title, description, sku, facets, updated_at | `card.updated` → ES bulk |
| **Qdrant point** | embedding, card_id, content_hash, partner_id | Re-embed only if hash changed |

---

## 5. Partitioning & indexing strategy

```mermaid
flowchart TB
    classDef pg fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef mongo fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef es fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100

    subgraph pg_part["PostgreSQL"]
        P_HASH["product<br/>HASH partner_id · 64 parts"]:::pg
        V_RANGE["version_history<br/>RANGE valid_from monthly"]:::pg
        P_IDX["UNIQUE partner_id + external_sku"]:::pg
    end

    subgraph mongo_part["MongoDB"]
        M_SHARD["shard partner_id + product_id"]:::mongo
        M_IDX["index product_id + namespace"]:::mongo
    end

    subgraph es_part["Elasticsearch"]
        E_ILM["ILM hot/warm/cold"]:::es
        E_ROUTE["routing partner_id"]:::es
        E_ALIAS["alias cards-search-read/write"]:::es
    end
```

---

## 6. Multi-tenant isolation

```mermaid
flowchart LR
    classDef tenant fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e
    classDef gate fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    JWT["JWT partner_id scope"]:::gate
    PG_R["PG row-level partner_id"]:::tenant
    MONGO_R["MongoDB partner_id in doc"]:::tenant
    ES_R["ES routing + filter"]:::tenant
    QD_R["Qdrant payload filter"]:::tenant

    JWT --> PG_R
    JWT --> MONGO_R
    JWT --> ES_R
    JWT --> QD_R
```

| Tier | Isolation model |
|------|-----------------|
| **SMB / P2** | Shared cluster, `partner_id` column/filter everywhere |
| **Prime / P0** | Dedicated ES routing key; optional MongoDB shard |
| **Enterprise** | Dedicated MongoDB shard or database-per-tenant |

---

## 7. Versioning flow (SCD2)

```mermaid
stateDiagram-v2
    classDef active fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef hist fill:#fff3e0,stroke:#ef6c00,color:#e65100

    [*] --> V1: first ingest
    V1 --> V2: content_hash change
    V2 --> V3: partner update
    V3 --> Tombstone: delete / GDPR

    note right of V2
        valid_from = now
        prior row valid_to = now
        version_no += 1
    end note
```

**Rule:** `content_hash = SHA256(canonical_json(title, description, specs, media))` — drives SCD2, ES upsert skip, and vector re-embed gate.

---

## Related files

| File | Content |
|------|---------|
| [`assessment/scenarios/02-data-modeling-schema.md`](../assessment/scenarios/02-data-modeling-schema.md) | ERD scenario (GitHub Mermaid) |
| [`assessment/schemas/README.md`](../assessment/schemas/README.md) | Schema hub on GitHub |
| [`assessment/schemas/product-v1.json`](../assessment/schemas/product-v1.json) | Ingest JSON Schema |
| [`samples/proposed/dq_contract.sql`](../samples/proposed/dq_contract.sql) | SQL contract tests |
| [`samples/proposed/mongodb_feed_attributes.py`](../samples/proposed/mongodb_feed_attributes.py) | MongoDB upsert sample |
