"""
Proposed: Qdrant upsert pattern for plugilo Card chunks — payload filters + content_hash dedup.
Requires qdrant-client in production; in-memory demo below.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any


@dataclass
class VectorPoint:
    point_id: str
    vector: list[float]
    payload: dict[str, Any]


def make_point_id(chunk_id: str) -> str:
    return hashlib.sha256(chunk_id.encode()).hexdigest()[:16]


def build_qdrant_payload(
    chunk_id: str,
    card_id: str,
    content_hash: str,
    partner_id: str,
    metadata: dict[str, Any],
) -> dict[str, Any]:
    """Payload indexed for tenant + catalog filters (Qdrant keyword indexes)."""
    return {
        "chunk_id": chunk_id,
        "card_id": card_id,
        "content_hash": content_hash,
        "partner_id": partner_id,
        "locale": metadata.get("locale", "en"),
        "brand": metadata.get("brand"),
        "content_type": metadata.get("content_type", "product"),
        "lineage_id": metadata.get("lineage_id", ""),
    }


class InMemoryQdrantCollection:
    """Demo: delete-by-card_id then upsert — prevents stale chunks after Card update."""

    def __init__(self, collection_name: str = "cards_v1"):
        self.name = collection_name
        self._points: dict[str, VectorPoint] = {}

    def delete_by_card_id(self, card_id: str) -> int:
        to_del = [pid for pid, p in self._points.items() if p.payload.get("card_id") == card_id]
        for pid in to_del:
            del self._points[pid]
        return len(to_del)

    def upsert(self, points: list[VectorPoint]) -> None:
        for p in points:
            self._points[p.point_id] = p

    def search(
        self,
        query_vector: list[float],
        partner_id: str,
        top_k: int = 8,
        score_threshold: float = 0.0,
    ) -> list[tuple[VectorPoint, float]]:
        """Naive cosine — prod uses Qdrant HNSW + metadata filter."""
        def cosine(a: list[float], b: list[float]) -> float:
            dot = sum(x * y for x, y in zip(a, b))
            na = sum(x * x for x in a) ** 0.5
            nb = sum(x * x for x in b) ** 0.5
            return dot / (na * nb + 1e-9)

        scored: list[tuple[VectorPoint, float]] = []
        for p in self._points.values():
            if p.payload.get("partner_id") != partner_id:
                continue
            s = cosine(query_vector, p.vector)
            if s >= score_threshold:
                scored.append((p, s))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]


if __name__ == "__main__":
    coll = InMemoryQdrantCollection()
    vec = [0.1, 0.2, 0.3]
    pt = VectorPoint(
        point_id=make_point_id("chunk-1"),
        vector=vec,
        payload=build_qdrant_payload(
            "chunk-1", "card-1001", "hash_v1", "partner_acme", {"brand": "Lenovo"}
        ),
    )
    coll.upsert([pt])
    hits = coll.search(vec, partner_id="partner_acme")
    print("hits:", len(hits), hits[0][0].payload["card_id"] if hits else None)
