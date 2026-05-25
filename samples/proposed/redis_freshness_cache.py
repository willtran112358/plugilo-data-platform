"""
Proposed: Redis cache for tier-1 Card reads — reduce ES/PG load; TTL tied to freshness SLO.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass
class CachedCard:
    card_id: str
    payload: dict[str, Any]
    content_hash: str
    cached_at: str

    def cache_key(self, partner_id: str) -> str:
        return f"card:{partner_id}:{self.card_id}"


class CardFreshnessCache:
    """Thin wrapper — use redis-py in production."""

    def __init__(self, ttl_seconds: int = 3600):
        self._store: dict[str, tuple[str, float]] = {}  # key -> (json, expire_epoch)
        self.ttl = ttl_seconds

    def get(self, key: str) -> dict[str, Any] | None:
        entry = self._store.get(key)
        if not entry:
            return None
        raw, expires = entry
        if datetime.now(timezone.utc).timestamp() > expires:
            del self._store[key]
            return None
        return json.loads(raw)

    def set(self, key: str, card: CachedCard) -> None:
        expires = datetime.now(timezone.utc).timestamp() + self.ttl
        self._store[key] = (json.dumps(card.payload), expires)

    def invalidate_on_hash_change(self, key: str, new_hash: str) -> bool:
        """Call after silver upsert when content_hash changes."""
        existing = self.get(key)
        if existing and existing.get("content_hash") == new_hash:
            return False
        self._store.pop(key, None)
        return True


if __name__ == "__main__":
    cache = CardFreshnessCache(ttl_seconds=1800)
    c = CachedCard(
        card_id="card-1001",
        payload={"title": "ThinkPad X1", "sku": "1001"},
        content_hash="abc123",
        cached_at=datetime.now(timezone.utc).isoformat(),
    )
    key = c.cache_key("partner_acme")
    cache.set(key, c)
    print("hit:", cache.get(key))
