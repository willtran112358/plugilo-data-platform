# Scenario 04 — Quality, Governance &amp; Observability

> Contracts, lineage, DQ metrics, GDPR & retention for plugilo partner data

Also available: [interactive HTML](04-governance-quality.html) (browser + Mermaid CDN).

---

## Diagram 1

```mermaid
flowchart TB
    subgraph contracts["Contract enforcement"]
        YAML["YAML schema registry"]
        STRICT["Strict — block Gold"]
        WEAK["Weak — warn + tag"]
    end

    subgraph lineage["Lineage tracking"]
        OL["OpenLineage events"]
        COL["Column tags in catalog"]
        PIPE["Pipeline run IDs"]
    end

    subgraph dq["Data quality dimensions"]
        ACC["Accuracy — source match"]
        COMP["Completeness — required fields"]
        TIME["Timeliness — freshness SLO"]
        CONS["Consistency — hash across stores"]
    end

    subgraph obs["Observability"]
        DASH["Grafana dashboards"]
        PD["PagerDuty on P0 miss"]
        AUDIT["Audit log — SOC 2"]
    end

    YAML --> STRICT
    YAML --> WEAK
    STRICT --> dq
    OL --> COL
    dq --> DASH
    DASH --> PD
    AUDIT -.-> lineage
```

---

## Diagram 2

```mermaid
flowchart LR
    subgraph metrics["Key metrics"]
        M1["ingest_rows_total"]
        M2["quarantine_rate"]
        M3["freshness_pct_by_tier"]
        M4["es_lag_seconds"]
        M5["pipeline_sla_miss"]
    end
    subgraph alerts["Alert thresholds"]
        A1["quarantine > 5% — Slack"]
        A2["P0 freshness < 95% — PagerDuty"]
        A3["DLQ depth > 100 — on-call"]
    end
    M2 --> A1
    M3 --> A2
    metrics --> alerts
```

---
