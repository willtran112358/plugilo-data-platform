"""
Proposed: Airflow DAG — bronze ingest → silver upsert → ES/vector publish + freshness SLO.
Requires: apache-airflow, optional Great Expectations / dbt in prod.
"""
from __future__ import annotations

from datetime import datetime, timedelta

# Airflow 2.x style — import fails outside Airflow; structure is the deliverable.
try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
    from airflow.sensors.python import PythonSensor
except ImportError:  # pragma: no cover
    DAG = PythonOperator = PythonSensor = None  # type: ignore


def bronze_ingest_cf1_feeds(**context):
    """Land immutable raw to s3://plugilo-lake/bronze/cards/dt={{ ds }}."""
    context["ti"].log.info("bronze_ingest: partner feeds landed")


def silver_merge_cards(**context):
    """Run idempotent silver upsert (see card_pipeline_sample.py)."""
    context["ti"].log.info("silver_merge: changed cards emitted")


def publish_to_elasticsearch(**context):
    """Bulk index changed cards; attach _freshness_ts."""
    context["ti"].log.info("es_publish: bulk complete")


def check_p0_freshness_slo(**context) -> bool:
    """SLO: tier-1 product cards indexed within 1h of source update."""
    # Prod: query ES / metadata table for max lag by partner tier
    return True


default_args = {
    "owner": "data-platform",
    "retries": 2,
    "retry_delay": timedelta(minutes=10),
}

if DAG is not None:
    with DAG(
        dag_id="card_freshness_medallion",
        default_args=default_args,
        schedule_interval="@hourly",
        start_date=datetime(2026, 1, 1),
        catchup=False,
        tags=["plugilo", "cards", "freshness"],
    ) as dag:
        bronze = PythonOperator(task_id="bronze_ingest", python_callable=bronze_ingest_cf1_feeds)
        silver = PythonOperator(task_id="silver_merge", python_callable=silver_merge_cards)
        es_pub = PythonOperator(task_id="publish_es", python_callable=publish_to_elasticsearch)
        slo = PythonSensor(
            task_id="p0_freshness_slo",
            python_callable=check_p0_freshness_slo,
            poke_interval=300,
            timeout=3600,
        )
        bronze >> silver >> es_pub >> slo
