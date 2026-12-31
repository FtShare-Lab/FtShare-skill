from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("alpha_factors_handler", HANDLER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class RawResponse:
    def __init__(self, body: str):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self):
        return self.body.encode("utf-8")


def page_payload(records, page=1, pages=1):
    return json.dumps({
        "code": 200,
        "message": "success",
        "data": {
            "family": "alpha101",
            "variant": "recommended_v1.1",
            "pageNum": page,
            "pageSize": len(records),
            "total": len(records),
            "pages": pages,
            "records": records,
        },
    })


def run_main(module, monkeypatch, argv, opened):
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", lambda request, timeout=60: opened(request))
    module.main()


def test_route_and_query_params(monkeypatch, capsys):
    module = load_handler()
    captured = []

    def opened(request):
        captured.append(request)
        return RawResponse(page_payload([{"trade_date": "20261225", "symbol": "000001.SZ", "alpha101_001": 0.28}]))

    run_main(
        module,
        monkeypatch,
        ["--family", "alpha101", "--variant", "recommended_v1.1", "--trade-date", "20261225", "--symbol", "000001.SZ", "--factors", "alpha101_001"],
        opened,
    )
    out = json.loads(capsys.readouterr().out)
    assert out["code"] == 200
    parsed = urlparse(captured[0].full_url)
    assert parsed.path == "/ftshare-gateway/api/v2/market/data/alpha-factors"
    assert parse_qs(parsed.query) == {
        "family": ["alpha101"],
        "variant": ["recommended_v1.1"],
        "trade_date": ["20261225"],
        "symbol": ["000001.SZ"],
        "factors": ["alpha101_001"],
    }


def test_csv_output(monkeypatch, capsys):
    module = load_handler()
    csv_body = "trade_date,symbol,alpha101_001\n20261225,000001.SZ,0.28\n"
    run_main(
        module,
        monkeypatch,
        ["--family", "alpha101", "--trade-date", "20261225", "--symbol", "000001.SZ", "--factors", "alpha101_001", "--format", "csv"],
        lambda r: RawResponse(csv_body),
    )
    assert capsys.readouterr().out == csv_body


def test_all_merges_pages(monkeypatch, capsys):
    module = load_handler()
    calls = []

    def opened(request):
        calls.append(request)
        page = int(parse_qs(urlparse(request.full_url).query)["page"][0])
        return RawResponse(page_payload([{"p": page}], page=page, pages=2))

    run_main(module, monkeypatch, ["--family", "alpha101", "--trade-date", "20261225", "--all"], opened)
    out = json.loads(capsys.readouterr().out)
    assert len(calls) == 2
    assert out["data"]["records"] == [{"p": 1}, {"p": 2}]


def test_validation(monkeypatch):
    module = load_handler()
    with pytest.raises(SystemExit):
        run_main(module, monkeypatch, ["--family", "alpha101", "--trade-date", "20261225", "--page-size", "2001"], lambda r: None)
    with pytest.raises(SystemExit):
        run_main(module, monkeypatch, ["--family", "alpha101", "--trade-date", "20261225", "--format", "csv", "--all"], lambda r: None)
