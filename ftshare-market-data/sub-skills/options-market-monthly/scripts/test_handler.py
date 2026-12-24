from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("options_market_monthly_handler", HANDLER)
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


def page_payload(records, page=1, pages=1, total=None):
    return {
        "code": 200,
        "message": "success",
        "data": {
            "pageNum": page,
            "pageSize": 5,
            "total": len(records) if total is None else total,
            "pages": pages,
            "records": records,
        },
    }


def run_main(module, monkeypatch, argv, opened):
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", lambda request, timeout=30: opened(request))
    module.main()


def test_options_route_parameters_and_records(monkeypatch, capsys):
    module = load_handler()
    requests = []

    def opened(request):
        requests.append(request)
        return Response(page_payload([{"security_id": "510050.SH", "month": "202611", "trade_days": 21}]))

    run_main(
        module, monkeypatch,
        ["--month", "202611", "--exchange", "SSE", "--page", "1", "--page-size", "5",
         "--fields", "security_id,month,trade_days,avg_daily_vol"],
        opened,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/options/market-monthly")
    assert parse_qs(url.query) == {
        "page": ["1"], "page_size": ["5"], "month": ["202611"], "exchange": ["SSE"],
        "fields": ["security_id,month,trade_days,avg_daily_vol"],
    }
    assert json.loads(capsys.readouterr().out)["data"]["records"] == [
        {"security_id": "510050.SH", "month": "202611", "trade_days": 21}
    ]


def test_month_range_and_default_pagination(monkeypatch):
    module = load_handler()
    requests = []
    run_main(
        module, monkeypatch,
        ["--security-id", "510050.SH", "--start-month", "202601", "--end-month", "202611"],
        lambda request: requests.append(request) or Response(page_payload([])),
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "page": ["1"], "page_size": ["1000"],
        "security_id": ["510050.SH"], "start_month": ["202601"], "end_month": ["202611"],
    }


def test_security_id_alone_is_allowed(monkeypatch):
    module = load_handler()
    requests = []
    run_main(
        module, monkeypatch,
        ["--security-id", "510050.SH"],
        lambda request: requests.append(request) or Response(page_payload([])),
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "page": ["1"], "page_size": ["1000"], "security_id": ["510050.SH"],
    }


def test_all_forces_first_page_and_aggregates_records(monkeypatch, capsys):
    module = load_handler()
    requested_pages = []

    def opened(request):
        page = int(parse_qs(urlparse(request.full_url).query)["page"][0])
        requested_pages.append(page)
        return Response(page_payload([{"row": page}], page=page, pages=2, total=2))

    run_main(module, monkeypatch, ["--month", "202611", "--all", "--page", "2"], opened)

    assert requested_pages == [1, 2]
    payload = json.loads(capsys.readouterr().out)
    assert [row["row"] for row in payload["data"]["records"]] == [1, 2]
    assert payload["data"]["pages"] == 2


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--exchange", "SSE"],
        ["--month", "202611", "--start-month", "202601", "--end-month", "202611"],
        ["--month", "202611", "--page", "0"],
        ["--month", "202611", "--page-size", "10001"],
        ["--month", "202611", "--exchange", "CFFEX"],
    ],
)
def test_invalid_arguments_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
