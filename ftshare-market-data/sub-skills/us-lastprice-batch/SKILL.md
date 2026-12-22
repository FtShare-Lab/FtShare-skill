---
name: us-lastprice-batch
description: 按一个或多个美股标的批量查询最新价，返回通过公开渠道获取的数据（us_lastprice_batch，GET /api/v1/market/data/us-lastprice/batch）。用户问指定美股代码的最新价、批量查询 AAPL/MSFT/NVDA 最新行情快照时使用。必填 --symbols（逗号分隔，1～20 个），无分页，原样输出按请求标的顺序排列的行情数组。
---

# 美股最新价批量行情

接口：`GET /api/v1/market/data/us-lastprice/batch`。在线文档：[《美股最新价批量行情》](https://ftai.chat/ftshare-gateway/doc/pages/i84yejgh.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 美股最新价批量行情（us_lastprice_batch） |
| 外部接口 | `GET /api/v1/market/data/us-lastprice/batch` |
| 请求方式 | GET（query 参数，`symbols` 使用逗号分隔） |
| 适用场景 | 按一个或多个美股标的批量查询最新价，数据通过公开渠道获取 |
| 数据范围 | 最新交易日快照，无历史时间维度；非交易日请求返回最近交易日的数据 |
| 单次限量 | `symbols` 必填，去重后 1～20 个标的；每个标的最多返回 1 条，无分页 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| symbols | string | 是 | 美股代码列表 | `AAPL,MSFT,NVDA` | CLI 传逗号分隔字符串；接口兼容重复参数和 URL 编码 JSON 字符串数组；去重后 1～20 个，单个代码不超过 20 字符 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`，`data` 为按请求标的顺序排列的行情数组，每个标的最多一条；无任何命中时为空数组。

`data` 数组：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| symbol | string | 美股代码；无法解析为美股代码时返回原始数字标识的十进制字符串 |
| ts_millis | integer | 行情快照时间，Unix 毫秒时间戳 |
| last_price | string | 最新成交价，字符串形式，固定保留四位小数 |

## 4. 调用方式

```bash
python <RUN_PY> us-lastprice-batch --symbols AAPL,MSFT,NVDA
python <RUN_PY> us-lastprice-batch --symbols AAPL
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 服务端会对 `symbols` 去除首尾空格、转为大写并按首次出现顺序去重；每个代码长度不超过 20，只能包含字母、数字、点和连字符，且必须以字母或数字开头。
- 请求标的不存在时不会占位，`data` 仅返回有数据的标的；无任何命中时 `data` 为空数组。
- `last_price` 在 JSON 中以字符串返回，固定保留四位小数。
- 参数错误返回 HTTP 400，响应 `code` 为 400 且 `data` 为 `null`。
