---
name: options-daily-kline
description: 分页查询 8 个交易所的期权日线行情（options_daily，GET /options/daily-kline）。用户问 ETF 期权、股指期权或商品期权的日线行情、某交易日全部期权收盘/结算/持仓量、某合约历史日线时使用。支持 --security-id、--trade-date、--start-date/--end-date、--exchange、--fields、--page、--page-size 与 --all 自动翻页。
---

# 期权日线行情

接口：`GET /options/daily-kline`。在线文档：[《期权日线行情》](https://ftai.chat/ftshare-gateway/doc/pages/7utwl06n.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权日线行情（options_daily） |
| 外部接口 | `GET /options/daily-kline` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询上交所、深交所 ETF 期权，中金所股指期权及商品期权日线行情 |
| 数据范围 | 8 个交易所按交易日每合约一条记录；起始交易日以上交所 2015-02-09 起为最早 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条；日期区间跨度不超过 366 天 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| security_id | string | 否 | 合约代码，带交易所后缀 | `10011425.SH` | 与 `trade_date` 或日期区间至少提供一项 |
| trade_date | string | 否 | 单个交易日 | `20261218` | 支持 `YYYY-MM-DD`；与日期区间互斥 |
| start_date | string | 否 | 起始交易日（含） | `20261201` | 必须与 `end_date` 成对传入，跨度不超过 366 天 |
| end_date | string | 否 | 结束交易日（含） | `20261218` | 必须与 `start_date` 成对传入 |
| exchange | string | 否 | 交易所过滤 | `SSE` | `SSE` / `SZSE` / `CFFEX` / `SHFE` / `DCE` / `CZCE` / `GFEX` / `INE`；不能单独作为过滤条件 |
| fields | string | 否 | 逗号分隔的字段投影 | `security_id,symbol,trade_date,close,settle,oi` | 仅支持本接口输出字段；未知、重复或空项返回 400 |
| page | integer | 否 | 页码 | `1` | 从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数 | `1000` | 默认 1000，范围 1～10000 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`；无记录时 `pages=0` 且 `records=[]`。

`records` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| security_id | string | 合约代码，带交易所规范后缀 |
| symbol | string | 交易所合约代码，不带市场后缀，如 `510050C2612A02800` |
| name | string / null | 合约名称，缺失时返回 `null` |
| trade_date | string | 交易日，格式 `YYYYMMDD` |
| exchange | string | 交易所代码 |
| pre_settle | number / null | 昨结算价 |
| pre_close | number / null | 昨收盘价；仅上交所、深交所有值，其余返回 `null` |
| open | number / null | 开盘价 |
| high | number / null | 最高价 |
| low | number / null | 最低价 |
| close | number / null | 收盘价 |
| settle | number / null | 结算价 |
| vol | number / null | 成交量；沪深交易所单位为张，其他为手 |
| amount | number / null | 成交额，单位统一为万元 |
| oi | number / null | 持仓量；沪深交易所单位为张，其他为手 |

## 4. 调用方式

```bash
# 查询某交易日上交所期权前 5 条
python <RUN_PY> options-daily-kline --trade-date 20261218 --exchange SSE --page 1 --page-size 5

# 按合约查询历史日线并投影字段
python <RUN_PY> options-daily-kline --security-id 10011425.SH --start-date 20261201 --end-date 20261218 --fields security_id,symbol,trade_date,close,settle,oi

# 自动翻页合并全部 records
python <RUN_PY> options-daily-kline --trade-date 20261218 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 至少提供 `security_id`、`trade_date` 或成对的 `start_date` 与 `end_date` 之一；仅传 `exchange` 或空查询返回 400。
- `trade_date` 与 `start_date`、`end_date` 互斥；`start_date` 与 `end_date` 必须同时传入，且两个日期的自然日差不超过 366 天。
- `security_id` 必须带交易所后缀（`.SH`、`.SZ`、`.CFX`、`.ZCE`、`.ZCE2`、`.SHF`、`.DCE`、`.GFE`、`.GFE2`、`.INE`）；`.ZCE2` 与 `.GFE2` 仅作为输入别名。
- 数值字段为空时返回 `null`，不补 `0`；未匹配到记录时返回 200 空分页。
- `--all` 忽略 `--page` 指定的起始页，始终从第 1 页请求，按 `data.pages` 翻页，并在原响应信封的 `data.records` 中合并全部记录；首页 `data=null` 时原样返回。
