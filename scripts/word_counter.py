# -*- coding: utf-8 -*-
"""
字数统计脚本
统计Markdown文件中正文字数（排除标题、图片引用、LaTeX公式、代码块等）
"""

import re
import sys
import argparse
import json


def count_words_in_markdown(markdown_text):
    """
    统计Markdown文件中的正文字数

    排除内容：
    - 标题标记（# ## 等）
    - 图片引用（![...](...)）
    - LaTeX公式（$...$ 和 $$...$$）
    - 代码块（```...``` 和 `...`）
    - Markdown链接和强调标记
    """

    # 移除非正文内容
    text = markdown_text

    # 移除图片引用 ![...](...)
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)

    # 移除LaTeX公式 $$...$$
    text = re.sub(r'\$\$.*?\$\$', '', text, flags=re.DOTALL)

    # 移除行内LaTeX公式 $...$
    text = re.sub(r'\$.*?\$', '', text)

    # 移除代码块 ```...```
    text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)

    # 移除行内代码 `...`
    text = re.sub(r'`.*?`', '', text)

    # 移除Markdown链接 [...](...)
    text = re.sub(r'\[.*?\]\(.*?\)', '', text)

    # 移除标题标记
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)

    # 移除水平线、列表标记等
    text = re.sub(r'^[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^---+$', '', text, flags=re.MULTILINE)

    # 移除HTML标签
    text = re.sub(r'<[^>]+>', '', text)

    # 移除多余空白字符，保留换行
    lines = text.split('\n')
    clean_lines = []
    for line in lines:
        line = line.strip()
        if line:
            clean_lines.append(line)

    text = ' '.join(clean_lines)

    # 统计字数（中文按字符，英文按单词）
    # 中文字符
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
    # 英文单词
    english_words = re.findall(r'[a-zA-Z]+', text)

    # 标点符号和其他字符不计入
    chinese_count = len(chinese_chars)
    english_count = len(english_words)

    total_count = chinese_count + english_count

    return {
        'chinese_chars': chinese_count,
        'english_words': english_count,
        'total': total_count,
        'text_sample': text[:200] if text else ''
    }


def main():
    parser = argparse.ArgumentParser(description='统计Markdown文件正文字数')
    parser.add_argument('file', help='Markdown文件路径')
    parser.add_argument('--min', type=int, default=800, help='最小字数（默认800）')
    parser.add_argument('--max', type=int, default=1000, help='最大字数（默认1000）')
    parser.add_argument('--verbose', action='store_true', help='显示详细信息')
    parser.add_argument('--json', action='store_true', help='输出JSON格式')

    args = parser.parse_args()

    try:
        with open(args.file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"错误：文件 '{args.file}' 未找到", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"错误：读取文件失败 - {e}", file=sys.stderr)
        sys.exit(1)

    result = count_words_in_markdown(content)

    # 判断状态
    if result['total'] < args.min:
        status = 'SHORT'
        exit_code = 1
    elif result['total'] > args.max:
        status = 'LONG'
        exit_code = 2
    else:
        status = 'OK'
        exit_code = 0

    if args.json:
        output = {
            'status': status,
            'word_count': result['total'],
            'chinese_chars': result['chinese_chars'],
            'english_words': result['english_words'],
            'min': args.min,
            'max': args.max
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(f"字数统计结果：")
        print(f"  总字数：{result['total']}")
        print(f"  中文字符：{result['chinese_chars']}")
        print(f"  英文字符：{result['english_words']}")
        print(f"  要求范围：{args.min} ~ {args.max}")
        print(f"  状态：{status}")

        if args.verbose:
            print(f"\n正文片段：")
            print(result['text_sample'])

    sys.exit(exit_code)


if __name__ == '__main__':
    main()
