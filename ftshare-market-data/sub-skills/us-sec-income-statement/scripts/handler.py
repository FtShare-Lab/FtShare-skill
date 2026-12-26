#!/usr/bin/env python3
"""查询美股公司的营业收入、成本、利润和每股收益，按报表横向返回 68 个可选财务指标。"""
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
ENDPOINT = "/fzt/data/us-financials/income-statement"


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
    if args.stock_code is not None:
        params["stock_code"] = args.stock_code
    if args.fiscal_year is not None:
        params["fiscal_year"] = args.fiscal_year
    if args.report_type is not None:
        params["report_type"] = args.report_type
    if args.period_end is not None:
        params["period_end"] = args.period_end
    if args.basis is not None:
        params["basis"] = args.basis
    if args.period_end_from is not None:
        params["period_end_from"] = args.period_end_from
    if args.period_end_to is not None:
        params["period_end_to"] = args.period_end_to
    if args.filed_through is not None:
        params["filed_through"] = args.filed_through
    if args.report_currency is not None:
        params["report_currency"] = args.report_currency
    if args.revision is not None:
        params["revision"] = args.revision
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
        page_params.setdefault("page_size", 500)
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
    parser = argparse.ArgumentParser(description="美股SEC利润表")
    parser.add_argument("--stock-code", dest="stock_code", default=None, help='单个美股代码，如 AAPL.US')
    parser.add_argument("--fiscal-year", dest="fiscal_year", default=None, type=int, help='发行人财年（四位整数 1000～9999）')
    parser.add_argument("--report-type", dest="report_type", default=None, choices=('Q1', 'Q2', 'Q3', 'FY'), help='报告类型：Q1 / Q2 / Q3 / FY')
    parser.add_argument("--period-end", dest="period_end", default=None, type=int, help='精确匹配实际期末（YYYYMMDD），与期末区间互斥')
    parser.add_argument("--basis", dest="basis", default=None, choices=('year', 'quarter', 'ytd'), help='口径：year / quarter / ytd（FY 仅 year，Q1～Q3 禁 year）')
    parser.add_argument("--period-end-from", dest="period_end_from", default=None, type=int, help='期末起日（YYYYMMDD），须与 --period-end-to 同传')
    parser.add_argument("--period-end-to", dest="period_end_to", default=None, type=int, help='期末止日（YYYYMMDD），须与 --period-end-from 同传')
    parser.add_argument("--filed-through", dest="filed_through", default=None, type=int, help='SEC 提交日截止（YYYYMMDD）')
    parser.add_argument("--report-currency", dest="report_currency", default=None, help='列报币种三位大写代码，如 USD')
    parser.add_argument("--revision", dest="revision", default=None, choices=('latest', 'all'), help='申报版本：latest（默认）或 all')
    parser.add_argument("--fields", dest="fields", default=None, help='逗号分隔的财务指标列名；省略返回全部指标')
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
