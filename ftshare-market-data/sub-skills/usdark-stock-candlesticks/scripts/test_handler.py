from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("usdark_stock_candlesticks_handler", HANDLER)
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


def test_v1_route_parameters_and_array_passthrough(monkeypatch, capsys):
    module = load_handler()
    candles = [{
        "symbol": "AAPL", "open": "346.96", "high": "349.33", "low": "345.2",
        "close": "346", "ts_millis": 1796572799999, "ts_millis_open": 1796486400000,
        "turnover": "10318914.4086", "volume": 29734.43,
    }]
    response = {"code": 200, "message": "success", "data": candles}
    requests = run_main(
        module, monkeypatch,
        ["--symbol", "AAPL", "--interval-unit", "DAY", "--since-ts-millis", "1796486400000",
         "--until-ts-millis", "1796572800000", "--adjust-kind", "NONE", "--limit", "5"],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v1/market/data/usdark/stock-candlesticks")
    assert parse_qs(url.query) == {
        "symbol": ["AAPL"], "interval_unit": ["day"], "since_ts_millis": ["1796486400000"],
        "until_ts_millis": ["1796572800000"], "adjust_kind": ["none"], "limit": ["5"],
    }
    assert json.loads(capsys.readouterr().out) == response


@pytest.mark.parametrize(
    "argv",
    [
        ["--interval-unit", "day", "--until-ts-millis", "1796572800000", "--limit", "5"],
        ["--symbol", "AAPL", "--until-ts-millis", "1796572800000", "--limit", "5"],
        ["--symbol", "AAPL", "--interval-unit", "day", "--limit", "5"],
    ],
)
def test_required_parameters(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2


def test_since_or_limit_is_required(monkeypatch):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", [
        "handler.py", "--symbol", "AAPL", "--interval-unit", "day", "--until-ts-millis", "1796572800000",
    ])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2


@pytest.mark.parametrize("limit", ["0", "1001"])
def test_limit_range_is_validated(monkeypatch, limit):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", [
        "handler.py", "--symbol", "AAPL", "--interval-unit", "day",
        "--until-ts-millis", "1796572800000", "--limit", limit,
    ])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
