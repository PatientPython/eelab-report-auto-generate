---
name: eereport-handwrite-transmit
description: 将Markdown电子实验报告转换为手写体PDF。继承handwrite-transmit功能，新增自动页眉（白底居中机构名称+下划线）、支持禁用页眉。当用户要求"生成手写体PDF"、"将报告转为手写"、"手写风格PDF"、"handwritten PDF"时触发。
---

# EEReport-Handwrite-Transmit: 电子实验报告手写体PDF生成器

将Markdown电子实验报告转换为手写风格的PDF文档，模拟真实的手写效果。

## 核心功能

- **手写字体**: 使用李国夫手写字体 (liguofu.ttf)
- **手写效果**: 基于Handright官方库的双层随机扰动（整体+笔画级）
- **标点过滤**: 自动移除标点符号，更适合手写风格
- **纯白背景**: 干净整洁的白底，无网格干扰
- **智能分页**: 最大化页面利用率，支持段落跨页拆分
- **图片嵌入**: 支持Markdown中的图片，自动嵌入到PDF相应位置
- **自动页眉**: 白底居中显示"电工电子国家级实验教学示范中心（哈尔滨工业大学）实验报告"，带下划线

## 字体配置

字体搜索路径（按优先级）:
1. `C:/Windows/Fonts/liguofu.ttf` (推荐: 先将字体安装到此)
2. `C:/Windows/Fonts/simhei.ttf` (备用)
3. `C:/Windows/Fonts/msyh.ttc` (微软雅黑)

## 文件路径规范

### 输入文件位置

Markdown格式的实验报告应位于：
```
实验x: (实验名)/实验报告/实验报告.md
```

### 输出文件位置

手写体PDF将保存在实验报告同目录下：
```
实验x: (实验名)/实验报告/实验报告_手写体.pdf
```

## 页眉配置

页眉参数（可在脚本中修改常量）:
| 参数 | 默认值 | 说明 |
|------|--------|------|
| `HEADER_TEXT` | "电工电子国家级实验教学示范中心（哈尔滨工业大学）实验报告" | 页眉文字 |
| `HEADER_FONT_SIZE` | 11 | 页眉字体大小(pt) |
| `HEADER_HEIGHT` | 50 | 页眉白底区域高度(pt) |
| `HEADER_MARGIN_TOP` | 18 | 页眉上边距(pt) |
| `HEADER_LINE_MARGIN` | 4 | 页眉文字到下划线距离(pt) |

## 使用流程

### Step 1: 确认输入文件

用户需要提供Markdown格式的实验报告文件。询问确认:
- 输入文件路径：`实验x: (实验名)/实验报告/实验报告.md`
- 输出文件路径：默认在同目录生成 `实验报告_手写体.pdf`

### Step 2: 检查环境

```bash
# 检查Python依赖
python -c "import handright; import PIL; import reportlab; print('依赖正常')"
```

如果依赖缺失:
```bash
python -m pip install handright Pillow reportlab
```

### Step 3: 执行转换

运行转换脚本:

```bash
python ${SKILL_DIR}/scripts/generate_handwritten_pdf.py \
    --input "实验报告.md" \
    --output "实验报告_手写体.pdf" \
    --font "C:/Windows/Fonts/liguofu.ttf"
```

禁用页眉（生成纯手写体）:

```bash
python ${SKILL_DIR}/scripts/generate_handwritten_pdf.py \
    --input "实验报告.md" \
    --no-header
```

### Step 4: 确认结果

检查生成的PDF文件，告知用户输出路径。

## 脚本参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--input` | 输入Markdown文件路径 | 必填 |
| `--output` | 输出PDF文件路径 | {input}_手写体.pdf |
| `--font` | 字体文件路径 | 自动搜索 |
| `--font-size` | 字体大小 | 80 |
| `--line-height` | 行高 | 100 |
| `--no-header` | 禁用自动页眉 | false |

## 排版规范（参考minimax-pdf）

### 页面布局
- **纸张**: A4 (595 x 842 points)
- **页眉区域**: 顶部 68pt (HEADER_HEIGHT + HEADER_MARGIN_TOP)
- **内容边距**: 左50pt, 右50pt, 上118pt(含页眉), 下50pt
- **可用宽度**: 495pt
- **可用高度**: 约650pt

### 字号与行高
- **正文**: 16pt, 行高26pt (渲染时放大3倍)
- **标题h1**: 20pt
- **标题h2**: 18pt
- **标题h3/h4**: 16pt

### 页眉规范
- **字体**: 楷体(songti/STKAITI) 或系统默认中文字体
- **字号**: 11pt
- **背景**: 纯白色
- **下划线**: 1.5pt粗，黑线
- **位置**: 距顶部18pt，居中

### 手写随机化效果（基于Handright官方算法）
采用双层随机扰动机制，模拟真实手写效果：

**整体扰动**：
- 字体大小扰动 sigma: 1.5
- 行间距扰动 sigma: 8
- 字间距扰动 sigma: 1.5

**笔画级扰动**（核心！）：
- 笔画X方向偏移扰动 sigma: 2.0
- 笔画Y方向偏移扰动 sigma: 2.0
- 笔画旋转角度扰动 sigma: 0.08

**额外随机效果**：
- **页边距随机**: 每页的左右边距有±8pt的随机微调
- **行首位置随机**: 每行的起始位置有±3pt的随机偏移
- **分割线随机**: 分割线的起止点有轻微随机偏移
- **页码位置随机**: 页码位置有轻微随机偏移

## 图片支持

当Markdown文件中包含图片时（如 `![标题](./images/image.png)`），图片会：
1. 自动解析图片路径（支持相对路径和绝对路径）
2. 按原始文档顺序嵌入到PDF对应位置
3. 保持宽高比缩放，最大宽度430pt，最大高度300pt
4. 图片标题（alt text）会以手写风格显示在图片下方

## 标点符号处理

自动移除以下标点:
- 中文标点: `，。！？；：""''【】（）、·—…`
- 英文标点: `,!?;:"'()[]`

数学公式简化:
- `\frac{a}{b}` → `(a)/(b)`
- `\sqrt{x}` → `根号(x)`
- `\sum` → `求和`
- `\int` → `积分`
- `\alpha` → `α`

## 错误处理

| 错误 | 处理方式 |
|------|----------|
| 字体文件不存在 | 尝试备选字体，报告错误 |
| 输入文件不存在 | 告知用户并要求提供正确路径 |
| PDF生成失败 | 检查reportlab依赖，显示详细错误 |

## 首次使用配置

如果用户反馈字体无法加载，指导用户:

1. 将 `liguofu.ttf` 复制到 `C:/Windows/Fonts/` 目录
2. 或修改脚本中的 `FALLBACK_FONTS` 列表添加自定义路径

## 依赖项

- Python 3.9+
- handright
- Pillow
- reportlab

安装命令:
```bash
pip install handright Pillow reportlab
```
