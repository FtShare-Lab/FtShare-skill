---
name: options-market-monthly
description: 分页查询沪深 ETF 期权标的月成交持仓汇总（options_market_monthly，GET /options/market-monthly）。用户问 ETF 期权标的月累计成交额、成交量、月末持仓量、PCR、当月交易日数与日均成交量时使用。支持 --month、--start-month/--end-month、--security-id、--exchange、--fields、--page、--page-size 与 --all 自动翻页。
---

# 期权标的月成交持仓汇总

接口：`GET /options/market-monthly`。在线文档：[《期权标的月成交持仓汇总》](https://ftai.chat/ftshare-gateway/doc/pages/116vc44y.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权标的月成交持仓汇总（options_market_monthly） |
| 外部接口 | `GET /options/market-monthly` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按月份与交易所汇总沪深 ETF 期权的成交与持仓情况，返回每个标的的月末合约数、月累计成交额与成交量、认购与认沽成交量、月末持仓量、认沽认购比率（PCR）、当月交易日数与日均成交量 |
| 数据范围 | 上交所（SSE）2015-02 起、深交所（SZSE）2019-12 起；仅沪深 ETF 期权，其他 6 个交易所不支持此接口 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条；未设置月份区间跨度上限，建议按需分段查询 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| month | string | 否 | 单个统计月份 | `202611` | `YYYYMM`；与 `start_month`、`end_month` 互斥；不接受 `YYYY-MM` |
| start_month | string | 否 | 起始月份（含） | `202601` | `YYYYMM`；可单独传入 |
| end_month | string | 否 | 结束月份（含） | `202611` | `YYYYMM`；可单独传入；与 `start_month` 同时传入时须满足 `start_month` 不晚于 `end_month` |
| security_id | string | 否 | ETF 标的代码 | `510050.SH` | 仅接受 6 位 ETF 标的代码加 `.SH` 或 `.SZ` 后缀 |
| exchange | string | 否 | 交易所过滤 | `SSE` | `SSE` 或 `SZSE`；不能单独作为过滤条件；与 `security_id` 后缀冲突时返回 400 |
| page | integer | 否 | 页码 | `1` | 从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数 | `1000` | 默认 1000，取值范围 1–10000 |
| fields | string | 否 | 逗号分隔的字段投影 | `security_id,month,trade_days,avg_daily_vol` | 仅支持本接口输出字段；未知、重复或空项返回 400 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`；无匹配记录时返回 `200` 空分页。

`records` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| security_id | string | ETF 标的代码，格式为 6 位代码加 `.SH` 或 `.SZ` |
| month | string | 统计月份，格式 `YYYYMM` |
| underlying_name | string / null | 标的名称（ETF 中文简称）；缺失时返回 `null` |
| exchange | string | 交易所代码：`SSE` 或 `SZSE` |
| contract_num | integer / null | 月末最后一个有数据交易日的合约数量；缺失时返回 `null` |
| total_amount | number / null | 月累计成交额，单位为万元；缺失时返回 `null` |
| total_vol | number / null | 月累计成交量，单位为张；缺失时返回 `null` |
| call_vol | number / null | 认购期权月累计成交量，单位为张；缺失时返回 `null` |
| put_vol | number / null | 认沽期权月累计成交量，单位为张；缺失时返回 `null` |
| put_call_vol_ratio | number / null | 月成交量认沽认购比率；分母为 0 或缺失时返回 `null` |
| oi_total | number / null | 月末总持仓量，单位为张；缺失时返回 `null` |
| oi_call | number / null | 月末认购期权持仓量，单位为张；缺失时返回 `null` |
| oi_put | number / null | 月末认沽期权持仓量，单位为张；缺失时返回 `null` |
| put_call_oi_ratio | number / null | 月末持仓量认沽认购比率；分母为 0 或缺失时返回 `null` |
| trade_days | integer | 当月实际有数据的交易日数 |
| avg_daily_vol | number / null | 日均成交量；`trade_days` 为 0 或成交缺失时返回 `null` |

## 4. 调用方式

```bash
# 查询某月汇总前 5 条
python <RUN_PY> options-market-monthly --month 202611 --page 1 --page-size 5

# 按标的与月份区间查询并投影字段
python <RUN_PY> options-market-monthly --security-id 510050.SH --start-month 202601 --end-month 202611 --fields security_id,month,trade_days,avg_daily_vol

# 自动翻页合并全部 records
python <RUN_PY> options-market-monthly --month 202611 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 至少提供 `month`、`start_month`、`end_month` 或 `security_id` 之一；仅传 `exchange` 或空查询返回 400。
- `month` 与 `start_month`、`end_month` 互斥；`start_month` 与 `end_month` 可单独传入，同时传入时须满足 `start_month` 不晚于 `end_month`。
- 月份格式为 `YYYYMM`（6 位数字，年份 1990 至 2100，月份 1 至 12），不接受 `YYYY-MM`。
- `total_amount`、`total_vol`、`call_vol`、`put_vol` 为当月累计值；`oi_total`、`oi_call`、`oi_put`、`contract_num` 为月末最后一个有数据交易日的快照。
- `avg_daily_vol` 为 `total_vol` 除以 `trade_days`，`trade_days` 为 0 或成交缺失时返回 `null`；两个 PCR 比率分母为 0 或缺失时返回 `null`。
- `total_amount` 单位为万元；成交量与持仓量单位为张；数值字段为空时返回 `null`，不补 `0`；无匹配记录时返回 `200` 空分页。
- `--all` 忽略 `--page` 指定的起始页，始终从第 1 页请求，按 `data.pages` 翻页并合并全部 `records`；首页 `data=null` 时原样返回。
