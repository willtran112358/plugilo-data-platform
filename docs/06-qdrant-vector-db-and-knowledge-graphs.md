# Qdrant, vector search & knowledge graphs — plugilo prep

> **Scope:** Nice-to-have JD — vector DB (Qdrant) and knowledge graphs for **plugilo Cards** (product truth + relationships). Colorised Mermaid renders in GitHub / VS Code / Cursor.

**Code sample:** [`samples/proposed/rag_card_chunker.py`](../samples/proposed/rag_card_chunker.py) · [`samples/proposed/qdrant_card_upsert.py`](../samples/proposed/qdrant_card_upsert.py)

---

## 1. When to use what (decision lens)

```mermaid
flowchart TB
    classDef vector fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e
    classDef graph fill:#e0f2f1,stroke:#00897b,stroke-width:2px,color:#004d40
    classDef hybrid fill:#fff8e1,stroke:#f9a825,stroke-width:2px,color:#e65100
    classDef question fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f

    Q["User question:<br/>Find similar specs / answer in prose?"]:::question
    Q --> V["Vector DB — Qdrant<br/>semantic similarity on chunks"]:::vector
    Q2["User question:<br/>Who supplies / competes / bundles with SKU?"]:::question
    Q2 --> G["Knowledge graph<br/>entities + typed edges"]:::graph
    V --> H["Hybrid RAG<br/>graph expand → vector rank → cite Card"]:::hybrid
    G --> H
```

| Need | Best fit | plugilo example |
|------|----------|-----------------|
| **Semantic Q&A** | Vector DB | "Which laptop has 32GB RAM under €2k?" |
| **Multi-hop relations** | Knowledge graph | "Which distributor carries cards from OEM X?" |
| **Strict SKU identity** | PostgreSQL + `card_id` | Same SKU must not merge wrong vectors |
| **Freshness** | Kafka `card.updated` → re-embed | Stale vector = wrong advisor answer |
| **Tenant isolation** | Metadata filter `partner_id` | GDPR + B2B network boundaries |

---

## 2. Qdrant in the plugilo RAG stack

```mermaid
flowchart LR
    classDef source fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef process fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef store fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e
    classDef serve fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef gov fill:#e0f7fa,stroke:#00838f,stroke-width:2px,color:#006064

    CARD["Silver dim_card<br/>content_hash"]:::source
    CHUNK["Chunk job<br/>800 chars + metadata"]:::process
    EMB["Embedding model<br/>text-embedding-3 / bge"]:::process
    QD["Qdrant collection<br/>cards_v1"]:::store
    ES["Elasticsearch<br/>keyword + facets"]:::store
    RAG["RAG orchestrator"]:::serve
    FILT["Metadata filter<br/>brand, locale, partner_id"]:::gov

    CARD --> CHUNK --> EMB --> QD
    CARD --> ES
    QD --> RAG
    ES --> RAG
    FILT -.-> QD
    FILT -.-> RAG
```

### 2.1 Collection design (Qdrant)

| Field | Purpose |
|-------|---------|
| **Point ID** | `chunk_id` (hash of card_id + index) |
| **Vector** | 768–1536 dims (match model) |
| **Payload** | `card_id`, `title`, `brand`, `locale`, `content_type`, `content_hash`, `lineage_id`, `partner_id` |
| **Indexes** | Keyword indexes on `brand`, `partner_id` for fast filter |
| **Versioning** | Upsert only when `content_hash` changes — delete stale points by `card_id` |

### 2.2 Retrieval flow (hybrid)

```mermaid
sequenceDiagram
    participant U as User / embed widget
    participant R as RAG service
    participant ES as Elasticsearch
    participant Q as Qdrant
    participant PG as PostgreSQL

    U->>R: question + partner context
    R->>ES: keyword / SKU exact match
    R->>Q: vector search + metadata filter
    Note over Q: top_k=8, score threshold 0.72
    Q-->>R: chunks + card_ids
    ES-->>R: facet hits
    R->>PG: verify card still active
    R-->>U: answer + citations (card_id, source_uri)
```

**Interview line (EN):**

> "We don't replace Elasticsearch — we use ES for lexical SKU match and Qdrant for semantic recall, with the same content_hash driving both so the advisor can't cite a card that's been superseded."

---

## 3. Knowledge graph — complement to vectors

Vectors answer **"what reads like this?"** Graphs answer **"what is connected how?"**

```mermaid
flowchart TB
    classDef entity fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20
    classDef rel fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef card fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1

    OEM["OEM :Manufacturer"]:::entity
    DIST["Distributor :Partner"]:::entity
    CARD["Card :ProductContent"]:::card
    STACK["Stack :Collection"]:::card
    SKU["SKU :Identifier"]:::entity
    CAT["Category :Taxonomy"]:::entity

    OEM -->|SUPPLIES| CARD
    DIST -->|SYNDICATES| CARD
    CARD -->|HAS_SKU| SKU
    CARD -->|IN_CATEGORY| CAT
    STACK -->|CONTAINS| CARD
    CARD -->|REPLACES| CARD
    CARD -->|COMPATIBLE_WITH| CARD
```

### 3.1 Graph vs relational vs vector

| Store | Strength | plugilo use |
|-------|----------|-------------|
| **PostgreSQL** | ACID, SoT for Card CRUD | Operational truth |
| **Neo4j / Neptune / RDF** | Traversals, explainability | Supply chain, bundle, replace |
| **Qdrant** | Similarity at scale | Natural-language advisor |
| **Elasticsearch** | Full-text, aggregations | Dealer portal search UI |

### 3.2 Graph-augmented RAG (GraphRAG pattern)

```mermaid
flowchart LR
    classDef step1 fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef step2 fill:#e8eaf6,stroke:#3949ab,stroke-width:2px,color:#1a237e
    classDef step3 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20

    Q["User query"]:::step1
    GQ["Graph: 1–2 hop<br/>from seed SKU/Card"]:::step1
    VQ["Vector: top-k chunks<br/>on expanded card set"]:::step2
    GEN["LLM + mandatory<br/>card_id citations"]:::step3

    Q --> GQ --> VQ --> GEN
```

**Example query:** *"What alternatives exist in the same stack as card-1001?"*  
→ Graph: `STACK -[:CONTAINS]-> CARD`, `CARD -[:REPLACES]-> CARD`  
→ Vector: rank chunks only within that card set  
→ LLM: answer with `card_id` list from context only

---

## 4. GDPR & multi-tenant on vectors + graph

```mermaid
flowchart TB
    classDef danger fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef action fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20

    ERASE["GDPR erasure request<br/>user / partner"]:::danger
    PG["PostgreSQL tombstone"]:::action
    ES["ES delete by partner_id"]:::action
    QD["Qdrant delete filter<br/>partner_id = X"]:::action
    KG["Graph detach / anonymize<br/>PII nodes"]:::action

    ERASE --> PG
    ERASE --> ES
    ERASE --> QD
    ERASE --> KG
```

---

## 5. Ops checklist (Qdrant)

| Check | Target |
|-------|--------|
| **Embedding model version** | Pinned in config; re-embed job on upgrade |
| **Index lag** | P95 < 1h for P0 cards (same as ES SLO) |
| **Duplicate points** | Delete-by-`card_id` before upsert new chunks |
| **Score calibration** | Tune threshold per locale on golden set |
| **Cost** | Monitor $/1M vectors; quantisation if >10M points |
| **Backup** | Snapshot collection + payload indexes |

---

## 6. Interview flashcards

| Question | Short answer |
|----------|--------------|
| **Qdrant vs Pinecone?** | Qdrant: self-host, rich payload filters, hybrid search; good for EU residency on plugilo.de stack |
| **Why not graph only?** | Product specs need semantic similarity; graphs excel at structure not prose |
| **Why not vectors only?** | "Compatible accessories" is a relation, not embedding neighbourhood |
| **How prevent hallucination?** | Ground on retrieved `card_id`; reject answer if no citation in context |
| **Chunk strategy?** | Structured markdown per Card; metadata filters for brand/locale/partner |

---

## 7. Further reading

- [Qdrant filtering](https://qdrant.tech/documentation/concepts/filtering/)
- [Neo4j GraphRAG patterns](https://neo4j.com/blog/genai/graphrag/)
- plugilo to-be: [`03-to-be-architecture.md`](03-to-be-architecture.md) § AI plane
