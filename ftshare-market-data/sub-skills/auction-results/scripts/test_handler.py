import importlib.util
import json
import os
import sys
import urllib.parse
from io import StringIO
from unittest.mock import patch


_DIR = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location(
    "auction_results_handler", os.path.join(_DIR, "handler.py")
)
handler = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(handler)


def _run(argv):
    with patch.dict(os.environ, {"FTSHARE_API_KEY": "test-key"}):
        with patch.object(sys, "argv", ["handler.py"] + argv):
            with patch("sys.stdout", new_callable=StringIO) as out:
                handler.main()
                return json.loads(out.getvalue())


def test_stock_code_query_and_symbol_response_passthrough():
    payload = {
        "code": 200,
        "message": "success",
        "data": {"records": [{
            "symbol": "000001.XSHE", "open": "10.97", "close": "10.96",
            "volume": 922400, "vwap": "10.9702",
        }]},
    }
    with patch.object(handler, "safe_urlopen") as mock_open:
        mock_open.return_value.__enter__.return_value.read.return_value = json.dumps(payload).encode()
        result = _run([
            "--stock_code", "000001.XSHE", "--trade_date", "20261204", "--page", "1",
        ])

    request = mock_open.call_args.args[0]
    parsed = urllib.parse.urlparse(request.full_url)
    query = urllib.parse.parse_qs(parsed.query)
    assert parsed.path == "/gateway/api/v2/market/data/auction-results"
    assert query["stock_code"] == ["000001.XSHE"]
    assert query["trade_date"] == ["20261204"]
    assert "ts_code" not in query
    assert result == payload
    assert result["data"]["records"][0]["symbol"] == "000001.XSHE"
