"""Automated verification of ODIN evaluation benchmarks."""

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[3] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from evaluate import run_evaluation  # noqa: E402


def test_evaluation_benchmarks_meet_thresholds() -> None:
    """Evaluation script must achieve 100% recall@3, 0% unsupported claims, and 100% Norns accuracy."""
    metrics = run_evaluation()

    assert metrics["chunk_count"] >= 5
    assert metrics["retrieval_recall_at_3"] == 1.0
    assert metrics["unsupported_claim_rate"] == 0.0
    assert metrics["norns_accuracy"] == 1.0
