---
name: usdark-stock-minutes
description: 查询单只暗盘标的历史分钟 K 线（usdark_stock_minutes，GET /api/v2/market/data/usdark/stock_minutes）。用户问暗盘 1/5/15/30/60 分钟 K 线、分钟开高低收、成交量或成交额时使用。必填 --symbol、--since-ts-millis、--until-ts-millis；可选 --interval-value、--adjust-kind、--limit，原样输出含 items 的分组数组。
---

# 暗盘历史分钟 K 线

接口：`GET /api/v2/market/data/usdark/stock_minutes`。文档《暗盘历史分钟K线》尚未发布，暂无公开在线链接。

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 暗盘历史分钟 K 线（usdark_stock_minutes） |
| 外部接口 | `GET /api/v2/market/data/usdark/stock_minutes` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询单只暗盘标的 1、5、15、30、60 分钟 K 线及开高低收、成交量额 |
| 数据范围 | 按 UTC 毫秒时间范围查询，起止跨度不超过 30 个北京时间自然日 |
| 单次限量 | 无分页；`limit` 为 1～1000，返回区间内最新的 N 根 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| symbol | string | 是 | 暗盘标的代码 | AAPL | 支持裸 base 代码，也兼容 `AAPLUSDT` |
| since_ts_millis | integer | 是 | 查询起点 | 1796486400000 | Unix 毫秒时间戳，按精确毫秒过滤 |
| until_ts_millis | integer | 是 | 查询终点 | 1796572800000 | Unix 毫秒时间戳，按精确毫秒过滤 |
| interval_value | integer | 否 | 分钟周期 | 1 | 仅支持 `1` / `5` / `15` / `30` / `60`，默认 1 |
| adjust_kind | string | 否 | 复权类型 | none | 仅支持 `none` 或省略，大小写不敏感 |
| limit | integer | 否 | 返回最新 N 根 | 5 | 范围 1～1000；缺省返回区间内全部 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为按标的划分的分组数组，每组包含：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| symbol | string | 对外裸 base 代码，不含 `USDT` 后缀 |
| name_cn | string | 中文简称；缺失时为空字符串 |
| total | integer | 当前分组经过 `limit` 截取后实际返回的 K 线数量 |
| items | array | 按 `ts_millis_open` 升序排列的 K 线 |

`items` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| open / high / low / close | string | 开高低收，USDT 计价，字符串保留源精度 |
| ts_millis_open | integer | K 线开始时间，Unix 毫秒时间戳 |
| ts_millis | integer | K 线结束时间，等于开始时间加周期减 1 毫秒 |
| turnover | string | 成交额，USDT 计价，字符串保留源精度 |
| volume | number | 基础资产成交量，JSON 数字，可能包含小数 |

## 4. 调用方式

```bash
python <RUN_PY> usdark-stock-minutes --symbol AAPL --since-ts-millis 1796486400000 --until-ts-millis 1796572800000 --interval-value 1 --limit 5
python <RUN_PY> usdark-stock-minutes --symbol AAPL --since-ts-millis 1796486400000 --until-ts-millis 1796572800000 --interval-value 60 --adjust-kind none
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 起止时间均按 Unix 毫秒时间戳精确过滤；查询跨度最多 30 个北京时间自然日。
- 北京时间展示需在 UTC 时间基础上加 8 小时。
- 日 K 线请使用 `usdark-stock-candlesticks` 子技能。
- 命令行工具原样输出完整响应，保留 `data` 分组及各组 `items`，不展平或重排。
