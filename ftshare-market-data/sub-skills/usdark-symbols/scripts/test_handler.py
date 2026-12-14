from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("usdark_symbols_handler", HANDLER)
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


def page_payload(page, symbols, total_pages=1, total_items=None):
    return {
        "code": 200,
        "message": "success",
        "data": {
            "page": page,
            "page_size": 50,
            "total_pages": total_pages,
            "total_items": len(symbols) if total_items is None else total_items,
            "items": [{"symbol": symbol} for symbol in symbols],
        },
    }


def run_main(module, monkeypatch, argv, opened):
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", lambda request, timeout=30: opened(request))
    module.main()


def test_v1_route_filters_and_pagination_are_forwarded(monkeypatch, capsys):
    module = load_handler()
    requests = []

    def opened(request):
        requests.append(request)
        return Response(page_payload(2, ["AAPL"]))

    run_main(module, monkeypatch,
             ["--market", "EQUITY", "--q", "AA", "--page", "2", "--page-size", "200"], opened)

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v1/market/data/usdark/symbols")
    assert parse_qs(url.query) == {
        "page": ["2"], "page_size": ["200"], "market": ["EQUITY"], "q": ["AA"],
    }
    assert json.loads(capsys.readouterr().out)["data"]["items"] == [{"symbol": "AAPL"}]


def test_default_pagination(monkeypatch):
    module = load_handler()
    requests = []
    run_main(module, monkeypatch, [], lambda request: requests.append(request) or Response(page_payload(1, [])))
    query = parse_qs(urlparse(requests[0].full_url).query)
    assert query == {"page": ["1"], "page_size": ["50"]}


def test_all_forces_first_page_and_aggregates_items(monkeypatch, capsys):
    module = load_handler()
    requested_pages = []

    def opened(request):
        page = int(parse_qs(urlparse(request.full_url).query)["page"][0])
        requested_pages.append(page)
        return Response(page_payload(page, ["AAPL" if page == 1 else "TENCENT"], total_pages=2, total_items=2))

    run_main(module, monkeypatch, ["--all", "--page", "2"], opened)

    assert requested_pages == [1, 2]
    payload = json.loads(capsys.readouterr().out)
    assert [item["symbol"] for item in payload["data"]["items"]] == ["AAPL", "TENCENT"]
    assert payload["data"]["total_pages"] == 2
    assert payload["data"]["total_items"] == 2


def test_all_preserves_null_data_response(monkeypatch, capsys):
    module = load_handler()
    response = {"code": 200, "message": "success", "data": None}
    run_main(module, monkeypatch, ["--all", "--page", "2"], lambda request: Response(response))
    assert json.loads(capsys.readouterr().out) == response


@pytest.mark.parametrize("argv", [["--page", "0"], ["--page-size", "0"], ["--page-size", "201"]])
def test_invalid_pagination_is_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
