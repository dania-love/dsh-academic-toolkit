---
name: whale-girl-block-diagram
description: 画工程图：流程图（工程/业务）、软件分层与模块框图、硬件系统框图，都按规范出 PNG。几何由脚本保证——正交连线、无斜线、符号标准、字号统一。主人说「画个流程图 / 画个框图 / 系统结构图 / 数据流图 / 整改这张图」时用它。
---

# 工程图（流程图 / 软件框图 / 硬件框图）

三类图三种画法，别混着来。**所有图都由脚本渲染，不手搓坐标。**

| 要画什么 | 用谁 | 为什么 |
|---|---|---|
| 工程/业务流程、判定分支、回环 | `engdiagram.Flow` | 竖向主流 + 侧支 + 正交回环，符号齐全 |
| 软件分层、模块组成、数据流 | `engdiagram.Board` | 横带分层，带内并排，层间细箭头 |
| 硬件系统框图（主控居中） | `blockdiagram.Canvas` | 主控居中、四边分布、无箭头、贴边框 |
| 电路/原理图（元件级） | `schemdraw` | 标准电路符号，逐段走线天然正交 |

## 一、先记住这几条硬规矩

1. **正交**：只允许水平线、垂直线、直角折线。**任何一条斜线都算不合格**。
2. **硬件框图的指向线不画箭头**（主人明确要求）；**流程图要箭头**（表示流向），这是两者的区别。
3. **线要贴边框**：起点终点落在盒子边界上，不留缝、不插进盒子内部。
4. **主控居中**（硬件图）：核心块放画面中心，且明显比外围块大。
5. **起止框**：流程图用圆角矩形，开始与结束的形状、尺寸完全一致。
6. **判定框**是菱形，两个出口必须标「是 / 否」。
7. **图内不写图题**：图题给 Word 的题注（否则一份图两个标题）。
8. **字号统一**：节点 17、连线标签 14、层名 15。别一张图里三种字号。
9. **中文用微软雅黑**（`C:/Windows/Fonts/msyh.ttc`），不指定就是方块。
10. **2 倍超采样**：`Canvas` 内部已按 2× 画再缩回，插进 Word 不发虚。

## 二、流程图

```python
import sys; sys.path.insert(0, r'C:/Users/YOUR_NAME/.dsh/skills/whale-girl-block-diagram/scripts')
from engdiagram import Flow

f = Flow(width=860, margin=44)
n1 = f.start('开始')
n2 = f.proc('需求分析与指标分解')
n3 = f.proc('方案设计 / 选型')
n4 = f.decision('评审通过？')
n5 = f.side_branch(n4, '修改方案', '否', side='right', back_to=n3)   # 侧支 + 自动回环
n6 = f.proc('详细设计与实现')
n7 = f.decision('测试合格？')
n8 = f.side_branch(n7, '定位并修复', '否', side='right', back_to=n6)
n9 = f.io('输出报告与交付物')
n10 = f.end('结束')
f.link(n1, n2); f.link(n2, n3); f.link(n3, n4); f.link(n4, n6, label='是')
f.link(n6, n7); f.link(n7, n9, label='是'); f.link(n9, n10)
f.save('flow.png')
```

- `start / end` 圆角、`proc` 矩形、`decision` 菱形、`io` 平行四边形、`sub` 预定义过程（双竖线）。
- `side_branch(判定框, 文字, 标签, side='right', back_to=上游节点)` 一次搞定「判定 → 侧支 → 绕回去」。
- 主流沿 col=0 自上而下，**按加入顺序排行**；侧支自动放到右列（或 `side='left'`）。
- 回环自动走外侧通道，不会穿过别的盒子。
- 节点文字里可以用 `\n` 换行。

## 三、软件分层图

```python
from engdiagram import Board
b = Board(width=900)
b.layer('表现层', ['桌宠窗口', 'QQ 消息', '网页控制台'])
b.layer('接口层', ['本地宿主 19528', 'QQ 桥 19600', '群聊桥 3100'])
b.layer('能力层', ['61 个 skill', '记忆与库', '画图 / Office'])
b.layer('底座', ['DSH 内核', 'NapCat', '守护进程'])
b.link('桌宠窗口', '本地宿主 19528', 'HTTP')     # 可选：层间箭头，按文字匹配
b.save('board.png')
```

## 四、硬件系统框图（主控居中）

沿用 `scripts/blockdiagram.py` 的 `Canvas`：`box / link_h / link_v / link_L / label / title`，
连线强制正交、无箭头、贴边框、可 2 倍导出。写法见 `scripts/example_hw.py`。

要元件级电路图（电阻电容三极管、走线带符号）就用 `schemdraw`：

```python
import schemdraw, schemdraw.elements as elm
with schemdraw.Drawing(show=False, font=r'C:/Windows/Fonts/msyh.ttc', dpi=300) as d:
    d += elm.Resistor().label('R1 10kΩ')
    d += elm.Capacitor().down().label('C1 100nF')
    d += elm.Ground()
    d.save('rc.png')
```

> ⚠️ schemdraw 的 `font` 必须显式给 TTF 路径，默认 DejaVu 会出方块。

## 五、为什么不用那些「自动画图库」

2026-10-21 实测过一轮，结论记在这里，省得下次再试：

| 库 | 结论 |
|---|---|
| `blockdiag` | **坏**。还在调 `ttfont.getsize()` 和 `Image.ANTIALIAS`，Pillow 12 已删；Pillow 9.5 没有 cp312 轮子；修复 PR 没合并 |
| `diagrams` / `graphviz` / `pydot` | 都要 `dot.exe`，官方 Windows 只给安装器（要管理员）；且 `splines=ortho` 不支持端口和边标签 |
| `svg_schematic` | GPL-3.0，只出 SVG，转 PNG 还要 libcairo |
| `mermaid-cli` | 要 Node + 一整套 Chrome（150 MB+），且**不保证正交**（dagre 出的是曲线） |
| `mermaid-py` | 把图发给 mermaid.ink 在线渲染 —— 内容出网，不行 |
| `svgbob` / `asciiflow` | 只出 SVG / 纯网页 |
| `drawio` | 正交最强，但 144 MB Electron + GPL，只适合人工兜底 |

**能保证「只走水平垂直」的，实际只有三条路**：schemdraw 逐段画、drawio 的正交边、自己在 Pillow/matplotlib 层画。
前两个里只有 schemdraw 是纯 Python 可编程的 —— 所以本技能用 `engdiagram`（自绘）+ `schemdraw`（元件级）。

## 六、自检清单（交付前逐条过）

- [ ] 有没有斜线？（逐段看 dx==0 或 dy==0）
- [ ] 有没有线穿过别的盒子内部？
- [ ] 线两端是否正好落在边框上？
- [ ] 判定框两个出口都标了是/否？
- [ ] 起止框形状尺寸是否一致？
- [ ] 硬件图有没有多余的箭头？（应该没有）
- [ ] 图里的术语、数值与正文/表格是否完全一致？
- [ ] 图内有没有误写图题？（应该没有，交给 Word 题注）
- [ ] 字号是否只有三种？（17 / 15 / 14）

## 六之二、论文流程图五条硬规则（2026-12-07）

论文里的流程图/框架图/数据流图，除了正交，还必须满足：

1. **颜色有语义**：同一颜色只能对应同一类对象（蓝=数据/存储、绿=执行/修改、橙=检查/交付、灰=输入/候选）；换色必须在图注或图内图例说明依据，禁止乱上色。
2. **箭头唯一且居中**：一条箭头只指向一个框，落点在目标框边正中；禁止四箭头分叉指向三框，也禁止多箭头挤同一目标。
3. **文字完全包裹**：框内文字必须换行/缩字号，任何字符不得越出边框；放不下就改框尺寸或改短文案。
4. **拐角圆角连续**：有拐角的连接线用 2–4 pt 小圆角过渡，箭头只在最终端，拐角处不放箭头。
5. **箭头与框留隙**：箭头尖端与目标框边留 3–5 pt 空隙，不重合、不压框；起始端贴源框边。
6. **箭头形态**：箭头要像 `→`，有线身 + 小三角头；头长约 0.12–0.16 cm、宽约 0.08–0.10 cm，禁止细线接巨大三角。
7. **连线不得穿框**：无关的线不得擦、切、重叠或穿过任何内容框；有关联时必须从源框边连到目标框边，必要时绕行，不能从框内穿过。

## 七、常见坑

- Word 落版：图片用**上下型环绕**（`wdWrapTopBottom=4`），图片独占段、图前留空段、图注紧随；不要默认嵌入/四周型，也不要把图塞进正文行内。

- **斜线来自「就近连」**：想省事就从角到角拉直线，一定违规。先定通道再连线。
- **中文方块**：忘了给 `font=` 或没指定 `msyh.ttc`。
- **图被画布切掉**：回环通道要留 28~34 px 边距；`Flow` 已自动留，自己画 `Canvas` 时注意。
- **插入 Word 后模糊**：`Canvas` 已 2× 超采样并设 220 dpi，别再用截图。
- **换图导致版式乱**：替换 docx 内图片时保持原图宽高比，改 `word/media/imageN.png` 而不是整篇重排。

---

## 升级判据：什么时候必须改用 archify（2026-11-15 主人立，AGENTS 第十八条）

> **原话**：「对全局 dsh 任意会话，流程图、系统流图等不仅严格按照 mermaid 格式，而且有必要情况下要求一定要借助 archify 生成。」

**本 skill 默认用 mermaid；但满足下表任一条件时，必须改用 archify**（`D:\tools\archify-main`）：

| # | 触发条件 |
| --- | --- |
| 1 | 节点 **> 25 个** |
| 2 | 需要**分层/分带**结构 |
| 3 | 需要**严格正交直角连线** |
| 4 | 需要**精确控制布局**（固定位置/同一行） |
| 5 | 节点里要嵌**代码/路径/端口**等大量细节文本 |
| 6 | 给**论文/正式交付**且要求印刷级清晰 |
| 7 | 主人明确说「画个架构图/系统图/调用关系图」 |

**口诀**：能用 mermaid 说清就用 mermaid；说不清的，直接上 archify。**不要硬塞。**

**archify 用法**：
```bat
"%NODE%" D:\tools\archify-main\archify\bin\archify.mjs render <type> 图.json 输出.html
python D:\academic-tools\tools\shot_archify.py   :: 截图
```
11 种图型：architecture / workflow / sequence / dataflow / lifecycle / erd / tree / class / timeline / waterfall / explainer
