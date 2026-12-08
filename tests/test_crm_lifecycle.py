from datetime import date

import pytest

from main.crm.lifecycle import FORMULA_LESS, in_band, shift_calendar


def test_shift_calendar_clamps_day_when_target_month_is_shorter() -> None:
    assert shift_calendar(date(2026, 3, 31), months=-1) == date(2026, 2, 28)
    assert shift_calendar(date(2024, 3, 31), months=-1) == date(2024, 2, 29)


def test_band_includes_visit_when_date_is_exact_older_edge() -> None:
    today = date(2026, 6, 15)
    edge = shift_calendar(today, months=-1)

    assert in_band("no return 1 to 3 months", edge, False, today) is True
    assert in_band("returned less than 1 month", edge, False, today) is False


def test_ranged_band_rejects_client_when_visit_is_missing() -> None:
    today = date(2026, 6, 15)
    assert in_band("returned less than 1 month", None, False, today) is False
    assert in_band("more than 5 years", None, False, today) is False


def test_formula_less_label_skips_visit_when_label_has_no_band() -> None:
    assert FORMULA_LESS == ("active clients", "needs attention", "abandoned")
    with pytest.raises(ValueError):
        in_band("active clients", date(2026, 6, 1), False, date(2026, 6, 15))
