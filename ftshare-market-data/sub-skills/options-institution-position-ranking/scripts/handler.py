#!/usr/bin/env python3
"""分页查询沪深 ETF 期权机构持仓量排名，支持日期、标的过滤与自动翻页。"""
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
ENDPOINT = "/options/institution-position-ranking"
EXCHANGES = ("SSE", "SZSE")
DEFAULT_PAGE_SIZE = 1000
MAX_PAGE_SIZE = 10000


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
    params = {"page": args.page, "page_size": args.page_size}
    for name in ("security_id", "exchange", "trade_date", "start_date", "end_date", "fields"):
        value = getattr(args, name)
        if value is not None:
            params[name] = value
    return params


def fetch_page(params):
    request = urllib.request.Request(
        BASE_URL + ENDPOINT + "?" + urllib.parse.urlencode(params),
        headers={**_REQUEST_HEADERS, "X-Client-Name": "ft-claw"},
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


def main():
    _require_api_key()
    parser = argparse.ArgumentParser(description="分页查询沪深 ETF 期权机构持仓量排名")
    parser.add_argument("--security-id", dest="security_id", default=None,
                        help="标的 ETF 代码，如 510050.SH；仅接受 6 位代码加 .SH 或 .SZ 后缀")
    parser.add_argument("--exchange", choices=EXCHANGES, default=None,
                        help="交易所过滤：SSE 或 SZSE；不能单独作为过滤条件")
    parser.add_argument("--trade-date", dest="trade_date", default=None,
                        help="单个交易日 YYYYMMDD 或 YYYY-MM-DD；与 --start-date/--end-date 互斥")
    parser.add_argument("--start-date", dest="start_date", default=None,
                        help="起始交易日（含）；必须与 --end-date 成对传入，跨度不超过 366 天")
    parser.add_argument("--end-date", dest="end_date", default=None,
                        help="结束交易日（含）；必须与 --start-date 成对传入")
    parser.add_argument("--fields", default=None,
                        help="逗号分隔的字段投影，如 security_id,call_put,rank_no,org_name,hold_vol,total_hold_vol,vol_ratio")
    parser.add_argument("--page", type=int, default=1, help="页码，从 1 开始，默认 1")
    parser.add_argument("--page-size", dest="page_size", type=int, default=DEFAULT_PAGE_SIZE,
                        help=f"每页条数，默认 {DEFAULT_PAGE_SIZE}，最大 {MAX_PAGE_SIZE}")
    parser.add_argument("--all", action="store_true", dest="fetch_all",
                        help="从第 1 页开始自动翻页并合并 records")
    args = parser.parse_args()

    if args.page < 1:
        parser.error("--page 须大于等于 1")
    if not 1 <= args.page_size <= MAX_PAGE_SIZE:
        parser.error(f"--page-size 须在 1～{MAX_PAGE_SIZE} 之间")
    ranged = args.start_date is not None or args.end_date is not None
    if args.trade_date is not None and ranged:
        parser.error("--trade-date 与 --start-date/--end-date 互斥")
    if ranged and (args.start_date is None or args.end_date is None):
        parser.error("--start-date 与 --end-date 必须成对传入")
    if args.security_id is None and args.trade_date is None and not ranged:
        parser.error("至少提供 --security-id、--trade-date 或成对的 --start-date/--end-date 之一")

    params = build_params(args)
    if args.fetch_all:
        first = fetch_page({**params, "page": 1})
        data = first.get("data")
        if data is None:
            result = first
        else:
            records = list(data.get("records") or [])
            total_pages = int(data.get("pages") or 0)
            for page in range(2, total_pages + 1):
                page_data = fetch_page({**params, "page": page}).get("data") or {}
                records.extend(page_data.get("records") or [])
            first["data"] = {**data, "records": records, "pages": total_pages}
            result = first
    else:
        result = fetch_page(params)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
