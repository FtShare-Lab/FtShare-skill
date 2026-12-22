#!/usr/bin/env python3
"""按一个或多个美股标的批量查询各自最新一条 BBO 行情记录中的最新成交价。"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

SAFE_URLOPENER = urllib.request.build_opener()

BASE_URL = os.environ.get("FTSHARE_BASE_URL", "https://ftai.chat/ftshare-gateway").rstrip("/")
_REQUEST_HEADERS = {"FTSHARE_API_KEY": os.environ["FTSHARE_API_KEY"], "Content-Type": "application/json"} if os.environ.get("FTSHARE_API_KEY") else {}
ENDPOINT = "/api/v3/market/data/us-bbo/batch"
MAX_SYMBOLS = 20
SYMBOL_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{0,19}$")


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


def parse_symbols(raw):
    symbols = [item.strip() for item in raw.split(",") if item.strip()]
    if not symbols:
        raise ValueError("symbols 不能为空")
    if len(symbols) > MAX_SYMBOLS:
        raise ValueError(f"symbols 最多 {MAX_SYMBOLS} 个，当前 {len(symbols)} 个")
    if any(not SYMBOL_PATTERN.match(item) for item in symbols):
        raise ValueError("symbols 中每个代码须不超过 20 字符，仅含字母、数字、点、连字符且首字符为字母或数字")
    return symbols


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
    parser = argparse.ArgumentParser(description="批量查询多个美股标的最新 BBO 最新成交价")
    parser.add_argument("--symbols", required=True,
                        help="美股代码列表，逗号分隔，1～20 个，例如 AAPL,MSFT,NVDA")
    args = parser.parse_args()

    try:
        symbols = parse_symbols(args.symbols)
    except ValueError as error:
        parser.error(str(error))

    payload = fetch({"symbols": ",".join(symbols)})
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
