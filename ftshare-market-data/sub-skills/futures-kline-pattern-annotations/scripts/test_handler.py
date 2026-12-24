from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("futures_kline_pattern_annotations_handler", HANDLER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class Response:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self):
        return json.dumps(self.payload).encode()


def run_main(module, monkeypatch, argv, payload):
    requests = []

    def opened(request, timeout=30):
        requests.append(request)
        return Response(payload)

    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", opened)
    module.main()
    return requests


def test_v3_route_parameters_and_paginated_passthrough(monkeypatch, capsys):
    module = load_handler()
    response = {
        "code": 200,
        "message": "success",
        "data": {
            "pageNum": 1,
            "pageSize": 5,
            "total": 1,
            "pages": 1,
            "records": [{
                "date": "2026-12-18",
                "futures_code": "A2705.DCE",
                "futures_name": "黄大豆1号",
                "role": "member",
                "start_time": "2026-12-15 11:00",
                "end_time": "2026-12-16 21:00",
                "pattern": "上升三角形",
                "direction": "neutral",
                "status": "confirmed",
                "confidence": 0.68,
                "key_points": [{"label": "左底", "time": "2026-12-15 11:00", "price": 5128.0}],
                "image_hash": "9cd06357ff28d643a1f6c328c656f23ea641d5cb5c44bdf22cd12dbfd8311fe5",
            }],
        },
    }
    requests = run_main(
        module, monkeypatch,
        [
            "--date", "20261218",
            "--futures-code", "A2705.DCE",
            "--pattern", "上升三角形",
            "--version", "v1_0",
            "--page", "1",
            "--page-size", "5",
        ],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v3/market/data/futures/kline-pattern-annotations")
    assert parse_qs(url.query) == {
        "page": ["1"],
        "page_size": ["5"],
        "date": ["20261218"],
        "futures_code": ["A2705.DCE"],
        "pattern": ["上升三角形"],
        "version": ["v1_0"],
    }
    assert json.loads(capsys.readouterr().out) == response


def test_defaults_and_optional_parameters_are_omitted(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        [],
        {"code": 200, "message": "success", "data": {"pageNum": 1, "pageSize": 50, "total": 0, "pages": 0, "records": []}},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "page": ["1"],
        "page_size": ["50"],
    }


@pytest.mark.parametrize(
    "argv",
    [
        ["--page", "0"],
        ["--page-size", "0"],
        ["--page-size", "4001"],
    ],
)
def test_invalid_arguments_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
