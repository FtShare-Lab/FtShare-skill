from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("options_member_rankings_handler", HANDLER)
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


def run_main(module, monkeypatch, argv, payload):
    requests = []

    def opened(request, timeout=30):
        requests.append(request)
        return Response(payload)

    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    monkeypatch.setattr(module, "safe_urlopen", opened)
    module.main()
    return requests


def test_options_route_exchange_and_full_envelope_passthrough(monkeypatch, capsys):
    module = load_handler()
    response = {
        "code": 200,
        "message": "success",
        "data": {
            "trade_date": "20261218",
            "exchange": "CFFEX",
            "opt_type": "指数期权",
            "unit": "手",
            "items": [{"series": "HO2612.CFFEX", "call_put": "ALL", "metric": "volume", "rank": 1}],
            "summaries": [{"series": "HO2612.CFFEX", "metric": "volume", "source": "derived"}],
        },
    }
    requests = run_main(
        module, monkeypatch,
        ["--exchange", "CFFEX", "--trade-date", "20261218"],
        response,
    )

    url = urlparse(requests[0].full_url)
    assert url.path.endswith("/options/member-volume-position-rankings")
    assert parse_qs(url.query) == {"exchange": ["CFFEX"], "trade_date": ["20261218"]}
    assert json.loads(capsys.readouterr().out) == response


def test_series_mode_and_optional_trade_date(monkeypatch):
    module = load_handler()
    requests = run_main(
        module, monkeypatch,
        ["--series", "SA2705.CZCE"],
        {"code": 200, "message": "success", "data": {"items": [], "summaries": []}},
    )
    assert parse_qs(urlparse(requests[0].full_url).query) == {"series": ["SA2705.CZCE"]}


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--series", "SA2705.CZCE", "--exchange", "CZCE"],
        ["--exchange", "UNKNOWN"],
    ],
)
def test_invalid_arguments_are_rejected(monkeypatch, argv):
    module = load_handler()
    monkeypatch.setenv("FTSHARE_API_KEY", "test-key")
    monkeypatch.setattr(sys, "argv", ["handler.py", *argv])
    with pytest.raises(SystemExit) as excinfo:
        module.main()
    assert excinfo.value.code == 2
