# 电子实验报告自动化工具

本项目提供两个 Skills，用于将原始实验数据自动生成规范实验报告，并转换为手写体 PDF。不到十分钟即可生成实验报告。

---

## 文件夹结构

每个实验的文件夹结构如下：

```
实验x: (实验名)/
├── 预习指南与原始数据/
│   └── 实验x预习指南与原始数据.md   # OCR 识别后的原始数据
└── 实验报告/
    ├── 实验报告.md                  # 生成的 Markdown 实验报告
    ├── 实验报告_手写体.pdf          # 手写体 PDF（可选）
    ├── images/                      # 图表图片目录
    │   ├── table_xxx.png
    │   └── chart_xxx.png
    └── generate_figures.py          # 绘图脚本（可选保留）
```

---

## Skills

### 1. eelab-report-generator

从原始实验数据和预习指南自动生成完整的电子实验报告。

**触发方式**：提供包含实验指南和原始数据的 markdown 文件后自动使用。

**功能**：

- 提取并重组实验目的、设备、原理等内容
- 使用 Python matplotlib 绘制专业数据表格图片
- 自动嵌入图表到 Markdown 报告
- 字数控制（800-1000字）

**输入**：`预习指南与原始数据/实验x预习指南与原始数据.md`

**输出**：`实验报告/实验报告.md`

**字数统计**：

```bash
python scripts/word_counter.py 实验报告.md --min 800 --max 1000
```

---

### 2. eereport-handwrite-transmit

将 Markdown 实验报告转换为手写体 PDF。

**触发方式**：用户要求"生成手写体PDF"、"将报告转为手写"等。

**功能**：

- 使用李国夫手写字体 (liguofu.ttf)。这个可以自行上网下载选择。
- 基于 Handright 库的笔画级随机扰动效果
- 自动移除标点符号
- 自动添加白底页眉（电工电子国家级实验教学示范中心）
- 智能分页，内容紧贴页眉

**输入**：`实验报告/实验报告.md`

**输出**：`实验报告/实验报告_手写体.pdf`

**使用示例**：

```bash
python ${SKILL_DIR}/scripts/generate_handwritten_pdf.py \
    --input "实验报告.md"
```

**禁用页眉**：

```bash
python ${SKILL_DIR}/scripts/generate_handwritten_pdf.py \
    --input "实验报告.md" --no-header
```

---

## 工作流程

1. **OCR 识别**：将实验手册拍照或扫描，OCR 识别后保存为 `预习指南与原始数据/实验x预习指南与原始数据.md`
2. **生成报告**：提供原始数据文件，使用 `eelab-report-generator` 生成完整实验报告
3. **生成手写体**（可选）：使用 `eereport-handwrite-transmit` 将报告转换为手写体 PDF
4. **打印提交**：打印手写体 PDF，手写签名后提交

---

## 依赖

- Python 3.9+
- matplotlib（图表生成）
- handright、Pillow、reportlab（手写体 PDF）

安装命令：

```bash
pip install matplotlib handright Pillow reportlab
```

---

## 页眉配置（eereport-handwrite-transmit）

页眉参数可在脚本中修改：

| 参数                  | 默认值                                                   | 说明                 |
| --------------------- | -------------------------------------------------------- | -------------------- |
| `HEADER_TEXT`       | 电工电子国家级实验教学示范中心（哈尔滨工业大学）实验报告 | 页眉文字             |
| `HEADER_FONT_SIZE`  | 11                                                       | 页眉字体大小(pt)     |
| `HEADER_HEIGHT`     | 50                                                       | 页眉白底区域高度(pt) |
| `HEADER_MARGIN_TOP` | 18                                                       | 页眉上边距(pt)       |

---

## 操作流程演示

[电子技术报告自动生成操作流程演示](电子技术报告自动生成操作流程演示.mp4)

---

## 注意事项

1. **字体**：Windows 用户建议将下载好的字体安装到 `C:/Windows/Fonts/`
2. **字数**：生成的报告正文字数设置在 800-1000 字之间
3. **图表**：所有数据表格使用 Python 绘制，确保跨平台一致性
4. **路径**：遵循上述文件夹结构，确保输入输出路径正确
