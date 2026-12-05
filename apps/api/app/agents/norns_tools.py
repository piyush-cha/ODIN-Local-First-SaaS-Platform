"""Deterministic date and financial calculation tools for Norns."""

import calendar
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal


def add_months(start_date: date, months: int) -> date:
    """Add calendar months to a date, clamping to the target month's last day."""
    if months < 0:
        raise ValueError("months must be non-negative")
    month_index = start_date.month - 1 + months
    year = start_date.year + month_index // 12
    month = month_index % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(start_date.day, last_day))


def calculate_renewal_window(
    effective_date: date,
    term_months: int,
    notice_days: int,
) -> tuple[date, date]:
    """Return (term_end_date, last_day_to_give_non_renewal_notice)."""
    if notice_days < 0:
        raise ValueError("notice_days must be non-negative")
    term_end = add_months(effective_date, term_months)
    notice_deadline = term_end - timedelta(days=notice_days)
    return term_end, notice_deadline


def calculate_late_fee_worst_case(
    principal_amount: Decimal,
    monthly_interest_rate_pct: Decimal,
    months_overdue: int,
) -> Decimal:
    """Compute simple monthly late-interest worst-case exposure rounded to 2 decimals."""
    if principal_amount < 0 or monthly_interest_rate_pct < 0 or months_overdue < 0:
        raise ValueError("Inputs must be non-negative")
    rate = monthly_interest_rate_pct / Decimal("100")
    interest = principal_amount * rate * Decimal(months_overdue)
    return interest.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
