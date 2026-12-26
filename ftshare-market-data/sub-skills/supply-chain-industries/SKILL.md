---
name: supply-chain-industries
description: 查询产业链行业检索、父子层级与一跳上下游关系（fzt_supply_chain_industries，GET /fzt/data/supply-chain/industries）。支持 --view list/names/hierarchy/relations、--keyword、--industry-name、--industry-path、--side 与 --all。
---

# 行业检索与上下游

接口：`GET /fzt/data/supply-chain/industries`。在线文档：[《行业检索与上下游》](https://ftai.chat/ftshare-gateway/doc/pages/56wl05hb.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 行业检索与上下游（fzt_supply_chain_industries） |
| 外部接口 | `GET /fzt/data/supply-chain/industries` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按名称或完整路径定位行业，查询分类层级、直接子行业和一跳上下游关系。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| view | string | 否 | 模式：list（默认）/ names / hierarchy / relations |
| keyword | string | 否 | 行业名称子串匹配（区分大小写） |
| industry_name | string | 否 | 行业名称精确匹配 |
| industry_path | string | 否 | 完整行业路径精确匹配 |
| parent_name | string | 否 | 直接父行业名称（仅 list） |
| parent_path | string | 否 | 直接父行业完整路径（仅 list） |
| side | string | 否 | 上下游方向（仅 relations）：upstream / downstream |
| snapshot_date | integer | 否 | 图谱快照日（YYYYMMDD） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> supply-chain-industries --page-size 4

# 自动翻页合并全部 records
python <RUN_PY> supply-chain-industries --page-size 4 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `hierarchy` 与 `relations` 必须且只能指定 `--industry-name` 或 `--industry-path` 之一。
- `--keyword` 与 `--industry-name` 互斥；`--parent-name` 与 `--parent-path` 互斥。
