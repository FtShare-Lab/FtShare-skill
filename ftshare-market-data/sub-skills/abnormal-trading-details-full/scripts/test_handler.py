from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("abnormal_trading_details_full_handler", HANDLER)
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


def page_payload(records):
    return {
        "code": 200,
        "message": "success",
        "data": {"pageNum": 1, "pageSize": 50, "total": len(records), "pages": 1, "records": records},
    }


def run_main(module, monkeypatch, argv, opened):
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", opened)
    module.main()


def test_v1_route_required_and_optional_params_and_nested_records(monkeypatch, capsys):
    module = load_handler()
    requests = []
    record = {
        "stock_code": "600127.SH",
        "stock_name": "金健米业",
        "trade_date": "20261202",
        "group_id": 1,
        "group_type": "daily",
        "reasons": ["有价格涨跌幅限制的日换手率达到20%的前五只证券"],
        "change_rate": -2.4922,
        "close": "9.3900",
        "turnover": "1523707366.0000",
        "more_turnover": "5776874655.0000",
        "listing_streak_days": 5,
        "is_listing_streak": True,
        "tradable_a_market_cap": "6026344417.0200",
        "market_cap": "6026344417.0200",
        "amplitude": 4.672897196261682,
        "turnover_rate": 25.2156,
        "buy_total": None,
        "sell_total": None,
        "net_buy": None,
        "top_buyers": [{"seat_name": "沪股通专用", "seat_type": "northbound", "buy": "65889064.8", "sell": "0", "net": "65889064.8"}],
        "top_sellers": [{"seat_name": "沪股通专用", "seat_type": "northbound", "buy": "0", "sell": "81881537.55", "net": "-81881537.55"}],
    }

    def opened(request, timeout=30):
        requests.append(request)
        return Response(page_payload([record]))

    run_main(
        module,
        monkeypatch,
        ["--trade-date", "20261202", "--stock-code", "600127.SH", "--page", "2", "--page-size", "200"],
        opened,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/api/v1/market/data/abnormal-trading-details-full")
    assert parse_qs(url.query) == {
        "trade_date": ["20261202"],
        "stock_code": ["600127.SH"],
        "page": ["2"],
        "page_size": ["200"],
    }
    payload = json.loads(capsys.readouterr().out)
    assert payload["data"]["records"] == [record]
    assert payload["data"]["records"][0]["top_buyers"] == record["top_buyers"]
    assert payload["data"]["records"][0]["top_sellers"] == record["top_sellers"]


def test_empty_records_are_passed_through(monkeypatch, capsys):
    module = load_handler()
    run_main(
        module,
        monkeypatch,
        ["--trade-date", "20261205"],
        lambda request, timeout=30: Response(page_payload([])),
    )
    assert json.loads(capsys.readouterr().out)["data"]["records"] == []


def test_trade_date_required(monkeypatch):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py"])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2


def test_all_forces_first_page_and_aggregates(monkeypatch, capsys):
    module = load_handler()
    requested_pages = []

    def opened(request, timeout=30):
        page = int(parse_qs(urlparse(request.full_url).query)["page"][0])
        requested_pages.append(page)
        return Response({
            "code": 200,
            "message": "success",
            "data": {
                "pageNum": page,
                "pageSize": 2,
                "total": 3,
                "pages": 3,
                "records": [{"stock_code": f"60000{page}.SH", "trade_date": "20261202"}],
            },
        })

    run_main(
        module,
        monkeypatch,
        ["--trade-date", "20261202", "--all", "--page", "2", "--page-size", "2"],
        opened,
    )

    assert requested_pages == [1, 2, 3]
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 3
    assert payload["pages"] == 3
    assert [r["stock_code"] for r in payload["records"]] == ["600001.SH", "600002.SH", "600003.SH"]


def test_all_preserves_null_data(monkeypatch, capsys):
    module = load_handler()
    run_main(
        module,
        monkeypatch,
        ["--trade-date", "20261202", "--all"],
        lambda request, timeout=30: Response({"code": 500, "message": "service unavailable", "data": None}),
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"code": 500, "message": "service unavailable", "data": None}
