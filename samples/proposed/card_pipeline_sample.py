"""
plugilo-style Card CDC pipeline (sample for interview / assessment).
Demonstrates: idempotent upsert, schema contract, freshness metadata, ES bulk index hook.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable


@dataclass(frozen=True)
class CardContract:
    """Minimal data contract — extend with Great Expectations / dbt tests in prod."""

    required_fields: tuple[str, ...] = (
        "card_id",
        "source_system",
        "content_type",
        "title",
        "source_uri",
        "updated_at",
    )

    def validate(self, record: dict[str, Any]) -> list[str]:
        errors: list[str] = []
        for f in self.required_fields:
            if record.get(f) in (None, ""):
                errors.append(f"missing:{f}")
        if record.get("content_type") not in {"product", "article", "video", "event"}:
            errors.append("invalid:content_type")
        return errors


@dataclass
class CardRecord:
    card_id: str
    source_system: str
    content_type: str
    title: str
    source_uri: str
    updated_at: datetime
    attributes: dict[str, Any] = field(default_factory=dict)
    lineage_id: str = ""

    @classmethod
    def from_feed(cls, raw: dict[str, Any]) -> "CardRecord":
        updated = raw.get("updated_at")
        if isinstance(updated, str):
            updated_dt = datetime.fromisoformat(updated.replace("Z", "+00:00"))
        else:
            updated_dt = datetime.now(timezone.utc)
        body = {k: v for k, v in raw.items() if k not in cls.__dataclass_fields__}
        rec = cls(
            card_id=str(raw["card_id"]),
            source_system=str(raw["source_system"]),
            content_type=str(raw["content_type"]),
            title=str(raw["title"]),
            source_uri=str(raw["source_uri"]),
            updated_at=updated_dt,
            attributes=body.get("attributes") or {},
        )
        rec.lineage_id = hashlib.sha256(
            json.dumps(raw, sort_keys=True, default=str).encode()
        ).hexdigest()[:16]
        return rec

    def content_hash(self) -> str:
        payload = {
            "title": self.title,
            "attributes": self.attributes,
            "source_uri": self.source_uri,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def silver_upsert(
    existing: dict[str, CardRecord] | None,
    incoming: Iterable[CardRecord],
    contract: CardContract,
) -> tuple[list[CardRecord], list[dict[str, Any]]]:
    """
    Idempotent silver layer: only emit when content_hash changes.
    Returns (changed_cards, quarantine_rows).
    """
    store = dict(existing or {})
    changed: list[CardRecord] = []
    quarantine: list[dict[str, Any]] = []

    for card in incoming:
        raw = {
            "card_id": card.card_id,
            "source_system": card.source_system,
            "content_type": card.content_type,
            "title": card.title,
            "source_uri": card.source_uri,
            "updated_at": card.updated_at.isoformat(),
        }
        errs = contract.validate(raw)
        if errs:
            quarantine.append({"card_id": card.card_id, "errors": errs, "raw": raw})
            continue

        prev = store.get(card.card_id)
        if prev is None or prev.content_hash() != card.content_hash():
            store[card.card_id] = card
            changed.append(card)

    return changed, quarantine


def to_elasticsearch_bulk(changed: list[CardRecord]) -> list[dict[str, Any]]:
    """NDJSON-style bulk lines for ES / OpenSearch."""
    actions: list[dict[str, Any]] = []
    for c in changed:
        doc = {
            "card_id": c.card_id,
            "title": c.title,
            "content_type": c.content_type,
            "attributes": c.attributes,
            "source_uri": c.source_uri,
            "updated_at": c.updated_at.isoformat(),
            "lineage_id": c.lineage_id,
            "_freshness_ts": datetime.now(timezone.utc).isoformat(),
        }
        actions.append({"index": {"_index": "cards_v1", "_id": c.card_id}})
        actions.append(doc)
    return actions


if __name__ == "__main__":
    contract = CardContract()
    feed = [
        {
            "card_id": "card-1001",
            "source_system": "pim_acme",
            "content_type": "product",
            "title": "ThinkPad X1 Carbon",
            "source_uri": "https://oem.example/sku/1001",
            "updated_at": "2026-05-20T10:00:00Z",
            "attributes": {"sku": "1001", "brand": "Lenovo"},
        },
        {
            "card_id": "card-1001",
            "source_system": "pim_acme",
            "content_type": "product",
            "title": "ThinkPad X1 Carbon Gen 12",  # change triggers upsert
            "source_uri": "https://oem.example/sku/1001",
            "updated_at": "2026-05-22T08:00:00Z",
            "attributes": {"sku": "1001", "brand": "Lenovo"},
        },
    ]
    incoming = [CardRecord.from_feed(r) for r in feed]
    changed, bad = silver_upsert(None, incoming, contract)
    print("changed:", len(changed), "quarantine:", bad)
    print("es_bulk_lines:", len(to_elasticsearch_bulk(changed)))
