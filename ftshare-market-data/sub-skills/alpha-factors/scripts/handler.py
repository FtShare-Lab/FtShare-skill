#!/usr/bin/env python3
"""查询 Alpha101 或 Alpha191 因子数据。"""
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
ENDPOINT = "/api/v2/market/data/alpha-factors"


def _require_api_key():
    key = os.environ.get("FTSHARE_API_KEY")
    if not key:
        print("FTSHARE_API_KEY environment variable is required", file=sys.stderr)
        raise SystemExit(2)
    return key


def safe_urlopen(req_or_url, timeout=60):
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
    params = {"family": args.family}
    for key in (
        "variant", "trade_date", "start_date", "end_date",
        "symbol", "factors", "page", "page_size", "full", "format",
    ):
        value = getattr(args, key)
        if value is not None:
            params[key] = value
    return params


def fetch_raw(params):
    key = _require_api_key()
    url = BASE_URL + ENDPOINT + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={**_REQUEST_HEADERS, "FTSHARE_API_KEY": key, "Content-Type": "application/json", "X-Client-Name": "ft-claw"},
        method="GET",
    )
    try:
        with safe_urlopen(request) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        print(f"HTTP {error.code}: {error.read().decode('utf-8', 'replace')}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as error:
        print(f"请求失败: {error.reason}", file=sys.stderr)
        sys.exit(1)


def fetch(params):
    return json.loads(fetch_raw(params))


def fetch_all(params):
    page = 1
    all_records = []
    first = None
    while True:
        page_params = dict(params)
        page_params["page"] = page
        page_params.setdefault("page_size", 200)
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
    parser = argparse.ArgumentParser(description="查询 Alpha101 或 Alpha191 因子数据。")
    parser.add_argument("--family", required=True, choices=["alpha101", "alpha191"], help="因子族：alpha101 或 alpha191")
    parser.add_argument("--variant", default=None, help="数据版本，如 recommended_v1.1/recommended_v1.0/sim_v1.0")
    parser.add_argument("--trade-date", dest="trade_date", default=None, help="交易日 YYYYMMDD")
    parser.add_argument("--start-date", dest="start_date", default=None, help="区间开始日期 YYYYMMDD")
    parser.add_argument("--end-date", dest="end_date", default=None, help="区间结束日期 YYYYMMDD")
    parser.add_argument("--symbol", default=None, help="股票代码（带 .SH/.SZ/.BJ 后缀）")
    parser.add_argument("--factors", default=None, help="逗号分隔的因子字段名，或 all")
    parser.add_argument("--page", type=int, default=None, help="页码，从 1 开始")
    parser.add_argument("--page-size", dest="page_size", type=int, default=None, help="每页记录数，取值 1～2000")
    parser.add_argument("--full", choices=["true", "false", "1", "0"], default=None, help="是否忽略分页返回全量")
    parser.add_argument("--format", choices=["json", "csv"], default=None, help="输出格式：json 或 csv")
    parser.add_argument("--all", action="store_true", help="自动翻页合并全部 records（仅 JSON 模式）")
    args = parser.parse_args()

    if args.page is not None and args.page < 1:
        parser.error("--page 须大于等于 1")
    if args.page_size is not None and not (1 <= args.page_size <= 2000):
        parser.error("--page-size 须在 1～2000 之间")
    if args.all and args.format == "csv":
        parser.error("--all 不支持 --format csv")

    params = build_params(args)
    if args.format == "csv":
        sys.stdout.write(fetch_raw(params))
        return

    payload = fetch_all(params) if args.all else fetch(params)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
