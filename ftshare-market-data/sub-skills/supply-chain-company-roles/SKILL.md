---
name: supply-chain-company-roles
description: 查询公司与行业关联角色（fzt_supply_chain_companies，GET /fzt/data/supply-chain/companies）。支持按行业或公司查询 main/related/supplement_tag 角色，支持 A 股和港股代码及 --all。
---

# 公司与行业关联

接口：`GET /fzt/data/supply-chain/companies`。在线文档：[《公司与行业关联》](https://ftai.chat/ftshare-gateway/doc/pages/rkm9uh5f.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 公司与行业关联（fzt_supply_chain_companies） |
| 外部接口 | `GET /fzt/data/supply-chain/companies` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按行业查公司，或按公司查主营行业、相关行业和补充标签。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| industry_name | string | 否 | 行业名称精确匹配（与 --industry-path 互斥） |
| keyword | string | 否 | 公司全称或简称子串匹配（与 --company-name 互斥） |
| industry_path | string | 否 | 行业完整路径精确匹配 |
| stock_code | string | 否 | 单个股票代码（A 股 .SH/.SZ/.BJ，港股 .HK） |
| company_name | string | 否 | 公司全称精确匹配 |
| role | string | 否 | 行业角色：main / related / supplement_tag |
| snapshot_date | integer | 否 | 图谱快照日（YYYYMMDD） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> supply-chain-company-roles --stock-code 300750.SZ --page-size 4

# 自动翻页合并全部 records
python <RUN_PY> supply-chain-company-roles --stock-code 300750.SZ --page-size 4 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `--industry-name`、`--industry-path`、`--stock-code`、`--company-name`、`--keyword` 至少传一项。
- 不能仅按 `--role` 查询。
