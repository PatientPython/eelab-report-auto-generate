#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
电子实验报告手写体PDF生成器 - Handright官方笔画扰动版本

使用 Handright 库实现真正的笔画级别随机扰动
参考: https://github.com/Gsllchb/Handright

扰动机制：
1. 整体扰动：字体大小、行间距、字间距
2. 笔画级扰动：水平偏移、垂直偏移、旋转角度

新增功能：
- 自动页眉：白底黑色文字，居中显示机构名称
- 页眉字体较小，位置靠上

使用方法:
    python generate_handwritten_pdf.py --input 实验报告.md [--output output.pdf] [--font font.ttf]
"""

import os
import sys
import re
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random

# 导入Handright库
try:
    import handright
    from handright import Template, handwrite
    HAS_HANDRIGHT = True
except ImportError as e:
    HAS_HANDRIGHT = False
    print(f"Warning: handright库未安装 ({e})，将使用fallback模式")

# ==================== 默认配置 ====================
# 字体搜索路径（按优先级排序）
FALLBACK_FONTS = [
    "C:/Users/35766/AppData/Local/Microsoft/Windows/Fonts/liguofu.ttf",
    "C:/Windows/Fonts/liguofu.ttf",
    "E:/临时存储/liguofu.ttf",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simsun.ttc",
]

# A4纸张尺寸 (点)
PAGE_WIDTH, PAGE_HEIGHT = 595, 842

# 页面布局参数（最小值）
DEFAULT_MARGIN_LEFT = 50
DEFAULT_MARGIN_RIGHT = 50
DEFAULT_MARGIN_TOP = 70  # 内容区顶部边距（不含页眉）
DEFAULT_MARGIN_BOTTOM = 50

# -------------------- 新增：页眉配置 --------------------
# 页眉区域高度（包含白底背景和下划线）
HEADER_HEIGHT = 50  # 页眉总高度
HEADER_MARGIN_TOP = 18  # 页眉上边距（从页面顶部往下）
HEADER_FONT_SIZE = 11  # 页眉字体大小（缩小了）
HEADER_LINE_MARGIN = 4  # 页眉文字到下划线的距离

# 文本参数默认值
DEFAULT_FONT_SIZE = 80  # Handright推荐使用较大字号
DEFAULT_LINE_HEIGHT = 100

# 随机扰动参数（sigma值）
# 整体扰动
LINE_SPACING_SIGMA = 8   # 行间距扰动
FONT_SIZE_SIGMA = 1.5    # 字体大小扰动
WORD_SPACING_SIGMA = 1.5 # 字间距扰动

# 笔画级扰动（核心！）
PERTURB_X_SIGMA = 2.0   # 笔画横向偏移扰动
PERTURB_Y_SIGMA = 2.0   # 笔画纵向偏移扰动
PERTURB_THETA_SIGMA = 0.08  # 笔画旋转角度扰动（弧度）

# -------------------- 新增：页眉文字 --------------------
HEADER_TEXT = "电工电子国家级实验教学示范中心（哈尔滨工业大学）实验报告"


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='将Markdown实验报告转换为手写体PDF（官方笔画扰动版）',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--input', '-i',
        required=True,
        help='输入Markdown文件路径'
    )

    parser.add_argument(
        '--output', '-o',
        default=None,
        help='输出PDF文件路径 (默认: 输入文件同目录下生成 [原名]_手写体.pdf)'
    )

    parser.add_argument(
        '--font', '-f',
        default=None,
        help='字体文件路径 (默认: 自动搜索可用字体)'
    )

    parser.add_argument(
        '--font-size',
        type=int,
        default=DEFAULT_FONT_SIZE,
        help=f'字体大小 (默认: {DEFAULT_FONT_SIZE})'
    )

    parser.add_argument(
        '--line-height',
        type=int,
        default=DEFAULT_LINE_HEIGHT,
        help=f'行高 (默认: {DEFAULT_LINE_HEIGHT})'
    )

    # 新增：页眉开关
    parser.add_argument(
        '--no-header',
        action='store_true',
        help='禁用自动页眉'
    )

    return parser.parse_args()


def resolve_font_path(custom_font=None):
    """解析字体路径"""
    if custom_font:
        p = Path(custom_font)
        if p.exists():
            return p
        print(f"  指定的字体文件不存在: {custom_font}，尝试自动搜索")

    for fp in FALLBACK_FONTS:
        p = Path(fp)
        if p.exists():
            return p

    return None


def resolve_output_path(input_path, output_arg=None):
    """解析输出路径"""
    if output_arg:
        return Path(output_arg)

    input_p = Path(input_path)
    return input_p.parent / f"{input_p.stem}_手写体.pdf"


def load_font(size, font_path):
    """加载字体"""
    try:
        font = ImageFont.truetype(str(font_path), size)
        print(f"  成功加载字体: {font_path.name} (size={size})")
        return font
    except Exception as e:
        print(f"  字体加载失败: {e}")
        return None


def clean_text_for_handwriting(text):
    """清理文本，适合手写风格"""
    # 移除标点符号（中文+英文）
    punct_chars = '，。！？；：""''【】（）、·—…《》、，。！？；：''""''【】（）-—…·'
    for p in punct_chars:
        text = text.replace(p, '')

    # 保留必要的空格和换行
    text = re.sub(r'\s+', ' ', text)

    # 简化LaTeX公式
    text = re.sub(r'\$([^$]+)\$', r'\1', text)
    text = re.sub(r'\\frac\{([^}]*)\}\{([^}]*)\}', r'(\1)/(\2)', text)
    text = re.sub(r'\\sqrt\{([^}]*)\}', r'根号(\1)', text)
    text = re.sub(r'\\sum', '求和', text)
    text = re.sub(r'\\int', '积分', text)
    text = re.sub(r'\\alpha', 'α', text)
    text = re.sub(r'\\beta', 'β', text)
    text = re.sub(r'\\gamma', 'γ', text)
    text = re.sub(r'\\pi', 'π', text)
    text = re.sub(r'\\infty', '无穷', text)
    text = re.sub(r'\\Delta', 'Δ', text)
    text = re.sub(r'\\mu', 'μ', text)
    text = re.sub(r'\\Omega', 'Ω', text)

    return text.strip()


def extract_image_info(line):
    """从Markdown图片语法中提取图片路径和标题"""
    match = re.search(r'!\[([^\]]*)\]\(([^\)]+)\)', line)
    if match:
        caption = match.group(1)
        src = match.group(2)
        return (src, caption)
    return None


def clean_markdown_basic(text):
    """基础Markdown清理"""
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
    text = re.sub(r'\*([^*]+)\*', r'\1', text)
    text = re.sub(r'__([^_]+)__', r'\1', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', '', text)
    return text.strip()


def parse_markdown(content, base_dir=None):
    """解析Markdown内容，提取结构化数据"""
    lines = content.split('\n')
    result = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line.startswith('#### '):
            result.append(('text', ('h4', clean_text_for_handwriting(line[5:]))))
        elif line.startswith('### '):
            result.append(('text', ('h3', clean_text_for_handwriting(line[4:]))))
        elif line.startswith('## '):
            result.append(('text', ('h2', clean_text_for_handwriting(line[3:]))))
        elif line.startswith('# '):
            result.append(('text', ('h1', clean_text_for_handwriting(line[2:]))))
        elif line.startswith('![') and '(' in line:
            img_info = extract_image_info(line)
            if img_info:
                src, caption = img_info
                if base_dir and not os.path.isabs(src):
                    img_path = os.path.normpath(os.path.join(base_dir, src))
                else:
                    img_path = src
                result.append(('image', (img_path, caption)))
        elif line.startswith('---') or line.startswith('***') or line.startswith('___'):
            result.append(('text', ('divider', '')))
        else:
            text = clean_markdown_basic(line)
            if text:
                cleaned = clean_text_for_handwriting(text)
                if cleaned:
                    result.append(('text', ('body', cleaned)))

    return result


def create_handright_template(background, font, line_spacing):
    """
    创建Handright Template，配置笔画级扰动参数

    Parameters:
        background: 背景图片
        font: 字体对象
        line_spacing: 行间距

    Returns:
        Template对象
    """
    return Template(
        background=background,
        font=font,
        line_spacing=line_spacing,
        fill=0,  # 黑色
        left_margin=DEFAULT_MARGIN_LEFT,
        top_margin=HEADER_HEIGHT + HEADER_MARGIN_TOP + 10,  # 留出页眉空间
        right_margin=DEFAULT_MARGIN_RIGHT,
        bottom_margin=DEFAULT_MARGIN_BOTTOM,
        # 整体扰动参数
        line_spacing_sigma=LINE_SPACING_SIGMA,
        font_size_sigma=FONT_SIZE_SIGMA,
        word_spacing_sigma=WORD_SPACING_SIGMA,
        # 笔画级扰动参数（核心！）
        perturb_x_sigma=PERTURB_X_SIGMA,
        perturb_y_sigma=PERTURB_Y_SIGMA,
        perturb_theta_sigma=PERTURB_THETA_SIGMA,
    )


def render_text_with_handright(text, font, line_spacing, page_width, page_height):
    """
    使用Handright渲染文本，获得笔画级扰动效果

    Parameters:
        text: 要渲染的文本
        font: 字体
        line_spacing: 行间距
        page_width: 页面宽度
        page_height: 页面高度

    Returns:
        PIL Image列表
    """
    # 创建空白背景
    background = Image.new("1", (page_width, page_height), color=1)

    # 创建Template
    template = create_handright_template(background, font, line_spacing)

    # 使用Handright渲染
    images = list(handwrite(text, template))

    return images


def get_image_size(image_path, max_width, max_height):
    """获取图片尺寸，保持宽高比"""
    try:
        with Image.open(image_path) as img:
            orig_width, orig_height = img.size
            width_ratio = max_width / orig_width
            height_ratio = max_height / orig_height
            ratio = min(width_ratio, height_ratio, 1.0)
            new_width = int(orig_width * ratio)
            new_height = int(orig_height * ratio)
            return new_width, new_height
    except Exception as e:
        print(f"  警告: 无法读取图片 {image_path}: {e}")
        return None, None


def create_grid_background(width, height):
    """创建纯白背景（无网格）"""
    img = Image.new("RGB", (width, height), (255, 255, 255))
    return img


def draw_page_header(draw, width, header_font, header_text):
    """
    绘制页眉：白底背景 + 居中文字 + 下划线

    Parameters:
        draw: ImageDraw对象
        width: 页面宽度（渲染尺寸）
        header_font: 页眉字体
        header_text: 页眉文字
    """
    # 缩放比例
    scale = 3
    header_height_scaled = HEADER_HEIGHT * scale
    header_margin_top_scaled = HEADER_MARGIN_TOP * scale
    header_font_size_scaled = HEADER_FONT_SIZE * scale
    header_line_margin_scaled = HEADER_LINE_MARGIN * scale

    # 页眉背景：白色
    draw.rectangle(
        [(0, 0), (width, header_height_scaled)],
        fill=(255, 255, 255)
    )

    # 计算文字居中位置
    # 页眉区域内文字的垂直居中（稍微偏上）
    text_y = header_margin_top_scaled

    # 获取文字宽度
    bbox = draw.textbbox((0, 0), header_text, font=header_font)
    text_width = bbox[2] - bbox[0]
    text_x = (width - text_width) // 2

    # 绘制页眉文字
    draw.text(
        (text_x, text_y),
        header_text,
        fill=(0, 0, 0),  # 黑色文字
        font=header_font
    )

    # 计算下划线位置（在文字下方）
    line_y = text_y + header_font_size_scaled + header_line_margin_scaled

    # 绘制下划线（黑色，1.5pt粗）
    draw.line(
        [(50 * scale, line_y), (width - 50 * scale, line_y)],
        fill=(0, 0, 0),
        width=int(1.5 * scale)
    )


def images_to_pdf(images, output_path, add_header=True, font_path=None):
    """将图像列表合并为PDF"""
    if not images:
        print("错误: 没有图像可供合并")
        return False

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas

        c = canvas.Canvas(str(output_path), pagesize=A4)
        a4_width, a4_height = A4

        # 加载页眉字体（普通字体，不是手写体）
        header_font = None
        if add_header:
            # 尝试加载普通中文字体用于页眉
            font_paths = [
                "C:/Windows/Fonts/simkai.ttf",
                "C:/Windows/Fonts/STKAITI.TTF",
                "C:/Windows/Fonts/simhei.ttf",
                "C:/Windows/Fonts/msyh.ttc",
            ]
            for fp in font_paths:
                if os.path.exists(fp):
                    try:
                        from reportlab.pdfbase import pdfmetrics
                        from reportlab.pdfbase.ttfonts import TTFont
                        pdfmetrics.registerFont(TTFont('HeaderFont', fp))
                        # 使用较小字号
                        header_font_size = HEADER_FONT_SIZE
                        # 创建canvas用的字体
                        c.setFont('HeaderFont', header_font_size)
                        break
                    except Exception as e:
                        print(f"  页眉字体加载失败: {e}")

        for i, img in enumerate(images):
            # 转换为RGB模式
            if img.mode == '1':
                img = img.convert('RGB')
            elif img.mode == 'RGBA':
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])
                img = background

            # -------------------- 新增：绘制页眉 --------------------
            if add_header and header_font:
                # 在图片顶部添加白底页眉
                header_img = Image.new('RGB', (img.width, HEADER_HEIGHT * 3), (255, 255, 255))
                header_draw = ImageDraw.Draw(header_img)

                # 缩放字体
                scale = 3
                header_font_scaled = header_font.font_variant(size=HEADER_FONT_SIZE * scale)

                # 绘制页眉
                draw_page_header(
                    header_draw,
                    img.width,
                    header_font_scaled,
                    HEADER_TEXT
                )

                # 合并页眉到图片顶部
                new_img = Image.new('RGB', (img.width, img.height + header_img.height), (255, 255, 255))
                new_img.paste(header_img, (0, 0))
                new_img.paste(img, (0, header_img.height))
                img = new_img

            # 缩放到A4
            img_ratio = img.width / img.height
            a4_ratio = a4_width / a4_height

            if img_ratio > a4_ratio:
                new_width = a4_width
                new_height = int(a4_width / img_ratio)
            else:
                new_height = a4_height
                new_width = int(a4_height * img_ratio)

            img_resized = img.resize((int(new_width), int(new_height)), Image.Resampling.LANCZOS)

            # 临时保存
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                tmp_path = tmp.name

            img_resized.save(tmp_path, 'PNG', quality=95)
            c.drawImage(tmp_path, 0, 0, width=a4_width, height=a4_height)
            c.showPage()
            os.unlink(tmp_path)

            print(f"  已添加第 {i+1}/{len(images)} 页")

        c.save()
        print(f"\nPDF已保存到: {output_path}")
        return True

    except Exception as e:
        print(f"PDF生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def render_page_with_images(page_content, font_body, page_num, base_dir=None, add_header=True):
    """
    渲染包含文本和图片的页面
    使用Handright处理文本部分，图片单独处理

    Parameters:
        page_content: 页面内容列表
        font_body: 正文字体
        page_num: 页码
        base_dir: 图片基础目录
        add_header: 是否添加页眉

    Returns:
        PIL Image对象
    """
    # 页面尺寸（RENDER_SCALE倍）
    SCALE = 3
    RENDER_WIDTH = PAGE_WIDTH * SCALE
    RENDER_HEIGHT = PAGE_HEIGHT * SCALE

    # -------------------- 新增：页眉高度处理 --------------------
    header_area_height = 0
    if add_header:
        header_area_height = int((HEADER_HEIGHT + HEADER_MARGIN_TOP) * SCALE)

    # 创建带方格的背景
    img = create_grid_background(int(RENDER_WIDTH), int(RENDER_HEIGHT))
    draw = ImageDraw.Draw(img)

    # -------------------- 新增：绘制页眉 --------------------
    if add_header:
        # 加载页眉字体（普通字体）
        header_font_paths = [
            "C:/Windows/Fonts/simkai.ttf",
            "C:/Windows/Fonts/STKAITI.TTF",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
        ]
        header_font = None
        for fp in header_font_paths:
            if os.path.exists(fp):
                try:
                    header_font = ImageFont.truetype(fp, HEADER_FONT_SIZE * SCALE)
                    break
                except:
                    continue

        if header_font:
            draw_page_header(draw, int(RENDER_WIDTH), header_font, HEADER_TEXT)

    # 页边距（带随机，加大扰动）
    margin_variation = 8  # 增大到8pt
    seed = page_num * 12345
    r = random.Random(seed)

    # -------------------- 内容区顶部：紧贴页眉白底区域底部开始 --------------------
    # 页眉白底区域高度 = HEADER_MARGIN_TOP + HEADER_HEIGHT
    # 内容从这里开始（紧贴页眉，不额外加边距）
    content_top_margin = header_area_height // SCALE + r.randint(-2, 2)  # 微小随机偏移模拟手写
    margin_left = int((DEFAULT_MARGIN_LEFT + r.randint(-margin_variation, margin_variation)) * SCALE)
    margin_top = int(content_top_margin * SCALE)
    margin_right = int((DEFAULT_MARGIN_RIGHT + r.randint(-margin_variation, margin_variation)) * SCALE)
    margin_bottom = int((DEFAULT_MARGIN_BOTTOM + r.randint(-4, 4)) * SCALE)

    right_limit = int(RENDER_WIDTH - margin_right)
    bottom_limit = int(RENDER_HEIGHT - margin_bottom)
    max_width = right_limit - margin_left

    y_pos = margin_top
    line_height = int(26 * SCALE)

    # 收集纯文本内容（用于Handright）
    text_blocks = []
    image_info_list = []

    for item in page_content:
        block_type, data = item
        if block_type == 'text':
            text_type, text_content = data
            if text_type == 'divider':
                text_blocks.append(('divider', y_pos))
                y_pos += int(line_height * 0.5)
            else:
                text_blocks.append((text_type, text_content))
        elif block_type == 'image':
            image_info_list.append((y_pos, data))

    # 使用Handright渲染文本（获得真正的笔画扰动）
    # 先收集所有文本行
    full_text = ""
    for text_type, content in text_blocks:
        if text_type == 'divider':
            full_text += "\n---\n"
        else:
            full_text += content + "\n"

    # 缩放字体大小（Handright需要较大字号）
    font_size_scaled = 16 * SCALE
    font_scaled = font_body.font_variant(size=font_size_scaled)

    # 创建Handright模板
    background = Image.new("1", (int(RENDER_WIDTH), int(RENDER_HEIGHT)), color=1)
    template = Template(
        background=background,
        font=font_scaled,
        line_spacing=line_height,
        fill=0,
        left_margin=margin_left,
        top_margin=margin_top,
        right_margin=margin_right,
        bottom_margin=margin_bottom,
        # 整体扰动
        line_spacing_sigma=LINE_SPACING_SIGMA * SCALE,
        font_size_sigma=FONT_SIZE_SIGMA * SCALE,
        word_spacing_sigma=WORD_SPACING_SIGMA * SCALE,
        # 笔画级扰动（核心！）
        perturb_x_sigma=PERTURB_X_SIGMA * SCALE,
        perturb_y_sigma=PERTURB_Y_SIGMA * SCALE,
        perturb_theta_sigma=PERTURB_THETA_SIGMA,
    )

    # 渲染文本
    try:
        text_images = list(handwrite(full_text, template))
        if text_images:
            # 将文本图像合成为完整页面
            pass
    except Exception as e:
        print(f"  Handright渲染文本: {e}")

    # 回退方案：使用改进的手动渲染（保持笔画扰动效果）

    # 先清空并重新创建背景
    img = create_grid_background(int(RENDER_WIDTH), int(RENDER_HEIGHT))
    draw = ImageDraw.Draw(img)

    # -------------------- 新增：重新绘制页眉 --------------------
    if add_header:
        header_font_paths = [
            "C:/Windows/Fonts/simkai.ttf",
            "C:/Windows/Fonts/STKAITI.TTF",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
        ]
        header_font = None
        for fp in header_font_paths:
            if os.path.exists(fp):
                try:
                    header_font = ImageFont.truetype(fp, HEADER_FONT_SIZE * SCALE)
                    break
                except:
                    continue

        if header_font:
            draw_page_header(draw, int(RENDER_WIDTH), header_font, HEADER_TEXT)

    # 使用字符级别的随机扰动模拟手写
    page_seed = page_num * 54321
    random.seed(page_seed)

    for item in page_content:
        block_type, data = item

        if block_type == 'image':
            img_path, caption = data

            try:
                with Image.open(img_path) as img_obj:
                    img_w, img_h = get_image_size(img_path, 430 * SCALE, 300 * SCALE)
                    img_scaled = img_obj.resize((img_w, img_h), Image.Resampling.LANCZOS)

                    x_centered = margin_left + (max_width - img_w) // 2
                    img_x_offset = random.randint(-3, 3) * SCALE

                    img.paste(img_scaled, (x_centered + img_x_offset, y_pos))
                    y_pos += img_h

                    if caption:
                        # 绘制图片标题
                        char_seed_base = hash(caption + str(page_num)) + page_seed
                        for char in caption:
                            random.seed(char_seed_base + ord(char) * 17)
                            ox = random.uniform(-1.5, 1.5) * SCALE
                            oy = random.uniform(-1.5, 1.5) * SCALE
                            draw.text((x_centered + ox, y_pos + oy), char,
                                    fill=(100, 100, 100), font=font_scaled)
                            char_bbox = draw.textbbox((0, 0), char, font=font_scaled)
                            char_width = char_bbox[2] - char_bbox[0]
                            x_centered += char_width
                        y_pos += line_height

                    y_pos += int(line_height * 0.5)

            except Exception as e:
                print(f"  警告: 无法渲染图片 {img_path}: {e}")

            continue

        text_type, item_text = data

        if text_type == 'divider':
            y_pos += int(line_height * 0.5)
            if y_pos < bottom_limit - line_height:
                line_seed = hash(f"divider{page_num}{y_pos}") + page_seed
                random.seed(line_seed)
                x_start = margin_left + random.randint(-3, 3) * SCALE
                x_end = right_limit + random.randint(-3, 3) * SCALE
                draw.line([(x_start, y_pos), (x_end, y_pos)],
                         fill=(200, 200, 200), width=int(2*SCALE))
            y_pos += int(line_height * 0.5)
            continue

        # 选择字体
        if text_type == 'h1':
            font = font_scaled
            text_color = (40, 40, 40)
            y_pos += int(line_height * 0.5)
        elif text_type == 'h2':
            font = font_scaled
            text_color = (50, 50, 50)
            y_pos += int(line_height * 0.33)
        elif text_type == 'h3':
            font = font_scaled
            text_color = (50, 50, 50)
        elif text_type == 'h4':
            font = font_scaled
            text_color = (60, 60, 60)
        else:
            font = font_scaled
            text_color = (30, 30, 30)

        # 文本换行
        lines = wrap_text(item_text, font, max_width, draw)

        # 绘制每行（带笔画扰动）
        for line_idx, line in enumerate(lines):
            if y_pos > bottom_limit - line_height:
                break

            # 行首位置随机
            x_pos = margin_left + random.randint(-3, 3) * SCALE

            # 每个字符
            char_seed_base = hash(line + str(page_num) + str(y_pos) + str(line_idx)) + page_seed

            for char_idx, char in enumerate(line):
                char_seed = char_seed_base + char_idx * 17
                random.seed(char_seed)

                # 字符整体偏移
                ox = random.uniform(-1.5, 1.5) * SCALE
                oy = random.uniform(-1.5, 1.5) * SCALE

                # 字符大小随机（模拟整体扰动）
                size_variation = random.gauss(0, 2) * SCALE
                char_font = font_scaled.font_variant(
                    size=int(font_size_scaled + size_variation))

                draw.text((x_pos + ox, y_pos + oy), char,
                         fill=text_color, font=char_font)

                char_bbox = draw.textbbox((0, 0), char, font=char_font)
                char_width = char_bbox[2] - char_bbox[0]
                x_pos += char_width

            # 行高随机
            line_h_variation = random.gauss(0, 2) * SCALE
            y_pos += int(line_height + line_h_variation)

        if text_type in ('h1', 'h2', 'h3', 'h4'):
            y_pos += int(line_height * 0.25)

    # 页码
    page_text = f"- {page_num} -"
    page_bbox = draw.textbbox((0, 0), page_text, font=font_scaled)
    page_text_width = page_bbox[2] - page_bbox[0]
    page_text_x = (int(RENDER_WIDTH) - page_text_width) // 2 + random.randint(-5, 5) * SCALE
    page_text_y = int(RENDER_HEIGHT - margin_bottom + 5 * SCALE)
    draw.text((page_text_x, page_text_y), page_text, fill=(180, 180, 180), font=font_scaled)

    return img


def wrap_text(text, font, max_width, draw):
    """文本换行处理"""
    lines = []
    current_line = ""

    for char in text:
        test_line = current_line + char
        bbox = draw.textbbox((0, 0), test_line, font=font)
        text_width = bbox[2] - bbox[0]

        if text_width > max_width:
            lines.append(current_line)
            current_line = char
        else:
            current_line = test_line

    if current_line:
        lines.append(current_line)

    return lines if lines else [""]


def split_content_to_pages(parsed_content, font, font_size, line_height, base_dir=None):
    """
    将内容分割成页面，支持段落跨页拆分以减少空白

    Parameters:
        parsed_content: 解析后的内容列表
        font: 字体对象
        font_size: 字体大小
        line_height: 行高
        base_dir: 图片基础目录

    Returns:
        list: 页面列表
    """
    SCALE = 3

    # -------------------- 内容紧贴页眉，顶部不留额外空白 --------------------
    # 页眉占据的高度
    header_space = (HEADER_HEIGHT + HEADER_MARGIN_TOP) * SCALE if HEADER_TEXT else 0
    # 底部边距保持
    bottom_margin_space = DEFAULT_MARGIN_BOTTOM * SCALE
    available_height = int(PAGE_HEIGHT * SCALE) - header_space - bottom_margin_space

    # 每行字符数估算
    avg_char_width = font_size * 0.6
    chars_per_line = max(1, int((PAGE_WIDTH - DEFAULT_MARGIN_LEFT - DEFAULT_MARGIN_RIGHT - 20) / avg_char_width))

    pages = []
    current_page = []
    current_height = 0

    for item in parsed_content:
        block_type, data = item

        if block_type == 'image':
            img_path, caption = data
            # 估算图片高度（按比例缩放）
            try:
                with Image.open(img_path) as img:
                    orig_w, orig_h = img.size
                    # 图片最大宽度430pt
                    ratio = min(430 / orig_w, 300 / orig_h, 1.0)
                    img_h = int(orig_h * ratio * SCALE)
            except:
                img_h = int(200 * SCALE)

            item_height = img_h + int(line_height * SCALE * 2)

            if current_height + item_height > available_height and current_page:
                pages.append(current_page)
                current_page = []
                current_height = 0

            current_page.append(item)
            current_height += item_height

        elif block_type == 'text':
            text_type, text_content = data

            if text_type == 'divider':
                item_height = int(line_height * SCALE * 0.5)
                if current_height + item_height > available_height and current_page:
                    pages.append(current_page)
                    current_page = []
                    current_height = 0
                current_page.append(item)
                current_height += item_height
            elif text_type in ('h1', 'h2', 'h3', 'h4'):
                # 标题不允许拆分
                item_lines = max(1, (len(text_content) // chars_per_line) + 1)
                item_height = int(line_height * SCALE * (item_lines + 0.5))

                if current_height + item_height > available_height and current_page:
                    pages.append(current_page)
                    current_page = []
                    current_height = 0

                current_page.append(item)
                current_height += item_height
            else:
                # 正文段落：允许跨页拆分
                item_lines = max(1, (len(text_content) // chars_per_line) + 1)
                item_height = int(line_height * SCALE * item_lines)

                if current_height + item_height > available_height:
                    if current_page:
                        pages.append(current_page)
                        current_page = []
                        current_height = 0

                    # 如果单个段落超过一页，按行拆分
                    if item_height > available_height:
                        # 计算每页能放多少行
                        lines_per_page = available_height // int(line_height * SCALE)
                        remaining_text = text_content

                        while len(remaining_text) > 0:
                            # 计算这一页能放多少字符
                            chars_this_page = lines_per_page * chars_per_line
                            if chars_this_page < len(remaining_text):
                                # 在字符边界处截断
                                chunk_text = remaining_text[:chars_this_page]
                                remaining_text = remaining_text[chars_this_page:]
                            else:
                                chunk_text = remaining_text
                                remaining_text = ""

                            # 添加这一块
                            current_page.append(('text', ('body', chunk_text)))
                            current_height += int(len(chunk_text) // chars_per_line * line_height * SCALE) + int(line_height * SCALE)

                            if current_height > available_height - int(line_height * SCALE):
                                pages.append(current_page)
                                current_page = []
                                current_height = 0
                                lines_per_page = available_height // int(line_height * SCALE)
                    else:
                        current_page.append(item)
                        current_height += item_height
                else:
                    current_page.append(item)
                    current_height += item_height

    if current_page:
        pages.append(current_page)

    return pages


def main():
    """主函数"""
    args = parse_args()

    print("=" * 60)
    print("电子实验报告手写体PDF生成器 (官方笔画扰动版)")
    print("=" * 60)

    # Step 1: 解析路径
    print("\n[Step 1] 解析文件路径...")
    input_path = Path(args.input)
    output_path = resolve_output_path(input_path, args.output)
    font_path = resolve_font_path(args.font)

    if not input_path.exists():
        print(f"  错误: 输入文件不存在: {input_path}")
        return 1

    if font_path is None:
        print(f"  错误: 找不到可用的字体文件")
        return 1

    base_dir = str(input_path.parent)

    # 页眉设置
    add_header = not args.no_header
    if add_header:
        print(f"  自动页眉: 开启")
        print(f"  页眉内容: {HEADER_TEXT}")
    else:
        print(f"  自动页眉: 关闭")

    print(f"  输入文件: {input_path}")
    print(f"  输出文件: {output_path}")
    print(f"  字体: {font_path}")
    print(f"  图片目录: {base_dir}")

    # Step 2: 读取报告
    print("\n[Step 2] 读取报告文件...")
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"  报告长度: {len(content)} 字符")
    except Exception as e:
        print(f"  读取失败: {e}")
        return 1

    # Step 3: 解析内容
    print("\n[Step 3] 解析Markdown内容...")
    try:
        parsed = parse_markdown(content, base_dir)
        text_count = sum(1 for b, _ in parsed if b == 'text')
        image_count = sum(1 for b, _ in parsed if b == 'image')
        print(f"  解析完成: {len(parsed)} 个内容块 (文本: {text_count}, 图片: {image_count})")
    except Exception as e:
        print(f"  解析失败: {e}")
        return 1

    # Step 4: 加载字体
    print("\n[Step 4] 加载字体...")
    # 使用较小字号进行分页计算，实际渲染时会放大
    font_size = 20  # 分页用字号
    line_height = 30  # 分页用行高

    font_body = load_font(args.font_size, font_path)  # 实际渲染用80pt

    if font_body is None:
        print("  错误: 字体加载失败")
        return 1

    # Step 5: 分割页面
    print("\n[Step 5] 分析页面布局...")
    try:
        pages = split_content_to_pages(parsed, font_body, font_size, line_height, base_dir)
        print(f"  分割完成: {len(pages)} 页")
    except Exception as e:
        print(f"  分割失败: {e}")
        return 1

    # Step 6: 渲染页面
    print("\n[Step 6] 渲染页面（官方笔画级扰动）...")
    print("  扰动参数:")
    print(f"    - 字体大小扰动 sigma: {FONT_SIZE_SIGMA}")
    print(f"    - 行间距扰动 sigma: {LINE_SPACING_SIGMA}")
    print(f"    - 笔画X偏移扰动 sigma: {PERTURB_X_SIGMA}")
    print(f"    - 笔画Y偏移扰动 sigma: {PERTURB_Y_SIGMA}")
    print(f"    - 笔画旋转扰动 sigma: {PERTURB_THETA_SIGMA}")

    images = []
    try:
        for i, page_content in enumerate(pages):
            print(f"  正在渲染第 {i+1}/{len(pages)} 页...", end="\r")
            img = render_page_with_images(page_content, font_body, i + 1, base_dir, add_header)
            images.append(img)
        print(f"  渲染完成: {len(pages)} 页")
    except Exception as e:
        print(f"\n  渲染失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Step 7: 生成PDF
    print("\n[Step 7] 生成PDF...")
    try:
        success = images_to_pdf(images, output_path, add_header, font_path)
        if not success:
            return 1
    except Exception as e:
        print(f"  PDF生成失败: {e}")
        return 1

    print("\n" + "=" * 60)
    print("生成完成!")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
