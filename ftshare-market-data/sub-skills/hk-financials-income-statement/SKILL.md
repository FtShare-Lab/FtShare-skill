---
name: hk-financials-income-statement
description: 分页查询港股利润表（fzt_hk_financials_income_statement，GET /fzt/data/hk-financials/income-statement），覆盖144 个可选财务指标。支持 --stock-code、--fiscal-year、--period-end、--basis、--fields、--page、--page-size 与 --all。
---

# 港股利润表

接口：`GET /fzt/data/hk-financials/income-statement`。在线文档：[《港股利润表》](https://ftai.chat/ftshare-gateway/doc/pages/kwfoh9u7.md)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 港股利润表（fzt_hk_financials_income_statement） |
| 外部接口 | `GET /fzt/data/hk-financials/income-statement` |
| 请求方式 | GET（query 参数） |
| 适用场景 | 按公司财年或实际报告期查询港股公司的港股利润表，每条记录包含 10 个公共字段及最多 144 个可选财务指标。 |
| 套餐归属 | 免费版 |
| 单次限量 | 分页；默认每页 50 条，最大 500 条 |

## 2. 请求参数

| 参数名 | 类型 | 是否必填 | 说明 |
|--------|------|----------|------|
| stock_code | string | 否 | 五位数字加 `.HK`（如 `00700.HK`），保留前导零；双柜台共用公司报表 |
| fiscal_year | integer | 否 | 发行人财年（1000～9999） |
| announcement_type | string | 否 | `annual` / `annual_revised` / `interim` / `quarterly` |
| period_end | integer | 否 | 精确期末 YYYYMMDD，与区间互斥 |
| basis | string | 否 | 期间口径：year/interim/quarter/ytd |
| period_end_from | integer | 否 | 期末区间下界 YYYYMMDD，须与 `--period-end-to` 同传 |
| period_end_to | integer | 否 | 期末区间上界 YYYYMMDD，须与 `--period-end-from` 同传 |
| filed_through | integer | 否 | 公告披露截止日 YYYYMMDD（含） |
| report_currency | string | 否 | 列报币种（三位大写，如 `CNY`/`HKD`/`USD`） |
| revision | string | 否 | `latest`（默认）或 `all` |
| fields | string | 否 | 逗号分隔的财务指标名，默认返回全部可选指标；不能含公共字段或重复项 |
| page | integer | 否 | 页码，从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数，取值 1～500，默认 50 |

## 3. 响应说明

外层固定为 `code` / `message` / `data`。`data` 为分页对象，包含 `pageNum`、`pageSize`、`total`、`pages`、`records`。完整字段与口径请参考上方在线文档。

## 4. 调用方式

```bash
python <RUN_PY> hk-financials-income-statement --stock-code 00700.HK --fields operating_revenue,operating_profit,net_profit --page-size 3

# 自动翻页合并全部 records
python <RUN_PY> hk-financials-income-statement --stock-code 00700.HK --page-size 50 --all
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- `stock_code`、`fiscal_year`、`period_end` 至少传一项；使用期末区间时还需提供 `stock_code` 或 `fiscal_year`。
- 财务数值保留正负号和十位小数（JSON 字符串），缺失或不适用时返回 `null`。
- `--all` 始终从第 1 页开始按 `data.pages` 翻页并合并全部 `records`。
