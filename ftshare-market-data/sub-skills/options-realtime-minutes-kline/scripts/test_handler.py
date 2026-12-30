from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

HANDLER = Path(__file__).with_name("handler.py")


def load_handler():
    spec = importlib.util.spec_from_file_location("options_realtime_minutes_kline_handler", HANDLER)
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


def test_route_and_symbols_param(monkeypatch, capsys):
    module = load_handler()
    captured = []

    def opened(request):
        captured.append(request)
        return Response({"code": 200, "message": "success", "data": []})

    run_main(module, monkeypatch, ["--symbols", "HO2701-C-2450.CFX,AG2702C11000.SHF"], opened)
    out = json.loads(capsys.readouterr().out)
    assert out["code"] == 200
    parsed = urlparse(captured[0].full_url)
    assert parsed.path == "/ftshare-gateway/options/realtime-minutes-kline"
    assert parse_qs(parsed.query) == {"symbols": ["HO2701-C-2450.CFX,AG2702C11000.SHF"]}


def test_max_symbols_validation(monkeypatch):
    module = load_handler()
    too_many = ",".join(f"IO2701-C-{2000 + i}.CFX" for i in range(21))
    with pytest.raises(SystemExit):
        run_main(module, monkeypatch, ["--symbols", too_many], lambda r: None)
