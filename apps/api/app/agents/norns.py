"""Norns: Deterministic Timeline & Obligation Intelligence agent."""

from app.agents.norns_tools import calculate_renewal_window
from app.schemas.agents import (
    NornsTimelineOutput,
    ThorExtractionOutput,
    TimelineItemOutput,
)


def run_norns(thor_output: ThorExtractionOutput) -> NornsTimelineOutput:
    """Compute contract milestones and notice deadlines using deterministic date math."""
    items: list[TimelineItemOutput] = []

    if thor_output.effective_date is not None:
        items.append(
            TimelineItemOutput(
                item_type="effective_date",
                title="Contract Effective Date",
                event_date=thor_output.effective_date,
                notice_deadline=None,
                worst_case_impact=None,
                calculation_basis="Extracted effective_date from contract text.",
            )
        )

    if (
        thor_output.effective_date is not None
        and thor_output.initial_term_months is not None
        and thor_output.initial_term_months > 0
    ):
        notice_days = thor_output.renewal_notice_days or 0
        term_end, notice_deadline = calculate_renewal_window(
            effective_date=thor_output.effective_date,
            term_months=thor_output.initial_term_months,
            notice_days=notice_days,
        )
        items.append(
            TimelineItemOutput(
                item_type="renewal_window",
                title="Initial Term End & Non-Renewal Notice Cutoff",
                event_date=term_end,
                notice_deadline=notice_deadline if notice_days > 0 else None,
                worst_case_impact=(
                    f"Missing the {notice_days}-day notice cutoff ({notice_deadline.isoformat()}) "
                    f"triggers automatic renewal for another {thor_output.initial_term_months} months."
                    if notice_days > 0
                    else "Term expires on event_date."
                ),
                calculation_basis=(
                    f"add_months({thor_output.effective_date.isoformat()}, "
                    f"{thor_output.initial_term_months}) - {notice_days} days"
                ),
            )
        )

    for ob in thor_output.obligations:
        if ob.due_date is not None:
            items.append(
                TimelineItemOutput(
                    item_type="obligation_due",
                    title=f"Obligation ({ob.obligated_party}): {ob.description[:80]}",
                    event_date=ob.due_date,
                    notice_deadline=None,
                    worst_case_impact=ob.penalty_summary,
                    calculation_basis="Explicit obligation due_date extracted by Thor.",
                )
            )

    return NornsTimelineOutput(timeline_items=items)
