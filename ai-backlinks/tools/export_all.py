#!/usr/bin/env python3
"""把所有结果合并成一个表格：duo-pose外链全部数据.xlsx"""
import os, json, glob, re
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
clean = lambda v: ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v
fill = PatternFill("solid", fgColor="1F4E78")
out = Workbook(); out.remove(out.active)

def copy(src_ws, name, header=True):
    ws = out.create_sheet(name[:31])
    for row in src_ws.iter_rows(values_only=True):
        ws.append([clean(v) for v in row])
    if header and ws.max_row > 1:
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = fill
        ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions
    for col, dim in src_ws.column_dimensions.items():
        if dim.width: ws.column_dimensions[col].width = dim.width
    return ws

final = openpyxl.load_workbook(os.path.join(BASE, "最终可免费提交平台.xlsx"))
short = openpyxl.load_workbook(os.path.join(BASE, "人工核查短名单.xlsx"))
master = openpyxl.load_workbook(os.path.join(BASE, "duo-pose免费外链平台清单.xlsx"))
first = openpyxl.load_workbook(os.path.join(BASE, "AI工具站外链平台清单.xlsx"))

idx = out.create_sheet("目录")
copy(final["总结"], "总结", header=False)["A1"].font = Font(bold=True, size=14)
for n in final.sheetnames[1:]:
    copy(final[n], n)
for n in short.sheetnames:
    copy(short[n], "短名单-" + n if n != "说明" else "短名单-说明", header=(n != "说明"))
for n in master.sheetnames:
    copy(master[n], "原始清单-" + n.replace("(免费)", ""), header=(n != "使用说明"))
for n in first.sheetnames:
    copy(first[n], "AI工具站初版-" + n, header=(n != "使用说明"))

desc = {
    "总结": "最终统计与判断方法说明",
    "✅免费-无条件": "自动核查 + 人工复核后，可直接免费提交的目录站（优先做）",
    "✅免费-需徽章或回链": "免费，但需在你网站放对方徽章/链接",
    "✅社区与内容平台(本身免费)": "社区、内容平台、GitHub 收录仓库，注册发帖免费",
    "❓需人工确认": "自动无法判断或被拦截的全部站点",
    "❌已跳过(收费或失效)": "收费、失效、低质目录（已跳过）",
}
idx.append(["工作表", "内容"])
for c in idx[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = fill
for n in out.sheetnames[1:]:
    d = desc.get(n) or ("人工核查短名单：" + n.split("-", 1)[1] if n.startswith("短名单-") else
                       "第二次整理的 duo-pose 候选清单（含 DR、来源）" if n.startswith("原始清单-") else
                       "第一次整理的 AI 工具站外链清单" if n.startswith("AI工具站初版-") else "")
    idx.append([n, d])
idx.column_dimensions["A"].width = 34; idx.column_dimensions["B"].width = 80
p = os.path.join(BASE, "duo-pose外链全部数据.xlsx"); out.save(p)
print(p, len(out.sheetnames))
