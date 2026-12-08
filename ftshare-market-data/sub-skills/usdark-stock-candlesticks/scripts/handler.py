#!/usr/bin/env python3
"""查询单只暗盘标的的历史日 K 线。"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

SAFE_URLOPENER = urllib.request.build_opener()

BASE_URL = os.environ.get("FTSHARE_BASE_URL", "https://market.ft.tech/gateway").rstrip("/")
_REQUEST_HEADERS = {"FTSHARE_API_KEY": os.environ["FTSHARE_API_KEY"], "Content-Type": "application/json"} if os.environ.get("FTSHARE_API_KEY") else {}
ENDPOINT = "/api/v1/market/data/usdark/stock-candlesticks"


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
    params = {
        "symbol": args.symbol,
        "interval_unit": args.interval_unit,
        "until_ts_millis": args.until_ts_millis,
    }
    for name in ("since_ts_millis", "adjust_kind", "limit"):
        value = getattr(args, name)
        if value is not None:
            params[name] = value
    return params


def fetch(params):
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
    parser = argparse.ArgumentParser(description="查询单只暗盘标的的历史日 K 线")
    parser.add_argument("--symbol", required=True, help="暗盘标的代码，如 AAPL 或 AAPLUSDT")
    parser.add_argument("--interval-unit", dest="interval_unit", required=True,
                        type=str.lower, choices=("day",), help="周期单位，仅支持 day")
    parser.add_argument("--until-ts-millis", dest="until_ts_millis", required=True, type=int,
                        help="查询终点，Unix 毫秒时间戳")
    parser.add_argument("--since-ts-millis", dest="since_ts_millis", type=int, default=None,
                        help="查询起点，Unix 毫秒时间戳；与 limit 至少提供一个")
    parser.add_argument("--adjust-kind", dest="adjust_kind", type=str.lower, choices=("none",), default=None,
                        help="复权类型，仅支持 none 或省略")
    parser.add_argument("--limit", type=int, default=None, help="返回最新 N 根日 K，范围 1～1000")
    args = parser.parse_args()

    if args.since_ts_millis is None and args.limit is None:
        parser.error("--since-ts-millis 与 --limit 至少提供一个")
    if args.limit is not None and not 1 <= args.limit <= 1000:
        parser.error("--limit 须在 1～1000 之间")

    payload = fetch(build_params(args))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
