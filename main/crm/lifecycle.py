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


def _between(visit: date, older: date, newer: date) -> bool:
    return visit <= older and visit > newer


def in_band(label: str, visit: date | None, is_archived: bool, today: date) -> bool:
    if label in FORMULA_LESS:
        raise ValueError("formula-less label does not take a visit date")
    if label == "archived":
        return is_archived
    if is_archived or visit is None:
        return False
    if label == "returned less than 1 month":
        return visit > shift_calendar(today, months=-1)
    if label == "no return 1 to 3 months":
        return _between(
            visit, shift_calendar(today, months=-1), shift_calendar(today, months=-3)
        )
    if label == "3 to 6 months":
        return _between(
            visit, shift_calendar(today, months=-3), shift_calendar(today, months=-6)
        )
    if label == "6 months to 1 year":
        return _between(
            visit, shift_calendar(today, months=-6), shift_calendar(today, years=-1)
        )
    if label == "1 to 2 years":
        return _between(
            visit, shift_calendar(today, years=-1), shift_calendar(today, years=-2)
        )
    if label == "2 to 3 years":
        return _between(
            visit, shift_calendar(today, years=-2), shift_calendar(today, years=-3)
        )
    if label == "3 to 5 years":
        return _between(
            visit, shift_calendar(today, years=-3), shift_calendar(today, years=-5)
        )
    if label == "more than 5 years":
        return visit <= shift_calendar(today, years=-5)
    raise ValueError("unknown lifecycle label")
