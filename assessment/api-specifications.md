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

## OpenAPI 3.0 specification

```yaml
openapi: 3.0.3
info:
  title: plugilo Data Access API
  description: Internal APIs for product metadata, versions, attributes, and indexing status
  version: 1.0.0
  contact:
    name: plugilo Data Platform
servers:
  - url: https://data-api.plugilo.internal/v1
    description: Internal production
security:
  - bearerAuth: []
paths:
  /products/{product_id}:
    get:
      summary: Get product metadata
      operationId: getProduct
      tags: [Products]
      parameters:
        - $ref: '#/components/parameters/ProductId'
        - name: include
          in: query
          schema:
            type: string
            example: variants,metadata,attributes
      responses:
        '200':
          description: Product found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductResponse'
        '404':
          $ref: '#/components/responses/NotFound'
  /products/{product_id}/versions:
    get:
      summary: List version history
      operationId: listProductVersions
      tags: [Versions]
      parameters:
        - $ref: '#/components/parameters/ProductId'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/PageSize'
        - name: valid_at
          in: query
          schema:
            type: string
            format: date-time
        - name: content_hash
          in: query
          schema:
            type: string
      responses:
        '200':
          description: Version list
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/VersionListResponse'
  /products/{product_id}/attributes:
    get:
      summary: Get product attributes
      operationId: getProductAttributes
      tags: [Attributes]
      parameters:
        - $ref: '#/components/parameters/ProductId'
        - name: namespace
          in: query
          schema:
            type: string
        - name: keys
          in: query
          schema:
            type: string
      responses:
        '200':
          description: Attributes
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AttributesResponse'
  /products/{product_id}/index-status:
    get:
      summary: Get indexing status
      operationId: getIndexStatus
      tags: [Indexing]
      parameters:
        - $ref: '#/components/parameters/ProductId'
      responses:
        '200':
          description: Index status
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/IndexStatusResponse'
    post:
      summary: Trigger reindex (admin)
      operationId: triggerReindex
      tags: [Indexing]
      parameters:
        - $ref: '#/components/parameters/ProductId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ReindexRequest'
      responses:
        '202':
          description: Reindex accepted
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReindexResponse'
  /partners/{partner_id}/products:
    get:
      summary: List partner products
      operationId: listPartnerProducts
      tags: [Partners]
      parameters:
        - name: partner_id
          in: path
          required: true
          schema:
            type: string
        - $ref: '#/components/parameters/Cursor'
        - name: updated_at__gte
          in: query
          schema:
            type: string
            format: date-time
        - name: is_active
          in: query
          schema:
            type: boolean
        - name: q
          in: query
          schema:
            type: string
      responses:
        '200':
          description: Product list
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductListResponse'
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
  parameters:
    ProductId:
      name: product_id
      in: path
      required: true
      schema:
        type: string
        format: uuid
    Page:
      name: page
      in: query
      schema:
        type: integer
        default: 1
        minimum: 1
    PageSize:
      name: page_size
      in: query
      schema:
        type: integer
        default: 50
        maximum: 200
    Cursor:
      name: cursor
      in: query
      schema:
        type: string
  responses:
    NotFound:
      description: Resource not found
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/Error'
  schemas:
    Error:
      type: object
      properties:
        error:
          type: object
          properties:
            code:
              type: string
            message:
              type: string
            request_id:
              type: string
    Pagination:
      type: object
      properties:
        page:
          type: integer
        page_size:
          type: integer
        total_count:
          type: integer
        next_cursor:
          type: string
          nullable: true
    Product:
      type: object
      properties:
        product_id:
          type: string
          format: uuid
        partner_id:
          type: string
        external_sku:
          type: string
        card_type:
          type: string
        title:
          type: string
        description:
          type: string
        source_url:
          type: string
          format: uri
        verified_owner_id:
          type: string
        content_hash:
          type: string
        is_active:
          type: boolean
        updated_at:
          type: string
          format: date-time
        version_no:
          type: integer
    ProductResponse:
      type: object
      properties:
        data:
          $ref: '#/components/schemas/Product'
    Version:
      type: object
      properties:
        version_id:
          type: string
          format: uuid
        version_no:
          type: integer
        content_hash:
          type: string
        valid_from:
          type: string
          format: date-time
        valid_to:
          type: string
          format: date-time
          nullable: true
        change_reason:
          type: string
        lineage_id:
          type: string
    VersionListResponse:
      type: object
      properties:
        data:
          type: array
          items:
            $ref: '#/components/schemas/Version'
        pagination:
          $ref: '#/components/schemas/Pagination'
    AttributesResponse:
      type: object
      properties:
        data:
          type: object
          properties:
            product_id:
              type: string
              format: uuid
            namespaces:
              type: array
              items:
                type: object
                properties:
                  attribute_namespace:
                    type: string
                  attributes:
                    type: object
                  updated_at:
                    type: string
                    format: date-time
    IndexStatusResponse:
      type: object
      properties:
        data:
          type: object
          properties:
            product_id:
              type: string
              format: uuid
            source:
              type: object
              properties:
                content_hash:
                  type: string
                updated_at:
                  type: string
                  format: date-time
            elasticsearch:
              $ref: '#/components/schemas/IndexTargetStatus'
            qdrant:
              $ref: '#/components/schemas/IndexTargetStatus'
            freshness_tier:
              type: string
              enum: [P0, P1, P2]
            within_slo:
              type: boolean
    IndexTargetStatus:
      type: object
      properties:
        status:
          type: string
          enum: [synced, pending, stale, missing, error]
        content_hash:
          type: string
        indexed_at:
          type: string
          format: date-time
        lag_seconds:
          type: integer
    ReindexRequest:
      type: object
      required: [targets, reason]
      properties:
        targets:
          type: array
          items:
            type: string
            enum: [elasticsearch, qdrant]
        reason:
          type: string
    ReindexResponse:
      type: object
      properties:
        data:
          type: object
          properties:
            job_id:
              type: string
            status:
              type: string
            estimated_completion_seconds:
              type: integer
    ProductListResponse:
      type: object
      properties:
        data:
          type: array
          items:
            $ref: '#/components/schemas/Product'
        pagination:
          $ref: '#/components/schemas/Pagination'
```
