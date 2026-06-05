# Assumptions

Design assumptions for the plugilo data platform proposal. Validate in discovery week 1.

---

## Domain

1. **plugilo domain:** Product = Card; Partner = OEM/distributor/publisher tenant; Stacks are app-layer collections over Cards.
2. **PostgreSQL** is operational SoT — architecture is evolutionary, not a greenfield rewrite.
3. **Content Factory 1** (DCI group) feeds converge with direct partner APIs into one Bronze path.

## Scale & stack

4. **Stack (hypothesis):** PostgreSQL, MongoDB, Redis, Elasticsearch, Qdrant, Kafka, S3 — validated in discovery.
5. **Scale target:** 50M+ products, 10K peak upserts/min, 5K+ search QPS within 18 months.
6. **Freshness SLOs:** P0 Prime &lt; 1h · P1 &lt; 6h · P2 &lt; 24h (source → search/vector).

## Operations & compliance

7. **Multi-cloud:** AWS primary (US); Azure reference for EU/DCI — portable dbt + OpenMetadata.
8. **Compliance:** GDPR erasure across Bronze, ES, Qdrant; SOC 2 readiness for enterprise OEMs.
9. Based on public [plugilo.com](https://www.plugilo.com), DCI filings, and typical B2B content-network patterns — not internal plugilo documentation.

---

## Related deliverables

| Deliverable | File |
|-------------|------|
| Architecture document | [`architecture-document.md`](architecture-document.md) |
| Scenario diagrams | [`scenario-diagrams.md`](scenario-diagrams.md) |
| ERD / JSON schemas | [`data-schemas.md`](data-schemas.md) |
| API specifications + OpenAPI | [`api-specifications.md`](api-specifications.md) |

Code samples: [`../samples/proposed/`](../samples/proposed/)

---

*May 2026*
