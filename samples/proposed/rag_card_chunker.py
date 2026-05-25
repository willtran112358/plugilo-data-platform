"""
RAG-ready chunking for plugilo Cards (interview sample).
Production: embedding model + Qdrant/Pinecone + eval harness.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any


@dataclass
class CardChunk:
    chunk_id: str
    card_id: str
    text: str
    metadata: dict[str, Any]


def chunk_card(
    card_id: str,
    title: str,
    attributes: dict[str, Any],
    max_chars: int = 800,
) -> list[CardChunk]:
    """Structured product cards → retrieval chunks with metadata for filtering."""
    lines = [f"# {title}"]
    for k, v in sorted(attributes.items()):
        if v is not None and str(v).strip():
            lines.append(f"- **{k}**: {v}")
    full_text = "\n".join(lines)

    chunks: list[CardChunk] = []
    start = 0
    idx = 0
    while start < len(full_text):
        piece = full_text[start : start + max_chars]
        chunk_id = hashlib.sha256(f"{card_id}:{idx}".encode()).hexdigest()[:12]
        chunks.append(
            CardChunk(
                chunk_id=chunk_id,
                card_id=card_id,
                text=piece,
                metadata={
                    "card_id": card_id,
                    "title": title,
                    "chunk_index": idx,
                    "content_type": attributes.get("content_type", "product"),
                    "brand": attributes.get("brand"),
                    "locale": attributes.get("locale", "en"),
                },
            )
        )
        start += max_chars
        idx += 1
    return chunks


def build_retrieval_filter(brand: str | None, locale: str = "en") -> dict[str, Any]:
    """Vector DB metadata filter — GDPR: tenant_id / partner_id added in prod."""
    f: dict[str, Any] = {"locale": locale}
    if brand:
        f["brand"] = brand
    return f


# Pseudo-eval: grounded answer must cite card_id present in context
def rag_grounding_check(answer: str, context_card_ids: set[str]) -> bool:
    return any(cid in answer for cid in context_card_ids)


if __name__ == "__main__":
    chunks = chunk_card(
        "card-1001",
        "ThinkPad X1 Carbon Gen 12",
        {"brand": "Lenovo", "sku": "1001", "warranty_years": 3},
    )
    print(f"chunks={len(chunks)} first={chunks[0].text[:80]}...")
