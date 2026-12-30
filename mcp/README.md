# dsh-academic-mcp（学术包 MCP server）

把 `dsh-academic-toolkit` 的出图与论文工具封装成标准 **MCP（Model Context Protocol）over stdio** 服务器，让任何支持 MCP 的客户端都能以结构化工具调用它们。

- 实现：`mcp/server.py`，**纯 Python 标准库**（Python 3.8+），无需 `pip install mcp`。
- 协议：JSON-RPC 2.0 每行一条；支持 `initialize`、`ping`、`tools/list`、`tools/call`。
- 可移植：包根自动解析为 `mcp/` 的上一级，也可用 `ACADEMIC_TOOLKIT_ROOT` 指定；不依赖作者本机路径。

## 工具

| 工具 | 作用 | 底层脚本 |
|---|---|---|
| `academic_engines_status` | 检查 MATLAB / Origin（win32com + ProgID 注册）/ python-docx / 相似度依赖是否可用（只读、不启动软件） | — |
| `academic_figure_matlab` | MATLAB `-batch` 论文数据图：line/bar/scatter/line_symbol/area/stem/box/hist/heatmap/subplots，`--spec` 多面板，误差棒，对数轴，`--style acad\|default\|origin`，`--venue` 版式，导出 PDF/PNG 等 + `.m` + meta | `MATLAB使用/paper_figure_matlab.py` |
| `academic_figure_origin` | Origin COM（LabTalk）数据图：line/scatter/line_symbol/bar/area/box，图例 `||` 多行，对数轴，轴范围，线宽，网格，PDF/PNG + meta | `origin使用/paper_figure_origin.py` |
| `academic_figure_similarity` | 参考图与生成图的复合相似度（墨区 SSIM + 边缘 F1 + 墨量覆盖 + 配色 + 外接框 IoU） | `MATLAB使用/figure_similarity.py` |
| `academic_docx` | JSON → 样式驱动的论文 docx（章节树、图题/表题/三线表、域编号交叉引用） | `scripts/paper_docx.py` |

每个工具都带 `title`、`annotations`（readOnlyHint / destructiveHint / idempotentHint / openWorldHint）与 `outputSchema`；返回值包含：
- 文本内容：JSON（`ok`、`outputs`、`message`、`meta`、`stderr_tail` 等）；
- `structuredContent`：同一 JSON 对象；
- 出图工具默认附 **PNG 图片块**（`include_preview: true`），模型可直接看成品自检；
- 失败时 `isError: true`，并带上子进程 stderr 尾部。

## 快速开始

```bash
# 1) 协议级自测（不启动 MATLAB/Origin）
python mcp/test_mcp.py

# 2) 作为 stdio MCP server 启动（由客户端驱动）
python mcp/server.py
```

最小 MCP 客户端配置（任意支持 stdio 的宿主）：

```json
{
  "mcpServers": {
    "academic": {
      "command": "<带 numpy/Pillow/pywin32 的 python 解释器绝对路径>",
      "args": ["<包根>/mcp/server.py"],
      "env": {
        "ACADEMIC_TOOLKIT_ROOT": "<包根>",
        "MATLAB_EXE": "<MATLAB 可执行文件>",
        "WIN32_PY": "<带 pywin32 的 python 解释器绝对路径>",
        "ACADEMIC_DOCX_PY": "<带 python-docx 的 python 解释器绝对路径>",
        "ACADEMIC_MCP_TMP": "<可写临时目录，建议不放系统盘>"
      }
    }
  }
}
```

DeepSeek Harness（DSH）通过配置型 bundle 接入：

```yaml
- insert:
    - id: academic-mcp-client
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: academic
        transport: stdio
        command: '<python>'
        args: ['<包根>/mcp/server.py']
        env:
          ACADEMIC_TOOLKIT_ROOT: '<包根>'
          MATLAB_EXE: '<MATLAB 可执行文件>'
          WIN32_PY: '<带 pywin32 的 python>'
          ACADEMIC_DOCX_PY: '<带 python-docx 的 python>'
        toolCallTimeoutMs: 600000   # 必须调大：默认 60 秒，MATLAB 冷启动+出图可能超过 60 秒
        startupTimeoutMs: 30000
```

## 环境变量

| 变量 | 作用 | 默认 |
|---|---|---|
| `ACADEMIC_TOOLKIT_ROOT` | 学术包根目录 | `server.py` 上两级 |
| `MATLAB_EXE` | MATLAB 可执行文件 | `PATH` 里的 `matlab` |
| `WIN32_PY` | Origin COM 用的 Python（须有 pywin32） | 当前解释器 |
| `ACADEMIC_DOCX_PY` / `DSH_PY` | `paper_docx.py` 用的 Python（须有 python-docx） | 当前解释器 |
| `ACADEMIC_MCP_TMP` | 子进程 TMP/TEMP 目录 | `<包根>/.mcp-tmp` |
| `ACADEMIC_MCP_ALLOW_SYSTEM_DRIVE` | 设为 `1` 才允许写 C 盘 | 未设置（拒绝写 C 盘） |

## 设计要点（借鉴自 MATLAB 官方 MCP）

对照 MathWorks 官方 MATLAB MCP Server v0.18.0 的 `tools/list`（5 个通用工具：`detect_matlab_toolboxes` / `check_matlab_code` / `evaluate_matlab_code` / `run_matlab_file` / `run_matlab_test_file`）：

- 官方 MCP 提供的是 **通用 MATLAB 代码执行**，没有结构化的学术出图工具、版式/样式/导出/meta 管理，也没有图片返回。本 server 用结构化出图工具补上这一层；通用 MATLAB 执行仍交给官方 MCP，两者按场景分工。
- 沿用官方的工具描述范式：`title` + 精确 `description`（写清何时用、约束与危险）、`inputSchema`（绝对路径/枚举/默认值）、`annotations`、`outputSchema`，以及 `initialize` 的 server `instructions` 写选型规则。
- 官方没有而这里补上的：**PNG 预览图片块**、`academic_engines_status` 预检、`timeout_s` 透传、把 meta 与 stderr 尾部随结果返回、以及固定选型路由（优先 MATLAB/Origin，只有不可用或用户点名才回落 matplotlib）。

## 验证记录（作者环境，2026-12-30 实测）

| 项 | 结果 |
|---|---|
| `mcp/test_mcp.py`（协议级） | 11 PASS（initialize / protocol fallback / capabilities / instructions / 5 tools / schemas / annotations / status / unknown tool / unknown method） |
| MATLAB 出图（`sample_data.csv`，line，acad，ieee-tran，300 dpi） | 成功，27.2 s，rc=0；PDF 10708 B、PNG 38419 B、`.m` 1119 B、meta 1026 B；返回 1 张预览图 |
| Origin COM 出图（`sample_data.csv`，line，acad） | 成功，16.0 s，rc=0；PDF 19745 B、PNG 56535 B、meta 1072 B；返回 1 张预览图 |
| 相似度（MATLAB 图 vs Origin 图） | 成功，0.6 s；composite 0.4471（44.71，工程代理指标，跨引擎对照仅验证管道） |
| `academic_docx` | 成功，0.2 s，输出 74722 B `.docx` |

> 以上耗时与字节数为作者机器一次性实测，仅供对照；其他环境以实际为准。MATLAB/Origin 需自行安装并取得授权，本包不提供软件与许可。

## 已知边界

- `academic_figure_matlab` / `academic_figure_origin` 是对现有脚本的**薄封装**：图型/样式能力以脚本本身为限（如 Origin 复杂版式/模板/工程文件仍需 GUI 或模板，详见根 README 与 `knowledge/`）。
- 本 server 不提供 MCP `resources` / `prompts` 能力（仅 `tools`）。
- MATLAB 官方 MCP 的 `--extension-file` 自定义工具机制需把 MATLAB 函数放在 MATLAB path 上；当前更通用的是本 server 的 Python 封装。
