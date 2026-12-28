---
name: lof-minutes
description: 查询单只 LOF 历史分钟 K 线（lof_minutes，GET /api/v2/market/data/lof_minutes）。支持 1/5/15/30/60 分钟周期及不复权/前复权/后复权，单次跨度不超过 30 个自然日。
---

# LOF历史分钟行情

接口：`GET /api/v2/market/data/lof_minutes`。在线文档：[《LOF历史分钟行情》](https://ftai.chat/ftshare-gateway/doc/pages/974u6qew.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | LOF历史分钟行情（lof_minutes） |
| 外部接口 | `GET /api/v2/market/data/lof_minutes` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 获取单只 LOF（沪市 501/502/506000-506099、深市 160000-169999）的历史分钟 K 线，按时间升序返回。 |
| 套餐归属 | 基础版 |
| 单次限量 | 无分页；`limit` 取值 1–1000；时间跨度不超过 30 个北京时间自然日 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| symbol | string | 是 | LOF 代码，须带交易所短后缀，如 `161725.SZ`、`501018.SH` |
| interval_value | integer | 否 | 分钟周期：`1`、`5`、`15`、`30`、`60`，默认 `1` |
| adjust_kind | string | 否 | 复权类型：`none`（默认）/ `forward` / `backward` |
| since_ts_millis | integer | 是 | 开始时间戳（毫秒）；跨度不超过 30 个北京时间自然日 |
| until_ts_millis | integer | 是 | 结束时间戳（毫秒） |
| limit | integer | 否 | 返回条数上限，取值 1～1000，返回范围内最新的 N 根 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为按时间升序排列的 K 线数组，每项含 `open`、`high`、`low`、`close`、`ts_millis`、`ts_millis_open`、`turnover`、`volume`。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> lof-minutes --symbol 161725.SZ --interval-value 5 --since-ts-millis 1798075800000 --until-ts-millis 1798095600000 --limit 5
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 仅支持历史分钟数据（2018-01-02 至今），不含当日实时分钟；仅接受 `.SH` / `.SZ` 短后缀。
- `since_ts_millis` 不得晚于 `until_ts_millis`，跨度不超过 30 个北京时间自然日。
