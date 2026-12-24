#!/usr/bin/env python3
"""分页查询暗盘标的目录，支持市场、代码前缀过滤与自动翻页。"""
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
ENDPOINT = "/api/v1/market/data/usdark/symbols"
DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 200
MARKETS = ("EQUITY", "HK_EQUITY", "KR_EQUITY", "TW_EQUITY", "CN_EQUITY", "COMMODITY", "FX", "PREMARKET")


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
    for name in ("market", "q"):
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
    parser = argparse.ArgumentParser(description="分页查询暗盘标的目录")
    parser.add_argument("--page", type=int, default=1, help="页码，从 1 开始，默认 1")
    parser.add_argument("--page-size", dest="page_size", type=int, default=DEFAULT_PAGE_SIZE,
                        help=f"每页条数，默认 {DEFAULT_PAGE_SIZE}，最大 {MAX_PAGE_SIZE}")
    parser.add_argument("--market", choices=MARKETS, default=None, help="市场分类过滤")
    parser.add_argument("--q", default=None, help="按对外 symbol 前缀搜索，大小写不敏感")
    parser.add_argument("--all", action="store_true", dest="fetch_all", help="从第 1 页开始自动翻页并合并 items")
    args = parser.parse_args()

    if args.page < 1:
        parser.error("--page 须大于等于 1")
    if not 1 <= args.page_size <= MAX_PAGE_SIZE:
        parser.error(f"--page-size 须在 1～{MAX_PAGE_SIZE} 之间")

    params = build_params(args)
    if args.fetch_all:
        first = fetch_page({**params, "page": 1})
        data = first.get("data")
        if data is None:
            result = first
        else:
            items = list(data.get("items") or [])
            total_pages = int(data.get("total_pages", 1))
            for page in range(2, total_pages + 1):
                page_data = fetch_page({**params, "page": page}).get("data") or {}
                items.extend(page_data.get("items") or [])
            first["data"] = {**data, "items": items, "total_pages": total_pages}
            result = first
    else:
        result = fetch_page(params)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
