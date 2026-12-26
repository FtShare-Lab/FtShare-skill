---
name: supply-chain-products
description: 查询公司主营产品的收入、成本、毛利和金额单位（fzt_supply_chain_products，GET /fzt/data/supply-chain/products）。支持 --stock-code（A 股/港股）、--company-name、--snapshot-date 与 --all。
---

# 公司主营产品

接口：`GET /fzt/data/supply-chain/products`。在线文档：[《公司主营产品》](https://ftai.chat/ftshare-gateway/doc/pages/q2k824hw.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 公司主营产品（fzt_supply_chain_products） |
| 外部接口 | `GET /fzt/data/supply-chain/products` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询公司主营产品的收入、成本、毛利和金额单位。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| stock_code | string | 否 | 单个股票代码（A 股 .SH/.SZ/.BJ，港股 .HK） |
| company_name | string | 否 | 公司全称精确匹配 |
| snapshot_date | integer | 否 | 图谱快照日（YYYYMMDD） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> supply-chain-products --stock-code 300750.SZ --page-size 4

# 自动翻页合并全部 records
python <RUN_PY> supply-chain-products --stock-code 300750.SZ --page-size 4 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `--stock-code` 与 `--company-name` 至少传一项。
- `period_position` 仅表示披露顺序，金额字段保留原始文本精度。
