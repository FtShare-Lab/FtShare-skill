---
name: index-open-weights
description: 分页查询六个宽基指数成分股的估算开盘权重（fzt_index_open_weights，GET /fzt/data/index/open-weights），覆盖上证50、沪深300、中证500、中证800、中证1000、中证2000，支持单日/区间与单股筛选。
---

# 指数成分股开盘权重估算

接口：`GET /fzt/data/index/open-weights`。在线文档：[《指数成分股开盘权重估算》](https://ftai.chat/ftshare-gateway/doc/pages/l2sa3i5f.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 指数成分股开盘权重估算（fzt_index_open_weights） |
| 外部接口 | `GET /fzt/data/index/open-weights` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按交易日当时的成分股名单查询指定宽基指数的估算开盘权重，支持单日全部成分股或单股历史区间查询。 |
| 套餐归属 | 基础版 |
| 单次限量 | 每次查询一个指数，最多 31 个自然日，默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| index_code | string | 是 | 指数代码：`000016.SH`、`000300.SH`、`000905.SH`、`000906.SH`、`000852.SH`、`932000.CSI` |
| stock_code | string | 否 | 单只成分股代码（六位数字 + `.SH`/`.SZ`/`.BJ`），省略则查询全部成分股 |
| trade_date | integer | 否 | 单日查询日期（YYYYMMDD），与区间参数互斥 |
| start_date | integer | 否 | 区间起始日期（YYYYMMDD），须与 `--end-date` 成对传入 |
| end_date | integer | 否 | 区间结束日期（YYYYMMDD），首尾均计入跨度，不超过 31 个自然日 |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`；每条记录含 `index_code`、`trade_date`、`stock_code`、`weight`。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> index-open-weights --index-code 000300.SH --trade-date 20261229 --page-size 1

# 单股区间查询
python <RUN_PY> index-open-weights --index-code 000905.SH --stock-code 000006.SZ --start-date 20170124 --end-date 20170126

# 自动翻页合并全部 records
python <RUN_PY> index-open-weights --index-code 000300.SH --trade-date 20261229 --page-size 500 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 覆盖范围：`000016.SH`/`000300.SH`/`000905.SH`/`000906.SH`/`000852.SH` 自 `2017-01-04` 起，`932000.CSI` 自 `2023-08-14` 起。
- `trade_date` 与成对 `start_date`/`end_date` 互斥且必须提供其一；区间跨度不超过 31 个自然日。
- 同一指数同一交易日全部成分股权重合计为 1（100%），核对时请省略 `--stock-code` 并取齐全部页。
- `--all` 始终从第 1 页开始按 `data.pages` 翻页并合并全部 `records`。
