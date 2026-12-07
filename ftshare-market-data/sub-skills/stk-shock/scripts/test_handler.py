from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("stk_shock_handler", HANDLER)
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
        return json.dumps(self.payload, ensure_ascii=False).encode()


def test_stock_code_query_and_response_passthrough(monkeypatch, capsys):
    module = load_handler()
    record = {
        "stock_code": "000779.SZ",
        "date": 20260811,
        "side": "buy",
        "rank": 1,
        "agency": "机构专用",
        "buy_value": "21701989.0000",
        "sell_value": "66140157.9100",
        "type": "A01",
        "reason": "振幅值达15%",
    }
    response = {"code": 200, "message": "success", "data": {"records": [record]}}
    requests = []

    def opened(request, timeout=30):
        requests.append(request)
        return Response(response)

    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(module, "safe_urlopen", opened)
    monkeypatch.setattr(sys, "argv", [
        "handler.py", "--stock_code", "000779.SZ", "--trade_date", "20260811",
    ])
    module.main()

    query = parse_qs(urlparse(requests[0].full_url).query)
    assert query["stock_code"] == ["000779.SZ"]
    assert "ts_code" not in query
    payload = json.loads(capsys.readouterr().out)
    assert payload["data"]["records"][0] == record
    assert payload["data"]["records"][0]["date"] == 20260811
    assert "order_book_id" not in payload["data"]["records"][0]
