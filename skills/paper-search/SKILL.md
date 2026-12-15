---
name: paper-search
description: >-
  文献检索与下载（本机 CLI，20+ 数据源）：要在 arXiv / OpenAlex / Crossref / PubMed /
  Semantic Scholar / Unpaywall 等源里找论文、按 DOI 查、下载 PDF、抽取全文时用它。
  触发词：找文献、搜论文、查文献、下载论文、取全文、DOI、arXiv、知网替代、文献检索。
license: 上游 openags/paper-search-mcp（MIT）
---

# paper-search（本机 CLI）

> 本机约定（2026-11-30）：**CLI 固定路径**，不要用裸 `paper-search`（PATH 里没有）。

## 路径

```bat
D:\dsh-local\venvs\paper\Scripts\paper-search.exe
```

装在 `D:\dsh-local\venvs\paper`（Python 3.14 venv，D 盘）。想升级：

```bat
D:\dsh-local\venvs\paper\Scripts\pip.exe install -U paper-search-mcp -i https://pypi.org/simple
```

## 可用子命令

```
paper-search {search,download,read,sources}
  search    多源检索
  download  下载 PDF
  read      下载并抽取全文文本
  sources   列出全部源（实测 21 个）
```

**源清单（实测）**：arxiv, base, biorxiv, citeseerx, core, crossref, dblp, doaj, europepmc,
google_scholar, hal, iacr, medrxiv, openaire, openalex, pmc, pubmed, semantic, ssrn, unpaywall, zenodo

## 实测可用的调用（2026-11-30 跑通）

```bat
:: 检索（返回 JSON：query / sources_used / source_results / total / papers[]）
"D:\dsh-local\venvs\paper\Scripts\paper-search.exe" search "nature figure design" -n 2 -s openalex,arxiv

:: 看有哪些源
"D:\dsh-local\venvs\paper\Scripts\paper-search.exe" sources

:: 下载 / 取全文（source 用上面的源名，id 用检索结果里的 paper_id）
"D:\dsh-local\venvs\paper\Scripts\paper-search.exe" download arxiv 2501.01234 -o D:\dsh-local\data\papers
"D:\dsh-local\venvs\paper\Scripts\paper-search.exe" read arxiv 2501.01234 -o D:\dsh-local\data\papers
```

## 两条踩过的坑

1. **`-s` 必须写显式源名**：这一版不认 `fastest` / `fast` 预设，写了会报
   `{"error":"No valid sources selected"}`。用 `-s openalex,crossref,arxiv` 这种。
2. **部分源没有 key 会告警**（CORE / DOAJ / Unpaywall）：只是限速或跳过回退，
   搜索仍能出结果；要稳定的话按提示去申请免费 key 写进 `.env`。
3. **OpenAlex / Semantic Scholar 会返回 HTTP 429**（免费额度按 IP 共享）——
   被限流就换 `-s crossref,arxiv`，或改用 `arxiv` MCP（见下）。

## 什么时候改用 arXiv MCP

只要目标是 **arXiv 上的论文**（要原始 LaTeX、BibTeX、分节精读），直接用 MCP 更省事：

| 需求 | 用 |
| --- | --- |
| 按题目/作者/分类在 arXiv 精确检索 | `mcp__arxiv__search_papers` |
| 取原始 LaTeX / 按节读 | `get_paper_latex` / `read_paper_section` |
| 要 BibTeX | `export_citations` |
| 跨源（含 PubMed、Crossref、中文库） | 还是本 CLI |

## 与其他 skill 的分工

- 只做**检索/下载/取全文**；**核验著录**走 `whale-girl-academic-citation`，格式走 `D:\dsh-local\data\csl\`
- 全流程规范见母树干 `paper-spec-hub`
- 精读提炼走 `whale-girl-paper-reading`
