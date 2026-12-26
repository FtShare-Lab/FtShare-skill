#!/usr/bin/env python3
"""按分类或链名浏览产业链目录，也可展开一条链的节点、父节点、所属环节和行业路径。"""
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
ENDPOINT = "/fzt/data/supply-chain/chains"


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
    if args.view is not None:
        params["view"] = args.view
    if args.category_name is not None:
        params["category_name"] = args.category_name
    if args.chain_name is not None:
        params["chain_name"] = args.chain_name
    if args.segment is not None:
        params["segment"] = args.segment
    if args.snapshot_date is not None:
        params["snapshot_date"] = args.snapshot_date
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
    parser = argparse.ArgumentParser(description="产业链目录与节点")
    parser.add_argument("--view", dest="view", default=None, choices=('list', 'nodes'), help='模式：list（默认，目录）或 nodes（链内节点）')
    parser.add_argument("--category-name", dest="category_name", default=None, help='目录分类名称精确匹配（list 模式）')
    parser.add_argument("--chain-name", dest="chain_name", default=None, help='产业链全名（nodes 必填，list 可选）')
    parser.add_argument("--segment", dest="segment", default=None, help='环节过滤（仅 nodes 模式）')
    parser.add_argument("--snapshot-date", dest="snapshot_date", default=None, type=int, help='图谱快照日（YYYYMMDD）')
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
