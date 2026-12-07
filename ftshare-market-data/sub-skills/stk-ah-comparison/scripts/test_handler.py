import importlib.util
import json
import os
import sys
import urllib.parse
from io import StringIO
from unittest.mock import patch


_DIR = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location(
    "stk_ah_comparison_handler", os.path.join(_DIR, "handler.py")
)
handler = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(handler)


def _run(argv):
    with patch.dict(os.environ, {"FTSHARE_API_KEY": "test-key"}):
        with patch.object(sys, "argv", ["handler.py"] + argv):
            with patch("sys.stdout", new_callable=StringIO) as out:
                handler.main()
                return json.loads(out.getvalue())


def test_stock_code_query_and_response_passthrough():
    payload = {
        "code": 200,
        "message": "success",
        "data": {"records": [{
            "hk_code": "00168.HK",
            "stock_code": "600600.SH",
            "stock_name": "青岛啤酒",
            "hk_close": "45.72",
            "hk_close_cny": "39.7549116",
            "exchange_rate": "0.86953",
            "close": "53.21",
            "ah_comparison": "1.338451",
            "ah_premium": "33.845097",
        }]},
    }
    with patch.object(handler.SAFE_URLOPENER, "open") as mock_open:
        mock_open.return_value.__enter__.return_value.read.return_value = json.dumps(payload).encode()
        result = _run(["--stock-code", "600600.SH", "--trade-date", "20260623"])

    request = mock_open.call_args.args[0]
    parsed = urllib.parse.urlparse(request.full_url)
    query = urllib.parse.parse_qs(parsed.query)
    assert parsed.path == "/gateway/api/v1/market/data/hk/stk-ah-comparison"
    assert query["stock_code"] == ["600600.SH"]
    assert query["trade_date"] == ["20260623"]
    assert "ts_code" not in query
    assert result == payload
