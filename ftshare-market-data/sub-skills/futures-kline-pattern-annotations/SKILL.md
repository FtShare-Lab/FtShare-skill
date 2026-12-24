---
name: futures-kline-pattern-annotations
description: 分页查询期货 K 线形态标注（futures_kline_pattern_annotations，GET /api/v3/market/data/futures/kline-pattern-annotations）。用户问期货 K 线形态识别、某合约形态标注、形态窗口/方向/状态/置信度/关键点位时使用。支持 --date、--futures-code、--pattern、--version、--page、--page-size；无必填参数。
---

# 期货K线形态标注

接口：`GET /api/v3/market/data/futures/kline-pattern-annotations`。在线文档：[《期货K线形态标注》](https://ftai.chat/ftshare-gateway/doc/pages/lvfth2n7.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 期货K线形态标注（futures_kline_pattern_annotations） |
| 外部接口 | `GET /api/v3/market/data/futures/kline-pattern-annotations` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 查询指定快照日的期货 K 线形态识别标注，包含合约代码、合约名称、角色、形态名、窗口区间、方向、状态、置信度、当前阶段、识别理由、关键点位与标注图标识 |
| 数据范围 | 按快照日期查询，数据从 `20261218` 开始；每个合约每日可有 0 到多条标注 |
| 单次限量 | 分页；默认每页 50 条，最大 4000 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| date | string | 否 | 快照日期 | `20261218` | 格式 `YYYYMMDD`；缺省为当天，按 CST 自然日计算，不使用交易日历；显式未来日期不报错，返回空分页 |
| futures_code | string | 否 | 合约代码 | `A2705.DCE` | 可带交易所后缀（如 `A2705.DCE`）或裸合约代码（如 `A2705`）；带后缀时按完整代码精确匹配，不带后缀时按合约主体匹配；匹配时去除首尾空白、不区分大小写，交易所后缀支持简称（如 `SHF` 代表 `SHFE`）；非法格式返回 HTTP 400 |
| pattern | string | 否 | 形态名等值筛选 | `上升三角形` | 例如 `箱体整理`、`双重顶`、`W底`、`上升三角形`、`上升旗形`；中文需 URL 编码（handler 自动编码） |
| version | string | 否 | 数据版本 | `v1_0` | 默认 `v1_0` |
| page | integer | 否 | 页码 | `1` | 从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数 | `50` | 默认 50，最大 4000 |

## 3. 响应说明

外层固定为 `code`（成功 200）/ `message`（成功 `success`）/ `data`（失败时为 `null`）。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`；无记录时 `pages=0`。

`records` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| date | string | 快照日期，格式 `YYYY-MM-DD` |
| futures_code | string | 期货合约代码，保留交易所后缀，如 `A2705.DCE` |
| futures_name | string | 合约名称或品种名称 |
| role | string | 合约角色，如 `dominant`、`member` |
| start_time | string | 形态窗口起始，格式 `YYYY-MM-DD HH:MM` |
| end_time | string | 形态窗口结束，格式 `YYYY-MM-DD HH:MM` |
| pattern | string | 形态名，如 `箱体整理`、`双重顶`、`W底`、`上升三角形`、`上升旗形` |
| direction | string | 方向，如 `neutral` |
| status | string | 识别状态：`forming`、`candidate`、`confirmed`、`failed` |
| confidence | number | 置信度，取值 0 到 1 |
| current_phase | string | 当前阶段描述 |
| rationale | string | 识别理由 |
| key_points | array / null | 标注关键点位数组；无关键点位时为 `null` |
| image_hash | string / null | 标注图标识，64 位小写十六进制；无标注图时为 `null` |

`key_points` 数组元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| label | string | 点位名称，如 `左底`、`右顶`、`颈线` |
| time | string | 点位时间，格式 `YYYY-MM-DD HH:MM` |
| price | number | 点位价格 |

## 4. 调用方式

```bash
# 查询某快照日标注
python <RUN_PY> futures-kline-pattern-annotations --date 20261218 --page 1 --page-size 5

# 按合约与形态筛选
python <RUN_PY> futures-kline-pattern-annotations --date 20261218 --futures-code A2705.DCE --pattern 上升三角形 --page 1 --page-size 1
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 所有参数均可选；未定义参数会被拒绝，`pattern` 由 handler 自动 URL 编码。
- `date` 缺省为当天，按 CST 自然日计算，不使用交易日历；显式未来日期不报错，返回空分页。
- `futures_code` 支持带交易所后缀或裸合约代码；合约代码为四位年月大写格式（郑商所同样为四位，如 `SR2609.CZCE`），非法格式返回 HTTP 400，无匹配记录时返回空分页。
- `image_hash` 仅为标注图标识；标注图下载接口不在本子技能范围内。
- 命令行工具原样输出完整分页响应，不展平 `records` 或丢弃 `key_points`。
