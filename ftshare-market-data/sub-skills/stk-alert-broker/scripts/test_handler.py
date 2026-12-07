from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("stk_alert_broker_handler", HANDLER)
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
        "stock_code": "513310.SH",
        "stock_name": "中韩芯片",
        "start_date": "20260811",
        "end_date": "20260824",
        "type": "交易所重点提示证券",
    }
    response = {"code": 200, "message": "success", "data": {"records": [record]}}
    requests = []

    def opened(request, timeout=30):
        requests.append(request)
        return Response(response)

    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(module, "safe_urlopen", opened)
    monkeypatch.setattr(sys, "argv", [
        "handler.py", "--stock_code", "513310.SH",
        "--start_date", "20260810", "--end_date", "20260814",
    ])
    module.main()

    query = parse_qs(urlparse(requests[0].full_url).query)
    assert query["stock_code"] == ["513310.SH"]
    assert "ts_code" not in query
    payload = json.loads(capsys.readouterr().out)
    assert payload["data"]["records"][0] == record
