---
name: options-exercise-daily
description: 分页查询五家商品交易所期权逐合约每日行权数量（options_exercise_daily，GET /options/exercise-daily），支持合约、系列、品种及 fields 字段投影。
---

# 期权行权日度数据

接口：`GET /options/exercise-daily`。在线文档：[《期权行权日度数据》](https://ftai.chat/ftshare-gateway/doc/pages/mak3q9dw.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权行权日度数据（options_exercise_daily） |
| 外部接口 | `GET /options/exercise-daily` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询郑商所、大商所、上期所、能源中心、广期所商品期权逐合约每日行权数量。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| trade_date | string | 否 | 单个交易日（YYYYMMDD 或 YYYY-MM-DD），与区间互斥 |
| start_date | string | 否 | 起始交易日（含），须与 --end-date 成对传入 |
| end_date | string | 否 | 结束交易日（含），须与 --start-date 成对传入 |
| security_id | string | 否 | 商品期权合约代码，如 A2701-P-5200.DCE |
| series | string | 否 | 期权系列，如 a2701.DCE、CJ2703.CZCE；兼容 `.ZCE`/`.ZCE2`/`.GFE`/`.GFE2`/`.SHF`（归一为全称） |
| product | string | 否 | 品种代码，如 a、CJ、cu，须与日期条件同传 |
| exchange | string | 否 | 交易所过滤，不能单独筛选 |
| call_put | string | 否 | 方向：C（认购）或 P（认沽） |
| min_exercise_volume | integer | 否 | 行权数量下限（非负整数） |
| fields | string | 否 | 逗号分隔字段投影；`*` 返回全部 11 列，缺省返回 10 列（不含 `unit`） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～10000，默认 1000 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`data_status`（`ok`/`degraded`/`pending`/`no_data`）、`warnings`、`records`。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> options-exercise-daily --trade-date 20261215 --page 1 --page-size 5

# 自动翻页合并全部 records
python <RUN_PY> options-exercise-daily --trade-date 20261215 --page 1 --page-size 5 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 至少提供 `security_id`、`series`、`trade_date` 或成对 `start_date`/`end_date` 之一。
- 日期区间自然日差不超过 366 天（含首尾最多 367 个自然日）；`min_exercise_volume` 为负数返回 400；`exercise_volume` 单位为手（单边）。
- `--all` 始终从第 1 页开始按 `data.pages` 翻页并合并全部 `records`。
