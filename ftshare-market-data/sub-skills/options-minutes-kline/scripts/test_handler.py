from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("options_minutes_kline_handler", HANDLER)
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


def page_payload(records, page=1, pages=1):
    return {
        "code": 200,
        "message": "success",
        "data": {
            "pageNum": page,
            "pageSize": len(records),
            "total": len(records),
            "pages": pages,
            "records": records,
        },
    }


def run_main(module, monkeypatch, argv, opened):
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", lambda request, timeout=30: opened(request))
    module.main()


def test_route_and_query_params(monkeypatch, capsys):
    module = load_handler()
    captured = []

    def opened(request):
        captured.append(request)
        return Response(page_payload([{"volume": 2}]))

    run_main(
        module,
        monkeypatch,
        ["--security-id", "IO2701-C-4200.CFX", "--trade-date", "20261225", "--only-traded", "true", "--fields", "datetime,close", "--page", "1", "--page-size", "5"],
        opened,
    )
    out = json.loads(capsys.readouterr().out)
    assert out["code"] == 200
    parsed = urlparse(captured[0].full_url)
    assert parsed.path == "/ftshare-gateway/options/minutes-kline"
    assert parse_qs(parsed.query) == {
        "security_id": ["IO2701-C-4200.CFX"],
        "trade_date": ["20261225"],
        "only_traded": ["true"],
        "fields": ["datetime,close"],
        "page": ["1"],
        "page_size": ["5"],
    }


def test_all_merges_pages(monkeypatch, capsys):
    module = load_handler()
    calls = []

    def opened(request):
        calls.append(request)
        page = int(parse_qs(urlparse(request.full_url).query)["page"][0])
        return Response(page_payload([{"p": page}], page=page, pages=2))

    run_main(module, monkeypatch, ["--security-id", "IO2701-C-4200.CFX", "--trade-date", "20261225", "--all"], opened)
    out = json.loads(capsys.readouterr().out)
    assert len(calls) == 2
    assert out["data"]["records"] == [{"p": 1}, {"p": 2}]


def test_page_size_validation(monkeypatch):
    module = load_handler()
    with pytest.raises(SystemExit):
        run_main(module, monkeypatch, ["--security-id", "IO2701-C-4200.CFX", "--trade-date", "20261225", "--page-size", "10001"], lambda r: None)
