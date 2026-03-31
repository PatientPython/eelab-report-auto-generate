---
name: eelab-report-generator
description: 从原始实验数据和实验指南自动生成完整的电子实验报告。当用户提供包含实验指南和原始数据记录的markdown文件时使用此技能。适用于用户需要将原始实验数据转化为正式实验报告的场景，包括但不限于：用户提到"实验报告"、"生成报告"、"写报告"，或者传入包含实验数据的md文件。此技能会重新组织所有内容，用Python绘制专业图表，并以图片形式嵌入到markdown报告中。使用方式：用户传入类似"原始数据与指南.md"的文件后，自动生成完整实验报告。
---

# 实验报告生成器

## 概述

此技能用于将用户提供的**原始实验数据与指南**文件，自动转换为一份完整、规范的电子实验报告（Markdown格式）。报告中的图表使用Python（matplotlib）生成，以图片形式嵌入。

## 核心原则

1. **原始数据不能作为报告正文**：必须重新书写所有内容，用自己的语言详述整个实验过程。
2. **自己绘制表格**：所有数据表格不得直接复制原始数据，需要使用Python绘制专业表格图片。
3. **图表嵌入**：所有图表使用Python的matplotlib库生成PNG图片，然后以`![描述](路径)`的方式嵌入到Markdown报告中。
4. **专业严谨**：报告语言应正式、专业，符合高校实验报告的写作规范。

## 输入格式

用户会提供一个markdown文件，通常包含以下两个主要部分：

### 第一部分：实验指南
- 课程信息（课程名称、实验名称、学时等）
- 仪器设备列表
- 实验任务描述（基本任务和研究任务）
- 实验预习要求
- 实验过程指导（含电路图、步骤说明）
- 实验注意事项

### 第二部分：原始数据记录
- 各项实验的测量数据（以HTML table形式呈现）
- 包含标称值、测量值、误差等数据

## 输出格式

生成一份完整的Markdown实验报告，结构如下：

```markdown
# [实验名称]

## 一、实验目的

[从实验指南中提取并重新组织实验目的，用完整的句子表达]

## 二、实验设备

[列出所有使用的仪器设备，可用表格或列表形式]

## 三、实验原理

[根据实验内容，阐述相关的理论知识，如基尔霍夫定律、叠加定理等。
需要包含必要的公式（使用LaTeX语法）和原理说明]

## 四、实验内容与步骤

### 4.1 [子实验名称]

[详细描述实验步骤，包括：
- 电路连接方式
- 仪器设置方法
- 测量过程
- 注意事项]

[如有电路图，使用Python绘制或引用原始图片]

### 4.2 [子实验名称]
...

## 五、实验数据与分析

### 5.1 [对应子实验]

![数据表格描述](./images/table_xxx.png)

[对数据进行分析讨论，包括：
- 误差计算与分析
- 定律/定理验证
- 测量结果评价]

### 5.2 [对应子实验]
...

## 六、实验结论

[总结实验结果和收获，包括：
- 各实验任务的完成情况
- 定律/定理的验证结论
- 测量方法的比较和建议
- 实验中遇到的问题和解决方法]

## 七、思考题

[如果原始数据中有思考题，需要回答]
```

## 图表生成规范

### 绘图脚本要求

使用Python + matplotlib绘制所有表格和图表。脚本应保存在报告同目录下的`images/`文件夹中。

### 表格绘制模板

当需要将数据以表格形式展示时，使用matplotlib绘制表格图片，而不是使用Markdown表格：

```python
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def draw_table(headers, data, title, save_path, col_widths=None):
    """
    绘制专业数据表格
    
    Parameters:
    - headers: 表头列表
    - data: 二维数据列表
    - title: 表格标题
    - save_path: 保存路径
    - col_widths: 各列宽度比例（可选）
    """
    fig, ax = plt.subplots(figsize=(max(len(headers) * 2, 8), max(len(data) * 0.6 + 1.5, 3)))
    ax.axis('off')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    
    table = ax.table(
        cellText=data,
        colLabels=headers,
        loc='center',
        cellLoc='center'
    )
    
    # 设置表格样式
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.8)
    
    # 表头样式
    for j in range(len(headers)):
        cell = table[0, j]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    
    # 数据行交替颜色
    for i in range(1, len(data) + 1):
        for j in range(len(headers)):
            cell = table[i, j]
            if i % 2 == 0:
                cell.set_facecolor('#D6E4F0')
            else:
                cell.set_facecolor('#FFFFFF')
    
    if col_widths:
        for j, w in enumerate(col_widths):
            for i in range(len(data) + 1):
                table[i, j].set_width(w)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"表格已保存: {save_path}")
```

### 图表绘制要求

对于需要绘制的图表（如柱状图、折线图等）：

```python
def draw_chart(x_data, y_data, title, xlabel, ylabel, save_path, chart_type='bar'):
    """绘制数据图表"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if chart_type == 'bar':
        bars = ax.bar(x_data, y_data, color='#4472C4', edgecolor='white', width=0.6)
        for bar, val in zip(bars, y_data):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01*max(y_data),
                   f'{val}', ha='center', va='bottom', fontsize=10)
    elif chart_type == 'line':
        ax.plot(x_data, y_data, 'o-', color='#4472C4', linewidth=2, markersize=8)
    
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"图表已保存: {save_path}")
```

## 字数控制要求

报告正文（不含标题层级）字数必须控制在 **800 ~ 1000 字**之间。

- 低于 800 字：需要**扩充**内容
- 超过 1000 字：需要**缩减**内容
- 800 ~ 1000 字：符合要求

**重要提示**：由于初次撰写的报告通常偏长，**初稿目标建议设定为900-950字**。如果超标需要缩减，优先删除"实验结论"中的重复表述和冗余连接词。

字数统计使用 `scripts/word_counter.py`，排除：标题标记、图片引用、LaTeX 公式、代码块等非正文内容。

### 缩减策略（字数超过 1000 字时）

按以下优先级逐项精简，直到字数达标：

1. **大幅精简"实验结论"**：将每条结论压缩为一句话，删除"通过实验我们发现"、"结果表明"等开场白，直接陈述结论
2. **精简"数据分析"中的重复性表述**：只保留核心数据值和关键结论，删除"误差在允许范围内"等重复性结论
3. **合并步骤描述**：将4.1-4.7中多个相似步骤合并为1-2段简洁概括
4. **删除冗余连接词**：删除"因此我们可以得出"、"根据上述分析可知"等因果连接词
5. **精简思考题答案**：只保留直接回答，去掉举例和展开说明

### 扩充策略（字数不足 800 字时）

1. **在数据分析部分增加误差来源分析**：讨论测量误差、系统误差、随机误差的来源
2. **扩充实验结论**：增加对实验方法有效性的评价和对改进方向的讨论（1-2句话）
3. **在思考题部分增加简短举例**：但不展开，只补充一句话说明

## 文件路径规范

### 输入文件位置

原始数据与预习指南文件应位于：
```
实验x: (实验名)/预习指南与原始数据/
```

例如：`实验1：基本操作规范/预习指南与原始数据/实验1预习指南与原始数据.md`

### 输出文件位置

生成的实验报告和相关文件应保存到：
```
实验x: (实验名)/实验报告/
```

输出结构：
```
实验x: (实验名)/实验报告/
├── 实验报告.md              # 生成的Markdown报告
├── images/                 # 图表图片目录
│   ├── table_xxx.png       # 数据表格图片
│   └── chart_xxx.png       # 图表图片
└── generate_figures.py    # 绘图脚本（可选保留）
```

## 工作流程

### Step 1: 解析原始文件

仔细阅读用户提供的原始数据文件（位于"预习指南与原始数据"文件夹），提取：

1. **实验基本信息**：课程名、实验名、设备等
2. **实验指南内容**：实验任务、步骤、原理等
3. **原始数据**：所有HTML表格中的测量数据
4. **电路图**：记录图片路径，报告中引用

### Step 2: 编写Python绘图脚本

根据提取的数据，编写一个完整的Python脚本（`generate_figures.py`），生成所有需要的表格图片和图表。脚本应：

- 保存在报告所在目录
- 自动创建`images/`子目录
- 为每个数据表格生成一张PNG图片
- 如有需要，生成数据对比图、误差分析图等
- 使用中文字体，确保中文正常显示
- 所有图片保存到`images/`目录下

### Step 3: 运行绘图脚本

执行Python脚本生成所有图片文件。**如果matplotlib未安装，先执行**：
```bash
pip install matplotlib
```
确认所有图片都正确生成。

### Step 4: 撰写实验报告

基于实验内容和数据，撰写完整的实验报告Markdown文件：

1. **重新组织语言**：不要复制粘贴原始数据，用自己的话详述实验过程
2. **嵌入图片**：在适当位置嵌入生成的表格图片和图表
3. **数据分析**：进行详细的误差分析、定律验证等
4. **引用原始电路图**：如果原始文件中有电路图图片，可以直接引用
5. **公式**：使用LaTeX语法书写物理公式

### Step 5: 保存报告

将报告保存为 `实验报告.md`，保存在"实验报告"文件夹中：
- 路径格式：`实验x: (实验名)/实验报告/实验报告.md`
- 图片目录：`实验x: (实验名)/实验报告/images/`

### Step 6: 字数检查与调整

报告撰写完成后，立即运行字数统计脚本进行验证：

```bash
python scripts/word_counter.py 实验报告.md --min 800 --max 1000
```

根据返回结果判断：
- **status = OK**：字数符合要求，流程结束
- **status = SHORT**：字数不足，按扩充策略增加内容，重新保存并再次统计
- **status = LONG**：字数超标，按缩减策略精简内容，重新保存并再次统计

**重要**：每次调整后都必须重新运行 `word_counter.py` 验证，直到 status 返回 OK。

### 字数统计脚本使用说明

```bash
# 基本用法（检查字数，显示判断结果）
python scripts/word_counter.py 实验报告.md

# 指定字数范围
python scripts/word_counter.py 实验报告.md --min 800 --max 1000

# 显示详细统计信息
python scripts/word_counter.py 实验报告.md --verbose

# 输出 JSON 格式（便于程序解析）
python scripts/word_counter.py 实验报告.md --json
```

退出码含义：
- `0` = 字数符合要求（OK）
- `1` = 字数不足（SHORT）
- `2` = 字数超标（LONG）

## 注意事项

1. **字体问题**：matplotlib在不同系统上中文字体支持不同。脚本中应包含字体回退机制：
   ```python
   plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STSong', 'DejaVu Sans']
   ```

2. **图片路径**：报告中的图片路径使用相对路径（如`./images/xxx.png`），确保报告可移植。

3. **数据精度**：保持与原始数据相同的精度，不要擅自四舍五入。

4. **单位**：所有物理量必须标明单位。

5. **误差计算**：
   - 绝对误差 = 测量值 - 标称值
   - 相对误差 = (测量值 - 标称值) / 标称值 × 100%

6. **KVL验证**：回路电压代数和应等于零（考虑参考方向）。

7. **KCL验证**：节点电流代数和应等于零（流入为正，流出为负）。

8. **叠加定理验证**：各电源单独作用时的响应之和应等于共同作用时的响应。

## 实验报告语言风格

- 使用第一人称复数（"我们"）或被动语态
- 描述实验步骤时使用过去时
- 分析和结论使用现在时
- 避免口语化表达
- 专业术语准确无误
