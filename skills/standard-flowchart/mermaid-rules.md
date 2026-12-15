# mermaid 落地手册（standard-flowchart 参考件）

配套 SKILL.md 第 3、7 节。**能直接复制跑通**，不写伪代码。

## 1. 完整可跑模板（黑白主题 + 直角连线 + 中文）

config.json（放在 .mmd 同目录）：

    {
      "theme": "base",
      "themeVariables": {
        "primaryColor": "#FFFFFF",
        "primaryTextColor": "#000000",
        "primaryBorderColor": "#000000",
        "lineColor": "#000000",
        "secondaryColor": "#FFFFFF",
        "tertiaryColor": "#FFFFFF",
        "edgeLabelBackground": "#FFFFFF",
        "fontFamily": "Microsoft YaHei, SimHei, sans-serif",
        "fontSize": "16px"
      },
      "flowchart": { "curve": "stepBefore", "htmlLabels": true, "nodeSpacing": 40, "rankSpacing": 50 }
    }

flow.mmd（首行是初始化指令，第二行起才是图）：

    %%{init: {"theme":"base","themeVariables":{"primaryColor":"#FFFFFF","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","edgeLabelBackground":"#FFFFFF","fontFamily":"Microsoft YaHei, SimHei, sans-serif","fontSize":"16px"},"flowchart":{"curve":"stepBefore"}}}%%
    flowchart TD
        s([开始])
        n1[初始化外设]
        d1{按键按下}
        n2["切换模式（点对点、组网）"]
        n3[保持当前模式]
        io[/显示状态/]
        e([结束])
        s --> n1 --> d1
        d1 -->|是| n2 --> io
        d1 -->|否| n3 --> io
        io --> e

**要点**：TD 一行只写一个节点的定义，连线集中在后面 —— 改图时只动连线区，不碰节点区。

## 2. 渲染命令（先判定有没有 CLI，别硬跑）

第一步（机械判定）：

    command -v mmdc || echo NO_CLI

**情况 A：有 mmdc**

    mmdc -i flow.mmd -o flow.png -w 1800 -b white -s 2 -c config.json

- -w 1800：输出宽 1800px（≥1600，符合 SKILL.md R7.4）
- -b white：底色白（黑框黑字白底的必要条件）
- -s 2：2 倍超采样，插进 Word 不发虚
- -c config.json：主题从这里来；.mmd 里的 init 指令与它冲突时以 init 为准，**两处必须一致**

**情况 B：没有 mmdc（本机实测就是这种情况）**

本机 `command -v mmdc` 为空，且 node 不在 PATH（只有运行时自带：
`C:/Users/YOUR_NAME/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/node/bin/node.exe`）。
两条路选一条，**别假装命令存在**：

1. 一次性联网装（装完才有 A）：
   `npx -p @mermaid-js/mermaid-cli mmdc -i flow.mmd -o flow.png -w 1800 -b white -s 2`
   判定：装完再跑 `command -v mmdc`，仍有输出才能用 A。
2. 纯 Python 兜底（不联网、不装包，只用 matplotlib）：用横竖线段 + 圆角/菱形/平行四边形自己画，等效于 mermaid 的效果与主题。要点：
   - 只用 `ax.plot([x1,x2],[y1,y1])`、`ax.plot([x,x],[y1,y2])` —— 天然直角，不可能出现斜线；
   - 字体 `C:/Windows/Fonts/msyh.ttc`；
   - `dpi=200`、`figsize` 换算到 1800px 宽；
   - 框内文字仍然按 SKILL.md 第 5 节的标点规则。

选择判据：**要改图 3 次以上就用 A（.mmd 一行改动即重渲）；一次性出图用 B 更快**。

## 3. 特殊字符：写法与转义

| 想写 | 写法 | 说明 |
| --- | --- | --- |
| 圆括号 | `n["文字（说明）"]` | 必须整段加双引号 |
| 斜杠 | `n["A/B 通路"]` | 必须加引号 |
| 冒号 | `n["模式：组网"]` | 必须加引号；总流程图里直接禁用它 |
| 百分号 | 不用；换成"百分比" | 两个百分号连写是注释语法 |
| 引号本身 | 外层用双引号、内层用中文引号 | 英文引号会截断字符串 |
| 换行 | `n["上行<br/>下行"]` | 只在 htmlLabels 为 true 时生效 |

## 4. 渲染炸掉的 10 个原因（按出现频率排）

1. 文字里有圆括号却没加双引号 —— 最常见，报错位置还常常指错行。
2. 中文全角顿号、逗号写进判定框后与"|"标签混用 —— 判定框里只用文字，别塞标点。
3. 连线写 `d -->|是| n2 --> io` 时中间夹了定义 —— 定义与连线分两区。
4. 节点 ID 用中文或带 `-` —— ID 只允许 ASCII 字母数字下划线。
5. 同一 ID 定义两次但形状不同（`s([开始])` 后又 `s[开始]`）—— 后者覆盖前者，形状静默变掉。
6. `flowchart` 写成 `graph`（旧语法）—— 能用但拿不到部分新形状。
7. init 指令不是**第一行**（前面有空行或注释）—— 被当普通文本，主题不生效。
8. config.json 里有中文标点或注释 —— JSON 不允许注释，直接解析失败。
9. 字体名写成 `微软雅黑` —— 必须写英文名 `Microsoft YaHei`。
10. 输出文件名带中文且路径含空格未加引号 —— 命令层失败，不是 mermaid 的问题。

## 5. 与 Word 的配合（数值已算好）

| 项 | 值 | 判定 |
| --- | --- | --- |
| 正文宽（A4，左右边距 3.17cm） | 14.66cm | 图宽 ≤ 14.66cm |
| 建议图宽 | 14.0~14.6cm | 统一取 14.4cm |
| PNG 像素宽 | ≥1600 | `python -c "from PIL import Image;print(Image.open('f.png').size)"` |
| 段落 | 独占、居中、段前段后 6pt | 图与正文不同段 |
| 题注 | 图下方，`图 3-1 软件总流程图` | 编号与章节一致 |

插入方式二选一：

- **嵌入型（优先）**：python-docx 的 `doc.add_picture(path, width=Cm(14.4))`，再给所在段落设居中。
- **上下型环绕**：需要文字贴着图上下流动时，在 drawing 里加 OOXML `<wp:wrapTopAndBottom/>`；一般论文用嵌入型即可，兼容性最好。

## 6. 交付检查命令（三条，跑完贴输出）

    # 1 标点（总流程图：只允许圆括号与顿号）
    grep -nP '[？。，！；：“”‘’…～]' flow.mmd || echo PUNCT_OK

    # 2 形状：有判定框就必须有是/否标签
    grep -nE '\{.*\}' flow.mmd ; grep -cE '\|是\||\|否\|' flow.mmd

    # 3 图宽
    python -c "from PIL import Image;w,h=Image.open('flow.png').size;print(w,h,'OK' if w>=1600 else 'TOO_SMALL')"
