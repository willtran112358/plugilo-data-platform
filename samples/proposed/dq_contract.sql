-- dbt-style data contract tests for plugilo Silver card dimension (sample)

-- uniqueness
-- dbt test: unique(card_id) on silver.dim_card

-- freshness: no card older than 7 days without source ping (products)
SELECT card_id, updated_at, source_system
FROM silver.dim_card
WHERE content_type = 'product'
  AND updated_at < CURRENT_TIMESTAMP - INTERVAL '7 days'
  AND is_active = TRUE;

-- referential: every card maps to known partner tenant
SELECT c.card_id
FROM silver.dim_card c
LEFT JOIN silver.dim_partner p ON c.partner_id = p.partner_id
WHERE p.partner_id IS NULL;

-- GDPR: PII columns must be tagged and masked in analytics mart
-- catalog tag: pii.email, pii.phone → gold mart exposes hashed only

-- anomaly: daily ingest volume drop > 40% vs 14d median
WITH daily AS (
  SELECT DATE(ingested_at) AS d, COUNT(*) AS cnt
  FROM bronze.raw_card_feed
  WHERE ingested_at >= CURRENT_DATE - 14
  GROUP BY 1
),
stats AS (
  SELECT AVG(cnt) AS avg_cnt FROM daily
)
SELECT d, cnt
FROM daily, stats
WHERE cnt < stats.avg_cnt * 0.6
ORDER BY d DESC
LIMIT 5;
