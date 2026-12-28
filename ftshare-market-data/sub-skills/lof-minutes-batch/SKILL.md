---
name: lof-minutes-batch
description: 批量查询多只 LOF 历史分钟 K 线（lof_minutes_batch，GET /api/v2/market/data/lof_minutes/batch）。支持 1～20 个标的、1/5/15/30/60 分钟周期及复权选项。
---

# 批量LOF历史分钟行情

接口：`GET /api/v2/market/data/lof_minutes/batch`。在线文档：[《批量LOF历史分钟行情》](https://ftai.chat/ftshare-gateway/doc/pages/6ytn4qb2.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 批量LOF历史分钟行情（lof_minutes_batch） |
| 外部接口 | `GET /api/v2/market/data/lof_minutes/batch` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 批量查询多只 LOF 的历史分钟 K 线，按输入顺序返回分组数组（每项含 `symbol`、`items`、`total`）。 |
| 套餐归属 | 基础版 |
| 单次限量 | 无分页；`symbols` 去重后 1–20 个；`limit` 取值 1–1000；跨度不超过 30 个北京时间自然日 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| symbols | string | 是 | 逗号分隔的 LOF 代码列表（须带后缀，去重后 1–20 个），如 `161725.SZ,501018.SH` |
| interval_value | integer | 否 | 分钟周期：`1`、`5`、`15`、`30`、`60`，默认 `1` |
| adjust_kind | string | 否 | 复权类型：`none`（默认）/ `forward` / `backward` |
| since_ts_millis | integer | 否 | 开始时间戳（毫秒）；与 `limit` 至少提供一个 |
| until_ts_millis | integer | 是 | 结束时间戳（毫秒） |
| limit | integer | 否 | 每只标的返回条数上限，取值 1～1000 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为按输入顺序排列的分组数组，每项含 `symbol`、`items`、`total`。完整字段与数据样例请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> lof-minutes-batch --symbols 161725.SZ,501018.SH --interval-value 5 --since-ts-millis 1798075800000 --until-ts-millis 1798095600000 --limit 3
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `--since-ts-millis` 与 `--limit` 至少提供一个；存在 `--since-ts-millis` 时不得晚于 `--until-ts-millis` 且跨度不超过 30 个北京时间自然日。
- 混入非 LOF 标的会导致整个请求失败。
