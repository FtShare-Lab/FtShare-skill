import importlib.util
import json
import os
import sys
import urllib.parse
from io import StringIO
from unittest.mock import patch


_DIR = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location(
    "report_announcement_list_handler", os.path.join(_DIR, "handler.py")
)
handler = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(handler)


def _run(argv):
    with patch.object(sys, "argv", ["handler.py"] + argv):
        with patch("sys.stdout", new_callable=StringIO) as out:
            handler.main()
            return json.loads(out.getvalue())


def _payload(records, pages=1):
    return {
        "code": 200,
        "message": "success",
        "data": {
            "pageNum": 1, "pageSize": 50, "total": len(records), "pages": pages,
            "records": records,
        },
    }


def _query(mock_open, call_index=0):
    url = mock_open.call_args_list[call_index].args[0]
    return urllib.parse.parse_qs(urllib.parse.urlparse(url).query)


def test_stock_code_query_and_response_passthrough():
    record = {
        "announcement_id": "1225521898",
        "stock_code": "600000",
        "stock_name": "浦发银行",
        "announcement_title": "2026年半年度报告",
    }
    payload = _payload([record])
    with patch.object(handler, "safe_urlopen") as mock_open:
        mock_open.return_value.__enter__.return_value.read.return_value = json.dumps(payload).encode()
        result = _run(["--date", "20260828", "--stock_code", "600000"])

    query = _query(mock_open)
    assert query["date"] == ["20260828"]
    assert query["stock_code"] == ["600000"]
    assert "sec_code" not in query
    assert result == payload


def test_all_keeps_stock_code_on_every_page():
    first = _payload([{"announcement_id": "1", "stock_code": "600000"}], pages=2)
    second = _payload([{"announcement_id": "2", "stock_code": "600000"}], pages=2)
    with patch.object(handler, "safe_urlopen") as mock_open:
        mock_open.return_value.__enter__.return_value.read.side_effect = [
            json.dumps(first).encode(), json.dumps(second).encode(),
        ]
        result = _run(["--date", "20260828", "--stock_code", "600000", "--all"])

    assert mock_open.call_count == 2
    for call_index in range(2):
        query = _query(mock_open, call_index)
        assert query["stock_code"] == ["600000"]
        assert "sec_code" not in query
    assert [row["announcement_id"] for row in result["data"]["records"]] == ["1", "2"]
