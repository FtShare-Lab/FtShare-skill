from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HANDLER = Path(__file__).with_name("handler.py")
BASE_ARGS = [
    "--exchange", "DCE",
    "--member_name", "永安期货",
    "--futures_code", "a2609",
]


def load_handler():
    spec = importlib.util.spec_from_file_location("member_build_process_handler", HANDLER)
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


def test_futures_code_query_and_record_fields_are_forwarded(monkeypatch, capsys):
    module = load_handler()
    record = {
        "futures_code": "a2609",
        "volume_value": 10000,
        "volume_change": 100,
        "contract_multiplier": 10,
        "contract_multiplier_source": "futures_instrument",
        "estimated_cumulative_pnl_year": 25000.0,
        "estimated_cumulative_pnl_year_wan": 2.5,
    }
    response = {"code": 200, "message": "success", "data": {"records": [record]}}

    payload, requests = invoke(module, BASE_ARGS, [response], monkeypatch, capsys)

    query = parse_qs(urlparse(str(requests[0])).query)
    assert query["futures_code"] == ["a2609"]
    assert query["member_name"] == ["永安期货"]
    assert "instrument_id" not in query
    assert payload["data"]["records"][0] == record


def test_all_preserves_null_data(monkeypatch, capsys):
    module = load_handler()
    response = {"code": 200, "message": "success", "data": None}

    payload, requests = invoke(module, BASE_ARGS + ["--all"], [response], monkeypatch, capsys)

    assert payload == response
    assert payload["data"] is None
    assert len(requests) == 1
