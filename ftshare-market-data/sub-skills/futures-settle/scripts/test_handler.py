from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("futures_settle_handler", HANDLER)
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


def test_futures_code_query_and_response_passthrough(monkeypatch, capsys):
    module = load_handler()
    record = {
        "futures_code": "A2609",
        "trade_date": 20260721,
        "settle": "4712",
        "trading_fee_rate": "0",
        "trading_fee": "2",
        "delivery_fee": None,
        "b_hedging_margin_rate": "0.07",
        "s_hedging_margin_rate": "0.07",
        "long_margin_rate": "0.07",
        "short_margin_rate": "0.07",
        "offset_today_fee": "2",
        "exchange": "DCE",
    }
    response = {"code": 200, "message": "success", "data": {"records": [record]}}
    requests = []

    def opened(request, timeout=30):
        requests.append(request)
        return Response(response)

    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(module, "safe_urlopen", opened)
    monkeypatch.setattr(sys, "argv", [
        "handler.py", "--futures-code", "A2609", "--trade-date", "20260721",
        "--page", "1", "--page-size", "5",
    ])
    module.main()

    query = parse_qs(urlparse(requests[0].full_url).query)
    assert query["futures_code"] == ["A2609"]
    assert query["trade_date"] == ["20260721"]
    assert "ts_code" not in query
    payload = json.loads(capsys.readouterr().out)
    assert payload["data"]["records"][0] == record
