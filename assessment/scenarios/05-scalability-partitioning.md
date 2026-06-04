# Scenario 05 — Scalability, Partitioning &amp; Storage

> 50M+ products, high write throughput, read-heavy search — cost-optimised storage

Also available: [interactive HTML](05-scalability-partitioning.html) (browser + Mermaid CDN).

---

## Diagram 1

```mermaid
flowchart TB
    ROOT["product — partitioned table"]
    P0["partition partner_hash_0<br/>~5M rows"]
    P1["partition partner_hash_1"]
    PN["partition partner_hash_N<br/>LIST/HASH by partner_id"]

    ROOT --> P0
    ROOT --> P1
    ROOT --> PN

    VH["version_history<br/>RANGE by valid_from monthly"]
```

---

## Diagram 2

```mermaid
flowchart LR
    MONGOS["mongos router"]
    S1["Shard 1<br/>partner_id A–M"]
    S2["Shard 2<br/>partner_id N–Z"]
    CFG["config servers"]

    MONGOS --> S1
    MONGOS --> S2
    CFG -.-> MONGOS
```

---

## Diagram 3

```mermaid
flowchart TB
    subgraph ilm["Index Lifecycle Management"]
        HOT["Hot — 7d<br/>3 primary shards, 2 replicas"]
        WARM["Warm — 30d<br/>shrink to 1 shard"]
        COLD["Cold — 90d<br/>searchable snapshots"]
        DEL["Delete tombstoned"]
    end
    HOT --> WARM --> COLD --> DEL
```

---
