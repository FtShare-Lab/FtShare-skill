from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("lof_candlesticks_batch_handler", HANDLER)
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


def test_v2_route_parameters_and_grouped_passthrough(monkeypatch, capsys):
    module = load_handler()
    response = {
        "code": 200,
        "message": "success",
        "data": [
            {
                "symbol": "161725.SZ",
                "items": [{
                    "open": "0.5560", "high": "0.5650", "low": "0.5520", "close": "0.5610",
                    "ts_millis": 1785308400000, "ts_millis_open": 1785288600000,
                    "turnover": "61610600.6780", "volume": 109981003,
                }],
                "total": 1,
            }
        ],
    }
    requests = run_main(
        module, monkeypatch,
        [
            "--symbols", "161725.SZ,501018.SH",
            "--interval-unit", "day",
            "--adjust-kind", "backward",
            "--since-ts-millis", "1782748800000",
            "--until-ts-millis", "1785427200000",
            "--limit", "5",
        ],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v2/market/data/lof-candlesticks/batch")
    assert parse_qs(url.query) == {
        "symbols": ["161725.SZ,501018.SH"],
        "interval_unit": ["day"],
        "adjust_kind": ["backward"],
        "since_ts_millis": ["1782748800000"],
        "until_ts_millis": ["1785427200000"],
        "limit": ["5"],
    }
    assert json.loads(capsys.readouterr().out) == response


def test_symbols_are_deduplicated_and_optional_fields_omitted(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        ["--symbols", "161725.SZ,501018.SH,161725.SZ", "--interval-unit", "week",
         "--until-ts-millis", "1785427200000", "--limit", "10"],
        {"code": 200, "message": "success", "data": []},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "symbols": ["161725.SZ,501018.SH"],
        "interval_unit": ["week"],
        "until_ts_millis": ["1785427200000"],
        "limit": ["10"],
    }


def test_more_than_twenty_unique_symbols_is_rejected(monkeypatch):
    module = load_handler()
    symbols = ",".join(f"16000{i}.SZ" for i in range(21))
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", "--symbols", symbols,
                                      "--interval-unit", "day", "--limit", "1",
                                      "--until-ts-millis", "1785427200000"])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 1


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--symbols", "161725.SZ", "--interval-unit", "day", "--until-ts-millis", "1785427200000"],
        ["--symbols", "161725.SZ", "--interval-unit", "minute",
         "--until-ts-millis", "1785427200000", "--limit", "5"],
        ["--symbols", "161725.SZ", "--interval-unit", "day",
         "--since-ts-millis", "1785427200000", "--until-ts-millis", "1782748800000"],
        ["--symbols", "161725.SZ", "--interval-unit", "day",
         "--until-ts-millis", "1785427200000", "--limit", "1001"],
    ],
)
def test_invalid_arguments_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
