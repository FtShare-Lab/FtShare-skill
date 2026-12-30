---
name: options-member-volume-position-rankings
description: 查询期权会员成交与持仓排名（options_member_volume_position_rankings，GET /options/member-volume-position-rankings）。用户问期权会员成交量排名、多头/空头持仓排名、期货公司期权席位排名、某交易日或某系列期权会员明细与榜单汇总时使用。必填 --series 或 --exchange 二选一，可选 --trade-date；无分页，原样输出含 items 与 summaries 的完整响应。
---

# 期权会员成交持仓排名

接口：`GET /options/member-volume-position-rankings`。在线文档：[《期权会员成交持仓排名》](https://ftai.chat/ftshare-gateway/doc/pages/ngfauaqx.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权会员成交持仓排名（options_member_volume_position_rankings） |
| 外部接口 | `GET /options/member-volume-position-rankings` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询中金所、郑商所、广期所期权会员的成交量、多头持仓与空头持仓排名 |
| 数据范围 | 按交易日查询；当前有数据的交易所为 CFFEX、CZCE、GFEX，可用日期自 2026-12-15 起；不传 `trade_date` 时返回最近一个可用交易日 |
| 单次限量 | 不分页；单次最多返回 100000 条会员明细记录 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| series | string | 否 | 标准排名系列（带市场后缀） | `HO2612.CFFEX` | 与 `exchange` 必须且只能提供一个；不要传单个期权合约代码 |
| exchange | string | 否 | 交易所代码 | `CFFEX` | `SSE` / `SZSE` / `DCE` / `CZCE` / `GFEX` / `CFFEX` / `SHFE` / `INE`；与 `series` 必须且只能提供一个 |
| trade_date | string | 否 | 交易日 | `20261218` | 支持 `YYYY-MM-DD`，响应统一为 `YYYYMMDD`；不传时返回最近一个可用交易日 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为会员排名对象，包含 `trade_date`、`exchange`、`opt_type`、`unit`、`items`、`summaries` 与可选的 `empty_reason`。

`items` 元素（会员明细）：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| series | string | 标准排名系列 |
| call_put | string | 方向：`C`、`P` 或 `ALL`（中金所合并榜） |
| metric | string | 指标：`volume`、`long` 或 `short` |
| rank | integer | 榜内名次，从 1 开始 |
| member_id | string / null | 会员编号，保留前导零；无数据时返回 `null` |
| member_name | string | 会员展示简称 |
| qty | integer | 指标数量，保留真实的 `0` |
| qty_chg | integer / null | 指标数量增减 |

`summaries` 元素（榜单汇总）：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| series | string | 标准排名系列 |
| call_put | string | 方向：`C`、`P` 或 `ALL` |
| metric | string | 指标：`volume`、`long` 或 `short` |
| level | string | 榜单层级：`underlying`、`product` 或 `series` |
| scope | string | 统计口径：`bilateral` 或 `single_side` |
| ranked_count | integer | 榜单中的会员行数，允许为 `0` |
| top_total | integer | 榜单内数量合计 |
| top_change | integer / null | 榜单内数量增减合计 |
| market_total | integer / null | 市场总量 |
| source | string | 汇总来源：`official` 或 `derived` |

## 4. 调用方式

```bash
# 按交易所查询指定交易日
python <RUN_PY> options-member-volume-position-rankings --exchange CFFEX --trade-date 20261218

# 按排名系列查询
python <RUN_PY> options-member-volume-position-rankings --series SA2705.CZCE --trade-date 20261218

# 不传交易日，返回最近一个可用交易日
python <RUN_PY> options-member-volume-position-rankings --exchange GFEX
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `series` 与 `exchange` 必须且只能提供一个。
- 当前有数据的交易所：中金所（`CFFEX`）、郑商所（`CZCE`）、广期所（`GFEX`）；大商所（`DCE`）、上期所（`SHFE`）、能源中心（`INE`）返回 200 空结果且 `empty_reason=not_disclosed`；上交所（`SSE`）、深交所（`SZSE`）暂无数据返回 503。
- `series` 后缀大小写不敏感，兼容交易所全称及短后缀/别名 `.ZCE`/`.ZCE2`/`.GFE`/`.GFE2`/`.CFX`/`.SHF`（查询与响应统一归一为交易所全称，ETF 保持 `.SH`/`.SZ`）；品种榜与月份榜为不同层级，不做合并。
- 指定日期早于 2026-12-15 返回 200 且 `empty_reason=out_of_coverage`；休市日返回 200 且 `empty_reason=non_trading_day`。
- 指定日期无数据时 `items` 与 `summaries` 为空数组，并可能返回 `empty_reason`：`not_disclosed`、`non_trading_day` 或 `out_of_coverage`。
- 命令行工具原样输出完整响应，不展平 `items` 或丢弃 `summaries`。
