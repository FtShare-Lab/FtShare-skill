---
name: options-exercise-expiry
description: 分页查询沪深 ETF 期权到期日行权数量（options_exercise_expiry，GET /options/exercise-expiry），支持 SSE/SZSE、认购/认沽及 fields 字段投影。
---

# 期权到期行权数据

接口：`GET /options/exercise-expiry`。在线文档：[《期权到期行权数据》](https://ftai.chat/ftshare-gateway/doc/pages/6bh3ffmv.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权到期行权数据（options_exercise_expiry） |
| 外部接口 | `GET /options/exercise-expiry` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询上交所（SSE）、深交所（SZSE）ETF 期权在合约到期日的行权数量（按 call_put 拆行）。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| expiry_date | string | 否 | 合约到期日（YYYYMMDD 或 YYYY-MM-DD），与区间/source_date 互斥 |
| start_date | string | 否 | 起始到期日（含），须与 --end-date 成对传入 |
| end_date | string | 否 | 结束到期日（含），须与 --start-date 成对传入 |
| source_date | string | 否 | 交易所原始业务日期（YYYYMMDD 或 YYYY-MM-DD） |
| security_id | string | 否 | ETF 标的代码，如 159915.SZ、510050.SH |
| exchange | string | 否 | 交易所：SSE 或 SZSE，不能单独筛选 |
| call_put | string | 否 | 方向：C（认购）或 P（认沽） |
| min_exercise_volume | integer | 否 | 行权数量下限（非负整数） |
| fields | string | 否 | 逗号分隔字段投影；`*` 返回全部 11 列，缺省返回 7 列（不含 `unit` 与 `expiry_date`/`exercise_date`/`settlement_date`） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～10000，默认 1000 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`data_status`（`ok`/`degraded`/`pending`/`no_data`）、`warnings`、`records`。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> options-exercise-expiry --expiry-date 20261125 --page 1 --page-size 5

# 自动翻页合并全部 records
python <RUN_PY> options-exercise-expiry --expiry-date 20261125 --page 1 --page-size 5 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 时间条件 `expiry_date`、成对 `start_date`/`end_date`、`source_date` 三者互斥；省略全部时间条件时须提供 `security_id`。
- 日期区间自然日差不超过 3660 天（含首尾最多 3661 个自然日）；`min_exercise_volume` 为负数返回 400；`exercise_volume` 单位为张，`null` 表示缺值，`0` 表示官方披露无行权。
- `--all` 始终从第 1 页开始按 `data.pages` 翻页并合并全部 `records`。
