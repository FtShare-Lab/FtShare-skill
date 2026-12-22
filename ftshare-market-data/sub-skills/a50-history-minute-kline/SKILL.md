---
name: a50-history-minute-kline
description: 查询 SGX A50 期货合约的历史分钟 K 线（a50_history_minute_kline，GET /api/v2/market/data/a50-history-minute-kline）。用户问 A50 历史分钟行情、富时中国 A50 期货历史分钟走势、CN2612 指定毫秒时间段分钟 K 线时使用。必填 --futures-code、--since-ts-millis、--until-ts-millis，可选 --market-id、--limit、--interval-value；无分页，原样输出按时间升序排列的分钟 K 线数组。
---

# A50历史分钟K线

接口：`GET /api/v2/market/data/a50-history-minute-kline`。在线文档：[《A50历史分钟K线》](https://ftai.chat/ftshare-gateway/doc/pages/luyvae4i.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | A50历史分钟K线（a50_history_minute_kline） |
| 外部接口 | `GET /api/v2/market/data/a50-history-minute-kline` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询 SGX（新加坡交易所）A50 期货合约指定毫秒时间范围内的历史 1 分钟 K 线 |
| 数据范围 | 历史 1 分钟 K 线（不含实时分钟），可查询范围以实际历史数据为准 |
| 单次限量 | 无分页；单合约；毫秒区间北京时间自然日跨度不超过 30 天；传入 `limit` 时返回区间内最新 1～1000 根 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| futures_code | string | 是 | 期货合约代码 | `CN2612` | 品种代码加 4 位年月，仅接受精确合约代码 |
| market_id | integer | 否 | 交易所编号 | `8232` | 省略时不限制 |
| since_ts_millis | integer | 是 | 开始时间戳（毫秒，闭区间） | `1797296400000` | 不得晚于 `until_ts_millis` |
| until_ts_millis | integer | 是 | 结束时间戳（毫秒，闭区间） | `1797296700000` | 与开始时间的北京时间自然日跨度不超过 30 天 |
| limit | integer | 否 | 返回区间内最新的 N 根 K 线 | `5` | 范围 1～1000；缺省返回区间内全部记录 |
| interval_value | integer | 否 | 分钟周期 | `1` | 仅支持 `1`（1 分钟 K 线）；缺省或传 `1` |

## 3. 响应说明

外层固定为 `code` / `message` / `data`，`data` 为按时间升序排列的 K 线数组，缺失分钟不补值，无记录时为空数组。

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
# 指定毫秒区间并返回最新 5 根分钟 K 线
python <RUN_PY> a50-history-minute-kline \
  --futures-code CN2612 \
  --since-ts-millis 1797296400000 \
  --until-ts-millis 1797296700000 \
  --limit 5

# 指定交易所编号
python <RUN_PY> a50-history-minute-kline \
  --futures-code CN2612 --market-id 8232 \
  --since-ts-millis 1797296400000 --until-ts-millis 1797296700000
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- SGX A50 交易日以北京时间当日 09:00 至次日 05:15 划分，跨零点夜盘分钟归属起始交易日。
- `since_ts_millis` 与 `until_ts_millis` 为 Unix 毫秒时间戳闭区间，查询跨度按北京时间自然日校验，包含起止日期最多 30 个自然日（非交易日也计入）。
- `limit` 截取区间内最新的 N 根 K 线，缺省时返回区间内全部 K 线；结果始终按时间升序排列。
- `open`、`high`、`low`、`close`、`turnover` 以十进制字符串返回，`volume` 为整数。
- 命令行工具原样输出完整响应，不展平或重排 `data` 数组。
