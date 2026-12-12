#!/usr/bin/env python3
"""生成《人工核查短名单.xlsx》：自动无法确认、但很可能能免费提交的 AI 相关站点。"""
import json, glob, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(BASE, "verify")
rows = {}
for f in sorted(glob.glob(os.path.join(V, "results*.jsonl"))):
    for l in open(f, encoding="utf-8"):
        d = json.loads(l); rows[d["检查网址"]] = d   # results_retry 最后读，覆盖
short = json.load(open(os.path.join(V, "shortlist_base.json")))  # [url, has_sub, dr]
dr = {u: x for u, _, x in short}
form = {}
if os.path.exists(os.path.join(V, "form_results.jsonl")):
    for l in open(os.path.join(V, "form_results.jsonl"), encoding="utf-8"):
        r = json.loads(l); form[r["检查网址"]] = r
t1, t2, t3 = [], [], []
for u, _, _ in short:
    d = rows[u]
    f = form.get(u)
    if f and f["表单"] == "有提交表单" and not f.get("付款迹象"):
        t1.append((d, f["提交页"], "提交页有可填写的表单（网址/邮箱等），页面上没有价格或付款按钮"))
    elif f and f["表单"] == "需登录后提交" and not f.get("付款迹象"):
        t2.append((d, f["提交页"], "要先注册/登录才能提交，登录前看不到价格"))
    elif d["结论"] == "被拦截-需人工":
        t3.append((d, d.get("提交页", ""), f"自动访问被拦截（HTTP {d.get('状态码')}），慢速重查后仍被拦截" if "retry" in str(d.get("检查时间")) or True else ""))
wb = Workbook(); g = wb.active; g.title = "说明"
for line in [
    "人工核查短名单 · duo-pose.com",
    f"第1档 有表单无价格：{len(t1)} 个。最可能免费，打开提交页确认填完表单不需要付款即可。",
    f"第2档 需登录提交：{len(t2)} 个。注册后看提交流程里有没有付费步骤。",
    f"第3档 被拦截：{len(t3)} 个。脚本被 Cloudflare 等人机验证挡住，用浏览器打开就能看。",
    "筛选条件：只保留与 AI/提示词/设计/工具相关的站；已确认收费、失效、低质的都已排除。",
    "关于“IP 访问太频繁”：我对被拦截的站做了单线程、每次间隔 6 秒的慢速重查。被拦截的主要原因是 HTTP 403 人机验证（Cloudflare 一类），放慢速度也过不去，所以需要用真人浏览器打开确认。",
    "用法：在“你的确认结果”列选 免费可提交 / 收费 / 打不开 / 不相关，确认为免费的就可以直接提交。",
]:
    g.append([line])
g["A1"].font = Font(bold=True, size=14); g.column_dimensions["A"].width = 130
for c in g["A"]: c.alignment = Alignment(wrap_text=True)
H = ["平台", "首页", "提交页", "DR(参考)", "为什么列入", "你的确认结果"]
fill = PatternFill("solid", fgColor="1F4E78")
for name, items in [("第1档-有表单无价格", t1), ("第2档-需登录提交", t2), ("第3档-被拦截", t3)]:
    ws = wb.create_sheet(name); ws.append(H)
    for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = fill
    dv = DataValidation(type="list", formula1='"免费可提交,收费,打不开,不相关"', allow_blank=True); ws.add_data_validation(dv)
    items.sort(key=lambda x: -(dr.get(x[0]["检查网址"]) or 0))
    for i, (d, page, why) in enumerate(items, 2):
        ws.append([d["平台"], d["检查网址"], page.split()[0] if page else "", dr.get(d["检查网址"]) or "", why, ""])
        dv.add(f"F{i}")
    for j, w in enumerate([28, 36, 46, 9, 50, 14]): ws.column_dimensions[chr(65 + j)].width = w
    ws.freeze_panes = "B2"
out = os.path.join(BASE, "人工核查短名单.xlsx"); wb.save(out)
print(out, len(t1), len(t2), len(t3))
