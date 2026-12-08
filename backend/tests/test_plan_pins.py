from datetime import date, time

from app.planners.models import OpeningWindow, PlanningCandidate, PlanningPreferences
from app.planners.opening_filter import weekday_key
from app.planners.trip import plan_trip


def _candidate(
    poi_id: int,
    name: str,
    *,
    visit_minutes: int = 60,
    windows: tuple[OpeningWindow, ...] = (),
) -> PlanningCandidate:
    return PlanningCandidate(
        poi_id=poi_id,
        name=name,
        category="historical",
        interest_tags={"history": 1.0},
        estimated_cost=0,
        visit_minutes=visit_minutes,
        confidence=0.9,
        opening_windows=windows,
    )


def _prefs(**overrides) -> PlanningPreferences:
    base = {
        "interests": {"history": 80},
        "budget_total": 0,
        "daily_start": time(9, 0),
        "daily_end": time(18, 0),
        "max_daily_items": 1,
        "avoid_tight_schedule": False,
        "max_walk_km": None,
    }
    base.update(overrides)
    return PlanningPreferences(**base)


def test_pinned_item_goes_to_requested_day() -> None:
    trip = plan_trip(
        date(2026, 12, 7),
        2,
        [_candidate(1, "A"), _candidate(2, "B")],
        _prefs(),
        pinned_by_day={2: [2]},
    )

    assert [item.poi_id for item in trip.days[0].items] == [1]
    assert [item.poi_id for item in trip.days[1].items] == [2]
    assert trip.pin_conflicts == ()


def test_future_pin_is_reserved_from_earlier_days() -> None:
    # A 的输入顺序在前；若不做预留，第 1 天会先排 A，把用户指定给第 2 天的 A 抢走。
    trip = plan_trip(
        date(2026, 12, 7),
        2,
        [_candidate(1, "A"), _candidate(2, "B")],
        _prefs(),
        pinned_by_day={2: [1]},
    )

    assert [item.poi_id for item in trip.days[0].items] == [2]
    assert [item.poi_id for item in trip.days[1].items] == [1]


def test_excluded_item_is_never_scheduled() -> None:
    trip = plan_trip(
        date(2026, 12, 7),
        1,
        [_candidate(1, "A"), _candidate(2, "B")],
        _prefs(),
        excluded_poi_ids=[1],
    )

    assert [item.poi_id for item in trip.days[0].items] == [2]


def test_all_candidates_excluded_yields_empty_plan() -> None:
    trip = plan_trip(
        date(2026, 12, 7),
        1,
        [_candidate(1, "A"), _candidate(2, "B")],
        _prefs(),
        excluded_poi_ids=[1, 2],
    )

    assert trip.status == "empty"
    assert trip.days[0].items == []


def test_closed_pin_reports_conflict() -> None:
    day = date(2026, 12, 7)
    closed = _candidate(
        1,
        "周一闭馆",
        windows=(
            OpeningWindow(day_of_week=weekday_key(day), is_closed=True),
        ),
    )
    trip = plan_trip(
        day,
        1,
        [closed, _candidate(2, "B")],
        _prefs(),
        pinned_by_day={1: [1]},
    )

    assert [item.poi_id for item in trip.days[0].items] == [2]
    assert len(trip.pin_conflicts) == 1
    conflict = trip.pin_conflicts[0]
    assert conflict.poi_id == 1
    assert conflict.reason_code == "closed_on_date"


def test_pin_not_in_city_reports_conflict() -> None:
    trip = plan_trip(
        date(2026, 12, 7),
        1,
        [_candidate(1, "A")],
        _prefs(),
        pinned_by_day={1: [99]},
    )

    assert trip.pin_conflicts[0].reason_code == "not_in_city"


def test_pin_too_long_for_window_reports_conflict() -> None:
    trip = plan_trip(
        date(2026, 12, 7),
        1,
        [_candidate(1, "耗时过长", visit_minutes=600)],
        _prefs(),
        pinned_by_day={1: [1]},
    )

    assert trip.pin_conflicts[0].reason_code == "too_long_for_window"


def test_multiple_pins_on_same_day_are_all_placed() -> None:
    trip = plan_trip(
        date(2026, 12, 7),
        1,
        [_candidate(1, "A"), _candidate(2, "B"), _candidate(3, "C")],
        _prefs(max_daily_items=2),
        pinned_by_day={1: [1, 2]},
    )

    placed = [item.poi_id for item in trip.days[0].items]
    assert placed == [1, 2]
    assert trip.pin_conflicts == ()


def test_no_pins_keeps_original_candidate_order() -> None:
    # 三个候选评分完全相同；没有指定/偏好时应保持输入顺序。
    trip = plan_trip(
        date(2026, 12, 7),
        1,
        [_candidate(1, "A"), _candidate(2, "B"), _candidate(3, "C")],
        _prefs(max_daily_items=2),
    )

    assert [item.poi_id for item in trip.days[0].items] == [1, 2]


def test_stability_prefers_previous_day() -> None:
    # 第 1 天原本是 B；评分相同时稳定偏好应让 B 留在第 1 天。
    trip = plan_trip(
        date(2026, 12, 7),
        2,
        [_candidate(1, "A"), _candidate(2, "B")],
        _prefs(),
        previous_day_by_poi={1: 2, 2: 1},
    )

    assert [item.poi_id for item in trip.days[0].items] == [2]
    assert [item.poi_id for item in trip.days[1].items] == [1]
