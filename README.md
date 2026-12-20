# 统编版初中语文古诗文资料库

本仓库整理了统编版初中语文六册教材中的古诗文机器可读数据、复习电子书，以及从教材 PDF / 公众号图片到成品电子书的完整工作资料。

- 数据版本：`1.1.0`（整理日期：2026-12-20）
- 覆盖：6 册、53 个古诗文板块、124 篇作品、1687 条注释、48 篇赏析
- 内容：课内古诗文和“课外古诗词诵读”的原文、教材注释、赏析
- 范围：只收古诗文，不含现代文、预习、思考探究和课后练习
- 九年级下册：已按微信公众号分享的 **2027 年春季统编修订版**图片整体更新

## 快速入口

- [数据说明与字段约定](data/README.md)
- [全六册 JSON](data/全六册.json)
- [单篇 JSONL](data/works.jsonl)
- [篇目索引](data/index.json)
- [复习版 EPUB](data/复习电子书/统编版初中语文古诗文复习.epub)
- [复习版 AZW3](data/复习电子书/统编版初中语文古诗文复习.azw3)
- [复习版 PDF](data/复习电子书/统编版初中语文古诗文复习.pdf)
- [复习版说明](data/复习电子书/README.md)
- [工作流程说明](workflow/README.md)

## 目录结构

```text
 junior-chinese-classics/
 ├── README.md                         本文件
 ├── COPYRIGHT.md                      来源与权利说明
 ├── data/                             最终成果（机器可读数据 + 电子书 + 源图 + 课本 PDF）
 │   ├── README.md                     数据字段、统计、提取与核验说明
 │   ├── 全六册.json / works.jsonl / index.json / schema.json
 │   ├── 七年级上册.json … 九年级下册.json
 │   ├── 七年级上册.md … 九年级下册.md
 │   ├── 校验报告.json
 │   ├── 复习电子书/                   EPUB、AZW3、PDF、封面与链接校验
 │   ├── 新版九年级下册原图/           166 张 JPG 及图片清单
 │   └── 语文九年级下册（2027年春季统编修订版，公众号分享图片）.pdf
 └── workflow/                         完整过程资料（已去重，不含依赖和缓存）
     ├── README.md                     三个阶段的说明与文件清单
     ├── 01_original_extraction/       原六册 PDF 的文字层抽取、OCR 对照与重建脚本
     ├── 02_grade9_update/             新版九年级下册的抓图、OCR、校订、旧版备份
     └── 03_ebook_build/               复习版 Markdown、HTML、封面、转换日志与回转核验
```

## 归档范围

已纳入：`data/` 中的全部最终成果、166 张新版九下原图及图片清单、新版九下课本 PDF、复习电子书及链接材料；`workflow/` 中的原始抽取/OCR 结果、逐页文字、版面中间稿、旧版九下备份、脚本、日志和核验样张。

未纳入（按归档决定）：原始六册输入 PDF（约 132MB）、第三方依赖 `pydeps/`、OCR 语言模型 `tessdata/`、缓存、空文件、重复的图片和课本 PDF 副本。它们是可重新获取或重复的材料，不改变最终成果与过程记录的可追溯性。

## 数据口径

- `text` / `text_lines` / `text_compact`：按行原文、分行数组和去换行检索文本。
- `notes[]`：作品自身的教材注释；`lesson_shared_notes[]` 是少数课文的共享出处/作者注。
- `pdf_pages[]` / `textbook_pages[]`：PDF 物理页和教材印刷页。前五册满足 `textbook_page = pdf_page - 7`；新版九年级下册相关页两者相等。
- 新版九年级下册由 6 个板块、15 篇作品、183 条注释组成；旧版九年级下册第六单元与九年级上册重叠的 9 篇已不在九下数据中。删并关系和改动清单见 `data/全六册.json` 的 `revision` 字段。
- 自动校验通过 9086 项，详见 [data/校验报告.json](data/校验报告.json)。

## 复习电子书与注释跳转

电子书按“册 → 单元 → 作品”编排，正文内注码可跳到本篇对应注释，每条注释末尾的“返回”可跳回正文原注码位置。共 1687 条注释：1567 条正文词句注、115 条篇目出处注、5 条本课共享注。

- EPUB：EPUB 3，1687 条注释带 `epub:type="footnote"`，有 151 条目录链接。
- PDF：A4 电子阅读版，139 页，含 151 条书签目录。
- AZW3：使用 `kindle_pw3` 输出配置；已回转 EPUB 验证 1687 组注释双向链接与 151 条 NCX 目录仍存在。
- 详细结果见 [data/复习电子书/校验报告.json](data/复习电子书/校验报告.json) 与 [data/复习电子书/链接清单.json](data/复习电子书/链接清单.json)。

## 来源与使用范围

教材原文、注释、赏析和图片来自用户提供的教材 PDF 及公众号“聂成华”分享的《2027年春季统编修订版九年级下语文教材》图片（https://mp.weixin.qq.com/s/0gNspadGuTL3_K6WDOt82g）。本仓库是个人学习资料归档，未添加 LICENSE；原教材及其图片的权利归原权利人，公开可见不等于获得复制、出版或商业使用授权。详见 [COPYRIGHT.md](COPYRIGHT.md)。

## 本地 Git

```bash
git clone https://github.com/pyqppp/junior-chinese-classics.git
cd junior-chinese-classics
```
