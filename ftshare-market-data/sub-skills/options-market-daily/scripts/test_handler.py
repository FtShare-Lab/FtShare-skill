from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("options_market_daily_handler", HANDLER)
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
        return Response(page_payload([{"security_id": "510050.SH", "total_amount": 16933.540956}]))

    run_main(
        module, monkeypatch,
        ["--trade-date", "20261218", "--exchange", "SSE", "--page", "1", "--page-size", "5",
         "--fields", "security_id,trade_date,total_amount,put_call_vol_ratio,contract_num"],
        opened,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/options/market-daily")
    assert parse_qs(url.query) == {
        "page": ["1"], "page_size": ["5"], "trade_date": ["20261218"], "exchange": ["SSE"],
        "fields": ["security_id,trade_date,total_amount,put_call_vol_ratio,contract_num"],
    }
    assert json.loads(capsys.readouterr().out)["data"]["records"] == [
        {"security_id": "510050.SH", "total_amount": 16933.540956}
    ]


def test_date_range_and_default_pagination(monkeypatch):
    module = load_handler()
    requests = []
    run_main(
        module, monkeypatch,
        ["--security-id", "510050.SH", "--start-date", "20261201", "--end-date", "20261218"],
        lambda request: requests.append(request) or Response(page_payload([])),
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "page": ["1"], "page_size": ["1000"],
        "security_id": ["510050.SH"], "start_date": ["20261201"], "end_date": ["20261218"],
    }


def test_single_start_date_is_allowed(monkeypatch):
    module = load_handler()
    requests = []
    run_main(
        module, monkeypatch,
        ["--start-date", "20261201"],
        lambda request: requests.append(request) or Response(page_payload([])),
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {
        "page": ["1"], "page_size": ["1000"], "start_date": ["20261201"],
    }


def test_all_forces_first_page_and_aggregates_records(monkeypatch, capsys):
    module = load_handler()
    requested_pages = []

    def opened(request):
        page = int(parse_qs(urlparse(request.full_url).query)["page"][0])
        requested_pages.append(page)
        return Response(page_payload([{"row": page}], page=page, pages=2, total=2))

    run_main(module, monkeypatch, ["--trade-date", "20261218", "--all", "--page", "2"], opened)

    assert requested_pages == [1, 2]
    payload = json.loads(capsys.readouterr().out)
    assert [row["row"] for row in payload["data"]["records"]] == [1, 2]
    assert payload["data"]["pages"] == 2


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--exchange", "SSE"],
        ["--trade-date", "20261218", "--start-date", "20261201", "--end-date", "20261218"],
        ["--trade-date", "20261218", "--page", "0"],
        ["--trade-date", "20261218", "--page-size", "10001"],
        ["--trade-date", "20261218", "--exchange", "CFFEX"],
    ],
)
def test_invalid_arguments_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
