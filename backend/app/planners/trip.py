"""多日行程规划。

在单日排程之上补齐三件当前规划还缺的事：

  1. 按日期连续生成 N 天，而不是只排一天。
  2. 同一个景点不跨日重复安排；已在前面日期用掉的候选不再进入后续日期。
  3. 把逐日费用累加成整趟费用，并给出预算差额与超额标记。

预算仍是**软约束**：超预算不会删除任何一天或任何一个景点，
只会在整趟结果上体现为 ``over_budget`` 和负的 ``budget_difference``。
"""

from collections.abc import Iterable
from dataclasses import replace
from datetime import date, timedelta

from app.planners.generator import day_fit_reason, generate_day_plan
from app.planners.models import (
    DayPlan,
    PIN_REASON_TEXT,
    PinConflict,
    PlanningCandidate,
    PlanningPreferences,
    PlanningWeather,
    TripPlan,
)
from app.planners.routing import RouteProvider

# 单次请求允许的最大旅行天数，避免一次请求排出不合理的超长行程。
MAX_TRIP_DAYS = 30


def _pin_conflict(
    day_index: int,
    poi_id: int,
    candidate: PlanningCandidate | None,
    travel_date: date,
    preferences: PlanningPreferences,
) -> PinConflict:
    if candidate is None:
        code = "not_in_city"
    else:
        code = day_fit_reason(candidate, travel_date, preferences) or "no_room"
    return PinConflict(
        day_index=day_index,
        poi_id=poi_id,
        poi_name=candidate.name if candidate is not None else f"POI {poi_id}",
        reason_code=code,
        reason=PIN_REASON_TEXT.get(code, code),
    )


def plan_trip(
    start_date: date,
    days: int,
    candidates: list[PlanningCandidate],
    preferences: PlanningPreferences,
    weather_suitable: bool | None = None,
    *,
    weather_by_date: dict[date, PlanningWeather] | None = None,
    route_provider: RouteProvider | None = None,
    city: str | None = None,
    transport_preference: str = "auto",
    pinned_by_day: dict[int, list[int]] | None = None,
    excluded_poi_ids: Iterable[int] | None = None,
    previous_day_by_poi: dict[int, int] | None = None,
    stability_bonus: float = 0.04,
) -> TripPlan:
    """生成连续 ``days`` 天的行程。

    每天都会在「尚未安排」的候选集合中重新排序，因此同一景点不会在两天
    都被推荐。若候选不足，后面的日期就是空行程，整趟状态相应标记为
    ``partial`` 或 ``empty``，而不是抛异常。

    每日候选评分使用「平均每日预算」作为参考（``total / days``），
    仅用于排序；整趟是否超预算只看累计费用，不要求每天花费相同。
    ``weather_suitable`` 为 None 表示天气未知，交给单日排程按中性处理。
    ``weather_by_date`` 与 ``route_provider`` 是 v0.3 接入点；缺省时保持旧行为。
    """
    if days < 1:
        raise ValueError("days must be at least 1")
    if days > MAX_TRIP_DAYS:
        raise ValueError(f"days must not exceed {MAX_TRIP_DAYS}")

    daily_reference_budget = (
        preferences.budget_total / days if preferences.budget_total > 0 else 0.0
    )
    day_preferences = replace(preferences, budget_total=daily_reference_budget)

    # 只保留有效天数内的非空指定；后续所有天数都基于这份规范化结果。
    pins = {
        day: list(dict.fromkeys(poi_ids))
        for day, poi_ids in (pinned_by_day or {}).items()
        if 1 <= day <= days and poi_ids
    }
    excluded = set(excluded_poi_ids or ())
    candidates_by_id = {candidate.poi_id: candidate for candidate in candidates}
    active_candidates = [
        candidate for candidate in candidates if candidate.poi_id not in excluded
    ]
    previous = previous_day_by_poi or {}
    conflicts: list[PinConflict] = []

    scheduled: set[int] = set()
    day_plans: list[DayPlan] = []

    for offset in range(days):
        travel_date = start_date + timedelta(days=offset)
        day_index = offset + 1
        pinned_today = pins.get(day_index, [])
        # 后面日期指定的景点先预留，不能被更早的日期按评分抢走。
        future_pins = {
            poi_id
            for future_day, poi_ids in pins.items()
            if future_day > day_index
            for poi_id in poi_ids
        }
        remaining = [
            candidate
            for candidate in active_candidates
            if candidate.poi_id not in scheduled
            and candidate.poi_id not in future_pins
        ]
        preferred_today = {
            poi_id
            for poi_id, pinned_day in previous.items()
            if pinned_day == day_index
        }
        day_plan = generate_day_plan(
            travel_date,
            remaining,
            day_preferences,
            weather_suitable,
            weather=(weather_by_date or {}).get(travel_date),
            route_provider=route_provider,
            city=city,
            transport_preference=transport_preference,
            pinned_poi_ids=set(pinned_today),
            preferred_poi_ids=preferred_today,
            stability_bonus=stability_bonus if previous else 0.0,
        )
        placed = {item.poi_id for item in day_plan.items}
        for poi_id in pinned_today:
            if poi_id in placed:
                continue
            conflicts.append(
                _pin_conflict(
                    day_index,
                    poi_id,
                    candidates_by_id.get(poi_id),
                    travel_date,
                    day_preferences,
                )
            )
        scheduled.update(placed)
        day_plans.append(day_plan)

    total_cost = sum(day_plan.estimated_cost for day_plan in day_plans)
    filled_days = sum(1 for day_plan in day_plans if day_plan.items)
    if filled_days == 0:
        status = "empty"
    elif filled_days < days:
        status = "partial"
    else:
        status = "ok"

    if weather_by_date is None:
        weather_known = weather_suitable is not None
    else:
        weather_known = all(
            (start_date + timedelta(days=offset)) in weather_by_date
            for offset in range(days)
        )

    return TripPlan(
        start_date=start_date,
        days=day_plans,
        total_estimated_cost=total_cost,
        budget_total=preferences.budget_total,
        status=status,
        weather_known=weather_known,
        pin_conflicts=tuple(
            sorted(conflicts, key=lambda item: (item.day_index, item.poi_id))
        ),
    )
