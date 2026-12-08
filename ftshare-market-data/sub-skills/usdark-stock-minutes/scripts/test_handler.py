from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("usdark_stock_minutes_handler", HANDLER)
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


def test_v2_route_parameters_and_grouped_array_passthrough(monkeypatch, capsys):
    module = load_handler()
    groups = [{
        "symbol": "AAPL", "name_cn": "苹果", "total": 1,
        "items": [{
            "open": "346", "high": "346", "low": "346", "close": "346",
            "ts_millis": 1796543579999, "ts_millis_open": 1796543520000,
            "turnover": "20.76", "volume": 0.06,
        }],
    }]
    response = {"code": 200, "message": "success", "data": groups}
    requests = run_main(
        module, monkeypatch,
        ["--symbol", "AAPL", "--since-ts-millis", "1796486400000", "--until-ts-millis", "1796572800000",
         "--interval-value", "5", "--adjust-kind", "NONE", "--limit", "5"],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v2/market/data/usdark/stock_minutes")
    assert parse_qs(url.query) == {
        "symbol": ["AAPL"], "since_ts_millis": ["1796486400000"], "until_ts_millis": ["1796572800000"],
        "interval_value": ["5"], "adjust_kind": ["none"], "limit": ["5"],
    }
    assert json.loads(capsys.readouterr().out) == response


def test_default_interval_is_one_and_optional_parameters_are_omitted(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        ["--symbol", "AAPL", "--since-ts-millis", "1796486400000", "--until-ts-millis", "1796572800000"],
        {"code": 200, "message": "success", "data": []},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "symbol": ["AAPL"], "since_ts_millis": ["1796486400000"],
        "until_ts_millis": ["1796572800000"], "interval_value": ["1"],
    }


@pytest.mark.parametrize(
    "argv",
    [
        ["--since-ts-millis", "1796486400000", "--until-ts-millis", "1796572800000"],
        ["--symbol", "AAPL", "--until-ts-millis", "1796572800000"],
        ["--symbol", "AAPL", "--since-ts-millis", "1796486400000"],
    ],
)
def test_required_parameters(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2


@pytest.mark.parametrize("limit", ["0", "1001"])
def test_limit_range_is_validated(monkeypatch, limit):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", [
        "handler.py", "--symbol", "AAPL", "--since-ts-millis", "1796486400000",
        "--until-ts-millis", "1796572800000", "--limit", limit,
    ])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
