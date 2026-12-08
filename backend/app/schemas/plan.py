"""方案版本相关的 schema。

``PlanCreateRequest`` 在现有规划请求之上补齐 v0.3 的人数、节奏、交通偏好和
餐饮/住宿预算字段。当前规划器只使用其中的日期、天数、预算、兴趣、每日时间窗
和每日条目上限；其余字段先进入请求快照并随版本保存，避免以后加字段时旧版本
无法解释。
"""

from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from app.planners.models import TripStatus
from app.schemas.planner import PlannerPlanRequest, TripPlanResponse


class PlanCreateRequest(PlannerPlanRequest):
    adults: int = Field(default=1, ge=1, description="成人数，至少 1 人")
    children: int = Field(default=0, ge=0, description="儿童数")
    pace: int = Field(default=50, ge=0, le=100, description="0 最轻松，100 最充实")
    transport_preference: Literal[
        "auto", "walk", "transit", "drive", "bicycle"
    ] = "auto"
    meal_budget_per_person_day: float | None = Field(default=None, ge=0)
    hotel_budget_per_room_night: float | None = Field(default=None, ge=0)
    rooms: int | None = Field(default=None, ge=1)
    nights: int | None = Field(default=None, ge=0)
    # 指定某天必须包含的景点（1 基天数 -> poi_id 列表）；空列表在入口被剔除。
    pinned_by_day: dict[int, list[int]] = Field(default_factory=dict)
    excluded_poi_ids: list[int] = Field(default_factory=list)
    # 调整所基于的版本；只用于稳定偏好和追溯，不改变条件来源。
    base_plan_id: int | None = Field(default=None, ge=1)

    @field_validator("pinned_by_day")
    @classmethod
    def _clean_pins(
        cls, value: dict[int, list[int]]
    ) -> dict[int, list[int]]:
        cleaned: dict[int, list[int]] = {}
        for day, poi_ids in value.items():
            if day < 1:
                raise ValueError("pinned day must be >= 1")
            unique = list(dict.fromkeys(poi_ids))
            if any(poi_id < 1 for poi_id in unique):
                raise ValueError("pinned poi ids must be >= 1")
            if unique:
                cleaned[day] = unique
        return cleaned

    @field_validator("excluded_poi_ids")
    @classmethod
    def _clean_excluded(cls, value: list[int]) -> list[int]:
        unique = list(dict.fromkeys(value))
        if any(poi_id < 1 for poi_id in unique):
            raise ValueError("excluded poi ids must be >= 1")
        return unique

    @model_validator(mode="after")
    def _validate_pins(self) -> "PlanCreateRequest":
        all_pinned: list[int] = []
        for day, poi_ids in self.pinned_by_day.items():
            if day > self.days:
                raise ValueError("pinned day is outside the trip")
            if len(poi_ids) > self.max_daily_items:
                raise ValueError(
                    "pinned pois per day exceed max_daily_items"
                )
            all_pinned.extend(poi_ids)
        if len(all_pinned) != len(set(all_pinned)):
            raise ValueError("a poi cannot be pinned to more than one day")
        if set(all_pinned) & set(self.excluded_poi_ids):
            raise ValueError("a poi cannot be pinned and excluded")
        return self

    @model_validator(mode="after")
    def _validate_nights(self) -> "PlanCreateRequest":
        if self.nights is not None and self.nights > self.days:
            raise ValueError("nights must not exceed days")
        return self

    @property
    def party_size(self) -> int:
        return self.adults + self.children

    @property
    def resolved_rooms(self) -> int:
        """默认每 2 人一间，至少 1 间。"""
        if self.rooms is not None:
            return self.rooms
        return max(1, (self.party_size + 1) // 2)

    @property
    def resolved_nights(self) -> int:
        """默认晚数 = 天数 - 1；1 天行程为 0 晚。"""
        if self.nights is not None:
            return self.nights
        return max(0, self.days - 1)


class PlanVersionSummary(BaseModel):
    plan_id: int
    version_no: int
    status: TripStatus
    start_date: date
    days: int
    adults: int
    children: int
    budget_total: float
    total_estimated_cost: float
    budget_difference: float
    over_budget: bool
    weather_known: bool
    generated_at: datetime


class PlanDetail(TripPlanResponse):
    plan_id: int
    trip_id: int
    version_no: int
    days_count: int
    generated_at: datetime
    request_snapshot: dict = Field(default_factory=dict)
    data_snapshot: dict = Field(default_factory=dict)


class PlanVersionList(BaseModel):
    items: list[PlanVersionSummary]
    total: int


class MealSuggestion(BaseModel):
    name: str
    address: str | None = None
    distance_m: int | None = None
    cost_amount: float | None = None
    rating: float | None = None
    travel_minutes: int | None = None
    area_id: str | None = None
    area_name: str | None = None
    quality_tag: str | None = None


class MealSuggestionList(BaseModel):
    items: list[MealSuggestion]
    total: int


class MealAreaSuggestion(BaseModel):
    id: str
    name: str
    popularity: float
    travel_minutes: int
    note: str | None = None
    area_type: str = "food_street"
    weather_friendly: bool = False


class MealAreaList(BaseModel):
    items: list[MealAreaSuggestion]
    meal_budget_minutes: int
    travel_budget_minutes: int
    min_eat_minutes: int
    total: int


class StaySuggestion(BaseModel):
    name: str
    address: str | None = None
    business_area: str | None = None
    stay_type: str | None = None
    distance_m: int | None = None
    avg_attraction_distance_m: int | None = None
    avg_commute_minutes: int | None = None
    max_commute_minutes: int | None = None
    day_commutes: list[int] = Field(default_factory=list)
    tier: str | None = None
    cost_amount: float | None = None
    over_budget: bool = False
    price_status: str | None = None
    price_source: str | None = None
    price_checked_at: str | None = None
    price_note: str | None = None
    rating: float | None = None


class StaySuggestionList(BaseModel):
    items: list[StaySuggestion]
    total: int


class MealSelection(BaseModel):
    day_index: int = Field(ge=1)
    meal_type: Literal["lunch", "dinner"]
    name: str
    address: str | None = None
    area_id: str | None = None
    travel_minutes: int | None = None
    cost_amount: float | None = None


class StaySelection(BaseModel):
    name: str
    address: str | None = None
    business_area: str | None = None
    tier: str | None = None
    cost_amount: float | None = None
    price_status: str | None = None
    price_source: str | None = None
    price_checked_at: str | None = None
    price_note: str | None = None
    rating: float | None = None


class PlanSelections(BaseModel):
    """与 PlanVersion 绑定的用户选择，不修改只读的 plan_json。"""

    meals: list[MealSelection] = Field(default_factory=list)
    stay: StaySelection | None = None


class PoiOption(BaseModel):
    """按天可调整的景点；status=closed 表示确定性冲突。"""

    poi_id: int
    name: str
    category: str
    visit_minutes: int
    ticket_price: float | None = None
    ticket_status: str = "unknown"
    current_day: int | None = None
    pinned_day: int | None = None
    excluded: bool = False
    selectable: bool = True
    status: str = "available"
    reason_code: str | None = None
    reason: str | None = None


class PoiOptionList(BaseModel):
    day_index: int
    date: date
    daily_start: time
    daily_end: time
    max_daily_items: int
    items: list[PoiOption]
