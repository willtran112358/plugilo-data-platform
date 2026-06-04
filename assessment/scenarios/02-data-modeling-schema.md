# Scenario 02 — Data Modeling &amp; Schema Design

> Unified Card/Product model — ERD, indexing, versioning & multi-tenant isolation

Also available: [interactive HTML](02-data-modeling-schema.html) (browser + Mermaid CDN).

---

## Diagram 1

```mermaid
erDiagram
    PARTNER ||--o{ PRODUCT : owns
    PRODUCT ||--o{ PRODUCT_VARIANT : has
    PRODUCT ||--|| PRODUCT_METADATA : describes
    PRODUCT ||--o{ PRODUCT_ATTRIBUTES : extends
    PRODUCT ||--o{ VERSION_HISTORY : versions
    PRODUCT ||--o| SEARCH_INDEX_DOCUMENT : projects_to

    PARTNER {
        uuid partner_id PK
        string tenant_id UK
        string tier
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

    PRODUCT_ATTRIBUTES {
        string _id PK
        uuid product_id FK
        string attribute_namespace
        jsonb attributes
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

    SEARCH_INDEX_DOCUMENT {
        string doc_id PK
        uuid product_id FK
        string partner_id
        tsvector search_text
        vector embedding
        jsonb facets
    }
```

---

## Diagram 2

```mermaid
stateDiagram-v2
    [*] --> Draft: partner submit
    Draft --> Validated: contract pass
    Validated --> Published: Silver upsert
    Published --> Published: content_hash change
    Published --> Tombstoned: delete / GDPR
    Validated --> Quarantine: contract fail
    Quarantine --> Draft: partner fix + resubmit
```

---
