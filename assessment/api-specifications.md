# API Specifications — plugilo Data Access (Internal)

Internal REST APIs for product metadata, version history, attributes, and indexing status.  
Base URL: `https://data-api.plugilo.internal/v1`  
Auth: `Authorization: Bearer <JWT>` with scoped `partner_id` claim.

---

## Common conventions

### Pagination

| Parameter | Type | Default | Max |
|-----------|------|---------|-----|
| `page` | integer | 1 | — |
| `page_size` | integer | 50 | 200 |
| `cursor` | string | — | preferred for large sets |

Response envelope:

```json
{
  "data": [],
  "pagination": {
    "page": 1,
    "page_size": 50,
    "total_count": 1234,
    "next_cursor": "eyJwIjoxfQ=="
  }
}
```

### Filtering

- Query params use `field__operator=value` (e.g. `updated_at__gte=2026-01-01T00:00:00Z`)
- Supported operators: `eq`, `gte`, `lte`, `in`, `contains`
- All list endpoints require `partner_id` scope match (from JWT or explicit filter for admin)

### Error format

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Product not found",
    "request_id": "req_abc123"
  }
}
```

| HTTP | Code | Meaning |
|------|------|---------|
| 400 | VALIDATION_ERROR | Invalid params or body |
| 401 | UNAUTHORIZED | Missing/invalid token |
| 403 | FORBIDDEN | partner_id scope mismatch |
| 404 | NOT_FOUND | Resource absent |
| 409 | CONFLICT | Optimistic lock failure |
| 429 | RATE_LIMITED | &gt; 1000 req/min per tenant |
| 500 | INTERNAL_ERROR | Server error |

---

## 1. Product metadata retrieval

### `GET /products/{product_id}`

Returns canonical product (Card) metadata from PostgreSQL SoT.

**Path parameters**

| Name | Type | Required |
|------|------|----------|
| product_id | uuid | yes |

**Query parameters**

| Name | Type | Description |
|------|------|-------------|
| include | string | Comma-separated: `variants`, `metadata`, `attributes` |

**Response 200**

```json
{
  "data": {
    "product_id": "550e8400-e29b-41d4-a716-446655440000",
    "partner_id": "partner_acme",
    "external_sku": "SKU-12345",
    "card_type": "product",
    "title": "Enterprise Router X500",
    "description": "High-performance enterprise router...",
    "source_url": "https://oem.example.com/products/x500",
    "verified_owner_id": "oem_acme",
    "content_hash": "a1b2c3d4e5f6",
    "is_active": true,
    "updated_at": "2026-05-30T14:22:00Z",
    "version_no": 42
  }
}
```

---

## 2. Version history lookup

### `GET /products/{product_id}/versions`

Paginated SCD2 version history ordered by `valid_from` descending.

**Query parameters**

| Name | Type | Description |
|------|------|-------------|
| page | integer | Page number |
| page_size | integer | Items per page (max 200) |
| valid_at | datetime | Point-in-time filter (ISO 8601) |
| content_hash | string | Filter exact hash |

**Response 200**

```json
{
  "data": [
    {
      "version_id": "660e8400-e29b-41d4-a716-446655440001",
      "version_no": 42,
      "content_hash": "a1b2c3d4e5f6",
      "valid_from": "2026-05-30T14:22:00Z",
      "valid_to": null,
      "change_reason": "partner_webhook",
      "lineage_id": "ln_9f3a2b1c"
    },
    {
      "version_id": "660e8400-e29b-41d4-a716-446655440000",
      "version_no": 41,
      "content_hash": "old_hash_value",
      "valid_from": "2026-05-28T09:00:00Z",
      "valid_to": "2026-05-30T14:22:00Z",
      "change_reason": "scheduled_batch",
      "lineage_id": "ln_8e2a1b0c"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 50,
    "total_count": 42,
    "next_cursor": null
  }
}
```

---

## 3. Attribute lookups

### `GET /products/{product_id}/attributes`

Flexible attributes from MongoDB, optionally filtered by namespace.

**Query parameters**

| Name | Type | Description |
|------|------|-------------|
| namespace | string | e.g. `electronics`, `it_distribution` |
| keys | string | Comma-separated attribute keys to project |

**Response 200**

```json
{
  "data": {
    "product_id": "550e8400-e29b-41d4-a716-446655440000",
    "namespaces": [
      {
        "attribute_namespace": "electronics",
        "attributes": {
          "ean": "4006381333931",
          "warranty_months": 24,
          "ports": { "ethernet": 48, "sfp": 4 }
        },
        "updated_at": "2026-05-30T14:22:00Z"
      }
    ]
  }
}
```

### `GET /partners/{partner_id}/products`

List products for a partner with filtering.

**Query parameters**

| Name | Type | Description |
|------|------|-------------|
| external_sku__in | string | Comma-separated SKUs |
| updated_at__gte | datetime | Freshness filter |
| is_active | boolean | Active/tombstoned |
| q | string | Full-text search (delegates to ES) |
| cursor | string | Cursor pagination |

**Response 200**

```json
{
  "data": [
    {
      "product_id": "550e8400-e29b-41d4-a716-446655440000",
      "external_sku": "SKU-12345",
      "title": "Enterprise Router X500",
      "updated_at": "2026-05-30T14:22:00Z"
    }
  ],
  "pagination": {
    "next_cursor": "eyJwIjoyfQ==",
    "total_count": 150000
  }
}
```

---

## 4. Indexing status

### `GET /products/{product_id}/index-status`

Returns sync state across Elasticsearch and Qdrant vs PostgreSQL SoT.

**Response 200**

```json
{
  "data": {
    "product_id": "550e8400-e29b-41d4-a716-446655440000",
    "source": {
      "content_hash": "a1b2c3d4e5f6",
      "updated_at": "2026-05-30T14:22:00Z"
    },
    "elasticsearch": {
      "status": "synced",
      "index": "cards-v1-p0-2026.05",
      "doc_id": "550e8400-e29b-41d4-a716-446655440000",
      "content_hash": "a1b2c3d4e5f6",
      "indexed_at": "2026-05-30T14:23:12Z",
      "lag_seconds": 72
    },
    "qdrant": {
      "status": "synced",
      "collection": "cards_v1",
      "point_id": "550e8400-e29b-41d4-a716-446655440000",
      "content_hash": "a1b2c3d4e5f6",
      "embedded_at": "2026-05-30T14:24:05Z",
      "lag_seconds": 125
    },
    "freshness_tier": "P0",
    "within_slo": true
  }
}
```

**Status values:** `synced` | `pending` | `stale` | `missing` | `error`

### `POST /products/{product_id}/index-status/reindex`

Admin-only: trigger reindex for a single product.

**Request body**

```json
{
  "targets": ["elasticsearch", "qdrant"],
  "reason": "manual_correction"
}
```

**Response 202**

```json
{
  "data": {
    "job_id": "reindex_job_xyz",
    "status": "accepted",
    "estimated_completion_seconds": 30
  }
}
```

---

## Rate limits & caching

| Tier | Limit | Cache |
|------|-------|-------|
| P0 | 2000 req/min | Redis 5 min TTL on GET product |
| P1/P2 | 1000 req/min | Redis 15 min TTL |
| Admin | 5000 req/min | no cache |

`Cache-Control: stale-while-revalidate=60` on product GET when ES fallback used.

---

See also: [`openapi.yaml`](openapi.yaml) · Webhook ingest sample: [`../samples/proposed/api_webhook_ingest.py`](../samples/proposed/api_webhook_ingest.py)
