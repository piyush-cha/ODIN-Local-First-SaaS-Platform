"""Tests for Norns deterministic calculation tools and agent Pydantic schemas."""

from datetime import date
from decimal import Decimal

import pytest

from app.agents.base import extract_json_object
from app.agents.norns_tools import (
    add_months,
    calculate_late_fee_worst_case,
    calculate_renewal_window,
)
from app.schemas.agents import EvidenceRef, RiskFindingOutput, TyrDecisionOutput


def test_add_months_clamps_end_of_month() -> None:
    """Adding 1 month to Jan 31 should clamp safely to Feb 28/29."""
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)


def test_calculate_renewal_window() -> None:
    """12-month term from 2026-01-15 with 60-day notice ends 2027-01-15, cutoff 2026-11-16."""
    term_end, notice_deadline = calculate_renewal_window(
        effective_date=date(2026, 1, 15),
        term_months=12,
        notice_days=60,
    )
    assert term_end == date(2027, 1, 15)
    assert notice_deadline == date(2026, 11, 16)


def test_calculate_late_fee_worst_case() -> None:
    """$10,000 overdue 3 months at 1.5%/month equals $450.00."""
    fee = calculate_late_fee_worst_case(
        principal_amount=Decimal("10000.00"),
        monthly_interest_rate_pct=Decimal("1.5"),
        months_overdue=3,
    )
    assert fee == Decimal("450.00")


def test_extract_json_object_handles_markdown_fences() -> None:
    """Fenced JSON blocks from local LLMs should parse cleanly."""
    parsed = extract_json_object('```json\n{"status": "ok", "count": 2}\n```')
    assert parsed == {"status": "ok", "count": 2}


def test_tyr_decision_schema_validation() -> None:
    """TyrDecisionOutput enforces valid risk severities and bounded scores."""
    decision = TyrDecisionOutput(
        overall_risk_level="High",
        overall_score=78.5,
        requires_human_approval=True,
        approval_title="Review 60-day auto-renewal & 3-month liability cap",
        approval_rationale="Cap is below 12-month contract value.",
        arbitrated_findings=[
            RiskFindingOutput(
                severity="High",
                score=78.5,
                category="liability",
                title="Low liability cap",
                description="Liability capped at 3 months of fees.",
                recommendation="Negotiate 12-month cap.",
                confidence=0.9,
                evidence_refs=[
                    EvidenceRef(
                        chunk_id="chunk-1",
                        clause_reference="5.1",
                        page_number=1,
                        quote="shall not exceed the fees paid by Client in the three (3) months",
                    )
                ],
            )
        ],
    )
    assert decision.overall_risk_level == "High"

    with pytest.raises(ValueError):
        TyrDecisionOutput(overall_risk_level="Extreme", overall_score=10.0)  # type: ignore[arg-type]
