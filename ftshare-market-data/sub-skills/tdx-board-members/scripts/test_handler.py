import importlib.util
import json
import os
import sys
import urllib.parse
from io import StringIO
from unittest.mock import patch


_DIR = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location(
    "tdx_board_members_handler", os.path.join(_DIR, "handler.py")
)
handler = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(handler)


def _run(argv):
    with patch.dict(os.environ, {"FTSHARE_API_KEY": "test-key"}):
        with patch.object(sys, "argv", ["handler.py"] + argv):
            with patch("sys.stdout", new_callable=StringIO) as out:
                handler.main()
                return json.loads(out.getvalue())


def test_new_query_fields_and_response_passthrough():
    payload = {
        "code": 200,
        "message": "success",
        "data": {
            "records": [{
                "trade_date": "2026-09-11",
                "board_code": "881002",
                "stock_code": "000552",
                "stock_name": "甘肃能化",
            }]
        },
    }
    with patch.object(handler, "safe_urlopen") as mock_open:
        mock_open.return_value.__enter__.return_value.read.return_value = json.dumps(payload).encode()
        result = _run([
            "--board_code", "881002", "--stock_code", "000552",
            "--stock_name", "甘肃能化",
        ])

    request = mock_open.call_args.args[0]
    parsed = urllib.parse.urlparse(request.full_url)
    query = urllib.parse.parse_qs(parsed.query)
    assert parsed.path == "/gateway/api/v1/market/data/tdx-board-members"
    assert query["board_code"] == ["881002"]
    assert query["stock_code"] == ["000552"]
    assert query["stock_name"] == ["甘肃能化"]
    assert not {"ts_code", "con_code", "con_name"} & query.keys()
    assert result == payload
