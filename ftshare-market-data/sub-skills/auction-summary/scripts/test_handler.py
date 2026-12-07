from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("auction_summary_handler", HANDLER)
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


def run_main(module, monkeypatch, argv, opened):
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", opened)
    module.main()


def test_v2_route_query_and_full_data_are_passed_through(monkeypatch, capsys):
    module = load_handler()
    requests = []
    data = {
        "trade_date": "20261203",
        "auction_turnover": "16916334.6336",
        "prev_auction_turnover": "16090332.1430",
        "up_count": 3534,
        "down_count": 1866,
        "prev_up_count": 3803,
        "prev_down_count": 1598,
        "prev_turnover": "1818126279.1890",
    }

    def opened(request, timeout=30):
        requests.append(request)
        return Response({"code": 200, "message": "success", "data": data})

    run_main(module, monkeypatch, ["--trade-date", "20261203"], opened)

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v2/market/data/auction-summary")
    assert parse_qs(url.query) == {"trade_date": ["20261203"]}
    assert json.loads(capsys.readouterr().out) == {"code": 200, "message": "success", "data": data}


def test_trade_date_underscore_alias_is_forwarded(monkeypatch):
    module = load_handler()
    requests = []

    def opened(request, timeout=30):
        requests.append(request)
        return Response({"code": 200, "message": "success", "data": None})

    run_main(module, monkeypatch, ["--trade_date", "2026-12-03"], opened)
    assert parse_qs(urlparse(requests[0].full_url).query) == {"trade_date": ["2026-12-03"]}


def test_null_data_is_passed_through(monkeypatch, capsys):
    module = load_handler()
    run_main(
        module,
        monkeypatch,
        ["--trade-date", "20261205"],
        lambda request, timeout=30: Response({"code": 200, "message": "success", "data": None}),
    )
    assert json.loads(capsys.readouterr().out)["data"] is None


def test_trade_date_required(monkeypatch):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py"])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
