---
name: parsed-industry-reports
description: 查询、预览与下载已解析入库的行业研报（industry_reports / industry_reports_preview / industry_reports_download，GET /api/v3/market/data/industry-reports 及 /preview、/download）。用户问某段时间的行业研报、某个申万行业的研报、行业研报摘要/正文预览、相关股票或要 ZIP 解析包时使用。支持 --start-date/--end-date、--sw-l1-code、--sw-l2-code、分页与 --all，以及 --preview、--download 配合 --download-url。
---

# 解析后行业研报

接口：`GET /api/v3/market/data/industry-reports`（列表）、`/preview`（预览）、`/download`（下载）。在线文档：[《解析后行业研报》](https://ftai.chat/ftshare-gateway/doc/p/gpmyqo4l)

## 1. 接口描述

| 项目 | 说明 |
|------|------|
| 接口名称 | 解析后行业研报（industry_reports / industry_reports_preview / industry_reports_download） |
| 外部接口 | `GET /api/v3/market/data/industry-reports`<br>`GET /api/v3/market/data/industry-reports/preview`<br>`GET /api/v3/market/data/industry-reports/download` |
| 请求方式 | GET |
| 适用场景 | 按披露日期范围查行业研报列表，按申万行业筛选；按 `download_url` 看摘要/相关股票/正文预览；按 `download_url` 下载 ZIP 解析包 |
| 数据范围 | 按披露日期范围查询，列表与预览响应日期统一为 `YYYYMMDD` |
| 单次限量 | 列表分页，`page_size` 默认 20、最大 200 |

同一子 skill 三种模式：

1. **列表模式**（默认）：`--start-date`、`--end-date` 必填，行业代码可选。
2. **预览模式**（`--preview`）：配合 `--download-url`，返回单篇研报摘要、正文预览与相关股票。
3. **下载模式**（`--download`）：配合 `--download-url`，落盘 `{report_id}.zip`。

## 2. 请求参数

列表模式：

| 参数名 | 类型 | 是否必填 | 描述 | 取值示例 | 备注 |
|--------|------|----------|------|----------|------|
| start_date | string | 是 | 披露日期闭区间起点 | 20261101 | 严格 `YYYYMMDD` |
| end_date | string | 是 | 披露日期闭区间终点 | 20261203 | 严格 `YYYYMMDD`；不得早于起点，跨度不超过一年 |
| sw_l1_code | string | 否 | 申万一级行业代码 | 110000 | 六位数字 |
| sw_l2_code | string | 否 | 申万二级行业代码 | 110700 | 六位数字；与一级代码同时传入时按 AND 精确匹配 |
| page | integer | 否 | 页码 | 1 | 从 1 开始，默认 1 |
| page_size | integer | 否 | 每页条数 | 20 | 默认 20，最大 200 |

预览 / 下载模式：

| 参数名 | 类型 | 是否必填 | 描述 | 备注 |
|--------|------|----------|------|------|
| download_url | string | 是 | 列表返回的解析包相对路径 | 原样传回；非法路径返回 400 |
| output_dir | string | 否 | 下载目录 | 默认当前目录；必须在当前工作目录内 |

## 3. 响应说明

列表 `data` 为分页对象：`pageNum` / `pageSize` / `total` / `pages` / `records`。

`records` 元素：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| report_id | string | 研报唯一标识，同时作为下载文件名 |
| report_title | string | 研报标题 |
| sw_l1_code / sw_l1_name | string / null | 申万一级行业代码 / 名称 |
| sw_l2_code / sw_l2_name | string / null | 申万二级行业代码 / 名称，无二级分类时为 `null` |
| org_name | string | 研究机构名称 |
| report_type | string | 取自上游 `report_type`，正常为 `industry` |
| rating_raw | string / null | 行业评级原文（如 `增持`）；缺失、空字符串或纯空白时为 `null` |
| rating_action | string / null | 评级变动原文；缺失、空字符串或纯空白时为 `null` |
| analyst_names | array / null | 分析师姓名数组，元素为 string；上游缺失、为空白、JSON `null`、非法 JSON 或非字符串数组时为 `null` |
| publish_date | string | 披露日期 `YYYYMMDD` |
| pdf_url | string | 原始 PDF 地址 |
| download_url | string / null | 解析包相对路径，如 `/industry-reports/<report_id>/r1/<sha256>.zip`；对象路径校验失败时为 `null`，该记录不可预览或下载 |

预览 `data` 为单条对象：保留列表全部字段，`download_url` 始终为有效的解析包相对路径；另加 `snippet`（摘要原文，可空）、`content_preview`（正文前 1000 字，Markdown）、`relevant_stocks`（以六位股票代码为键的对象，值为 `{"stock_name": "..."}`）、`page_count`（原 PDF 页数，不可用时为 `0`）、`package_size_bytes`、`asset_count`。`analyst_names` 降级为 `null` 不会阻断预览。

下载返回 `application/zip`，文件名为 `{report_id}.zip`，支持 `ETag` / `If-None-Match` 条件下载（命中返回 304）。

### ZIP 解析包

以下 6 项直接位于 ZIP 根目录，不额外套一层报告目录：

| 条目 | 内容 |
|------|------|
| `markdown_text.md` | 纯文本正文，不含图片引用 |
| `markdown_full.md` | 完整 Markdown 正文，保留 `images/...` 图片引用 |
| `document.html` | 可直接渲染的正文 HTML，图片使用相对路径 |
| `asset_manifest.json` | 图片清单，元素形如 `{"key": "images/..."}` |
| `source_snapshot.json` | 该篇研报的元信息快照，含申万行业分类与相关股票 |
| `images/` | 从 PDF 拆出的图表与表格图片，数量随研报变化 |

`source_snapshot.json` 中的 `publish_date`、`content_date` 使用 `YYYY-MM-DD`，与列表和预览响应中的 `YYYYMMDD` 不同。

## 4. 调用方式

```bash
# 列表：某段时间的行业研报
python <RUN_PY> parsed-industry-reports --start-date 20261101 --end-date 20261203 --page 1 --page-size 5

# 列表：按申万一级 + 二级行业筛选
python <RUN_PY> parsed-industry-reports --start-date 20260101 --end-date 20261203 --sw-l1-code 110000 --sw-l2-code 110700

# 预览：先拿到 download_url
python <RUN_PY> parsed-industry-reports --preview --download-url "/industry-reports/<report_id>/r1/<sha256>.zip"

# 下载 ZIP
python <RUN_PY> parsed-industry-reports --download --download-url "/industry-reports/<report_id>/r1/<sha256>.zip" --output-dir download
```

> `<RUN_PY>` 为主 `SKILL.md` 同级的 `run.py` 绝对路径。

## 5. 注意事项

- 日期严格使用 `YYYYMMDD`；`end_date` 不能早于 `start_date`，单次跨度不超过一年。
- 行业筛选只支持代码；`sw_l1_name`、`sw_l2_name` 只出现在响应中，不能作为筛选条件。
- 只传 `sw_l1_code` 返回该一级行业下全部报告；同时传一级、二级按 AND 语义精确匹配。
- `relevant_stocks` 不是筛选参数，仅预览返回。
- 预览与下载必须使用列表返回的非空 `download_url` 原样定位，无需再传其他参数；`download_url=null` 的记录不可预览或下载。
- `analyst_names` 的降级只影响该字段，不会丢弃列表记录或阻断预览。
- 找不到记录或解析包时返回 404，响应体为 `{"error": "..."}`。
- 输出文件必须落在当前工作目录内；`--all` 输出聚合结构 `{"records": [...], "pages": N, "total": M}`。
