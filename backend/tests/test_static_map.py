"""静态地图参数、编号标注与失败降级的单元测试。"""

import io

import httpx
import pytest
from PIL import Image

from app.core.config import settings
from app.services.static_map import (
    MAP_HEIGHT,
    MAP_PADDING,
    MAP_WIDTH,
    StaticMapError,
    build_static_map_params,
    draw_numbered_markers,
    fetch_static_map,
)


def test_build_params_centers_and_fits_points() -> None:
    params = build_static_map_params(
        [(116.40, 39.90), (116.41, 39.91)], key="test-key"
    )
    values = dict(params)

    assert values["key"] == "test-key"
    assert values["size"] == "750*420"
    assert values["location"] == "116.405000,39.905000"
    assert 10 <= int(values["zoom"]) <= 16
    assert all(name != "markers" for name, _ in params)


def test_fetch_rejects_non_png_response(monkeypatch) -> None:
    monkeypatch.setattr(settings, "amap_mode", "live")
    monkeypatch.setattr(settings, "amap_api_key", "test-key")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"status": "0", "info": "INVALID"})

    with pytest.raises(StaticMapError):
        fetch_static_map(
            [(116.40, 39.90)],
            client=httpx.Client(transport=httpx.MockTransport(handler)),
        )


def _png() -> bytes:
    output = io.BytesIO()
    Image.new("RGB", (750, 420), "white").save(output, format="PNG")
    return output.getvalue()


def test_fetch_draws_numbered_markers(monkeypatch) -> None:
    monkeypatch.setattr(settings, "amap_mode", "live")
    monkeypatch.setattr(settings, "amap_api_key", "test-key")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=_png(), headers={"content-type": "image/png"})

    result = fetch_static_map(
        [(116.40, 39.90), (116.41, 39.91)],
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    assert result.startswith(b"\x89PNG")
    image = Image.open(io.BytesIO(result))
    assert image.size == (750, 420)


def test_far_points_zoom_out_until_markers_fit() -> None:
    points = [(116.010579, 40.354892), (116.404589, 39.880510)]
    params = build_static_map_params(points, key="test-key")
    values = dict(params)
    zoom = int(values["zoom"])

    assert zoom <= 9

    center_lon, center_lat = (float(value) for value in values["location"].split(","))
    result = draw_numbered_markers(
        _png(),
        points,
        center=(center_lon, center_lat),
        zoom=zoom,
    )
    image = Image.open(io.BytesIO(result)).convert("RGB")
    # 用 getdata() 批量读取像素；逐点 getpixel 在部分 Pillow/Windows 组合下
    # 会在 30 万次调用后偶发访问冲突，且速度明显更慢。
    marker_pixels = [
        (index % image.width, index // image.width)
        for index, pixel in enumerate(image.getdata())
        if pixel == (232, 163, 61)
    ]

    assert marker_pixels
    assert min(x for x, _ in marker_pixels) >= MAP_PADDING
    assert max(x for x, _ in marker_pixels) <= MAP_WIDTH - MAP_PADDING
    assert min(y for _, y in marker_pixels) >= MAP_PADDING
    assert max(y for _, y in marker_pixels) <= MAP_HEIGHT - MAP_PADDING


def test_project_uses_amap_512_tile_scale() -> None:
    # 高德静态图 zoom 按 512px 世界瓦片；0.002° 经度差在 zoom=16 约 186px。
    from app.services.static_map import _project

    x1, _ = _project(
        116.386315,
        39.937222,
        center_lon=116.386315,
        center_lat=39.937222,
        zoom=16,
        width=750,
        height=420,
    )
    x2, _ = _project(
        116.388315,
        39.937222,
        center_lon=116.386315,
        center_lat=39.937222,
        zoom=16,
        width=750,
        height=420,
    )

    assert 185 <= x2 - x1 <= 188


def test_mock_mode_returns_local_map_without_http(monkeypatch) -> None:
    monkeypatch.setattr(settings, "amap_mode", "mock")

    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("mock 模式不应请求高德")

    result = fetch_static_map(
        [(116.40, 39.90), (116.41, 39.91)],
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    assert result.startswith(b"\x89PNG")
    assert Image.open(io.BytesIO(result)).size == (750, 420)
