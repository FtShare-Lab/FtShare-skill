---
name: a50-realtime-minute-kline
description: 查询 SGX A50 期货合约当前 SGX 交易日的实时分钟 K 线（a50_realtime_minute_kline，GET /api/v4/market/data/a50-realtime-minute-kline）。用户问 A50 实时分钟行情、富时中国 A50 期货盘中走势、CN2612 实时分钟 K 线时使用。必填 --futures-code，可选 --market-id；无分页，原样输出按时间升序排列的分钟 K 线数组。
---

# A50实时分钟K线

接口：`GET /api/v4/market/data/a50-realtime-minute-kline`。在线文档：[《A50实时分钟K线》](https://ftai.chat/ftshare-gateway/doc/pages/lydukh9q.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | A50实时分钟K线（a50_realtime_minute_kline） |
| 外部接口 | `GET /api/v4/market/data/a50-realtime-minute-kline` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询 SGX（新加坡交易所）A50 期货合约当前 SGX 交易日的实时分钟 K 线 |
| 数据范围 | 当前 SGX 交易日（北京时间当日 09:00 至次日 05:15）截至请求时刻的已生成分钟 |
| 单次限量 | 无分页；单合约；返回当前 SGX 交易日全部可用分钟 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| futures_code | string | 是 | 期货合约代码 | `CN2612` | 品种代码加 4 位年月，仅接受精确合约代码 |
| market_id | integer | 否 | 交易所编号 | `8232` | 省略时不限制 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`，`data` 为按分钟升序排列的 K 线数组，缺失分钟不补值，无记录时为空数组。

| 字段名 | 类型 | 说明 |
|--------|------|------|
| futures_code | string | 期货合约代码，例如 `CN2612` |
| product_code | string | 期货品种代码，例如 `CN` |
| market_id | integer | 交易所编号，例如 `8232` |
| trade_date | integer | 所属 SGX 交易日，格式 `YYYYMMDD`；09:00 前的夜盘分钟归起始交易日 |
| minute | string | 北京时间分钟结束时刻，格式 `YYYY-MM-DD HH:MM` |
| ts_ms | integer | 分钟结束时刻的 Unix 毫秒时间戳 |
| ts_open_ms | integer | 分钟开始时刻的 Unix 毫秒时间戳 |
| open | string | 开盘价，十进制字符串 |
| high | string | 最高价，十进制字符串 |
| low | string | 最低价，十进制字符串 |
| close | string | 收盘价，十进制字符串 |
| turnover | string | 成交额，十进制字符串 |
| volume | integer | 成交量 |

## 4. 调用方式

```bash
python <RUN_PY> a50-realtime-minute-kline --futures-code CN2612
python <RUN_PY> a50-realtime-minute-kline --futures-code CN2612 --market-id 8232
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 仅查询当前 SGX 交易日，服务端按北京时间请求时刻自动确定交易日与返回范围。
- SGX A50 交易日以北京时间当日 09:00 至次日 05:15 划分，跨零点夜盘分钟归属起始交易日。
- `open`、`high`、`low`、`close`、`turnover` 以十进制字符串返回，`volume` 为整数。
- 命令行工具原样输出完整响应，不展平或重排 `data` 数组。
