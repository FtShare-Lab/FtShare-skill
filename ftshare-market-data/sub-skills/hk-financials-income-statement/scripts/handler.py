#!/usr/bin/env python3
"""分页查询港股利润表。"""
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
ENDPOINT = "/fzt/data/hk-financials/income-statement"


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
    params = {}
    for key in (
        "stock_code", "fiscal_year", "announcement_type", "period_end", "basis",
        "period_end_from", "period_end_to", "filed_through", "report_currency",
        "revision", "fields", "page", "page_size",
    ):
        value = getattr(args, key)
        if value is not None:
            params[key] = value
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
        page_params.setdefault("page_size", 500)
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
    parser = argparse.ArgumentParser(description="分页查询港股利润表。")
    parser.add_argument("--stock-code", dest="stock_code", default=None, help="五位港股代码加 .HK，如 00700.HK")
    parser.add_argument("--fiscal-year", dest="fiscal_year", type=int, default=None, help="财年（1000～9999）")
    parser.add_argument("--announcement-type", dest="announcement_type", default=None, help="annual/annual_revised/interim/quarterly")
    parser.add_argument("--period-end", dest="period_end", type=int, default=None, help="精确期末 YYYYMMDD")
    parser.add_argument("--basis", dest="basis", default=None, help="期间口径：year/interim/quarter/ytd")
    parser.add_argument("--period-end-from", dest="period_end_from", type=int, default=None, help="期末区间下界 YYYYMMDD")
    parser.add_argument("--period-end-to", dest="period_end_to", type=int, default=None, help="期末区间上界 YYYYMMDD")
    parser.add_argument("--filed-through", dest="filed_through", type=int, default=None, help="披露截止日 YYYYMMDD")
    parser.add_argument("--report-currency", dest="report_currency", default=None, help="列报币种，如 CNY/HKD/USD")
    parser.add_argument("--revision", dest="revision", default=None, help="latest 或 all")
    parser.add_argument("--fields", dest="fields", default=None, help="逗号分隔的财务指标名")
    parser.add_argument("--page", type=int, default=None, help="页码，从 1 开始")
    parser.add_argument("--page-size", dest="page_size", type=int, default=None, help="每页记录数，取值 1～500")
    parser.add_argument("--all", action="store_true", help="自动翻页合并全部 records")
    args = parser.parse_args()
    if args.page is not None and args.page < 1:
        parser.error("--page 须大于等于 1")
    if args.page_size is not None and not (1 <= args.page_size <= 500):
        parser.error("--page-size 须在 1～500 之间")
    params = build_params(args)
    payload = fetch_all(params) if args.all else fetch(params)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
