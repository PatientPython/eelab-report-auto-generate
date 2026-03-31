"""
通用表格图片生成器
用于将实验数据绘制为专业的表格图片（PNG）。
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import sys

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STSong', 'KaiTi', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def draw_table(headers, data, title, save_path, col_widths=None, header_color='#4472C4'):
    """
    绘制专业数据表格并保存为图片。

    Parameters:
    ----------
    headers : list of str
        表头列表，如 ['序号', '标称值', '测量值', '误差']
    data : list of list
        二维数据列表，每行为一组数据
    title : str
        表格标题
    save_path : str
        保存路径（含文件名，如 './images/table1.png'）
    col_widths : list of float, optional
        各列宽度比例
    header_color : str, optional
        表头背景颜色，默认蓝色
    """
    n_cols = len(headers)
    n_rows = len(data)

    # 自动计算图片大小
    fig_width = max(n_cols * 2.2, 8)
    fig_height = max(n_rows * 0.65 + 2.0, 3)

    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.axis('off')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20, loc='center')

    table = ax.table(
        cellText=data,
        colLabels=headers,
        loc='center',
        cellLoc='center'
    )

    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.8)

    # 表头样式
    for j in range(n_cols):
        cell = table[0, j]
        cell.set_facecolor(header_color)
        cell.set_text_props(color='white', fontweight='bold')
        cell.set_edgecolor('#CCCCCC')

    # 数据行交替颜色
    for i in range(1, n_rows + 1):
        for j in range(n_cols):
            cell = table[i, j]
            if i % 2 == 0:
                cell.set_facecolor('#D6E4F0')
            else:
                cell.set_facecolor('#FFFFFF')
            cell.set_edgecolor('#CCCCCC')

    # 自定义列宽
    if col_widths:
        for j, w in enumerate(col_widths):
            for i in range(n_rows + 1):
                table[i, j].set_width(w)

    # 确保输出目录存在
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"表格已保存: {save_path}")


def draw_comparison_bar(categories, values_list, legend_labels, title, ylabel, save_path,
                        colors=None):
    """
    绘制分组柱状对比图。

    Parameters:
    ----------
    categories : list of str
        X轴分类标签
    values_list : list of list
        每组数据的值列表
    legend_labels : list of str
        图例标签
    title : str
        图表标题
    ylabel : str
        Y轴标签
    save_path : str
        保存路径
    colors : list of str, optional
        各组颜色
    """
    import numpy as np

    if colors is None:
        colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#FFC000', '#5B9BD5']

    n_groups = len(categories)
    n_series = len(values_list)
    bar_width = 0.8 / n_series
    x = np.arange(n_groups)

    fig, ax = plt.subplots(figsize=(max(n_groups * 2, 8), 6))

    for i, (values, label) in enumerate(zip(values_list, legend_labels)):
        offset = (i - n_series / 2 + 0.5) * bar_width
        bars = ax.bar(x + offset, values, bar_width, label=label,
                      color=colors[i % len(colors)], edgecolor='white')
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    f'{val}', ha='center', va='bottom', fontsize=9)

    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=10)
    ax.legend(fontsize=10)
    ax.grid(True, axis='y', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"图表已保存: {save_path}")


def draw_line_chart(x_data, y_data_list, legend_labels, title, xlabel, ylabel, save_path,
                    colors=None):
    """
    绘制折线图。

    Parameters:
    ----------
    x_data : list
        X轴数据
    y_data_list : list of list
        多条线的Y轴数据
    legend_labels : list of str
        图例标签
    title : str
        图表标题
    xlabel : str
        X轴标签
    ylabel : str
        Y轴标签
    save_path : str
        保存路径
    colors : list of str, optional
        各线条颜色
    """
    if colors is None:
        colors = ['#4472C4', '#ED7D31', '#A5A5A5', '#FFC000', '#5B9BD5']

    fig, ax = plt.subplots(figsize=(10, 6))

    for i, (y_data, label) in enumerate(zip(y_data_list, legend_labels)):
        ax.plot(x_data, y_data, 'o-', color=colors[i % len(colors)],
                linewidth=2, markersize=8, label=label)

    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"图表已保存: {save_path}")


def draw_error_bar_chart(categories, measured, nominal, title, save_path):
    """
    绘制测量值与标称值的误差对比图。

    Parameters:
    ----------
    categories : list of str
        元件名称/编号
    measured : list of float
        测量值
    nominal : list of float
        标称值
    title : str
        图表标题
    save_path : str
        保存路径
    """
    import numpy as np

    errors = [m - n for m, n in zip(measured, nominal)]
    rel_errors = [(m - n) / n * 100 for m, n in zip(measured, nominal)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # 绝对误差
    colors_abs = ['#4472C4' if e >= 0 else '#ED7D31' for e in errors]
    bars1 = ax1.bar(categories, errors, color=colors_abs, edgecolor='white', width=0.5)
    ax1.set_title('绝对误差', fontsize=13, fontweight='bold')
    ax1.set_ylabel('绝对误差', fontsize=11)
    ax1.axhline(y=0, color='gray', linestyle='--', linewidth=0.8)
    ax1.grid(True, axis='y', alpha=0.3)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    for bar, val in zip(bars1, errors):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                 f'{val:+.3f}', ha='center', va='bottom' if val >= 0 else 'top', fontsize=10)

    # 相对误差
    colors_rel = ['#4472C4' if e >= 0 else '#ED7D31' for e in rel_errors]
    bars2 = ax2.bar(categories, rel_errors, color=colors_rel, edgecolor='white', width=0.5)
    ax2.set_title('相对误差 (%)', fontsize=13, fontweight='bold')
    ax2.set_ylabel('相对误差 (%)', fontsize=11)
    ax2.axhline(y=0, color='gray', linestyle='--', linewidth=0.8)
    ax2.grid(True, axis='y', alpha=0.3)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    for bar, val in zip(bars2, rel_errors):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                 f'{val:+.2f}%', ha='center', va='bottom' if val >= 0 else 'top', fontsize=10)

    fig.suptitle(title, fontsize=15, fontweight='bold', y=1.02)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"误差图已保存: {save_path}")


if __name__ == '__main__':
    # 示例用法
    print("表格生成器模块 - 请在绘图脚本中 import 使用")
    print("示例:")
    print("  from table_generator import draw_table, draw_comparison_bar")
    print("  draw_table(['A','B','C'], [['1','2','3']], '示例', './images/demo.png')")
