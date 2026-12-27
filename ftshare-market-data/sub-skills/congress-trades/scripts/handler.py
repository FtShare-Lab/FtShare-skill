#!/usr/bin/env python3
"""查询项目固定十人精选名单内的美国国会议员证券交易披露。"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

SAFE_URLOPENER = urllib.request.build_opener()

BASE_URL = os.environ.get("FTSHARE_BASE_URL", "https://ftai.chat/ftshare-gateway").rstrip("/")
_REQUEST_HEADERS = {"FTSHARE_API_KEY": os.environ["FTSHARE_API_KEY"], "Content-Type": "application/json"} if os.environ.get("FTSHARE_API_KEY") else {}
ENDPOINT = "/fzt/data/congress/trades"


def _require_api_key():
    key = os.environ.get("FTSHARE_API_KEY")
    if not key:
        print("FTSHARE_API_KEY environment variable is required", file=sys.stderr)
        raise SystemExit(2)
    return key


def safe_urlopen(req_or_url, timeout=30):
    if isinstance(req_or_url, urllib.request.Request):
        url = req_or_url.full_url
    else:
        url = str(req_or_url)
    parsed = urllib.parse.urlparse(url)
    base = urllib.parse.urlparse(BASE_URL)
    if parsed.scheme != base.scheme or parsed.netloc != base.netloc:
        print(f"Invalid URL for safe_urlopen: {url}", file=sys.stderr)
        sys.exit(1)
    if not isinstance(req_or_url, urllib.request.Request):
        req_or_url = urllib.request.Request(url, headers=_REQUEST_HEADERS, method="GET")
    for key, value in _REQUEST_HEADERS.items():
        req_or_url.add_unredirected_header(key, value)
    return SAFE_URLOPENER.open(req_or_url, timeout=timeout)


def build_params(args):
    params = {}
    if args.member_name is not None:
        params["member_name"] = args.member_name
    if args.stock_code is not None:
        params["stock_code"] = args.stock_code
    if args.chamber is not None:
        params["chamber"] = args.chamber
    if args.owner_type is not None:
        params["owner_type"] = args.owner_type
    if args.transaction_type is not None:
        params["transaction_type"] = args.transaction_type
    if args.trade_date is not None:
        params["trade_date"] = args.trade_date
    if args.start_date is not None:
        params["start_date"] = args.start_date
    if args.end_date is not None:
        params["end_date"] = args.end_date
    if args.filing_date is not None:
        params["filing_date"] = args.filing_date
    if args.filing_start_date is not None:
        params["filing_start_date"] = args.filing_start_date
    if args.filing_end_date is not None:
        params["filing_end_date"] = args.filing_end_date
    if args.page is not None:
        params["page"] = args.page
    if args.page_size is not None:
        params["page_size"] = args.page_size
    return params


def fetch(params):
    key = _require_api_key()
    url = BASE_URL + ENDPOINT
    if params:
        url += "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={**_REQUEST_HEADERS, "FTSHARE_API_KEY": key, "Content-Type": "application/json", "X-Client-Name": "ft-claw"},
        method="GET",
    )
    try:
        with safe_urlopen(request) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        print(f"HTTP {error.code}: {error.read().decode()}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as error:
        print(f"请求失败: {error.reason}", file=sys.stderr)
        sys.exit(1)


def fetch_all(params):
    page = 1
    all_records = []
    first = None
    while True:
        page_params = dict(params)
        page_params["page"] = page
        page_params.setdefault("page_size", 500)
        payload = fetch(page_params)
        if first is None:
            first = payload
        data = payload.get("data")
        if not isinstance(data, dict):
            return payload
        records = data.get("records") or []
        all_records.extend(records)
        pages = data.get("pages") or 0
        if pages <= 0 or page >= pages or not records:
            break
        page += 1
    first["data"]["records"] = all_records
    first["data"]["pageNum"] = 1
    first["data"]["pageSize"] = len(all_records)
    first["data"]["pages"] = 1 if all_records else 0
    return first


def main():
    _require_api_key()
    parser = argparse.ArgumentParser(description="美国国会议员交易精选（固定十人精选名单）")
    parser.add_argument("--member-name", dest="member_name", default=None, help='精选议员姓名（仅匹配当前十人精选名单，规范名或历史别名，最多 128 字符）')
    parser.add_argument("--stock-code", dest="stock_code", default=None, help='美股代码，如 AAPL.US、BRK.B.US')
    parser.add_argument("--chamber", dest="chamber", default=None, choices=('house', 'senator'), help='院别：house（众议院）或 senator（参议院）')
    parser.add_argument("--owner-type", dest="owner_type", default=None, help='持有人类型，如 Self、Spouse')
    parser.add_argument("--transaction-type", dest="transaction_type", default=None, choices=('Purchase', 'Sale', 'Sale (Partial)', 'Sale (Full)', 'Exchange'), help='交易类型：Purchase / Sale / Sale (Partial) / Sale (Full) / Exchange')
    parser.add_argument("--trade-date", dest="trade_date", default=None, type=int, help='交易日（YYYYMMDD），与交易日期区间互斥')
    parser.add_argument("--start-date", dest="start_date", default=None, type=int, help='交易起日（YYYYMMDD），须与 --end-date 同传')
    parser.add_argument("--end-date", dest="end_date", default=None, type=int, help='交易止日（YYYYMMDD），须与 --start-date 同传')
    parser.add_argument("--filing-date", dest="filing_date", default=None, type=int, help='申报日（YYYYMMDD），与申报日期区间互斥')
    parser.add_argument("--filing-start-date", dest="filing_start_date", default=None, type=int, help='申报起日（YYYYMMDD），须与 --filing-end-date 同传')
    parser.add_argument("--filing-end-date", dest="filing_end_date", default=None, type=int, help='申报止日（YYYYMMDD），须与 --filing-start-date 同传')
    parser.add_argument("--page", type=int, default=None, help="页码，从 1 开始")
    parser.add_argument("--page-size", dest="page_size", type=int, default=None, help="每页记录数，取值 1～500")
    parser.add_argument("--all", action="store_true", help="自动翻页合并全部 records")
    args = parser.parse_args()
    if args.page is not None and args.page < 1:
        parser.error("--page 须大于等于 1")
    if args.page_size is not None and not (1 <= args.page_size <= 500):
        parser.error("--page-size 须在 1～500 之间")
    params = build_params(args)
    payload = fetch_all(params) if args.all else fetch(params)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
