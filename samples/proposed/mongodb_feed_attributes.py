"""
Proposed: MongoDB collection for raw feed snapshots — flexible OEM attributes before silver conformation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class FeedSnapshot:
    """One document per ingest batch row — bronze-equivalent in document store."""

    feed_id: str
    partner_id: str
    source_system: str
    raw_payload: dict[str, Any]
    ingested_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    schema_version: str = "v1"
    lineage_id: str = ""

    def to_mongo_doc(self) -> dict[str, Any]:
        return {
            "_id": self.feed_id,
            "partner_id": self.partner_id,
            "source_system": self.source_system,
            "raw": self.raw_payload,
            "ingested_at": self.ingested_at,
            "schema_version": self.schema_version,
            "lineage_id": self.lineage_id,
        }


class InMemoryFeedStore:
    """Stand-in for pymongo — demonstrates upsert + indexed query pattern."""

    def __init__(self):
        self._docs: dict[str, dict[str, Any]] = {}

    def upsert_snapshot(self, snap: FeedSnapshot) -> None:
        self._docs[snap.feed_id] = snap.to_mongo_doc()

    def find_by_partner(self, partner_id: str, limit: int = 100) -> list[dict[str, Any]]:
        return [
            d
            for d in self._docs.values()
            if d.get("partner_id") == partner_id
        ][:limit]


if __name__ == "__main__":
    store = InMemoryFeedStore()
    snap = FeedSnapshot(
        feed_id="feed-001",
        partner_id="oem_lenovo",
        source_system="pim_api",
        raw_payload={"sku": "1001", "attrs": {"warranty_months": 36, "color": None}},
        lineage_id="ln-abc",
    )
    store.upsert_snapshot(snap)
    print(store.find_by_partner("oem_lenovo"))
