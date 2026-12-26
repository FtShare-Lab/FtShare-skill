---
name: supply-chain-chains
description: 查询产业链目录与链内节点结构（fzt_supply_chain_chains，GET /fzt/data/supply-chain/chains）。支持 --view list/nodes、--category-name、--chain-name、--segment、--snapshot-date 与 --all。
---

# 产业链目录与节点

接口：`GET /fzt/data/supply-chain/chains`。在线文档：[《产业链目录与节点》](https://ftai.chat/ftshare-gateway/doc/pages/356rqaf3.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 产业链目录与节点（fzt_supply_chain_chains） |
| 外部接口 | `GET /fzt/data/supply-chain/chains` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按分类或链名浏览产业链目录，也可展开一条链的节点、父节点、所属环节和行业路径。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| view | string | 否 | 模式：list（默认，目录）或 nodes（链内节点） |
| category_name | string | 否 | 目录分类名称精确匹配（list 模式） |
| chain_name | string | 否 | 产业链全名（nodes 必填，list 可选） |
| segment | string | 否 | 环节过滤（仅 nodes 模式） |
| snapshot_date | integer | 否 | 图谱快照日（YYYYMMDD） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（部分接口另含 `snapshot_date` / `as_of_date`）。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> supply-chain-chains --page-size 4

# 自动翻页合并全部 records
python <RUN_PY> supply-chain-chains --page-size 4 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `view=nodes` 必须指定唯一的 `--chain-name`，且不能传 `--category-name`。
- 翻页时建议沿用首个响应中的 `snapshot_date`。
