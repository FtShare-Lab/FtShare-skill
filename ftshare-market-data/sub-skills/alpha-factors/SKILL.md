---
name: alpha-factors
description: 查询 Alpha101 或 Alpha191 因子数据（market_v2_alpha_factors，GET /api/v2/market/data/alpha-factors），支持按交易日全市场/多股或按单股同年区间查询，支持推荐版/模拟版、因子子集、分页、全量、JSON 与 CSV 输出。
---

# Alpha101与Alpha191因子数据

接口：`GET /api/v2/market/data/alpha-factors`。在线文档：[《Alpha101与Alpha191因子数据》](https://ftai.chat/ftshare-gateway/doc/pages/lgu8kvcm.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | Alpha101与Alpha191因子数据（alpha_factors） |
| 外部接口 | `GET /api/v2/market/data/alpha-factors` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询 Alpha101（`alpha101_001`～`alpha101_101`）或 Alpha191（`alpha191_001`～`alpha191_191`）因子数据，覆盖 2016-01-04 至最新可用交易日，T 日 20:00 左右更新。 |
| 套餐归属 | 基础版 |
| 单次限量 | 缺省返回全部记录；传入 `--page` 或 `--page-size` 时启用分页，默认 `page=1`、`page_size=200`，最大 `2000`；`--full true` 时忽略分页返回全量 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| family | string | 是 | 因子族：`alpha101` 或 `alpha191` |
| variant | string | 否 | 数据版本；alpha101 默认 `recommended_v1.1`，alpha191 默认 `recommended_v1.0`，模拟版均为 `sim_v1.0` |
| trade_date | string | 否 | 按天查询交易日 `YYYYMMDD`，与区间互斥 |
| start_date | string | 否 | 区间开始日期 `YYYYMMDD`，须与 `--end-date` 同传且位于同一年 |
| end_date | string | 否 | 区间结束日期 `YYYYMMDD`，须与 `--start-date` 同传且位于同一年 |
| symbol | string | 否 | 股票代码（带 `.SH`/`.SZ`/`.BJ` 后缀）；按天查询支持逗号分隔多个代码，区间查询必传且仅一个 |
| factors | string | 否 | 逗号分隔的因子字段名；不传或 `all` 返回全部因子列 |
| page | integer | 否 | 页码，从 1 开始；传入后启用分页 |
| page_size | integer | 否 | 每页数量，取值 `1～2000`，默认 `200`；传入后启用分页 |
| full | string | 否 | `true`/`1` 忽略分页返回全量；`false`/`0` 按普通分页规则处理 |
| format | string | 否 | 输出格式：`json`（默认）或 `csv` |

## 3. 响应说明

- `format=json`（默认）：外层固定为 `code` / `message` / `data`，`data` 含 `family`、`variant`、`pageNum`、`pageSize`、`total`、`pages`、`records`。
- `format=csv`：原样输出不带外层信封的 UTF-8 CSV 文本。
- 缺少因子值或非有限浮点时，JSON 中为 `null`，CSV 中为空字段。

## 4. 调用方式

```bash
python <RUN_PY> alpha-factors --family alpha101 --variant recommended_v1.1 --trade-date 20261225 --symbol 000001.SZ --factors alpha101_001

# 同年区间查询
python <RUN_PY> alpha-factors --family alpha101 --start-date 20261222 --end-date 20261225 --symbol 000001.SZ --factors alpha101_001

# CSV 输出
python <RUN_PY> alpha-factors --family alpha101 --trade-date 20261225 --symbol 000001.SZ --factors alpha101_001 --format csv

# 自动翻页合并全部 records
python <RUN_PY> alpha-factors --family alpha101 --trade-date 20261225 --factors alpha101_001 --page-size 500 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 区间查询必须传单个 `symbol`，且 `start_date`/`end_date` 不能跨年（跨年返回 400）。
- 按天请求日期无数据时返回 404 `NO_DATA_FOR_DATE`（含 `latest_available_date`）。
- 全市场全因子响应较大，建议显式传 `--factors` 与 `--page-size`。
- `--all` 仅适用于 JSON 模式，始终从第 1 页按 `data.pages` 翻页合并 `records`。
