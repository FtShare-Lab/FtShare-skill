#!/usr/bin/env python3
"""查询 SGX A50 期货合约的历史分钟 K 线。"""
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
ENDPOINT = "/api/v2/market/data/a50-history-minute-kline"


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
        "futures_code": args.futures_code,
        "since_ts_millis": args.since_ts_millis,
        "until_ts_millis": args.until_ts_millis,
    }
    for name in ("market_id", "limit", "interval_value"):
        value = getattr(args, name)
        if value is not None:
            params[name] = value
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
    parser = argparse.ArgumentParser(description="查询 SGX A50 期货合约的历史分钟 K 线")
    parser.add_argument("--futures-code", dest="futures_code", required=True,
                        help="期货合约代码，品种代码加 4 位年月，例如 CN2612")
    parser.add_argument("--market-id", dest="market_id", type=int, default=None,
                        help="交易所编号，例如 8232；省略时不限制")
    parser.add_argument("--since-ts-millis", dest="since_ts_millis", type=int, required=True,
                        help="开始 Unix 毫秒时间戳，闭区间")
    parser.add_argument("--until-ts-millis", dest="until_ts_millis", type=int, required=True,
                        help="结束 Unix 毫秒时间戳，闭区间；与开始时间的北京时间自然日跨度不超过 30 天")
    parser.add_argument("--limit", type=int, default=None,
                        help="返回区间内最新的 N 根 K 线，范围 1～1000；缺省返回范围内全部记录")
    parser.add_argument("--interval-value", dest="interval_value", type=int, choices=(1,), default=None,
                        help="分钟周期，仅支持 1（1 分钟 K 线）；缺省或传 1")
    args = parser.parse_args()

    if args.limit is not None and not 1 <= args.limit <= 1000:
        parser.error("--limit 须在 1～1000 之间")
    if args.since_ts_millis > args.until_ts_millis:
        parser.error("--since-ts-millis 不得晚于 --until-ts-millis")

    payload = fetch(build_params(args))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
