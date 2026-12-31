---
name: congress-trades
description: 分页查询当前已收录的全部美国国会议员证券交易披露明细（fzt_congress_trades，GET /fzt/data/congress/trades）。支持按议员姓名、美股代码、院别、持有人、交易类型、交易日及申报日筛选，支持 --all 自动翻页。
---

# 美国国会议员交易披露明细

接口：`GET /fzt/data/congress/trades`。在线文档：[《美国国会议员交易披露明细》](https://ftai.chat/ftshare-gateway/doc/pages/39c4d812.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 美国国会议员交易披露明细（fzt_congress_trades） |
| 外部接口 | `GET /fzt/data/congress/trades` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按议员、证券代码、院别、持有人、交易类型、交易日或申报日查询当前已收录的全部美国国会议员证券交易披露明细（不限于固定名单）。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| member_name | string | 否 | 议员姓名（覆盖当前已收录的全部非空姓名，支持历史写法归一化） |
| stock_code | string | 否 | 美股代码，如 AAPL.US、BRK.B.US |
| chamber | string | 否 | 院别：house（众议院）或 senator（参议院） |
| owner_type | string | 否 | 持有人类型，如 Self、Spouse |
| transaction_type | string | 否 | 交易类型：Purchase / Sale / Sale (Partial) / Sale (Full) / Exchange |
| trade_date | integer | 否 | 交易日（YYYYMMDD），与交易日期区间互斥 |
| start_date | integer | 否 | 交易起日（YYYYMMDD），须与 --end-date 同传 |
| end_date | integer | 否 | 交易止日（YYYYMMDD），须与 --start-date 同传 |
| filing_date | integer | 否 | 申报日（YYYYMMDD），与申报日期区间互斥 |
| filing_start_date | integer | 否 | 申报起日（YYYYMMDD），须与 --filing-end-date 同传 |
| filing_end_date | integer | 否 | 申报止日（YYYYMMDD），须与 --filing-start-date 同传 |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> congress-trades --member-name "Nancy Pelosi" --start-date 20260101 --end-date 20261231 --page-size 3

# 自动翻页合并全部 records
python <RUN_PY> congress-trades --stock-code AAPL.US --page-size 50 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 本接口查询范围已扩展为当前已收录的全部非空议员姓名（不代表美国国会议员全体成员）；如需保持原十人精选范围，请显式传入对应的 `--member-name`。
- 至少传一个业务筛选条件，仅传分页参数时返回 HTTP 400（code=40001）。
- 每个日期区间最多 366 个自然日；单日与区间互斥。
- `--all` 始终从第 1 页开始按 `data.pages` 翻页并合并全部 `records`。
