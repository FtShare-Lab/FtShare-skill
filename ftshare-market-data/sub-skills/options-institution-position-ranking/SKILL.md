---
name: options-institution-position-ranking
description: 分页查询沪深 ETF 期权机构持仓量排名（options_institution_position_ranking，GET /options/institution-position-ranking）。用户问期权机构持仓量排名、ETF 期权会员持仓前 5 名、某标的或某交易日机构持仓占比时使用。支持 --security-id、--exchange、--trade-date、--start-date/--end-date、--fields、--page、--page-size 与 --all 自动翻页。
---

# 期权机构持仓量排名

接口：`GET /options/institution-position-ranking`。在线文档：[《期权机构持仓量排名》](https://ftai.chat/ftshare-gateway/doc/pages/jcwsvdq3.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权机构持仓量排名（options_institution_position_ranking） |
| 外部接口 | `GET /options/institution-position-ranking` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询沪深 ETF 期权机构持仓量排名，按交易日、交易所、标的与方向返回前 5 名会员的持仓量、市场总持仓量及占比 |
| 数据范围 | 上交所（SSE）2015-02-09 起、深交所（SZSE）2019-12-23 起；仅沪深 ETF 期权，其他交易所不支持 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条；日期区间跨度不超过 366 天 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| security_id | string | 否 | 标的 ETF 代码 | `510050.SH` | 仅接受 6 位 ETF 标的代码加 `.SH` 或 `.SZ` 后缀；不接受单个期权合约代码 |
| exchange | string | 否 | 交易所过滤 | `SSE` | `SSE` 或 `SZSE`；不能单独作为过滤条件；与 `security_id` 后缀冲突时返回 400 |
| trade_date | string | 否 | 单个交易日 | `20261218` | `YYYYMMDD` 或 `YYYY-MM-DD`；与日期区间互斥 |
| start_date | string | 否 | 起始交易日（含） | `20261201` | 必须与 `end_date` 成对传入，跨度不超过 366 天 |
| end_date | string | 否 | 结束交易日（含） | `20261218` | 必须与 `start_date` 成对传入 |
| page | integer | 否 | 页码 | `1` | 从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数 | `1000` | 默认 1000，取值范围 1–10000 |
| fields | string | 否 | 逗号分隔的字段投影 | `security_id,call_put,rank_no,org_name,hold_vol,total_hold_vol,vol_ratio` | 仅支持本接口输出字段；未知、重复或空项返回 400 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`；无记录时 `pages=0` 且 `records=[]`。

`records` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| security_id | string | 标的 ETF 代码 |
| trade_date | string | 交易日，格式 `YYYYMMDD` |
| underlying_name | string / null | 标的名称（ETF 中文简称）；缺失时返回 `null` |
| exchange | string | 交易所代码：`SSE` 或 `SZSE` |
| call_put | string | 方向：`C` 或 `P` |
| total_hold_vol | integer / null | 该标的该方向的市场总持仓量；缺失时返回 `null` |
| rank_no | integer | 会员排名，取值 1 至 5 |
| org_name | string | 会员或经营机构展示简称 |
| hold_vol | integer | 机构持仓量 |
| vol_ratio | number / null | 机构持仓量占市场总持仓量的比例；分母缺失或不大于 0 时返回 `null` |

## 4. 调用方式

```bash
# 查询某交易日排名前 5 条
python <RUN_PY> options-institution-position-ranking --trade-date 20261218 --page 1 --page-size 5

# 按标的与日期区间查询并投影字段
python <RUN_PY> options-institution-position-ranking --security-id 510050.SH --start-date 20261201 --end-date 20261218 --fields security_id,call_put,rank_no,org_name,hold_vol,total_hold_vol,vol_ratio

# 自动翻页合并全部 records
python <RUN_PY> options-institution-position-ranking --trade-date 20261218 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 至少提供 `security_id`、`trade_date` 或成对的 `start_date` 与 `end_date` 之一；仅传 `exchange` 或空查询返回 400。
- `trade_date` 与 `start_date`、`end_date` 互斥；`start_date` 与 `end_date` 必须同时传入，且两个日期的自然日差不超过 366 天。
- 未传 `security_id` 时，按每个交易日、交易所、方向分别取市场持仓量前 3 名标的；传入 `security_id` 时返回该标的全部已披露的前 5 名。
- `org_name` 为交易所披露的会员或经营机构展示简称，不代表单个客户或基金持仓；持仓量为交易所汇总口径，不区分多头与空头。
- 单日查询指定交易日无已发布排名时返回 `503`，休市日返回 `200` 空分页；日期区间或仅 `security_id` 查询无数据时返回 `200` 空分页。
- `--all` 忽略 `--page` 指定的起始页，始终从第 1 页请求，按 `data.pages` 翻页并合并全部 `records`；首页 `data=null` 时原样返回。
