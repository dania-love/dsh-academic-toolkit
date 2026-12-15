---
name: whale-girl-office-beautify
description: 美化已有的 Word（.docx）/PPT（.pptx）：只改字体、字号、行距、段距、缩进、标题层级、表格样式、图片尺寸与版心，**一个字都不改**。内置内容指纹守卫（改动了就自动回滚）。主人说「美化一下这份 PPT / 把这份 Word 排版弄好看点 / 统一一下格式 / 按论文格式排一下」时用它。
---

# Word / PPT 美化（只动外观，不动文字）

## 一、什么时候用它

- 主人发来一份现成的 .docx / .pptx，说「美化」「排版」「统一格式」「看着乱」「按标准排一下」。
- 她自己做完的文档，交付前统一一遍外观。
- **不要**用它做「写一份新的」——那是 `office-docx` / `office-pptx` 的事。

## 二、铁律（违反任何一条都不要交）

1. **一个字都不改。** 不增、不删、不改标点、不在中英文之间插空格。
2. **先备份，再动手。** 脚本会自动生成 `原文件.bak-时间戳.docx`。
3. **信任守卫，不信自己。** 脚本改完会重新抽一遍全文比对 sha256；不一致就自动回滚并报错。看到 `"same": false` 就当没做过。
4. **不确定就先 `--dry`**，把「会改多少段/多少表」报给主人看。

## 三、怎么跑

```bash
PY="C:/Users/YOUR_NAME/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
SK="C:/Users/YOUR_NAME/.dsh/skills/whale-girl-office-beautify/scripts/office_beautify.py"

# 先看会改什么（不写盘）
"$PY" "$SK" beautify 报告.docx --dry

# 就地美化（自动备份 + 守卫）
"$PY" "$SK" beautify 报告.docx

# 另存一份
"$PY" "$SK" beautify 报告.docx --out 报告-美化版.docx

# PPT（默认 deck 档：微软雅黑、标题 32、正文 18、行距 1.2）
"$PY" "$SK" beautify 汇报.pptx

# 只校验两份文件的文字是否一致
"$PY" "$SK" check 原稿.docx 美化后.docx
```

> ⚠️ **必须用上面的绝对路径调 Python。** PATH 上的 `python` 是 LibreOffice 自带的 3.13，里面没有 python-docx，会直接 `ModuleNotFoundError: docx`。

### 档位（`--profile`）

| 档 | 正文 | 标题 | 版心 | 适合 |
|---|---|---|---|---|
| `clean`（默认） | 宋体 12pt / Times，1.5 倍 | 微软雅黑，18/15/13 | 2.54 / 3.17 cm | 技术报告、课程设计、项目文档 |
| `official` | 仿宋 16pt，1.5 倍 | 黑体 22 | 3.7/3.5/2.8/2.6 | 公文、通知、总结 |
| `academic` | 宋体小四，1.5 倍，首行缩进 2 字符 | 黑体 16/14/12 | 2.54 / 3.17 cm | 论文、期刊投稿 |
| `deck` | 微软雅黑 18pt，行距 1.2 | 微软雅黑 34/32 | — | PPT |

## 四、它到底改了什么

**docx**
- 页面：版心四边；关掉中文行网格（`docGrid` 会把行距量化成固定值，不关就「设了 1.5 倍看着没变」）。
- 样式：`Normal` / `Heading 1–6` / `Title` / `Caption` 的字号、字体、粗细、段前后、行距。
- 段落：按样式名判角色（标题 N / 标题 / 副标题 / 题注 / 列表 / 正文），正文加首行缩进 2 字符（用 `firstLineChars`，换字号不跑版），标题清缩进、加段前距。
- 每个 run：中文 `w:eastAsia` + 西文 `w:ascii/hAnsi` + `w:hint="eastAsia"`，并**删掉 `w:*Theme` 属性**（不删字体永远不生效）。
- 表格：三线表（顶/底 1.5 磅、表头下 0.75 磅、无竖线），表头加粗。
- 图片：超过版心宽的缩到版心宽（只改 `wp:extent`，不裁不删）。
- 中文排版小事：避头尾、中西文自动间距、允许标点溢出。

**pptx**
- 每一页每个 run：`a:latin` / `a:ea` / `a:cs` 三件套（python-pptx 只写 latin，不补 ea 中文就回落主题字体）。
- 段落：行距、段前后；标题占位符不加段前距。
- 文本框：内边距收到 0.1 英寸、`word_wrap` 打开。
- 表格：字号统一、行距、表头加粗。
- 母版 `txStyles` 的 titleStyle/bodyStyle 也写一遍，这样**新加页不会又变回默认字体**。

**它不改**：文字、段落顺序、图片内容、图表数据、页眉页脚文字、批注、修订。不带页码——加页码算「加内容」，主人明确要才另外做。

## 五、守卫怎么工作

1. 动手前：解包 zip，按文档顺序抽 `word/document.xml` + 页眉页脚 + 脚注 + 批注里的全部 `w:t`（pptx 抽所有 `a:t` 和备注），归一化（NFC、换行、NBSP、零宽字符）后存一个 sha256。
2. 动手后：再抽一次，比对「段数 + 字符数 + sha256」。
3. 不一致：把备份还原回去，`ok: false`，退出码 4。
4. `check` 子命令可以任何时候单独验两份文件。

**为什么抽 `w:t` 而不是用 python-docx 的 `paragraphs`**：表格单元格、文本框、页眉页脚、脚注都不在 `document.paragraphs` 里，只比它会漏检。直接扫 XML 最硬。

## 六、常见坑

- **字体设了没反应**：十有八九是 `w:asciiTheme` 这些主题属性还在。脚本会删，手改时别忘。
- **中文变成宋体英文也变宋体**：`w:hint` 没设成 `eastAsia`。
- **PPT 打开提示「需要修复」**：`a:rPr` 的子元素顺序乱了（`latin/ea/cs` 必须按 schema 排在 fill/effect 之后）。脚本用 `pptx_fix_order()` 兜住，自己加元素时也要走它。
- **SmartArt / 3D / OLE**：python-pptx 保存时可能丢件。脚本自带文字守卫但管不了这些，遇到复杂 PPT 先 `--out` 另存、打开抽查。
- **表格样式 KeyError**：`table.style = 'XXX'` 要求 `styles.xml` 里已经有这个 styleId；脚本因此直接写 `w:tblBorders`，不依赖样式表。
- **页眉页脚文字**：脚本不碰；如果主人要改页眉，那是改内容，得单独确认。

## 七、做完怎么汇报

给主人看三行就够：

```
美化了 X 段 / Y 个 run / Z 张表；文字没动（986 段、14436 字，指纹一致）；
备份在 报告.bak-20261021-160722.docx
```

不要贴整份 JSON，除非他问细节。
