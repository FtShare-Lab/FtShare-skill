#!/usr/bin/env python3
"""查询单只 LOF 历史日/周/月/年 K 线。"""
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
ENDPOINT = "/api/v1/market/data/lof-candlesticks"

INTERVAL_UNITS = ("day", "week", "month", "year")
ADJUST_KINDS = ("none", "forward", "backward")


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
        "since_ts_millis": args.since_ts_millis,
        "until_ts_millis": args.until_ts_millis,
    }
    if args.adjust_kind != "none":
        params["adjust_kind"] = args.adjust_kind
    if args.limit is not None:
        params["limit"] = args.limit
    return params


def fetch(params):
    key = _require_api_key()
    request = urllib.request.Request(
        BASE_URL + ENDPOINT + "?" + urllib.parse.urlencode(params),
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


def main():
    _require_api_key()
    parser = argparse.ArgumentParser(description="查询单只 LOF 历史日/周/月/年 K 线")
    parser.add_argument("--symbol", required=True,
                        help="LOF 代码，如 161725.SZ、501018.SH；支持 .SH/.SZ、.XSHG/.XSHE 后缀及可推断交易所的六码裸代码")
    parser.add_argument("--interval-unit", dest="interval_unit", required=True,
                        type=str.lower, choices=INTERVAL_UNITS,
                        help="K 线周期：day/week/month/year（不支持 minute）")
    parser.add_argument("--adjust-kind", dest="adjust_kind", default="none",
                        type=str.lower, choices=ADJUST_KINDS,
                        help="复权：none（默认，不复权）/forward（前复权）/backward（后复权）")
    parser.add_argument("--since-ts-millis", dest="since_ts_millis", required=True, type=int,
                        help="开始时间戳（毫秒）；与结束时间跨度不超过 12 个自然月")
    parser.add_argument("--until-ts-millis", dest="until_ts_millis", required=True, type=int,
                        help="结束时间戳（毫秒）")
    parser.add_argument("--limit", type=int, default=None,
                        help="返回范围内最新的 N 根；不传时返回范围内全部数据")
    args = parser.parse_args()

    if args.since_ts_millis > args.until_ts_millis:
        parser.error("--since-ts-millis 不得晚于 --until-ts-millis")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit 须大于等于 1")

    payload = fetch(build_params(args))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
