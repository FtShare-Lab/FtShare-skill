---
name: supply-chain-exposure
description: 查询个股所属产业链、单链成分股及潜在上下游企业（fzt_supply_chain_exposure，GET /fzt/data/supply-chain/exposure）。支持 --view chains/members/neighbors、--stock-code、--chain-name、--direction、--group-by 与 --all。
---

# 个股产业链暴露与关联企业

接口：`GET /fzt/data/supply-chain/exposure`。在线文档：[《个股产业链暴露与关联企业》](https://ftai.chat/ftshare-gateway/doc/pages/6y5g5gy3.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 个股产业链暴露与关联企业（fzt_supply_chain_exposure） |
| 外部接口 | `GET /fzt/data/supply-chain/exposure` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询个股所属产业链、单链成分股及潜在上下游企业。 |
| 套餐归属 | 进阶版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| view | string | 否 | 模式：chains（默认）/ members / neighbors |
| stock_code | string | 否 | 单个 A 股代码（.SH/.SZ/.BJ）；chains/neighbors 必填 |
| chain_name | string | 否 | 产业链全名；members 必填，chains 可选，neighbors 禁传 |
| segment | string | 否 | 环节过滤（仅 members） |
| group_by | string | 否 | 邻居分组（仅 neighbors）：company / industry |
| direction | string | 否 | 上下游方向（仅 neighbors 必填）：upstream / downstream |
| trade_date | integer | 否 | 交易日（YYYYMMDD）；chains/members 必填，neighbors 禁传 |
| snapshot_date | integer | 否 | 图谱快照日（YYYYMMDD） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> supply-chain-exposure --stock-code 300750.SZ --trade-date 20261214 --page-size 4

# 自动翻页合并全部 records
python <RUN_PY> supply-chain-exposure --stock-code 300750.SZ --trade-date 20261214 --page-size 4 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `chains` 须传 `--stock-code` 与 `--trade-date`；`members` 须传 `--chain-name` 与 `--trade-date`。
- `neighbors` 须传 `--stock-code` 与 `--direction`，禁传 `--trade-date`、`--chain-name`、`--segment`。
