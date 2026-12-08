---
name: member-position-ranking
description: 查询指定交易日/交易所/合约/方向的期货会员成交量与持仓排名（品种/合约/方向/会员/成交量或持仓量及变化/净持仓）。用户提到「会员持仓排名」「会员成交量排名」「期货会员持仓」「多头排名」「空头排名」「member position ranking」时使用。按交易所/合约/交易日/方向过滤，分页返回，page_size 最大 200，支持 --all 翻页。
---

# 查询期货会员成交量与持仓排名

接口：`GET /api/v2/market/data/member-position-ranking`。在线文档：[《会员持仓排名》](https://ftai.chat/ftshare-gateway/doc/pages/aftwyj12.md)

## 接口说明

| 项目 | 说明 |
|------|------|
| 接口名称 | 查询期货会员成交量与持仓排名 |
| 外部接口 | GET /api/v2/market/data/member-position-ranking |
| 请求方式 | GET |
| 适用场景 | 查询指定交易日、交易所、合约及方向的期货会员成交量与持仓排名 |

## 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| exchange | string | 是 | 交易所代码 | `DCE` | `SHFE`/`DCE`/`CZCE` 等 |
| futures_code | string | 是 | 期货合约代码，不带交易所后缀 | `a2605` | - |
| trade_date | string | 是 | 交易日 | `20260721` | 严格使用 YYYYMMDD 或 YYYY-MM-DD |
| direction | string | 是 | 排名方向 | `long` | `long`、`short` 或 `volume`，也接受中文和缩写别名 |
| page | integer | 否 | 页码 | `1` | 默认 1 |
| page_size | integer | 否 | 每页条数 | `50` | 默认 50，最大 200 |

`direction` 别名：
- `long`：`long_rank`、`long_position`、`lp`、`lp_rank`、`多头`、`多头持仓`、`持买单量`。
- `short`：`short_rank`、`short_position`、`sp`、`sp_rank`、`空头`、`空头持仓`、`持卖单量`。
- `volume`：`volume_rank`、`volume_rankings`、`cj`、`成交`、`成交量`、`成交排名`、`成交量排名`。

## 执行方式

```bash
# 查某合约某日多头会员排名
python <RUN_PY> member-position-ranking --exchange DCE --futures_code a2609 --trade_date 20260721 --direction long
# 查空头排名并翻全量
python <RUN_PY> member-position-ranking --exchange SHFE --futures_code rb2610 --trade_date 20260721 --direction short --all
# 查成交量排名
python <RUN_PY> member-position-ranking --exchange DCE --futures_code a2609 --trade_date 20260721 --direction volume
```

`<RUN_PY>` 为主 SKILL.md 同级的 `run.py` 绝对路径。

## 响应结构

返回 `code/message/data`，有数据时记录位于 `data.records`。所查询年份没有排名数据时返回 `code=200`、`message=success`、`data=null`；有排名数据但无匹配记录时返回空分页对象。`--all` 同样保留服务端返回的 `data=null`。

### data 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| pageNum / pageSize | integer | 当前页码 / 每页条数 |
| total / pages | integer | 总记录数 / 总页数 |
| records | array | 会员成交量与持仓排名记录列表 |

### records 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| variety | string | 品种名称或代码 |
| futures_code | string | 期货合约代码，不带交易所后缀 |
| date | string | 交易日 |
| direction | string | 归一化后的排名方向：`long`、`short` 或 `volume` |
| broker | string | 期货会员主体名称，去除末尾席位后缀 |
| broker_id | string/null | 交易所会员编号；空字符串归一为 `null`，前导零保留；同名但编号不同的记录可分别返回 |
| oi | integer/null | 持仓量；`direction=volume` 时表示成交量 |
| oi_chg | integer/null | 持仓量变化；`direction=volume` 时表示成交量变化 |
| net_position | integer/null | 净持仓；`direction=volume` 时为 `null` |

## 注意事项

- `exchange`、`futures_code`、`trade_date`、`direction` 四者均为必填。
- 合约代码：CZCE 接受三位或四位年月码，响应返回大写四位代码；CFFEX 响应返回大写代码；其他交易所保留源格式。响应代码不带交易所后缀。
- `page_size` 最大 200。
