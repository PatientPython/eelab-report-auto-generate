# -*- coding: utf-8 -*-
"""
生成电子实验报告所需的数据表格图片
使用matplotlib绘制专业数据表格
"""

import os
import matplotlib
matplotlib.use('Agg')  # 无GUI后端
import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STSong', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 输出目录
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(OUTPUT_DIR, 'images')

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
    # 根据列数和数据行数确定图形尺寸
    n_cols = len(headers)
    n_rows = len(data)

    # 动态计算图形高度和宽度
    fig_width = max(n_cols * 2.2, 10)
    fig_height = max(n_rows * 0.7 + 2.0, 3.5)

    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.axis('off')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

    # 创建表格
    table = ax.table(
        cellText=data,
        colLabels=headers,
        loc='center',
        cellLoc='center'
    )

    # 设置表格样式
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 2.0)

    # 表头样式 - 深蓝色背景白色文字
    for j in range(n_cols):
        cell = table[0, j]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')

    # 数据行交替颜色
    for i in range(1, n_rows + 1):
        for j in range(n_cols):
            cell = table[i, j]
            if i % 2 == 0:
                cell.set_facecolor('#D6E4F0')
            else:
                cell.set_facecolor('#FFFFFF')

    # 设置列宽
    if col_widths:
        for j, w in enumerate(col_widths):
            for i in range(n_rows + 1):
                table[i, j].set_width(w)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"表格已保存: {save_path}")


def main():
    """主函数 - 生成所有数据表格图片"""

    # 创建图片输出目录
    if not os.path.exists(IMAGES_DIR):
        os.makedirs(IMAGES_DIR)
        print(f"已创建目录: {IMAGES_DIR}")

    # ============================================================
    # 表格1: 电阻测量数据
    # ============================================================
    headers1 = ['序号', '色环标注值', '标注误差', '测量值', '实际误差', '误差是否在合理范围']
    data1 = [
        ['1', '68Ω', '±5%', '67.2Ω', '-0.8Ω', '是'],
        ['2', '51Ω', '±5%', '51.1Ω', '+0.1Ω', '是']
    ]
    draw_table(headers1, data1, '电阻测量数据',
                os.path.join(IMAGES_DIR, 'table_resistor.png'))

    # ============================================================
    # 表格2: 电容测量数据
    # ============================================================
    headers2 = ['序号', '电容标注值', '测量值', '实际误差', '误差是否在合理范围']
    data2 = [
        ['1', '0.33μF', '0.38μF', '+0.05μF', '是'],
        ['2', '2μF', '1.973μF', '-0.027μF', '是']
    ]
    draw_table(headers2, data2, '电容测量数据',
                os.path.join(IMAGES_DIR, 'table_capacitor.png'))

    # ============================================================
    # 表格3: 直流电压测量数据
    # ============================================================
    headers3 = ['电压源示数', 'Us测量值', 'U1测量值', 'U2测量值', '计算回路电压之和']
    data3 = [
        ['15.0V', '15.0V', '-14.3V', '703mV', '15.003V']
    ]
    draw_table(headers3, data3, '直流电压测量数据',
                os.path.join(IMAGES_DIR, 'table_dc_voltage.png'))

    # ============================================================
    # 表格4: 直流电流测量数据
    # ============================================================
    headers4 = ['电流源示数', 'I通', 'I断', '实际电流值I=I通-I断', '计算误差']
    data4 = [
        ['20mA', '+137mA', '+120mA', '+17mA', '-3mA']
    ]
    draw_table(headers4, data4, '直流电流测量数据',
                os.path.join(IMAGES_DIR, 'table_dc_current.png'))

    # ============================================================
    # 表格5: 间接法测电流数据
    # ============================================================
    headers5 = ['测量电阻', '测量电压', '计算电流']
    data5 = [
        ['R1=2.985kΩ', 'U1=4.03V', 'I1=2.03mA'],
        ['R2=1.979kΩ', 'U2=1.99V', 'I2=1.01mA'],
        ['R3=1.986kΩ', 'U3=6.01V', 'I3=3.03mA']
    ]
    draw_table(headers5, data5, '间接法测电流数据',
                os.path.join(IMAGES_DIR, 'table_indirect_current.png'))

    # ============================================================
    # 表格6: 叠加定理验证数据
    # ============================================================
    headers6 = ['测量条件', 'UR1', 'UR2', 'UR3']
    data6 = [
        ['Us1、Us2共同作用', '-4.99V', '+16.7mV', '+4.97V'],
        ['Us1单独作用', '-6.63V', '+3.34V', '+3.31V'],
        ['Us2单独作用', '+1.66V', '-3.33V', '+1.65V']
    ]
    draw_table(headers6, data6, '叠加定理验证数据',
                os.path.join(IMAGES_DIR, 'table_superposition.png'))

    # ============================================================
    # 表格7: 函数信号发生器测量数据（三种方法）
    # ============================================================
    headers7 = ['方法', 'VDC(有效值)', 'VPEV(峰峰值)', '频率']
    data7 = [
        ['方法1: Scope自动测量', '4.95V', '—', '—'],
        ['方法2: 直接测量法', '—', '14.0V', '1250Hz'],
        ['方法3: 光标测量', '—', '13.8V', '1250Hz']
    ]
    draw_table(headers7, data7, '函数信号发生器输出信号测量',
                os.path.join(IMAGES_DIR, 'table_signal_methods.png'))

    # ============================================================
    # 表格8: 不同模式下测量结果比较
    # ============================================================
    headers8 = ['信号源电压', '频率', '数字万用表', '测试仪万用表模式', '示波器模式(Full)', '示波器模式(20kHz)']
    data8 = [
        ['5V', '50Hz', '4.94', '4.96', '4.96', '4.93'],
        ['5V', '1kHz', '4.94', '4.87', '4.94', '4.91'],
        ['5V', '5kHz', '3.904', '4.82', '4.93', '4.82'],
        ['5V', '10kHz', '2.683', '4.56', '4.93', '4.56']
    ]
    draw_table(headers8, data8, '不同模式下测量结果比较',
                os.path.join(IMAGES_DIR, 'table_mode_comparison.png'))

    print("\n所有表格图片生成完成！")
    print(f"图片保存位置: {IMAGES_DIR}")


if __name__ == '__main__':
    main()
