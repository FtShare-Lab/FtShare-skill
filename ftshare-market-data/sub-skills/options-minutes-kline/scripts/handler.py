#!/usr/bin/env python3
"""分页查询单个商品/股指期权合约历史 1 分钟 K 线。"""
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
ENDPOINT = "/options/minutes-kline"


def _require_api_key():
    key = os.environ.get("FTSHARE_API_KEY")
    if not key:
        print("FTSHARE_API_KEY environment variable is required", file=sys.stderr)
        raise SystemExit(2)
    return key


def safe_urlopen(req_or_url, timeout=30):
    url = req_or_url.full_url if isinstance(req_or_url, urllib.request.Request) else str(req_or_url)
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
    params = {"security_id": args.security_id}
    if args.trade_date is not None:
        params["trade_date"] = args.trade_date
    if args.start_date is not None:
        params["start_date"] = args.start_date
    if args.end_date is not None:
        params["end_date"] = args.end_date
    if args.exchange is not None:
        params["exchange"] = args.exchange
    if args.interval is not None:
        params["interval"] = args.interval
    if args.only_traded is not None:
        params["only_traded"] = args.only_traded
    if args.fields is not None:
        params["fields"] = args.fields
    if args.page is not None:
        params["page"] = args.page
    if args.page_size is not None:
        params["page_size"] = args.page_size
    return params


def fetch(params):
    key = _require_api_key()
    url = BASE_URL + ENDPOINT + "?" + urllib.parse.urlencode(params)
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
        page_params.setdefault("page_size", 1000)
        payload = fetch(page_params)
        if first is None:
            first = payload
        data = payload.get("data") or {}
        records = data.get("records") or []
        all_records.extend(records)
        pages = data.get("pages") or 0
        if page >= pages or not records:
            break
        page += 1
    data = dict((first or {}).get("data") or {})
    data["pageNum"] = 1
    data["pageSize"] = len(all_records)
    data["total"] = len(all_records)
    data["pages"] = 1 if all_records else 0
    data["records"] = all_records
    result = dict(first or {})
    result["data"] = data
    return result


def main():
    parser = argparse.ArgumentParser(description="分页查询单个商品/股指期权合约历史 1 分钟 K 线。")
    parser.add_argument("--security-id", dest="security_id", required=True, help="期权合约代码，如 IO2701-C-4200.CFX")
    parser.add_argument("--trade-date", dest="trade_date", default=None, help="单个交易日 YYYYMMDD 或 YYYY-MM-DD")
    parser.add_argument("--start-date", dest="start_date", default=None, help="起始交易日 YYYYMMDD 或 YYYY-MM-DD")
    parser.add_argument("--end-date", dest="end_date", default=None, help="结束交易日 YYYYMMDD 或 YYYY-MM-DD")
    parser.add_argument("--exchange", default=None, help="交易所代码：CFFEX/SHFE/DCE/CZCE/GFEX/INE")
    parser.add_argument("--interval", default=None, help="K 线周期，默认 1min（可选 1min/1m）")
    parser.add_argument("--only-traded", dest="only_traded", choices=["true", "false"], default=None, help="是否只返回有成交分钟")
    parser.add_argument("--fields", default=None, help="逗号分隔字段投影")
    parser.add_argument("--page", type=int, default=None, help="页码，从 1 开始")
    parser.add_argument("--page-size", dest="page_size", type=int, default=None, help="每页记录数，取值 1～10000")
    parser.add_argument("--all", action="store_true", help="自动翻页合并全部 records")
    args = parser.parse_args()
    if args.page is not None and args.page < 1:
        parser.error("--page 须大于等于 1")
    if args.page_size is not None and not (1 <= args.page_size <= 10000):
        parser.error("--page-size 须在 1～10000 之间")
    params = build_params(args)
    payload = fetch_all(params) if args.all else fetch(params)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
