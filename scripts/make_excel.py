#!/usr/bin/env python3
"""
make_excel.py — 扫描发票归档目录，生成 Excel 统计表
读取 ../config.yaml 获取路径配置
文件名格式须为: 开票单位_YYYYMMDD_金额元.pdf
"""

import os
import sys
from datetime import datetime
from pathlib import Path

try:
    import yaml
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("请先安装依赖: pip install pyyaml openpyxl")
    sys.exit(1)

# ── 读取配置 ────────────────────────────────────────────────
CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"
with open(CONFIG_PATH, encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

ARCHIVE_DIR  = Path(cfg["paths"]["archive"]).expanduser()
excel_output = cfg["paths"].get("excel_output", "")
if excel_output:
    OUTPUT_PATH = Path(excel_output).expanduser()
else:
    OUTPUT_PATH = ARCHIVE_DIR.parent / "发票统计表.xlsx"

# ── 解析文件名 ────────────────────────────────────────────────

def parse_filename(filename: str):
    """从文件名 '开票单位_YYYYMMDD_金额元.pdf' 解析三个字段"""
    name = filename.replace(".pdf", "")
    parts = name.rsplit("_", 2)
    if len(parts) == 3:
        unit, date_str, amount_str = parts
        amount_str = amount_str.replace("元", "")
        try:
            date   = datetime.strptime(date_str, "%Y%m%d").strftime("%Y-%m-%d")
            amount = float(amount_str)
            return unit, date, amount
        except (ValueError, TypeError):
            pass
    return name, "", 0.0

# ── 生成 Excel ────────────────────────────────────────────────

def make_excel():
    if not ARCHIVE_DIR.exists():
        print(f"归档目录不存在: {ARCHIVE_DIR}")
        sys.exit(1)

    files   = sorted(f for f in os.listdir(ARCHIVE_DIR) if f.endswith(".pdf"))
    records = []
    for f in files:
        unit, date, amount = parse_filename(f)
        records.append((unit, date, amount, f))
    records.sort(key=lambda x: x[1])

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "发票统计"

    # 样式
    thin         = Side(style="thin", color="AAAAAA")
    border       = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill  = PatternFill("solid", fgColor="1F4E79")
    alt_fill     = PatternFill("solid", fgColor="D6E4F0")
    total_fill   = PatternFill("solid", fgColor="F0F0F0")

    # 标题行
    ws.merge_cells("A1:E1")
    tc           = ws["A1"]
    tc.value     = "发票统计表"
    tc.font      = Font(bold=True, size=14, color="FFFFFF")
    tc.fill      = PatternFill("solid", fgColor="1F4E79")
    tc.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    # 表头
    headers    = ["序号", "开票单位", "开票日期", "金额（元）", "文件名"]
    col_widths = [6, 40, 14, 14, 60]
    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell           = ws.cell(row=2, column=col, value=h)
        cell.font      = Font(bold=True, color="FFFFFF")
        cell.fill      = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border    = border
        ws.column_dimensions[get_column_letter(col)].width = w
    ws.row_dimensions[2].height = 20

    # 数据行
    for i, (unit, date, amount, fname) in enumerate(records, 1):
        row  = i + 2
        fill = alt_fill if i % 2 == 0 else PatternFill()
        for col, val in enumerate([i, unit, date, amount, fname], 1):
            cell           = ws.cell(row=row, column=col, value=val)
            cell.font      = Font(size=10)
            cell.border    = border
            cell.fill      = fill
            if col in (1, 3):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif col == 4:
                cell.number_format = '#,##0.00'
                cell.alignment     = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[row].height = 18

    # 合计行
    tr = len(records) + 3
    for col in range(1, 6):
        c        = ws.cell(row=tr, column=col)
        c.border = border
        c.fill   = total_fill
    ws.cell(row=tr, column=1, value="合计").font      = Font(bold=True)
    ws.cell(row=tr, column=1).alignment               = Alignment(horizontal="center")
    ws.cell(row=tr, column=2, value=f"共 {len(records)} 张发票").font = Font(bold=True)
    total = sum(r[2] for r in records)
    amt   = ws.cell(row=tr, column=4, value=total)
    amt.font          = Font(bold=True, color="C00000")
    amt.number_format = '#,##0.00'
    amt.alignment     = Alignment(horizontal="right")

    ws.freeze_panes = "A3"
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT_PATH)
    print(f"✅ 统计表已生成: {OUTPUT_PATH}")
    print(f"   共 {len(records)} 张发票，合计 ¥{total:,.2f}")

if __name__ == "__main__":
    make_excel()
