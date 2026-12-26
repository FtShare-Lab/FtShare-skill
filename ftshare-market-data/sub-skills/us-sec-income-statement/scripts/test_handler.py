from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("us_sec_income_statement_handler", HANDLER)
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
        return Response(page_payload([{"ok": 1}]))

    run_main(module, monkeypatch, ['--stock-code', 'AAPL.US', '--fiscal-year', '2024', '--basis', 'quarter', '--fields', 'operating_revenue,consolidated_net_income', '--page-size', '4'], opened)
    assert len(captured) == 1
    parsed = urlparse(captured[0].full_url)
    assert parsed.path == "/ftshare-gateway/fzt/data/us-financials/income-statement"
    assert parse_qs(parsed.query) == {'stock_code': ['AAPL.US'], 'fiscal_year': ['2024'], 'basis': ['quarter'], 'fields': ['operating_revenue,consolidated_net_income'], 'page_size': ['4']}
    assert captured[0].get_header("Ftshare_api_key") == "test-key"
    assert json.loads(capsys.readouterr().out)["code"] == 200


def test_fetch_all_merges_pages(monkeypatch, capsys):
    module = load_handler()
    pages = [
        page_payload([{"idx": 1}], page=1, pages=2),
        page_payload([{"idx": 2}], page=2, pages=2),
    ]
    calls = []

    def opened(request):
        calls.append(request)
        return Response(pages[len(calls) - 1])

    run_main(module, monkeypatch, ['--stock-code', 'AAPL.US', '--fiscal-year', '2024', '--basis', 'quarter', '--fields', 'operating_revenue,consolidated_net_income', '--page-size', '4'] + ["--all"], opened)
    assert len(calls) == 2
    out = json.loads(capsys.readouterr().out)
    assert out["data"]["records"] == [{"idx": 1}, {"idx": 2}]


def test_page_size_validation(monkeypatch):
    module = load_handler()
    with pytest.raises(SystemExit):
        run_main(module, monkeypatch, ['--stock-code', 'AAPL.US', '--fiscal-year', '2024', '--basis', 'quarter', '--fields', 'operating_revenue,consolidated_net_income', '--page-size'] + ["501"], lambda r: None)
