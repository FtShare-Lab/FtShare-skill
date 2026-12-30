---
name: options-exercise-monthly
description: 分页查询中金所股指期权（IO/HO/MO）月度行权汇总（options_exercise_monthly，GET /options/exercise-monthly），支持月份区间、系列及 fields 字段投影。
---

# 期权行权月度汇总

接口：`GET /options/exercise-monthly`。在线文档：[《期权行权月度汇总》](https://ftai.chat/ftshare-gateway/doc/pages/xw46khqc.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权行权月度汇总（options_exercise_monthly） |
| 外部接口 | `GET /options/exercise-monthly` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询中金所（CFFEX）IO、HO、MO 股指期权月度到期未平仓量、未行权量与行权量。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| month | string | 否 | 单个到期合约月（YYYYMM），与月份区间互斥 |
| start_month | string | 否 | 起始月份（含，YYYYMM），须与 --end-month 成对传入 |
| end_month | string | 否 | 结束月份（含，YYYYMM），须与 --start-month 成对传入 |
| series | string | 否 | 期权系列，如 IO2611.CFFEX；兼容 `.CFX`（归一为 `.CFFEX`） |
| exchange | string | 否 | 交易所过滤：CFFEX，不能单独筛选 |
| product | string | 否 | 产品代码：IO/HO/MO，须与月份条件同传 |
| min_exercise_volume | integer | 否 | 行权量下限（非负整数） |
| fields | string | 否 | 逗号分隔字段投影；`*` 返回全部 9 列，缺省返回 8 列（不含 `unit`） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～10000，默认 1000 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`data_status`（`ok`/`degraded`/`pending`/`no_data`）、`warnings`、`records`。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> options-exercise-monthly --month 202611 --page 1 --page-size 5

# 自动翻页合并全部 records
python <RUN_PY> options-exercise-monthly --month 202611 --page 1 --page-size 5 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 至少提供 `month`、成对 `start_month`/`end_month` 或 `series` 之一。
- 三个数量字段单位均为手（单边），满足到期未平仓量 = 到期未行权量 + 行权量。
- `--all` 始终从第 1 页开始按 `data.pages` 翻页并合并全部 `records`。
