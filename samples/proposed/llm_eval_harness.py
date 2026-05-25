"""
Proposed: LLM / RAG eval harness for plugilo golden set — grounding + recall@k.
Production: wire to staging RAG API; store reports in mart_rag_training.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class GoldenCase:
    eval_id: str
    question: str
    partner_id: str
    expected_card_ids: list[str]
    forbidden_card_ids: list[str] = field(default_factory=list)
    expected_facts: list[str] = field(default_factory=list)
    locale: str = "en"
    tier: str = "P0"


@dataclass
class RagResponse:
    answer: str
    cited_card_ids: list[str]
    retrieved_card_ids: list[str]
    latency_ms: float


def recall_at_k(retrieved: list[str], expected: list[str], k: int = 8) -> bool:
    top = set(retrieved[:k])
    return bool(top.intersection(expected))


def grounding_ok(cited: list[str], retrieved: list[str]) -> bool:
    """Cited cards must come from retrieval context only."""
    retrieved_set = set(retrieved)
    return all(c in retrieved_set for c in cited) and len(cited) > 0


def forbidden_ok(cited: list[str], forbidden: list[str]) -> bool:
    return not set(cited).intersection(forbidden)


def facts_present(answer: str, expected_facts: list[str]) -> bool:
    lower = answer.lower()
    return all(f.lower() in lower for f in expected_facts)


@dataclass
class EvalResult:
    eval_id: str
    passed: bool
    recall: bool
    grounding: bool
    forbidden: bool
    facts: bool
    details: dict[str, Any]


class EvalHarness:
    def __init__(
        self,
        rag_fn: Callable[[GoldenCase], RagResponse],
        gates: dict[str, float] | None = None,
    ):
        self.rag_fn = rag_fn
        self.gates = gates or {
            "grounding_rate": 0.95,
            "recall_rate": 0.92,
        }

    def run(self, cases: list[GoldenCase]) -> dict[str, Any]:
        results: list[EvalResult] = []
        for case in cases:
            resp = self.rag_fn(case)
            r_recall = recall_at_k(resp.retrieved_card_ids, case.expected_card_ids)
            r_ground = grounding_ok(resp.cited_card_ids, resp.retrieved_card_ids)
            r_forbid = forbidden_ok(resp.cited_card_ids, case.forbidden_card_ids)
            r_facts = facts_present(resp.answer, case.expected_facts) if case.expected_facts else True
            passed = r_recall and r_ground and r_forbid and r_facts
            results.append(
                EvalResult(
                    eval_id=case.eval_id,
                    passed=passed,
                    recall=r_recall,
                    grounding=r_ground,
                    forbidden=r_forbid,
                    facts=r_facts,
                    details={
                        "cited": resp.cited_card_ids,
                        "retrieved": resp.retrieved_card_ids,
                        "latency_ms": resp.latency_ms,
                    },
                )
            )

        n = len(results) or 1
        summary = {
            "total": len(results),
            "passed": sum(1 for r in results if r.passed),
            "grounding_rate": sum(1 for r in results if r.grounding) / n,
            "recall_rate": sum(1 for r in results if r.recall) / n,
            "ci_pass": (
                sum(1 for r in results if r.grounding) / n >= self.gates["grounding_rate"]
                and sum(1 for r in results if r.recall) / n >= self.gates["recall_rate"]
            ),
            "failures": [r.eval_id for r in results if not r.passed],
        }
        return {"summary": summary, "results": [r.__dict__ for r in results]}


def _mock_rag(case: GoldenCase) -> RagResponse:
    """Stub — replace with HTTP call to staging RAG."""
    cid = case.expected_card_ids[0]
    return RagResponse(
        answer=f"The product is {cid} with 32GB RAM (Gen 12).",
        cited_card_ids=[cid],
        retrieved_card_ids=[cid, "card-other"],
        latency_ms=420.0,
    )


if __name__ == "__main__":
    cases = [
        GoldenCase(
            eval_id="eval-001",
            question="Does ThinkPad X1 have 32GB RAM?",
            partner_id="partner_acme",
            expected_card_ids=["card-1001"],
            expected_facts=["32GB", "Gen 12"],
        ),
    ]
    report = EvalHarness(_mock_rag).run(cases)
    print(json.dumps(report["summary"], indent=2))
