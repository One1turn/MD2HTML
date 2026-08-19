#!/usr/bin/env python3
"""
📝 MD2HTML — Markdown 转 HTML 转换器
纯 Python 标准库，零依赖
"""

import sys
import re
import argparse
import html

def escapeHtml(text):
    return html.escape(text, quote=False)

def md2html(md_text):
    lines = md_text.split("\n")
    result = []
    i = 0
    in_list = None  # "ul" or "ol"
    in_blockquote = False
    
    def closeList():
        nonlocal in_list
        if in_list:
            result.append(f"</{in_list}>")
            in_list = None
    
    def closeBlockquote():
        nonlocal in_blockquote
        if in_blockquote:
            result.append("</blockquote>")
            in_blockquote = False
    
    def processInline(text):
        text = escapeHtml(text)
        # 转义后的文本处理行内标记
        # 代码
        text = re.sub(r"&#x60;(!?)&#x60;(.+?)&#x60;", lambda m: f"<code>{m.group(2)}</code>", text)
        text = re.sub(r"`(.+?)`", lambda m: f"<code>{escapeHtml(m.group(1))}</code>", text)
        # 加粗
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
        # 斜体
        text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
        text = re.sub(r"_(.+?)_", r"<em>\1</em>", text)
        # 删除线
        text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
        # 图片
        text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', text)
        # 链接
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
        return text
    
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        # 空行
        if not stripped:
            closeList()
            closeBlockquote()
            result.append("")
            i += 1
            continue
        
        # 代码块
        if stripped.startswith("```"):
            closeList()
            closeBlockquote()
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            code = "\n".join(code_lines)
            if lang:
                result.append(f'<pre><code class="language-{escapeHtml(lang)}">{escapeHtml(code)}</code></pre>')
            else:
                result.append(f"<pre><code>{escapeHtml(code)}</code></pre>")
            i += 1
            continue
        
        # 标题
        m = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if m:
            closeList()
            closeBlockquote()
            level = len(m.group(1))
            text = processInline(m.group(2))
            result.append(f"<h{level}>{text}</h{level}>")
            i += 1
            continue
        
        # 水平线
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            closeList()
            closeBlockquote()
            result.append("<hr>")
            i += 1
            continue
        
        # 引用
        if stripped.startswith(">"):
            closeList()
            if not in_blockquote:
                result.append("<blockquote>")
                in_blockquote = True
            quote_text = stripped[1:].strip()
            result.append(f"<p>{processInline(quote_text)}</p>")
            i += 1
            continue
        
        # 表格
        if "|" in stripped and i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i+1].strip()):
            closeList()
            closeBlockquote()
            # 表头
            headers = [c.strip() for c in stripped.split("|")[1:-1]]
            # 分隔行
            i += 1
            aligns = []
            for cell in lines[i].strip().split("|")[1:-1]:
                cell = cell.strip()
                if cell.startswith(":") and cell.endswith(":"):
                    aligns.append("center")
                elif cell.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 1
            
            table = '<table>\n<thead>\n<tr>'
            for h in headers:
                table += f"<th>{processInline(h)}</th>"
            table += "</tr>\n</thead>\n<tbody>"
            
            while i < len(lines) and "|" in lines[i].strip():
                cells = [c.strip() for c in lines[i].strip().split("|")[1:-1]]
                if not cells:
                    break
                table += "\n<tr>"
                for c in cells:
                    table += f"<td>{processInline(c)}</td>"
                table += "</tr>"
                i += 1
            
            table += "\n</tbody>\n</table>"
            result.append(table)
            continue
        
        # 无序列表
        if re.match(r"^[-*+]\s+", stripped):
            if in_list != "ul":
                closeList()
                result.append("<ul>")
                in_list = "ul"
            item = re.sub(r"^[-*+]\s+", "", stripped)
            result.append(f"<li>{processInline(item)}</li>")
            i += 1
            continue
        
        # 有序列表
        if re.match(r"^\d+\.\s+", stripped):
            if in_list != "ol":
                closeList()
                result.append("<ol>")
                in_list = "ol"
            item = re.sub(r"^\d+\.\s+", "", stripped)
            result.append(f"<li>{processInline(item)}</li>")
            i += 1
            continue
        
        # 普通段落
        closeList()
        closeBlockquote()
        text = processInline(stripped)
        result.append(f"<p>{text}</p>")
        i += 1
    
    closeList()
    closeBlockquote()
    return "\n".join(result)


DEFAULT_CSS = """
body {
    max-width: 800px;
    margin: 2rem auto;
    padding: 0 1rem;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    line-height: 1.8;
    color: #333;
    background: #fff;
}
h1, h2, h3, h4, h5, h6 { margin-top: 1.5em; margin-bottom: 0.5em; }
h1 { font-size: 2em; border-bottom: 2px solid #eee; padding-bottom: .3em; }
h2 { font-size: 1.5em; border-bottom: 1px solid #eee; padding-bottom: .3em; }
code {
    background: #f6f8fa; padding: 2px 6px; border-radius: 3px;
    font-family: "SFMono-Regular", Consolas, monospace; font-size: 0.9em;
}
pre { background: #f6f8fa; padding: 1rem; border-radius: 6px; overflow-x: auto; }
pre code { background: none; padding: 0; }
blockquote {
    border-left: 4px solid #dfe2e5; padding: 0 1rem; color: #6a737d;
    margin: 1rem 0;
}
table { border-collapse: collapse; margin: 1rem 0; }
th, td { border: 1px solid #dfe2e5; padding: 6px 13px; }
th { background: #f6f8fa; font-weight: 600; }
tr:nth-child(even) { background: #f6f8fa; }
img { max-width: 100%; }
a { color: #0366d6; text-decoration: none; }
a:hover { text-decoration: underline; }
hr { border: none; border-top: 2px solid #eee; margin: 2rem 0; }
"""


def main():
    parser = argparse.ArgumentParser(description="📝 MD2HTML — Markdown 转 HTML")
    parser.add_argument("input", nargs="?", default="-", help="输入文件 (默认 stdin)")
    parser.add_argument("-o", "--output", type=str, default="-", help="输出文件 (默认 stdout)")
    parser.add_argument("--title", type=str, default="Document", help="页面标题")
    parser.add_argument("--style", action="store_true", help="自带 CSS 样式")
    args = parser.parse_args()
    
    if args.input == "-":
        md_text = sys.stdin.read()
    else:
        with open(args.input, "r", encoding="utf-8") as f:
            md_text = f.read()
    
    body = md2html(md_text)
    
    if args.style:
        html_output = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escapeHtml(args.title)}</title>
    <style>{DEFAULT_CSS}</style>
</head>
<body>
{body}
</body>
</html>"""
    else:
        html_output = body
    
    if args.output == "-":
        print(html_output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(html_output)
        print(f"✅ 输出: {args.output}")


if __name__ == "__main__":
    main()
