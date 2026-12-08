---
name: member-build-process
description: 查询单个期货会员在指定合约/日期区间的持仓变化，并结合合约行情估算每日及自然年累计盈亏。用户提到「会员建仓过程」「期货会员持仓盈亏」「会员净持仓变化」「member build process」时使用。按交易所/会员/合约过滤，可选日期区间和合约乘数，分页返回，page_size 最大 200，支持 --all 翻页。
---

# 查询期货会员建仓过程

接口：`GET /api/v2/market/data/member-build-process`。在线文档：[《会员建仓过程》](https://ftai.chat/ftshare-gateway/doc/pages/h32opb6k.md)

## 接口说明

| 项目 | 说明 |
|------|------|
| 接口名称 | 查询期货会员建仓过程 |
| 外部接口 | GET /api/v2/market/data/member-build-process |
| 请求方式 | GET |
| 适用场景 | 查询单个期货会员在指定合约和日期区间内的持仓变化，估算每日及自然年累计盈亏 |

## 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| exchange | string | 是 | 交易所代码 | `DCE` | `SHFE`/`DCE`/`CZCE` 等 |
| member_name | string | 是 | 会员主体名称 | `永安期货` | 末尾 `(代客)`、`(自营)`、`(经纪)` 及其全角形式会被去除 |
| futures_code | string | 是 | 期货合约代码，不带交易所后缀 | `a2609` | - |
| start_date | string | 否 | 起始日期 | `20260701` | 严格使用 YYYYMMDD 或 YYYY-MM-DD，默认 `20260101` |
| end_date | string | 否 | 结束日期 | `20260721` | 严格使用 YYYYMMDD 或 YYYY-MM-DD，默认当天，不得晚于今天 |
| contract_multiplier | number | 否 | 合约乘数 | `10` | 显式传入时必须是有限正数，并覆盖其他乘数来源 |
| page | integer | 否 | 页码 | `1` | 默认 1，必须大于等于 1 |
| page_size | integer | 否 | 每页条数 | `50` | 默认 50，范围 1～200 |

## 执行方式

```bash
# 查某会员某合约某区间建仓过程
python <RUN_PY> member-build-process --exchange DCE --member_name 永安期货 --futures_code a2609 --start_date 20260701 --end_date 20260721
# 指定合约乘数并自动翻页
python <RUN_PY> member-build-process --exchange SHFE --member_name 永安期货 --futures_code rb2601 --contract_multiplier 10 --all
```

`<RUN_PY>` 为主 SKILL.md 同级的 `run.py` 绝对路径。

## 响应结构

返回 `code/message/data`。有匹配数据时记录位于 `data.records`；未查询到匹配的会员排名记录时，`code=200`、`message=success`、`data=null`。存在历史排名但当前请求区间无输出时，`data` 仍为分页对象，`records` 为空数组。

### data 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| pageNum / pageSize | integer | 当前页码 / 每页条数 |
| total / pages | integer | 总记录数 / 总页数 |
| records | array | 成交持仓过程记录列表 |

### records 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| trade_date | string | 交易日 |
| exchange / futures_code / product_name | string | 交易所 / 不带交易所后缀的期货合约代码 / 品种名称 |
| member_name | string | 去除末尾席位后缀后的会员主体名称 |
| volume_rank | integer/null | 成交量排名；未进入前 20 时为 `null` |
| volume_value / volume_change | integer/null | 成交量 / 成交量变化；未进入前 20 时按展示口径输出 `0` |
| long_rank | integer/null | 多头排名；未进入前 20 时为 `null` |
| long_value / long_change | integer/null | 多头持仓量 / 变化；未进入前 20 时按展示口径输出 `0` |
| short_rank | integer/null | 空头排名；未进入前 20 时为 `null` |
| short_value / short_change | integer/null | 空头持仓量 / 变化；未进入前 20 时按展示口径输出 `0` |
| net_position | integer/null | 按展示口径计算的净持仓；两个持仓方向均未观察到时为 `0` |
| observed_side | string | 实际观察到的方向，由 `long`、`short`、`volume` 组成 |
| open_price / high_price / low_price / close_price | string/null | 当日开高低收 |
| settlement_price / pre_settlement_price | string/null | 结算价 / 前结算价 |
| volume / open_interest / open_interest_change | string/null | 合约成交量 / 持仓量 / 持仓量变化；行情不足计算时变化为 `null` |
| contract_multiplier | number/null | 实际使用的合约乘数 |
| contract_multiplier_source | string/null | 乘数来源：`request`、`futures_instrument` 或 `default` |
| estimated_net_change | integer/null | 估算净持仓变化 |
| estimated_position_cost | number/null | 估算持仓成本，不参与自然年累计盈亏 |
| estimated_daily_pnl / estimated_daily_pnl_wan | number/null | 估算当日盈亏 / 万元 |
| estimated_cumulative_pnl_year / estimated_cumulative_pnl_year_wan | number/null | 估算自然年累计盈亏 / 万元，跨自然年重新开始 |

## 注意事项

- `exchange`、`member_name`、`futures_code` 均为必填。
- 合约代码：CZCE 接受三位或四位年月码，响应返回大写四位代码；CFFEX 响应返回大写代码；其他交易所保留源格式。响应代码不带交易所后缀。
- 合约乘数按“显式请求值 → 合约信息 → 品种默认值”的优先级确定，对应来源分别为 `request`、`futures_instrument`、`default`。
- 请求和响应中的 `member_name` 均使用去除席位后缀后的会员主体名称；同一主体带不同席位后缀的记录可合并。
- 未进入前 20 时六个排名数值字段输出 `0` 是展示口径，不代表真实零成交或零持仓，对应 `rank` 仍为 `null`。
- `estimated_daily_pnl` 按上一交易日净持仓 ×（当日结算价 − 当日前结算价）× 合约乘数估算；输入不足时为 `null`。
- 自然年累计盈亏在首个可计算日前为 `null`；后续不可计算日保留该自然年已累计值，跨自然年后重新开始累计。
- `page=0`、`page_size=0` 或 `page_size>200` 属于参数错误，返回 `400`。
- 多数价格/数量字段以字符串返回，估算字段为 number；`--all` 在原响应 `data=null` 时保留 `null`，不会改写为空分页对象。
