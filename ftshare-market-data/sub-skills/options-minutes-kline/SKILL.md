---
name: options-minutes-kline
description: 分页查询单个期权合约历史 1 分钟 K 线（options_minutes_kline，GET /options/minutes-kline），覆盖全部 8 家交易所（含 SSE/SZSE），含 open_interest 字段，支持 only_traded 与 fields 字段投影。
---

# 期权历史分钟K线

接口：`GET /options/minutes-kline`。在线文档：[《期权历史分钟K线》](https://ftai.chat/ftshare-gateway/doc/pages/x3ona91t.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权历史分钟K线（options_minutes_kline） |
| 外部接口 | `GET /options/minutes-kline` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询全部 8 家交易所（SSE、SZSE、CFFEX、SHFE、DCE、CZCE、GFEX、INE）单个期权合约的历史 1 分钟 K 线行情。 |
| 套餐归属 | 基础版 |
| 单次限量 | 分页；默认每页 1000 条，最大 10000 条；单合约查询；日期区间自然日差不超过 30 天 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| security_id | string | 是 | 单个期权合约代码（带后缀 `.SH`/`.SZ`/`.CFX`/`.SHF`/`.DCE`/`.ZCE`/`.GFE`/`.INE`，兼容 `.ZCE2`/`.GFE2`） |
| trade_date | string | 否 | 单个交易日（YYYYMMDD 或 YYYY-MM-DD），与区间互斥 |
| start_date | string | 否 | 起始交易日（含），须与 `--end-date` 成对传入 |
| end_date | string | 否 | 结束交易日（含），与 `start_date` 自然日差不超过 30 天 |
| exchange | string | 否 | 交易所代码：`SSE`/`SZSE`/`CFFEX`/`SHFE`/`DCE`/`CZCE`/`GFEX`/`INE`，须与后缀一致 |
| interval | string | 否 | K 线周期，默认 `1min`（可选 `1min`/`1m`） |
| only_traded | string | 否 | 是否仅返回成交量 > 0 的记录（`true`/`false`），默认 `false` |
| fields | string | 否 | 逗号分隔字段投影，缺省返回全部 14 个字段（含 `open_interest`） |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～10000，默认 1000 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`（共 14 个字段（含 `open_interest`））。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> options-minutes-kline --security-id IO2701-C-4200.CFX --trade-date 20261225 --page 1 --page-size 5

# 仅保留有成交分钟并自动翻页
python <RUN_PY> options-minutes-kline --security-id IO2701-C-4200.CFX --trade-date 20261225 --only-traded true --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 仅支持单个合约查询；已覆盖上交所（`.SH`）、深交所（`.SZ`）等全部 8 家交易所（沪深 `volume` 单位为张，其余为手）。
- `trade_date` 与成对 `start_date`/`end_date` 互斥且必须二选一；区间自然日差不超过 30 天（含首尾最多 31 个自然日）。
- `volume` 单位为手，`amount` 单位为元，`vwap` 在零成交或缺失时为 `null`。
- `--all` 始终从第 1 页开始按 `data.pages` 翻页并合并全部 `records`。
