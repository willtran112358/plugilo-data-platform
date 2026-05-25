"""
Proposed: API-based partner webhook — idempotent ingest with delivery_id dedup + lineage.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass
class WebhookEnvelope:
    delivery_id: str
    partner_id: str
    event_type: str  # card.upsert | card.delete
    payload: dict[str, Any]
    received_at: datetime

    @classmethod
    def from_http_body(cls, body: dict[str, Any]) -> "WebhookEnvelope":
        return cls(
            delivery_id=str(body["delivery_id"]),
            partner_id=str(body["partner_id"]),
            event_type=str(body["event_type"]),
            payload=body.get("data") or {},
            received_at=datetime.now(timezone.utc),
        )

    def lineage_id(self) -> str:
        canonical = json.dumps(
            {"delivery_id": self.delivery_id, "payload": self.payload},
            sort_keys=True,
            default=str,
        )
        return hashlib.sha256(canonical.encode()).hexdigest()[:16]


class WebhookIngestHandler:
    """Idempotent handler — production: persist dedup table in PostgreSQL."""

    def __init__(self):
        self._seen: set[str] = set()

    def handle(self, env: WebhookEnvelope) -> dict[str, Any]:
        if env.delivery_id in self._seen:
            return {"status": "duplicate", "delivery_id": env.delivery_id}
        self._seen.add(env.delivery_id)

        if env.event_type == "card.delete":
            return {
                "status": "accepted",
                "action": "tombstone",
                "card_id": env.payload.get("card_id"),
                "lineage_id": env.lineage_id(),
            }

        return {
            "status": "accepted",
            "action": "enqueue_bronze",
            "lineage_id": env.lineage_id(),
            "partner_id": env.partner_id,
        }


if __name__ == "__main__":
    handler = WebhookIngestHandler()
    body = {
        "delivery_id": "wh-99",
        "partner_id": "dist_api",
        "event_type": "card.upsert",
        "data": {"card_id": "card-200", "title": "Switch 24p"},
    }
    env = WebhookEnvelope.from_http_body(body)
    print(handler.handle(env))
    print(handler.handle(env))  # duplicate
