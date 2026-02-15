## 文献数据抓取与结构化（任务 2）

使用 **PyMuPDF + 正则表达式**，从 PDF 文献中抽取：

- 发光峰值（emission peak）
- 量子产率（quantum yield / QY / PLQY）

并输出为 CSV。

### 1) 安装依赖

```bash
pip install pymupdf
```

### 2) 放置 PDF

将文献 PDF 放到 `pdfs/` 目录（可自定义目录参数）。

### 3) 运行脚本

```bash
python extract_pdf_metrics.py --input-dir pdfs --output output/literature_metrics.csv
```

### 4) 输出格式

CSV 字段：

- `file`：PDF 文件名
- `emission_peaks`：匹配到的发光峰值（nm，多个值用 `;` 分隔）
- `quantum_yield`：匹配到的量子产率（百分比，多个值用 `;` 分隔）

> 说明：当前仓库未包含 PDF 样本，脚本会在有 PDF 后自动处理。
