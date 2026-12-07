---
name: abnormal-trading-details-full
description: 查询指定交易日的龙虎榜个股全量明细（abnormal_trading_details_full，GET /api/v1/market/data/abnormal-trading-details-full）。按股票与上榜原因组返回行情、组级榜总额及买入/卖出前五席位；同一股票可因不同原因返回多行。支持 --trade-date、--stock-code、分页与 --all。
---

# 龙虎榜个股全量明细

接口：`GET /api/v1/market/data/abnormal-trading-details-full`。

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 龙虎榜个股全量明细（abnormal_trading_details_full） |
| 外部接口 | `GET /api/v1/market/data/abnormal-trading-details-full` |
| 请求方式 | GET |
| 适用场景 | 按交易日查询龙虎榜股票原因组、行情指标、组级榜总额与买卖前五席位 |
| 数据范围 | 按交易日查询；沪深自 2017-01-03 起，北交所自 2021-11-15 起 |
| 单次限量 | 分页，`page_size` 默认 50、最大 200 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| trade_date | string | 是 | 交易日期 | 20261202 | `YYYYMMDD`，兼容 `YYYY-MM-DD`；缺失或格式非法返回参数错误 |
| stock_code | string | 否 | 股票代码 | 600127.SH | 六位代码可带 `.SH` / `.SZ` / `.BJ` 后缀，也可传裸码 |
| page | integer | 否 | 页码 | 1 | 从 1 开始，默认 1；小于 1 时服务端按 1 处理 |
| page_size | integer | 否 | 每页条数 | 50 | 默认 50，范围 1～200；超过 200 时服务端按 200 处理 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象：`pageNum` / `pageSize` / `total` / `pages` / `records`。

`records` 按“股票 × 原因组”返回，同一股票同日可能有多行：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| stock_code | string | 股票代码，带 `.SH` / `.SZ` / `.BJ` 后缀 |
| stock_name | string / null | 股票名称 |
| trade_date | string | 交易日 `YYYYMMDD` |
| group_id | integer | 同一股票同日原因组序号，从 1 开始 |
| group_type | string | `daily` / `multi_day` / `severe` / `unknown` |
| reasons | array | 组内上榜原因，交易所口径原文 |
| change_rate | number / null | 涨跌幅，百分比单位 |
| close | string / null | 收盘价，单位元 |
| turnover | string / null | 当日成交额，单位元 |
| more_turnover | string / null | 最近 3 个上榜交易日成交额合计，单位元；北交所当前为 `null` |
| listing_streak_days | integer | 连续上榜交易日数；本轮首日为 0 |
| is_listing_streak | boolean | 前一交易日也在龙虎榜上时为 `true` |
| tradable_a_market_cap | string / null | A 股流通市值，单位元 |
| market_cap | string / null | 总市值，单位元 |
| amplitude | number / null | 振幅，百分比单位 |
| turnover_rate | number / null | 换手率，百分比单位 |
| buy_total | string / null | 组级榜单买入总额，单位元；当前为 `null` |
| sell_total | string / null | 组级榜单卖出总额，单位元；当前为 `null` |
| net_buy | string / null | 组级榜单净买入，单位元；当前为 `null` |
| top_buyers | array | 买入金额前五席位 |
| top_sellers | array | 卖出金额前五席位 |

`top_buyers` / `top_sellers` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| seat_name | string | 席位名称 |
| seat_type | string | `institution` / `northbound` / `broker` / `individual` |
| buy | string | 买入金额，单位元 |
| sell | string | 卖出金额，单位元 |
| net | string | 净买入金额，单位元，等于 `buy - sell` |

## 4. 调用方式

```bash
# 查询指定交易日全量明细分页
python <RUN_PY> abnormal-trading-details-full --trade-date 20261202 --page 1 --page-size 50

# 筛选单只股票
python <RUN_PY> abnormal-trading-details-full --trade-date 20261202 --stock-code 600127.SH

# 自动翻页取全量
python <RUN_PY> abnormal-trading-details-full --trade-date 20261202 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 非交易日、未来日期、早于数据范围或当日无数据时，返回 `200` 且 `records` 为空数组。
- 金额字段均为字符串，单位元；组级金额通常保留 4 位小数，席位金额可能省略尾零。
- `listing_streak_days` 首日为 0；`is_listing_streak=true` 等价于 `listing_streak_days > 0`。
- `top_buyers` / `top_sellers` 最多 5 条；严重异常组可能少于 5 条或为空数组。
- `--all` 输出聚合结构 `{"records": [...], "pages": N, "total": M}`，不再保留逐页信封。
