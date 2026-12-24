from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("lof_realtime_minute_kline_handler", HANDLER)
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


def test_v4_route_parameters_and_grouped_passthrough(monkeypatch, capsys):
    module = load_handler()
    response = {
        "code": 200,
        "message": "success",
        "data": [
            {
                "symbol": "161725.SZ",
                "items": [{
                    "open": "0.6170", "high": "0.6170", "low": "0.6170", "close": "0.6170",
                    "ts_millis": 1797989400000, "ts_millis_open": 1797989340000,
                    "turnover": "99256.7900", "volume": 160870,
                }],
                "total": 1,
            }
        ],
    }
    requests = run_main(
        module, monkeypatch,
        ["--symbols", "161725.SZ,501018.SH"],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v4/market/data/lof-realtime-minute-kline")
    assert parse_qs(url.query) == {"symbols": ["161725.SZ,501018.SH"]}
    assert json.loads(capsys.readouterr().out) == response


def test_space_separated_symbols_are_joined(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        ["--symbols", "161725.SZ", "501018.SH"],
        {"code": 200, "message": "success", "data": []},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {"symbols": ["161725.SZ,501018.SH"]}


def test_duplicate_symbols_are_preserved(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        ["--symbols", "161725.SZ,161725.SZ"],
        {"code": 200, "message": "success", "data": []},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {"symbols": ["161725.SZ,161725.SZ"]}


def test_more_than_twenty_symbols_is_rejected(monkeypatch):
    module = load_handler()
    symbols = ",".join(f"16000{i}.SZ" for i in range(21))
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", "--symbols", symbols])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2


def test_missing_symbols_is_rejected(monkeypatch):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py"])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
