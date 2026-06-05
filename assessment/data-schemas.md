# Data schemas & ERD

Entity model and ingest contract for plugilo **Cards** (products). ERD in Mermaid; full `product-v1` JSON schema included below.

---

## Entity-relationship diagram (PostgreSQL core)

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
    }

    PRODUCT {
        uuid product_id PK
        uuid partner_id FK
        string external_sku UK
        string content_hash
        timestamptz updated_at
    }

    PRODUCT_VARIANT {
        uuid variant_id PK
        uuid product_id FK
        string sku
        string locale
    }

    PRODUCT_METADATA {
        uuid product_id PK
        string source_url
        string verified_owner_id
        string title
    }

    VERSION_HISTORY {
        uuid version_id PK
        uuid product_id FK
        int version_no
        string content_hash
        timestamptz valid_from
        timestamptz valid_to
    }

    STACK {
        uuid stack_id PK
        uuid owner_user_id
        string visibility
    }

    STACK_CARD {
        uuid stack_id FK
        uuid product_id FK
        int sort_order
    }
```

**Full design** (partitioning, MongoDB, ES, Qdrant): [`../docs/08-database-design.md`](../docs/08-database-design.md)

---

## Multi-store map

```mermaid
flowchart TB
    classDef pg fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef mongo fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef es fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef qd fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef redis fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c

    PG["PostgreSQL<br/>Partner · Product · Version"]:::pg
    MONGO["MongoDB<br/>ProductAttributes"]:::mongo
    ES["Elasticsearch<br/>SearchIndexDocument"]:::es
    QD["Qdrant<br/>embeddings"]:::qd
    REDIS["Redis<br/>cache"]:::redis

    PG --> ES
    PG --> QD
    PG --> REDIS
    PG -.-> MONGO
```

---

## Ingest contract — `product-v1.json`

| Field | Required | Purpose |
|-------|----------|---------|
| `partner_id` | yes | Tenant scope |
| `external_sku` | yes | Partner SKU (idempotency key) |
| `title` | yes | Card display |
| `source_url` | yes | Verified source link (HTTPS) |
| `verified_owner_id` | no | Certified owner |
| `variants[]` | no | Locale / price / specs |
| `attributes` | no | OEM flex fields → MongoDB |
| `delivery_id` | no | Webhook dedup |

**Strict mode:** missing required fields → quarantine (see [Scenario 3](scenario-diagrams.md#scenario-3)).

---

## Domain mapping

| plugilo product | Schema entity |
|-----------------|---------------|
| Card | `PRODUCT` + `PRODUCT_METADATA` |
| Stack | `STACK` + `STACK_CARD` |
| Partner / OEM | `PARTNER` |
| Prime tier | `PARTNER.tier = P0` |

---

## Full JSON Schema (`product-v1`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://plugilo.com/schemas/product-v1.json",
  "title": "ProductV1",
  "description": "Unified plugilo product (Card) ingest contract — strict mode",
  "type": "object",
  "required": ["external_sku", "title", "source_url", "partner_id"],
  "properties": {
    "partner_id": {
      "type": "string",
      "minLength": 1,
      "description": "Tenant identifier — must match JWT scope"
    },
    "external_sku": {
      "type": "string",
      "minLength": 1,
      "maxLength": 128,
      "pattern": "^[A-Za-z0-9._-]+$"
    },
    "card_type": {
      "type": "string",
      "enum": ["product", "article", "video", "event"],
      "default": "product"
    },
    "title": {
      "type": "string",
      "minLength": 3,
      "maxLength": 500
    },
    "description": {
      "type": "string",
      "maxLength": 10000
    },
    "source_url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https://"
    },
    "verified_owner_id": {
      "type": "string"
    },
    "locale": {
      "type": "string",
      "pattern": "^[a-z]{2}(-[A-Z]{2})?$",
      "default": "en"
    },
    "variants": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/ProductVariant"
      }
    },
    "attributes": {
      "type": "object",
      "additionalProperties": true
    },
    "delivery_id": {
      "type": "string",
      "description": "Webhook idempotency key"
    }
  },
  "$defs": {
    "ProductVariant": {
      "type": "object",
      "required": ["sku"],
      "properties": {
        "sku": { "type": "string" },
        "locale": { "type": "string" },
        "price": { "type": "number", "minimum": 0 },
        "currency": { "type": "string", "pattern": "^[A-Z]{3}$" },
        "specs": { "type": "object" }
      }
    }
  }
}
```
