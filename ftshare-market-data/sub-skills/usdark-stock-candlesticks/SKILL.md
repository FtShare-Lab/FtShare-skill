---
name: usdark-stock-candlesticks
description: 查询单只暗盘标的历史日 K 线（usdark_stock_candlesticks，GET /api/v1/market/data/usdark/stock-candlesticks）。用户问暗盘日 K、历史开高低收、日成交量或日成交额时使用。必填 --symbol、--interval-unit day、--until-ts-millis；可选 --since-ts-millis、--adjust-kind、--limit，原样输出日 K 数组。
---

# 暗盘历史日 K 线

接口：`GET /api/v1/market/data/usdark/stock-candlesticks`。文档《暗盘历史日K线》尚未发布，暂无公开在线链接。

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 暗盘历史日 K 线（usdark_stock_candlesticks） |
| 外部接口 | `GET /api/v1/market/data/usdark/stock-candlesticks` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询单只暗盘标的按北京时间自然日聚合的开高低收、成交额和成交量 |
| 数据范围 | 按北京时间自然日查询，单次跨度不超过 12 个自然月 |
| 单次限量 | 无分页；`since_ts_millis` 与 `limit` 至少提供一个，`limit` 为 1～1000 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| symbol | string | 是 | 暗盘标的代码 | AAPL | 支持裸 base 代码，也兼容 `AAPLUSDT` |
| interval_unit | string | 是 | 周期单位 | day | 一期仅支持 `day`，大小写不敏感 |
| until_ts_millis | integer | 是 | 查询终点 | 1796572800000 | Unix 毫秒时间戳，终点日期包含在查询范围内 |
| since_ts_millis | integer | 否 | 查询起点 | 1796486400000 | Unix 毫秒时间戳；与 `limit` 至少提供一个 |
| adjust_kind | string | 否 | 复权类型 | none | 仅支持 `none` 或省略，大小写不敏感 |
| limit | integer | 否 | 返回最新 N 根日 K | 5 | 范围 1～1000；与 `since_ts_millis` 至少提供一个 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`，`data` 为日 K 数组。

| 字段名 | 类型 | 说明 |
|--------|------|------|
| symbol | string | 对外裸 base 代码，不含 `USDT` 后缀 |
| name_cn | string | 中文简称；缺失时为空字符串 |
| open / high / low / close | string | 开高低收，USDT 计价，字符串保留源精度 |
| ts_millis_open | integer | 北京时间当天 `00:00:00.000` 对应的 Unix 毫秒时间戳 |
| ts_millis | integer | 北京时间当天 `23:59:59.999` 对应的 Unix 毫秒时间戳 |
| turnover | string | 成交额，USDT 计价，字符串保留源精度 |
| volume | number | 基础资产成交量，JSON 数字，可能包含小数 |

## 4. 调用方式

```bash
python <RUN_PY> usdark-stock-candlesticks --symbol AAPL --interval-unit day --until-ts-millis 1796572800000 --limit 5
python <RUN_PY> usdark-stock-candlesticks --symbol AAPL --interval-unit day --since-ts-millis 1796486400000 --until-ts-millis 1796572800000 --adjust-kind none
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 日 K 按北京时间自然日切分；起止时间的日期部分也按北京时间解释。
- 单次查询跨度最多 12 个北京时间自然月。
- 分钟级 K 线请使用 `usdark-stock-minutes` 子技能。
- 命令行工具原样输出完整响应，不展平或重排 `data` 数组。
