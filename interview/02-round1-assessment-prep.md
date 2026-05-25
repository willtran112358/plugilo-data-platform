# Round 1 — Test assessment prep

Reco/plugilo thường dùng **online test** trước technical. Chuẩn bị theo nhóm dưới (dựa trên JD + SaaS content platform).

---

## Likely format

| Section | Topics | Time hint |
|---------|--------|-----------|
| SQL | joins, window, dedup, SCD2, freshness | 45–60 min |
| Python | ETL, JSON feeds, API pagination, pytest | 45–60 min |
| System design (optional) | pipeline sketch, trade-offs | 30 min |

---

## SQL drills

### 1. Latest version per card (SCD2-style)

```sql
SELECT *
FROM (
  SELECT *,
         ROW_NUMBER() OVER (
           PARTITION BY card_id
           ORDER BY updated_at DESC
         ) AS rn
  FROM silver.card_versions
) t
WHERE rn = 1;
```

### 2. Stale products (>48h since source update)

```sql
SELECT card_id, updated_at,
       EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - updated_at))/3600 AS hours_stale
FROM silver.dim_card
WHERE content_type = 'product'
  AND updated_at < CURRENT_TIMESTAMP - INTERVAL '48 hours';
```

### 3. Daily ingest anomaly

```sql
WITH daily AS (
  SELECT DATE(ingested_at) d, COUNT(*) cnt
  FROM bronze.raw_feed GROUP BY 1
)
SELECT d, cnt,
       AVG(cnt) OVER (ORDER BY d ROWS BETWEEN 13 PRECEDING AND CURRENT ROW) AS ma14
FROM daily;
```

---

## Python drills

- Parse **nested JSON** product feed → flat `card_id`, attributes  
- **Idempotent** write: skip if `content_hash` unchanged (see `samples/card_pipeline_sample.py`)  
- **Rate-limited** HTTP ingest with retries + dead-letter queue  
- Unit test: contract validation rejects missing `source_uri`

---

## System design prompt (practice 25 min)

**"Design ingestion for 10M product cards, 5% daily change, search <2s"**

Outline answer:

1. **Sources** → Bronze S3 partitioned by `source_system/date`  
2. **Spark/Glue** Silver merge on `card_id` + hash  
3. **Kafka** `card.updated` for incremental ES/Qdrant  
4. **ES** sharded by locale; **Qdrant** collection per env  
5. **DQ** quarantine table; blocking alerts  
6. **SLO** freshness dashboard; cost = lifecycle + incremental indexing  

---

## Day-before checklist

- [ ] Stable internet; quiet room  
- [ ] Run `samples/card_pipeline_sample.py` once locally  
- [ ] Review `00-quick-analysis-business.md` — 1 số €725K segment  
- [ ] Sleep — test often timed  
