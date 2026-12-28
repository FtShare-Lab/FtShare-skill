#!/usr/bin/env python3
"""查询郑商所、大商所、上期所、能源中心、广期所商品期权逐合约每日行权数量。"""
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
ENDPOINT = "/options/exercise-daily"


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
    if args.trade_date is not None:
        params["trade_date"] = args.trade_date
    if args.start_date is not None:
        params["start_date"] = args.start_date
    if args.end_date is not None:
        params["end_date"] = args.end_date
    if args.security_id is not None:
        params["security_id"] = args.security_id
    if args.series is not None:
        params["series"] = args.series
    if args.product is not None:
        params["product"] = args.product
    if args.exchange is not None:
        params["exchange"] = args.exchange
    if args.call_put is not None:
        params["call_put"] = args.call_put
    if args.min_exercise_volume is not None:
        params["min_exercise_volume"] = args.min_exercise_volume
    if args.fields is not None:
        params["fields"] = args.fields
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
        page_params.setdefault("page_size", 1000)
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
    parser = argparse.ArgumentParser(description='期权行权日度数据')
    parser.add_argument("--trade-date", dest="trade_date", default=None, help='单个交易日（YYYYMMDD 或 YYYY-MM-DD），与区间互斥')
    parser.add_argument("--start-date", dest="start_date", default=None, help='起始交易日（含），须与 --end-date 成对传入')
    parser.add_argument("--end-date", dest="end_date", default=None, help='结束交易日（含），须与 --start-date 成对传入')
    parser.add_argument("--security-id", dest="security_id", default=None, help='商品期权合约代码，如 A2701-P-5200.DCE')
    parser.add_argument("--series", dest="series", default=None, help='期权系列，如 a2701.DCE、CJ2703.CZCE')
    parser.add_argument("--product", dest="product", default=None, help='品种代码，如 a、CJ、cu，须与日期条件同传')
    parser.add_argument("--exchange", dest="exchange", default=None, choices=('CZCE', 'DCE', 'SHFE', 'INE', 'GFEX'), help='交易所过滤，不能单独筛选')
    parser.add_argument("--call-put", dest="call_put", default=None, choices=('C', 'P'), help='方向：C（认购）或 P（认沽）')
    parser.add_argument("--min-exercise-volume", dest="min_exercise_volume", default=None, type=int, help='行权数量下限（非负整数）')
    parser.add_argument("--fields", dest="fields", default=None, help='逗号分隔字段投影')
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
