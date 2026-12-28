from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("lof_minutes_handler", HANDLER)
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
        return Response({"code": 200, "message": "success", "data": []})

    run_main(
        module,
        monkeypatch,
        ["--symbol", "161725.SZ", "--interval-value", "5", "--since-ts-millis", "1798075800000", "--until-ts-millis", "1798095600000", "--limit", "5"],
        opened,
    )
    assert len(captured) == 1
    parsed = urlparse(captured[0].full_url)
    assert parsed.path == "/ftshare-gateway/api/v2/market/data/lof_minutes"
    assert parse_qs(parsed.query) == {
        "symbol": ["161725.SZ"],
        "interval_value": ["5"],
        "since_ts_millis": ["1798075800000"],
        "until_ts_millis": ["1798095600000"],
        "limit": ["5"],
    }
    assert json.loads(capsys.readouterr().out)["code"] == 200


def test_limit_validation(monkeypatch):
    module = load_handler()
    with pytest.raises(SystemExit):
        run_main(
            module,
            monkeypatch,
            ["--symbol", "161725.SZ", "--since-ts-millis", "1798075800000", "--until-ts-millis", "1798095600000", "--limit", "1001"],
            lambda r: None,
        )
