---
name: lof-candlesticks-batch
description: 批量查询多只 LOF 历史日/周/月/年 K 线（lof_candlesticks_batch，GET /api/v2/market/data/lof-candlesticks/batch）。用户问多只 LOF 的日/周/月/年 K 线、批量 LOF 开高低收、多只 LOF 对比 K 线时使用。必填 --symbols、--interval-unit、--until-ts-millis；--since-ts-millis 与 --limit 至少提供一个；可选 --adjust-kind。
---

# 批量LOFK线

接口：`GET /api/v2/market/data/lof-candlesticks/batch`。在线文档：[《批量LOFK线》](https://ftai.chat/ftshare-gateway/doc/pages/h6li47nc.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 批量LOFK线（lof_candlesticks_batch） |
| 外部接口 | `GET /api/v2/market/data/lof-candlesticks/batch` |
| 请求方式 | GET（query 参数，`symbols` 使用逗号分隔） |
| 适用场景 | 一次批量获取 1～20 只 LOF 的历史日/周/月/年 K 线（开高低收、成交量、成交额），支持前复权/后复权/不复权 |
| 数据范围 | 历史 K 线覆盖最早可用交易日至最新交易日 |
| 单次限量 | 无分页；`symbols` 去重后 1–20 个；`limit` 取值 1–1000；存在 `since_ts_millis` 时按周期限制跨度：`day` 不超过 12 个自然月、`week` 不超过 120 个自然月、`month` 不超过 360 个自然月、`year` 不超过 600 个自然月 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| symbols | string | 是 | LOF 代码列表，逗号分隔 | `161725.SZ,501018.SH` | 每项须带交易所后缀（`.SH`/`.SZ` 或 `.XSHG`/`.XSHE`），不带后缀的六码裸代码返回参数错误；兼容重复参数和 JSON 字符串数组格式；去重后 1–20 个 |
| interval_unit | string | 是 | 周期单位 | `day` | `day` / `week` / `month` / `year`，大小写不敏感；传入 `minute` 返回参数错误 |
| adjust_kind | string | 否 | 复权类型 | `forward` | `none`（默认，不复权）/ `forward`（前复权）/ `backward`（后复权），小写 |
| since_ts_millis | int | 否 | 开始时间戳（毫秒） | `1782748800000` | 与 `limit` 至少提供一个；不得晚于 `until_ts_millis`；跨度按周期限制 |
| until_ts_millis | int | 是 | 结束时间戳（毫秒） | `1785427200000` | - |
| limit | int | 否 | 每只标的返回条数上限 | `5` | 取值 1–1000，返回范围内最新的 N 根；不传且提供 `since_ts_millis` 时返回范围内全部数据 |

## 3. 响应说明

外层固定为 `code`（成功 200）/ `message`（成功 `success`）/ `data`（失败时为 `null`）。`data` 为按输入顺序排列的非分页分组数组，每项结构为 `{symbol, items, total}`：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| symbol | string | LOF 代码；响应统一使用 `.SH`、`.SZ` 短后缀 |
| items | array | 该标的的 K 线数组；无数据时为空数组 |
| total | integer | `items` 的 K 线条数；无数据时为 0 |

`items` 中每根 K 线字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| open | string | 开盘价，单位元 |
| high | string | 最高价，单位元 |
| low | string | 最低价，单位元 |
| close | string | 收盘价，单位元 |
| ts_millis | integer | 收盘时间戳，单位毫秒 |
| ts_millis_open | integer | 开盘时间戳，单位毫秒 |
| turnover | string | 成交额，单位元 |
| volume | integer | 成交量 |

## 4. 调用方式

```bash
python <RUN_PY> lof-candlesticks-batch --symbols 161725.SZ,501018.SH --interval-unit day --since-ts-millis 1782748800000 --until-ts-millis 1785427200000 --limit 5
python <RUN_PY> lof-candlesticks-batch --symbols 161725.SZ,501018.SH --interval-unit week --adjust-kind forward --until-ts-millis 1785427200000 --limit 10
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `symbols`、`interval_unit`、`until_ts_millis` 必填；`since_ts_millis` 与 `limit` 至少提供一个。
- 仅接受 LOF 标的；混入其他类别标的时整个请求失败，不静默过滤。
- `symbols` 中每项都必须带交易所后缀；重复标的去重后按输入顺序返回分组。
- `interval_unit` 仅支持 `day`、`week`、`month`、`year`，不支持分钟 K 线。
- 省略 `since_ts_millis` 时按 `until_ts_millis` 与 `limit` 返回最近 N 根；提供 `since_ts_millis` 时，`limit` 截取范围内最新的 N 根。
- 存在 `since_ts_millis` 时跨度上限按周期变化：`day` 12 个自然月、`week` 120 个自然月、`month` 360 个自然月、`year` 600 个自然月。
- 无数据不等于请求失败，应同时检查 `code` 与 `data`。
