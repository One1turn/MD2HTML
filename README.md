# 📝 MD2HTML — Markdown 转 HTML 转换器

> 纯 Python Markdown 转 HTML 工具，零依赖。支持标题、列表、代码块、表格、引用、加粗/斜体、链接、图片等。

## 安装

```bash
git clone https://github.com/One1turn/MD2HTML.git
cd MD2HTML
```

## 使用

```bash
# 转换文件
python md2html.py input.md -o output.html

# 转换并自带 CSS 样式
python md2html.py input.md -o output.html --style

# 从 stdin 读取
cat README.md | python md2html.py

# 指定页面标题
python md2html.py input.md -o output.html --title "My Document" --style
```

## 支持的 Markdown 语法

- ✅ 标题 `#` ~ `######`
- ✅ 加粗 `**text**` / `__text__`
- ✅ 斜体 `*text*` / `_text_`
- ✅ 删除线 `~~text~~`
- ✅ 代码 `` `inline` `` 和 ` ```block``` `
- ✅ 无序列表 `- ` / `* `
- ✅ 有序列表 `1. `
- ✅ 引用 `> `
- ✅ 链接 `[text](url)`
- ✅ 图片 `![alt](url)`
- ✅ 水平线 `---`
- ✅ 表格 `| a | b |`
- ✅ 转义字符 `\`

MIT License
