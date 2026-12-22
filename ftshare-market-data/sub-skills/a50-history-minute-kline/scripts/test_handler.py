from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("a50_history_minute_kline_handler", HANDLER)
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


def test_v2_route_parameters_and_array_passthrough(monkeypatch, capsys):
    module = load_handler()
    bars = [
        {
            "futures_code": "CN2612",
            "product_code": "CN",
            "market_id": 8232,
            "trade_date": 20261215,
            "minute": "2026-12-15 09:01",
            "ts_ms": 1797296460000,
            "ts_open_ms": 1797296400000,
            "open": "12596",
            "high": "12604",
            "low": "12588",
            "close": "12591",
            "turnover": "16413164",
            "volume": 1303,
        }
    ]
    response = {"code": 200, "message": "success", "data": bars}
    requests = run_main(
        module, monkeypatch,
        [
            "--futures-code", "CN2612",
            "--market-id", "8232",
            "--since-ts-millis", "1797296400000",
            "--until-ts-millis", "1797296700000",
            "--limit", "5",
            "--interval-value", "1",
        ],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v2/market/data/a50-history-minute-kline")
    assert parse_qs(url.query) == {
        "futures_code": ["CN2612"],
        "market_id": ["8232"],
        "since_ts_millis": ["1797296400000"],
        "until_ts_millis": ["1797296700000"],
        "limit": ["5"],
        "interval_value": ["1"],
    }
    assert json.loads(capsys.readouterr().out) == response


def test_optional_parameters_are_omitted(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        ["--futures-code", "CN2612", "--since-ts-millis", "1797296400000", "--until-ts-millis", "1797296700000"],
        {"code": 200, "message": "success", "data": []},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "futures_code": ["CN2612"],
        "since_ts_millis": ["1797296400000"],
        "until_ts_millis": ["1797296700000"],
    }


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--futures-code", "CN2612", "--since-ts-millis", "1797296400000"],
        ["--futures-code", "CN2612", "--since-ts-millis", "1797296700001", "--until-ts-millis", "1797296700000"],
        ["--futures-code", "CN2612", "--since-ts-millis", "1797296400000", "--until-ts-millis", "1797296700000", "--limit", "1001"],
        ["--futures-code", "CN2612", "--since-ts-millis", "1797296400000", "--until-ts-millis", "1797296700000", "--interval-value", "5"],
    ],
)
def test_invalid_arguments_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
