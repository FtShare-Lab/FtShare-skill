---
name: options-market-daily
description: 分页查询沪深 ETF 期权标的日成交持仓汇总（options_market_daily，GET /options/market-daily）。用户问 ETF 期权标的日成交额、成交量、认购认沽成交量、持仓量、PCR 认沽认购比率时使用。支持 --security-id、--trade-date、--start-date/--end-date、--exchange、--fields、--page、--page-size 与 --all 自动翻页。
---

# 期权标的日成交持仓汇总

接口：`GET /options/market-daily`。在线文档：[《期权标的日成交持仓汇总》](https://ftai.chat/ftshare-gateway/doc/pages/5jhn4lyw.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权标的日成交持仓汇总（options_market_daily） |
| 外部接口 | `GET /options/market-daily` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按交易日与交易所汇总沪深 ETF 期权的成交与持仓情况，返回每个标的的合约数、成交额、成交量、认购与认沽成交量、持仓量及认沽认购比率（PCR） |
| 数据范围 | 上交所（SSE）2015-02-09 起、深交所（SZSE）2019-12-23 起；仅沪深 ETF 期权，其他 6 个交易所不支持此接口 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条；未设置日期区间跨度上限，建议按需分段查询 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| security_id | string | 否 | ETF 标的代码 | `510050.SH` | 仅接受 6 位 ETF 标的代码加 `.SH` 或 `.SZ` 后缀；不接受单个期权合约代码 |
| trade_date | string | 否 | 单个交易日 | `20261218` | `YYYYMMDD` 或 `YYYY-MM-DD`；与日期区间互斥 |
| start_date | string | 否 | 起始交易日（含） | `20261201` | 可单独传入 |
| end_date | string | 否 | 结束交易日（含） | `20261218` | 可单独传入；与 `start_date` 同时传入时须满足 `start_date` 不晚于 `end_date` |
| exchange | string | 否 | 交易所过滤 | `SSE` | `SSE` 或 `SZSE`；不能单独作为过滤条件；与 `security_id` 后缀冲突时返回 400 |
| page | integer | 否 | 页码 | `1` | 从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数 | `1000` | 默认 1000，取值范围 1–10000 |
| fields | string | 否 | 逗号分隔的字段投影 | `security_id,trade_date,total_amount,put_call_vol_ratio,contract_num` | 仅支持本接口输出字段；未知、重复或空项返回 400 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`；无匹配记录时返回 `200` 空分页。

`records` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| security_id | string | ETF 标的代码，格式为 6 位代码加 `.SH` 或 `.SZ` |
| trade_date | string | 交易日，格式 `YYYYMMDD` |
| underlying_name | string / null | 标的名称（ETF 中文简称）；缺失时返回 `null` |
| exchange | string | 交易所代码：`SSE` 或 `SZSE` |
| contract_num | integer / null | 当日在市且有数据的合约数量；缺失时返回 `null` |
| total_amount | number / null | 标的当日总成交额，单位为万元；缺失时返回 `null` |
| total_vol | number / null | 标的当日总成交量，单位为张；缺失时返回 `null` |
| call_vol | number / null | 认购期权成交量，单位为张；缺失时返回 `null` |
| put_vol | number / null | 认沽期权成交量，单位为张；缺失时返回 `null` |
| put_call_vol_ratio | number / null | 认沽认购成交量比率；分母为 0 或缺失时返回 `null` |
| oi_total | number / null | 当日总持仓量，单位为张；缺失时返回 `null` |
| oi_call | number / null | 认购期权持仓量，单位为张；缺失时返回 `null` |
| oi_put | number / null | 认沽期权持仓量，单位为张；缺失时返回 `null` |
| put_call_oi_ratio | number / null | 认沽认购持仓量比率；分母为 0 或缺失时返回 `null` |

## 4. 调用方式

```bash
# 查询某交易日汇总前 5 条
python <RUN_PY> options-market-daily --trade-date 20261218 --page 1 --page-size 5

# 按标的与日期区间查询并投影字段
python <RUN_PY> options-market-daily --security-id 510050.SH --start-date 20261201 --end-date 20261218 --fields security_id,trade_date,total_amount,put_call_vol_ratio,contract_num

# 自动翻页合并全部 records
python <RUN_PY> options-market-daily --trade-date 20261218 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 至少提供 `security_id`、`trade_date`、`start_date` 或 `end_date` 之一；仅传 `exchange` 或空查询返回 400。
- `trade_date` 与 `start_date`、`end_date` 互斥；`start_date` 与 `end_date` 可单独传入，同时传入时须满足 `start_date` 不晚于 `end_date`。
- `total_amount` 单位为万元；`total_vol`、`call_vol`、`put_vol`、`oi_total`、`oi_call`、`oi_put` 单位为张。
- 数值字段为空时返回 `null`，不补 `0`；无匹配记录时返回 `200` 空分页。
- `fields` 为逗号分隔的字段投影，仅支持本接口输出字段；未知、重复或空项返回 400。
- `--all` 忽略 `--page` 指定的起始页，始终从第 1 页请求，按 `data.pages` 翻页并合并全部 `records`；首页 `data=null` 时原样返回。
