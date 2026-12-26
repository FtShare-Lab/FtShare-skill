---
name: supply-chain-statistics
description: 按日统计产业链或环节的在市公司数、成交额、涨跌幅和样本覆盖率（fzt_supply_chain_statistics，GET /fzt/data/supply-chain/statistics）。支持 --level chain/segment、--trade-date 或区间查询及 --all。
---

# 每日统计与成分结构

接口：`GET /fzt/data/supply-chain/statistics`。在线文档：[《每日统计与成分结构》](https://ftai.chat/ftshare-gateway/doc/pages/bawq6l89.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 每日统计与成分结构（fzt_supply_chain_statistics） |
| 外部接口 | `GET /fzt/data/supply-chain/statistics` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按日统计产业链或环节的在市公司数、成交额、涨跌幅和样本覆盖率；全链查询还返回成分结构。 |
| 套餐归属 | 基础版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| level | string | 否 | 统计维度：chain（默认）或 segment |
| chain_name | string | 否 | 产业链全名（区间查询必填，单日可选） |
| segment | string | 否 | 环节过滤（仅 level=segment） |
| trade_date | integer | 否 | 单个交易日（YYYYMMDD），与区间互斥 |
| start_date | integer | 否 | 区间首日（YYYYMMDD），须与 --end-date 同传 |
| end_date | integer | 否 | 区间末日（YYYYMMDD），须与 --start-date 同传 |
| snapshot_date | integer | 否 | 图谱快照日（YYYYMMDD） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> supply-chain-statistics --trade-date 20261214 --page-size 4

# 自动翻页合并全部 records
python <RUN_PY> supply-chain-statistics --trade-date 20261214 --page-size 4 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 单日传 `--trade-date`；区间须同时传 `--chain-name`、`--start-date` 和 `--end-date`（最长 366 自然日）。
