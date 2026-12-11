import calendar
from datetime import date

FORMULA_LESS = ("active clients", "needs attention", "abandoned")

LABELS = (
    "active clients",
    "returned less than 1 month",
    "no return 1 to 3 months",
    "3 to 6 months",
    "6 months to 1 year",
    "needs attention",
    "1 to 2 years",
    "2 to 3 years",
    "abandoned",
    "3 to 5 years",
    "more than 5 years",
    "archived",
)


def shift_calendar(day: date, months: int = 0, years: int = 0) -> date:
    month_index = day.month - 1 + months
    year = day.year + years + month_index // 12
    month = month_index % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(day.day, last_day))


def ranged_band(label: str, today: date) -> tuple[date | None, date | None]:
    """Inclusive older edge and exclusive newer edge. None leaves that side open."""
    if label in FORMULA_LESS:
        raise ValueError("formula-less label does not take a visit date")
    bands = {
        "returned less than 1 month": (None, shift_calendar(today, months=-1)),
        "no return 1 to 3 months": (
            shift_calendar(today, months=-1),
            shift_calendar(today, months=-3),
        ),
        "3 to 6 months": (
            shift_calendar(today, months=-3),
            shift_calendar(today, months=-6),
        ),
        "6 months to 1 year": (
            shift_calendar(today, months=-6),
            shift_calendar(today, years=-1),
        ),
        "1 to 2 years": (
            shift_calendar(today, years=-1),
            shift_calendar(today, years=-2),
        ),
        "2 to 3 years": (
            shift_calendar(today, years=-2),
            shift_calendar(today, years=-3),
        ),
        "3 to 5 years": (
            shift_calendar(today, years=-3),
            shift_calendar(today, years=-5),
        ),
        "more than 5 years": (shift_calendar(today, years=-5), None),
    }
    try:
        return bands[label]
    except KeyError as exc:
        raise ValueError("unknown lifecycle label") from exc


def in_band(label: str, visit: date | None, is_archived: bool, today: date) -> bool:
    if label in FORMULA_LESS:
        raise ValueError("formula-less label does not take a visit date")
    if label == "archived":
        return is_archived
    if is_archived or visit is None:
        return False
    older, newer = ranged_band(label, today)
    if older is not None and visit > older:
        return False
    if newer is not None and visit <= newer:
        return False
    return True
