from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HANDLER = Path(__file__).with_name("handler.py")
BASE_ARGS = [
    "--exchange", "DCE",
    "--futures_code", "a2605",
    "--trade_date", "20260721",
]


def load_handler():
    spec = importlib.util.spec_from_file_location("member_position_ranking_handler", HANDLER)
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


def invoke(module, argv, responses, monkeypatch, capsys):
    requests = []
    pending = iter(responses)

    def opened(url):
        requests.append(url)
        return Response(next(pending))

    monkeypatch.setattr(sys, "argv", ["handler.py"] + argv)
    monkeypatch.setattr(module, "safe_urlopen", opened)
    module.main()
    return json.loads(capsys.readouterr().out), requests


def test_volume_direction_and_record_fields_are_forwarded(monkeypatch, capsys):
    module = load_handler()
    record = {
        "variety": "豆一",
        "futures_code": "A2605",
        "date": "2026-07-21",
        "direction": "volume",
        "broker": "永安期货",
        "broker_id": "0123",
        "oi": 10000,
        "oi_chg": 200,
        "net_position": None,
    }
    response = {"code": 200, "message": "success", "data": {"records": [record]}}

    payload, requests = invoke(
        module, BASE_ARGS + ["--direction", "volume"], [response], monkeypatch, capsys
    )

    query = parse_qs(urlparse(str(requests[0])).query)
    assert query["futures_code"] == ["a2605"]
    assert query["direction"] == ["volume"]
    assert "instrument_id" not in query
    assert payload["data"]["records"][0] == record
    assert payload["data"]["records"][0]["net_position"] is None


def test_all_preserves_null_data(monkeypatch, capsys):
    module = load_handler()
    response = {"code": 200, "message": "success", "data": None}

    payload, requests = invoke(
        module, BASE_ARGS + ["--direction", "long", "--all"],
        [response], monkeypatch, capsys
    )

    assert payload == response
    assert payload["data"] is None
    assert len(requests) == 1
