---
name: lof-realtime-minute-kline
description: 查询 LOF 当前交易日实时 1 分钟 K 线（lof_realtime_minute_kline，GET /api/v4/market/data/lof-realtime-minute-kline）。用户问 LOF 实时分钟行情、LOF 盘中走势、某只或多只 LOF 今日分钟 K 线时使用。必填 --symbols，1～20 个；无分页，原样输出按输入顺序分组的 symbol/items/total 数组。
---

# LOF实时分钟K线

接口：`GET /api/v4/market/data/lof-realtime-minute-kline`。在线文档：[《LOF实时分钟K线》](https://ftai.chat/ftshare-gateway/doc/pages/enpj04xy.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | LOF实时分钟K线（lof_realtime_minute_kline） |
| 外部接口 | `GET /api/v4/market/data/lof-realtime-minute-kline` |
| 请求方式 | GET（query 参数，`symbols` 使用逗号分隔） |
| 适用场景 | 批量获取 LOF 在当前交易日内的实时 1 分钟 K 线（开高低收、毫秒时间戳、成交量、成交额） |
| 数据范围 | 当前交易日；盘中返回截至当前时刻的已生成分钟 K 线 |
| 单次限量 | 无分页；单次最多查询 20 个标的 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| symbols | string | 是 | LOF 代码列表 | `161725.SZ,501018.SH` | 逗号分隔，至少 1 个、最多 20 个；也兼容 JSON 字符串数组格式；支持 `.SH`/`.SZ`、`.XSHG`/`.XSHE` 后缀及可推断交易所的六码裸代码 |

## 3. 响应说明

外层固定为 `code`（成功 200）/ `message`（成功 `success`）/ `data`（失败时为 `null`）。`data` 为按输入顺序返回的 LOF K 线分组数组，每项结构为 `{symbol, items, total}`：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| symbol | string | LOF 代码；响应使用标准市场后缀 |
| items | array | 该 LOF 的实时分钟 K 线列表；无行情时为空数组 |
| total | integer | `items` 中的 K 线数量 |

`items` 中每根 K 线字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| open | string | 开盘价，单位元；以字符串返回 |
| high | string | 最高价，单位元；以字符串返回 |
| low | string | 最低价，单位元；以字符串返回 |
| close | string | 收盘价，单位元；以字符串返回 |
| ts_millis | integer | K 线收盘时间戳，单位毫秒 |
| ts_millis_open | integer | K 线开盘时间戳，单位毫秒 |
| turnover | string | 成交额，单位元；以字符串返回 |
| volume | integer | 成交量 |

## 4. 调用方式

```bash
python <RUN_PY> lof-realtime-minute-kline --symbols 161725.SZ,501018.SH
python <RUN_PY> lof-realtime-minute-kline --symbols 161725.SZ 501018.SH
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `symbols` 必填，单次 1 至 20 个；CLI 支持逗号分隔或空格分隔，请求时统一以逗号分隔发送。
- 仅接受 LOF 标的；传入股票、ETF、指数或其他非 LOF 标的会返回参数错误。
- 该接口固定返回 1 分钟 K 线，不支持指定日期、时间范围、周期、复权方式或返回条数。
- 同一标的重复传入时按输入顺序返回多组结果；标的无当日行情时，该标的仍保留在结果中，但 `items` 为空、`total` 为 0。
- 无数据不等于请求失败，应同时检查 `code` 与 `data`。
