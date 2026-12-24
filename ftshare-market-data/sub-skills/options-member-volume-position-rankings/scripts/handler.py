#!/usr/bin/env python3
"""查询期权会员成交与持仓排名，返回会员明细与榜单汇总。"""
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
ENDPOINT = "/options/member-volume-position-rankings"
EXCHANGES = ("SSE", "SZSE", "DCE", "CZCE", "GFEX", "CFFEX", "SHFE", "INE")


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
    for name in ("series", "exchange", "trade_date"):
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
    parser = argparse.ArgumentParser(description="查询期权会员成交与持仓排名")
    parser.add_argument("--series", default=None,
                        help="标准排名系列（带市场后缀），如 510300.SH、SA2705.CZCE、IO2612.CFFEX；与 --exchange 只能提供一个")
    parser.add_argument("--exchange", choices=EXCHANGES, default=None,
                        help="交易所代码；与 --series 只能提供一个")
    parser.add_argument("--trade-date", dest="trade_date", default=None,
                        help="交易日 YYYYMMDD 或 YYYY-MM-DD；不传时返回该交易所最近一个可用交易日")
    args = parser.parse_args()

    if (args.series is None) == (args.exchange is None):
        parser.error("--series 与 --exchange 必须且只能提供一个")

    payload = fetch(build_params(args))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
