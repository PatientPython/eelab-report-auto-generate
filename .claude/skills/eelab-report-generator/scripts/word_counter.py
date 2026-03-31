"""
实验报告字数统计工具

统计 Markdown 报告的中文正文字数（排除图片标记、LaTeX公式、标题标记等非正文内容）。
支持命令行调用，输出字数统计结果和是否超标的判断。

用法:
    python word_counter.py <报告文件路径> [--min 800] [--max 1000]
"""

import re
import sys
import os


def count_chinese_words(filepath, verbose=False):
    """
    统计 Markdown 文件的正文字数。

    统计规则：
    - 中文字符：每个汉字计 1 字
    - 英文/数字：连续的英文单词或数字串计 1 字
    - 排除内容：图片标记 ![...](...), LaTeX 公式 $...$, 
      Markdown 标题符号 #, 代码块 ```...```, HTML 标签,
      纯标点符号行

    Parameters:
    ----------
    filepath : str
        Markdown 文件路径
    verbose : bool
        是否输出详细信息

    Returns:
    -------
    dict
        {
            'total': 总字数,
            'chinese_chars': 中文字符数,
            'english_words': 英文单词/数字串数,
            'lines_counted': 统计的行数,
            'lines_skipped': 跳过的行数
        }
    """
    if not os.path.exists(filepath):
        print(f"错误: 文件不存在 - {filepath}")
        sys.exit(1)

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')

    chinese_chars = 0
    english_words = 0
    lines_counted = 0
    lines_skipped = 0
    in_code_block = False

    for line in lines:
        stripped = line.strip()

        # 跳过代码块
        if stripped.startswith('```'):
            in_code_block = not in_code_block
            lines_skipped += 1
            continue
        if in_code_block:
            lines_skipped += 1
            continue

        # 跳过空行
        if not stripped:
            continue

        # 跳过纯图片行 ![xxx](xxx)
        if re.match(r'^!\[.*\]\(.*\)$', stripped):
            lines_skipped += 1
            continue

        lines_counted += 1

        # 清洗当前行内容
        cleaned = stripped

        # 移除 Markdown 标题标记 (保留标题文字)
        cleaned = re.sub(r'^#{1,6}\s+', '', cleaned)

        # 移除行内图片引用
        cleaned = re.sub(r'!\[.*?\]\(.*?\)', '', cleaned)

        # 移除行内链接（保留显示文字）
        cleaned = re.sub(r'\[([^\]]*)\]\([^\)]*\)', r'\1', cleaned)

        # 移除 LaTeX 公式 ($$...$$ 和 $...$)
        cleaned = re.sub(r'\$\$.*?\$\$', '', cleaned)
        cleaned = re.sub(r'\$[^$]+?\$', '', cleaned)

        # 移除 HTML 标签
        cleaned = re.sub(r'<[^>]+>', '', cleaned)

        # 移除 Markdown 粗体/斜体标记
        cleaned = re.sub(r'\*{1,3}([^*]+)\*{1,3}', r'\1', cleaned)

        # 移除列表标记
        cleaned = re.sub(r'^[\-\*\+]\s+', '', cleaned)
        cleaned = re.sub(r'^\d+[\.\)]\s+', '', cleaned)

        # 统计中文字符
        cn = re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', cleaned)
        chinese_chars += len(cn)

        # 统计英文单词和数字串（连续英文/数字算1个词）
        en = re.findall(r'[a-zA-Z0-9]+(?:\.[0-9]+)*', cleaned)
        english_words += len(en)

        if verbose and (cn or en):
            cn_count = len(cn)
            en_count = len(en)
            print(f"  行: {stripped[:50]}... → 中文{cn_count} + 英文{en_count}")

    total = chinese_chars + english_words

    return {
        'total': total,
        'chinese_chars': chinese_chars,
        'english_words': english_words,
        'lines_counted': lines_counted,
        'lines_skipped': lines_skipped
    }


def print_report(stats, min_words=800, max_words=1000):
    """打印字数统计报告"""
    total = stats['total']

    print("=" * 50)
    print("  实验报告字数统计")
    print("=" * 50)
    print(f"  中文字符数:  {stats['chinese_chars']}")
    print(f"  英文/数字词: {stats['english_words']}")
    print(f"  ─────────────────────────")
    print(f"  总字数:      {total}")
    print(f"  目标范围:    {min_words} ~ {max_words} 字")
    print(f"  统计行数:    {stats['lines_counted']} (跳过 {stats['lines_skipped']} 行)")
    print("=" * 50)

    if total < min_words:
        diff = min_words - total
        print(f"  [WARNING] 字数不足，还需增加约 {diff} 字")
        return 'SHORT'
    elif total > max_words:
        diff = total - max_words
        print(f"  [WARNING] 字数超标，需要缩减约 {diff} 字")
        return 'LONG'
    else:
        print(f"  [OK] 字数符合要求")
        return 'OK'


def main():
    import argparse
    parser = argparse.ArgumentParser(description='实验报告字数统计工具')
    parser.add_argument('filepath', help='Markdown 报告文件路径')
    parser.add_argument('--min', type=int, default=800, help='最小字数（默认800）')
    parser.add_argument('--max', type=int, default=1000, help='最大字数（默认1000）')
    parser.add_argument('--verbose', '-v', action='store_true', help='输出详细统计')
    parser.add_argument('--json', action='store_true', help='以JSON格式输出结果')

    args = parser.parse_args()

    stats = count_chinese_words(args.filepath, verbose=args.verbose)
    status = print_report(stats, args.min, args.max)

    if args.json:
        import json
        result = {
            **stats,
            'status': status,
            'min_words': args.min,
            'max_words': args.max
        }
        print("\nJSON输出:")
        print(json.dumps(result, ensure_ascii=False, indent=2))

    # 返回退出码: 0=OK, 1=SHORT, 2=LONG
    if status == 'OK':
        sys.exit(0)
    elif status == 'SHORT':
        sys.exit(1)
    else:
        sys.exit(2)


if __name__ == '__main__':
    main()
