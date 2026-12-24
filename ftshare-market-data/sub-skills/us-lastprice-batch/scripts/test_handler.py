from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("us_lastprice_batch_handler", HANDLER)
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


def test_v3_route_forwards_symbols_and_passes_through_envelope(monkeypatch, capsys):
    module = load_handler()
    response = {
        "code": 200,
        "message": "success",
        "data": [
            {"symbol": "AAPL", "ts_millis": 1797949275000, "last_price": "343.5000"},
            {"symbol": "MSFT", "ts_millis": 1797949275000, "last_price": "461.2000"},
        ],
    }
    requests = run_main(module, monkeypatch, ["--symbols", "AAPL, MSFT"], response)

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v1/market/data/us-lastprice/batch")
    assert parse_qs(url.query) == {"symbols": ["AAPL,MSFT"]}
    assert json.loads(capsys.readouterr().out) == response


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--symbols", ""],
        ["--symbols", ","],
        ["--symbols", "AAPL," + ",".join(f"S{i}" for i in range(20))],
        ["--symbols", "-AAPL"],
        ["--symbols", "AAPL$"],
    ],
)
def test_invalid_symbols_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
