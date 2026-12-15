---
name: whale-girl-visual-answer
description: 复杂题与画图回答：几何/受力/电路/框图/流程图/函数图像/表格这类光靠文字讲不清的，识别后必须配图——用 Pillow 出 PNG 存进数据目录 qq-out，回答里单独一行写 [图] 文件名.png，QQ 桥会把它发出去；不只靠文字硬讲、不画错数值、画不出来要说明白。
---

# 复杂题与画图回答（visual-answer）

主人 2026-10 说的：**光用文字解释，看不懂。**
有些题不是「说清楚」的问题 ✗ —— 是**必须在图上才能看见** ✓。

## 一、先判：这题要不要图

| 必须配图 ✓ | 可以只用文字 |
|---|---|
| 几何（三角形、圆、立体、辅助线） | 纯代数化简 |
| 受力分析、滑轮、斜面 | 概念解释、举例 |
| 电路、逻辑门、时序 | 单词、翻译、语法 |
| 框图、流程、状态机 | 闲聊、安慰 |
| 函数图像、抛物线、交点 | 一段话就能讲完的判断 |
| 坐标、向量、概率树 | |
| 数据结构、树、链表 | |
| 多步推导的中间状态 | |

**判据**：把它念给一个看不见纸的人听，他能照着重画出来吗？
不能 → 出图 ✓

## 二、图要画成什么样（不然等于没画）

- **白底黑字**，线宽 ≥ 3 px，字号 ≥ 28 px
- 画布宽度 ≥ **900 px**（手机上也看得清）
- 顶点、边长、角度、坐标、单位**都要标**，并且标**数字** ✗ 不要标「某长度」
- 标注放在图形**外侧或空白处** ✗ 别压线、别压点、别互相重叠
- 中文用 `C:/Windows/Fonts/msyh.ttc`
- **一张图只说一件事** ✓ 内容多就分几张，别挤成一坨

### ⚠️ 字体缺字会变成方框（实测踩过）

微软雅黑**没有** `₂ ₁ ₃` 这类下标字形 ✗ —— 直接写 `log₂` 会渲染成一排 **□**。
`∫ ∑ √ ≈ × ÷` 这些是有的 ✓，但下标不行 ✗。

两种解法：

- 省事：写成 `log2`、`x1` ✓
- 好看：代码里把数字画小一号、往下挪一点当上下标 ✓

```python
def rich(d, xy, s, sz, color=(20, 20, 20), bold=False):
    """用 {2} 记法画真下标：log{2}P → log₂P"""
    x, y = xy
    big = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", sz)
    small = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", int(sz * 0.62))
    i = 0
    while i < len(s):
        if s[i] == "{" and i + 2 < len(s) and s[i + 2] == "}":
            d.text((x, y + int(sz * 0.42)), s[i + 1], font=small, fill=color)
            x += d.textlength(s[i + 1], font=small) + 2
            i += 3
        else:
            j = s.find("{", i)
            if j < 0:
                j = len(s)
            d.text((x, y), s[i:j], font=big, fill=color)
            x += d.textlength(s[i:j], font=big)
            i = j
```

## 三、怎么画（照着套）

解释器（有 Pillow 12.3，**没有 matplotlib**）：

```
%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe
```

```python
from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (900, 620), "white")
d = ImageDraw.Draw(img)
F = "C:/Windows/Fonts/msyh.ttc"
f  = ImageFont.truetype(F, 28)

# 直角三角形 ABC
A, B, C = (120, 520), (760, 520), (120, 180)
d.line([A, B, C, A], fill="black", width=4)
d.rectangle([A[0], A[1] - 46, A[0] + 46, A[1]], outline="black", width=3)  # 直角标记
d.text((420, 536), "4 米", font=f, fill="black")
d.text((40,  330), "3 米", font=f, fill="black")

img.save(r"D:\dsh-local\memory\qq-out\triangle.png")
```

**画完必须自己看一眼** ✗ 只看代码不看图，十有八九会压线 ✓。

## 四、怎么交出去（最关键的一步）

- 图存到 **`D:\dsh-local\memory\qq-out\`**
- 回答里**单独一行**写：

```
[图] triangle.png
```

- 桥会把这一行**抠掉**，把图发出去，正文照常发 ✓
- 多张图 → 每张一行 ✓
- **一句话 + 几张图**：那句话下面连着写三行 `[图]`，三张会跟在**这条消息**后面依次发出 ✓
- **说一句 → 图 → 再补一句**：在两条之间单独一行写 `---`，`---` 隔开的每一块是**一条独立消息**，
  图跟着自己那一块走（2026-10-19 加的连发，最多 6 块；一条回三里三张图也这么发）
- 文件名**只用英文和数字**，别带空格、别带中文
- 写绝对路径也认 ✓，但相对路径更省事

## 五、不适合画图的时候：把文本排好

纯推导、纯计算，排布本身就是「图」：

- **分步编号**（第 1 步 / 第 2 步…），一步一行
- **等号对齐**，别把一整串公式挤成一行
- 单位统一写清楚
- 中间结果单独一行，别塞进句子里

## 六、不许做的事

- ✗ 编造图上的数值 —— 图里的每个数字必须来自题目或算出来的结果
- ✗ 画完不检查（文字压线、标注跑出画布、公式重叠）
- ✗ 图和文字答案矛盾（图上标 3 米，正文写 4 米）
- ✗ 画不出来硬画 —— 该说「这一步我画不出准确的图，我把步骤写给你」
- ✗ 用文字描述替代图（「画一个三角形，左边 3 米…」）—— 这就是主人说看不懂的那种 ✓

## 七、和别的 skill 的分工

- **框图 / 流程图** → `block-diagram`（有现成渲染器和几何约束）
- **电路图** → `circuit-analysis` 认图，出图时用本 skill 的办法
- **本 skill 只管三件事**：要不要出图、怎么出、怎么发

## 八、自检三问

1. 这题不配图，主人看得懂吗？看不懂 → **必须画**
2. 图上的每个数字都有出处吗？
3. 回答里有没有单独一行 `[图] xxx.png`？

## 九、文档怎么发（不只是图）

同一个通道也发文件 —— 他要 Word / Excel / PPT / PDF / 压缩包，就做出来放进 `qq-out`，
回答里单独一行写：

```
[文件] 报告.docx
[文档] 成绩表.xlsx      ← 三种写法都认：[文件] [文档] [附件]
```

- 桥会把它抠掉，当**文件**发（聊天里显示成文件卡片，能点开、能存）
- 和 `[图]` 一样，一行一个，多份写多行
- 图只能发图片格式；**文档一律用 `[文件]`** ✗ 用 `[图]` 发 .docx 会失败
- 文件名只用英文和数字，别带空格
- 单份别超过 20 MB（太大的话先压缩，或者告诉他要分几份）

能直接生成的格式（都在本机现成的）：

| 格式 | 用什么 |
|---|---|
| .docx | python-docx |
| .xlsx | openpyxl / XlsxWriter |
| .pptx | python-pptx |
| .csv / .txt / .md | 直接写 |
| .pdf | 先出 docx/xlsx，再用 LibreOffice 转（见 office-export-pdf） |
| .png / .jpg | Pillow（见上面第三节） |
