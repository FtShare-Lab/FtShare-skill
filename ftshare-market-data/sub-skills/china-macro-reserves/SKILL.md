---
name: china-macro-reserves
description: 按月查询中国黄金储备持有量和美元价值，或中国外汇储备美元金额（fzt_macro_reserves，GET /fzt/data/macro/reserves）。必填 --reserve-type gold/foreign_exchange；可选 --period、--start-period/--end-period、--page、--page-size 与 --all。
---

# 中国黄金与外汇储备

接口：`GET /fzt/data/macro/reserves`。在线文档：[《中国黄金与外汇储备》](https://ftai.chat/ftshare-gateway/doc/pages/pgmo50rp.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 中国黄金与外汇储备（fzt_macro_reserves） |
| 外部接口 | `GET /fzt/data/macro/reserves` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按月查询中国黄金储备的持有量和美元价值，或查询中国外汇储备的美元金额。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| reserve_type | string | 是 | 储备类型：gold（黄金）或 foreign_exchange（外汇） |
| period | string | 否 | 单个月份（YYYY-MM），与区间互斥 |
| start_period | string | 否 | 起始月份（YYYY-MM），须与 --end-period 同传 |
| end_period | string | 否 | 结束月份（YYYY-MM），须与 --start-period 同传 |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> china-macro-reserves --reserve-type gold --start-period 2026-09 --end-period 2026-11 --page-size 3

# 自动翻页合并全部 records
python <RUN_PY> china-macro-reserves --reserve-type gold --start-period 2026-09 --end-period 2026-11 --page-size 3 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 每次查询一种储备类型，金额与重量均为十进制字符串。
- 单月传 `--period`；区间须成对传入 `--start-period` 与 `--end-period`；不传则返回全部历史月份。
