---
name: usdark-stock-intraday
description: 查询单只暗盘标的分钟分时数据（usdark_stock_intraday，GET /api/v4/market/data/usdark/stock-intraday）。用户问暗盘分时走势、分钟价格、当日累计均价、累计成交量或累计成交额时使用。必填 --symbol，可选 --range、--days、--ts-ms；无分页，原样输出分时点数组。
---

# 暗盘分时

接口：`GET /api/v4/market/data/usdark/stock-intraday`。文档《暗盘分时》尚未发布，暂无公开在线链接。

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 暗盘分时（usdark_stock_intraday） |
| 外部接口 | `GET /api/v4/market/data/usdark/stock-intraday` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询单只暗盘标的分钟价格、当日累计均价、累计成交量和累计成交额 |
| 数据范围 | 按北京时间自然日查询，支持当日及此前 1～5 个自然日 |
| 单次限量 | 无分页，单只标的，`days` 为 1～5 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| symbol | string | 是 | 暗盘标的代码 | AAPL | 支持裸 base 代码，也兼容 `AAPLUSDT` |
| range | string | 否 | 查询范围 | Today | `Today` / `FiveDays`，大小写敏感，默认 `FiveDays`；`days` 存在时不生效 |
| days | integer | 否 | 最近自然日数 | 1 | 范围 1～5，`1` 表示当日；优先于 `range` |
| ts_ms | integer | 否 | 输出过滤起点 | 1796543220000 | Unix 毫秒时间戳；只过滤返回点，不影响当日累计起点 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`，`data` 为按时间升序排列的分时点数组。

| 字段名 | 类型 | 说明 |
|--------|------|------|
| symbol | string | 对外裸 base 代码，不含 `USDT` 后缀 |
| name_cn | string | 中文简称；缺失时为空字符串 |
| ts_ms | integer | 分钟起点，Unix 毫秒时间戳 |
| price | number | 当前分钟收盘价，USDT 计价 |
| avg_price | number / null | 当日累计均价；累计成交量为 0 时为 `null` |
| volume | number | 从北京时间当天零点开始累计的基础资产成交量 |
| turnover | number | 从北京时间当天零点开始累计的成交额，USDT 计价 |

## 4. 调用方式

```bash
python <RUN_PY> usdark-stock-intraday --symbol AAPL --range Today
python <RUN_PY> usdark-stock-intraday --symbol AAPL --days 5 --ts-ms 1796543220000
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 分时按北京时间自然日切分，累计成交量和成交额从当天 `00:00:00.000` 开始计算。
- `ts_ms` 早于当天零点时按当天零点处理，且不能晚于当前时间。
- 命令行工具原样输出完整响应，不展平或重排 `data` 数组。
