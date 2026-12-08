from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("usdark_stock_intraday_handler", HANDLER)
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


def test_v4_route_parameters_and_array_passthrough(monkeypatch, capsys):
    module = load_handler()
    points = [{"symbol": "AAPL", "ts_ms": 1796543220000, "price": 346.04, "avg_price": None}]
    response = {"code": 200, "message": "success", "data": points}
    requests = run_main(
        module, monkeypatch,
        ["--symbol", "AAPL", "--range", "Today", "--days", "1", "--ts-ms", "1796543220000"],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v4/market/data/usdark/stock-intraday")
    assert parse_qs(url.query) == {
        "symbol": ["AAPL"], "range": ["Today"], "days": ["1"], "ts_ms": ["1796543220000"],
    }
    assert json.loads(capsys.readouterr().out) == response


def test_optional_parameters_are_omitted(monkeypatch):
    module = load_handler()
    requests = run_main(module, monkeypatch, ["--symbol", "AAPLUSDT"],
                        {"code": 200, "message": "success", "data": []})
    assert parse_qs(urlparse(requests[0].full_url).query) == {"symbol": ["AAPLUSDT"]}


def test_symbol_is_required(monkeypatch):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py"])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2


@pytest.mark.parametrize("days", ["0", "6"])
def test_days_must_be_between_one_and_five(monkeypatch, days):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", "--symbol", "AAPL", "--days", days])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
