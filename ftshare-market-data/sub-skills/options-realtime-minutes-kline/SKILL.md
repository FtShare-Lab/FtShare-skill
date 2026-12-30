---
name: options-realtime-minutes-kline
description: 批量查询期权合约当前北京时间自然日的实时 1 分钟 K 线（options_realtime_minutes_kline，GET /options/realtime-minutes-kline），支持 1～20 个合约，无分页，含 open_interest 字段。
---

# 期权实时分钟K线

接口：`GET /options/realtime-minutes-kline`。在线文档：[《期权实时分钟K线》](https://ftai.chat/ftshare-gateway/doc/pages/qkolq0jk.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期权实时分钟K线（options_realtime_minutes_kline） |
| 外部接口 | `GET /options/realtime-minutes-kline` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 批量查询中金所、上期所、大商所、郑商所、广期所、能源中心期权合约当前北京时间自然日的实时 1 分钟 K 线；上交所、深交所暂返回空分组。 |
| 套餐归属 | 专业版 |
| 单次限量 | 一次 1～20 个合约；无分页 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| symbols | array | 是 | 期权合约代码列表（1～20 个，带后缀 `.CFX`/`.SHF`/`.DCE`/`.ZCE`/`.GFE`/`.INE`/`.SH`/`.SZ`，支持逗号或空格分隔） |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为按输入顺序排列的合约分组数组，每组含 `security_id`、`symbol`、`exchange`、`trade_date`、`items`、`total`（明细含 `open_interest`）。完整字段请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> options-realtime-minutes-kline --symbols HO2701-C-2450.CFX,AG2702C11000.SHF
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 仅支持带交易所后缀的代码（兼容 `.ZCE2`/`.GFE2` 别名），规范化后重复合约返回 400。
- CZCE 显式四位年份保留请求年份，三位年份按当日补齐。
