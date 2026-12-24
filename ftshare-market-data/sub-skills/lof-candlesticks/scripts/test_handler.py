from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("lof_candlesticks_handler", HANDLER)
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
    bars = [
        {
            "open": "0.5470",
            "high": "0.5510",
            "low": "0.5360",
            "close": "0.5380",
            "ts_millis": 1784876400000,
            "ts_millis_open": 1784856600000,
            "turnover": "39308260.3020",
            "volume": 72487854,
        }
    ]
    response = {"code": 200, "message": "success", "data": bars}
    requests = run_main(
        module, monkeypatch,
        [
            "--symbol", "161725.SZ",
            "--interval-unit", "day",
            "--adjust-kind", "forward",
            "--since-ts-millis", "1782748800000",
            "--until-ts-millis", "1785427200000",
            "--limit", "5",
        ],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v1/market/data/lof-candlesticks")
    assert parse_qs(url.query) == {
        "symbol": ["161725.SZ"],
        "interval_unit": ["day"],
        "adjust_kind": ["forward"],
        "since_ts_millis": ["1782748800000"],
        "until_ts_millis": ["1785427200000"],
        "limit": ["5"],
    }
    assert json.loads(capsys.readouterr().out) == response


def test_default_adjust_kind_and_limit_are_omitted(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        ["--symbol", "161725.SZ", "--interval-unit", "week",
         "--since-ts-millis", "1782748800000", "--until-ts-millis", "1785427200000"],
        {"code": 200, "message": "success", "data": []},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "symbol": ["161725.SZ"],
        "interval_unit": ["week"],
        "since_ts_millis": ["1782748800000"],
        "until_ts_millis": ["1785427200000"],
    }


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--symbol", "161725.SZ", "--interval-unit", "day", "--since-ts-millis", "1782748800000"],
        ["--symbol", "161725.SZ", "--interval-unit", "minute",
         "--since-ts-millis", "1782748800000", "--until-ts-millis", "1785427200000"],
        ["--symbol", "161725.SZ", "--interval-unit", "day",
         "--since-ts-millis", "1785427200000", "--until-ts-millis", "1782748800000"],
        ["--symbol", "161725.SZ", "--interval-unit", "day",
         "--since-ts-millis", "1782748800000", "--until-ts-millis", "1785427200000", "--limit", "0"],
    ],
)
def test_invalid_arguments_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
