# 工作流程资料

本目录保留从原始教材到最终成果的主要过程资料，按三个阶段组织。去掉了第三方依赖（`pydeps/`）、OCR 语言模型（`tessdata/`）、缓存、空文件和重复副本；最终成果与源图只在 `../data/` 保留一份。

## 01_original_extraction

第一轮六册 PDF 的结构化抽取（前五册文字层，九年级下册旧版同样先走这一轮）。

- 脚本：`pdf_utils.py`、`extract_core.py`、`manifest_data.py`、`notes_v2.py`、`notes_v3.py`、`build_final.py`、`publish.py`、`validate_final.py`、`write_report.py`、`diagnose.py` 及 QA 脚本。
- `raw_text/`、`layout_text/`：PDF 文字层逐页提取的中间文本；`layout_text` 保留了版面坐标/分行读取的结果。
- `ocr_volume/`：第一轮选择性 OCR 的逐册输入 PDF、页清单和响应 JSON。
- `ocr_tmp/`、`render/`：漏字复核、渲染对照和修字记录。
- QA 文本：正文差异、注释差异与修复前后记录。

这些脚本保留了当时使用的绝对路径和旧版中间依赖，属于可追溯的历史代码；如需重跑，请先改为本仓库内路径并安装 `pypdf`、`Pillow`、`requests`、`beautifulsoup4` 等依赖。

## 02_grade9_update

2027 年春季统编修订版九年级下册替换旧版的全部过程。

- `download_images.py`、`raw/article.html`、`images_manifest.json`：公众号原文与 166 张图片的下载记录。166 张规范保存的 JPG 在 `../data/新版九年级下册原图/`，未在此处重复。
- `ocr_relevant.py`、`ocr_input_relevant.pdf`、`ocr_relevant.json`、`ocr_relevant_rich.json`、`ocr_pages.json`：仅对目录 2 页和诗文相关 17 页做的选择性 OCR（普通与版面识别）。
- `ocr_pages_text/`、`parsed_ocr_notes_raw*.json`、`ocr_body_lines*`、`reflow_lines.py` 等：OCR 文本分页、注文解析、行次对照与正文分行核验。
- `build_new_9b.py`、`merge_and_publish_v2.py`、`validate_v2.py`：重建九年级下册记录、合并六册、发布与校验。
- `old_9b_backup/`：替换前的旧版六册数据副本，用于追溯修订差异。
- `contact/`、`crops/`：抽样视觉核对缩略图与放大裁片；`ocr_rich_test_062.json` 等为 OCR 响应试读。
- `new9b` 的新版课本 PDF 与 166 张原图不在此重复；它们位于 `../data/`。

## 03_ebook_build

复习合订电子书的可编辑源和转换校验资料。

- `build_review_book.py`：从 `../../data/全六册.json` 生成带注码链接的 Markdown 与锚点清单。
- `make_cover.py`：生成封面；`render_html.py`：转成 EPUB 输入 HTML。
- `source/`：可再排版的 Markdown、HTML、CSS、封面和 `link_manifest.json`（1687 条注释的引用/目标锚点及正文位置）。
- `preview/`：PDF 抽查样张。
- `azw3_roundtrip/`：AZW3 回转成 EPUB 后的链接和 NCX 目录核验稿。
- `md2pdf.log`、`epub_convert.log`、`azw3_convert.log`、`azw3_meta.txt`、`validate_review.py`：转换与校验记录。
- 最终三份电子书、封面、README 和校验报告在 `../data/复习电子书/`，未在此重复。
