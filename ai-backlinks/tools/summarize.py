#!/usr/bin/env python3
"""汇总 verify/results*.jsonl，生成「最终可免费提交平台」表格。"""
import glob, json, re, os
from collections import Counter
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
clean = lambda v: ILLEGAL_CHARACTERS_RE.sub('', v) if isinstance(v, str) else v

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBMIT_PATH = re.compile(r"submit|/add|add-|list-your|get-listed|/new|launch|suggest|提交|收录", re.I)

rows = {}
for f in sorted(glob.glob(os.path.join(BASE, "verify", "results*.jsonl"))):
    for line in open(f, encoding="utf-8"):
        try:
            d = json.loads(line)
        except Exception:
            continue
        rows[d["检查网址"]] = d  # 后跑的结果覆盖先跑的

OVR = json.load(open(os.path.join(BASE, "tools", "manual_overrides.json"), encoding="utf-8"))
CTX = re.compile(r"list|launch|submi|director|backlink|dofollow|do-follow|badge|queue|forever|always free|zero cost|free track|widget|embed|提交|收录", re.I)

def key(u):
    return re.sub(r"^https?://(www\.)?", "", u).split("/")[0]

def final_verdict(d):
    v = d["结论"]
    ev = d.get("依据", "")
    k = key(d["检查网址"])
    if k in OVR:
        return OVR[k][0], OVR[k][1]
    if v.startswith("免费"):
        import sys as _s; _s.path.insert(0, os.path.join(BASE, "tools")); import check_free as _cf
        if not _cf.FREE.search(ev.split("|")[0].replace("免费:", "", 1)):
            return "无法判断-需人工", "按修正后的规则复核，“$0.xx”之类不是免费"
        if not CTX.search(ev.split("|")[0]):
            return "无法判断-需人工", "“免费”字样附近没有提交/收录相关的词，可能指别的东西"
        free_part = ev.split("|")[0]
        if re.search(r"worth|value|save", free_part, re.I):
            return "无法判断-需人工", "“免费”字样疑似付费套餐的赠品说明"
        if not any(SUBMIT_PATH.search(p) for p in d.get("提交页", "").split()):
            return "无法判断-需人工", "只在价格页看到免费字样，可能是产品本身的免费套餐，不是目录站"
    return v, ""

res = []
for d in rows.values():
    v, extra = final_verdict(d)
    d["最终结论"] = v
    d["复核说明"] = extra
    res.append(d)

cnt = Counter(d["最终结论"] for d in res)

# 社区/内容平台：注册发帖本身免费，不需要自动检查
COMMUNITY_SHEETS = ["GitHub收录仓库(免费)", "AI绘画与提示词社区(免费)", "美术与设计社区(免费)", "中文平台(免费)", "韩文与日文平台(免费)", "通用品牌资料页(免费)"]
src = openpyxl.load_workbook(os.path.join(BASE, "duo-pose免费外链平台清单.xlsx"))
community = []
for s in COMMUNITY_SHEETS:
    for r in src[s].iter_rows(min_row=2, values_only=True):
        community.append((s, r[0], r[1], r[2], r[4], r[6]))
_extra = os.path.join(BASE, "tools", "extra_free.json")
if os.path.exists(_extra):
    community += [tuple(x) for x in json.load(open(_extra, encoding="utf-8"))]

wb = Workbook()
g = wb.active
g.title = "总结"
order = ["免费-无条件", "免费-需徽章或回链", "疑似仅收费", "低质网页目录-不建议", "无法判断-需人工", "被拦截-需人工", "失效"]
lines = [
    "duo-pose.com 可免费提交外链平台 · 自动核查结果",
    f"核查时间：最后一次 {max(d['检查时间'] for d in res) if res else '-'}；共自动检查 {len(res)} 个目录站。",
    *[f"{k}：{cnt.get(k, 0)} 个" for k in order],
    f"另有 {len(community)} 个社区/内容平台（GitHub 仓库、AI 绘画社区、美术社区、中日韩平台、品牌资料页），注册和发帖本身免费，不需要检查，单独列在一张表里。",
    "",
    "人工复核：自动判为“免费”的条目我逐条看过页面摘录，把“免费”指别的产品、写明已停止免费、以及老式本地商家网页目录的条目改判（见 tools/manual_overrides.json）。",
    "判断方法：脚本打开每个站的首页，找到“提交/收录/价格”页，读取页面文字：有“免费提交/Free listing/$0”等字样的判为免费；同时要求放徽章或回链的判为“需徽章”；只看到价格的判为疑似仅收费（已跳过）。",
    "局限：这是按页面文字的自动初判，不是人工逐个确认。需要登录才能看到价格、全靠 JS 渲染、或有 Cloudflare 拦截的站，没办法自动判断，归入“需人工”。“免费”的站也可能提交到最后一步才要求付费，遇到就跳过。",
    "建议用法：先提交“免费-无条件”，再做“免费-需徽章或回链”（把徽章统一放在页脚）。“疑似仅收费”和“失效”直接忽略。",
]
for l in lines:
    g.append([l])
g["A1"].font = Font(bold=True, size=14)
g.column_dimensions["A"].width = 140
for c in g["A"]:
    c.alignment = Alignment(wrap_text=True)

H = ["平台", "网址", "来源分类", "结论", "页面依据(摘录)", "提交/价格页", "复核说明", "检查时间", "提交状态"]
fill = PatternFill("solid", fgColor="1F4E78")

def sheet(name, items):
    ws = wb.create_sheet(name)
    ws.append(H)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = fill
    for d in items:
        ws.append([clean(x) for x in [d["平台"], d["检查网址"], d["分类"], d["最终结论"], d.get("依据", ""), d.get("提交页", ""), d["复核说明"], d["检查时间"], "待提交"]])
    for j, w in enumerate([28, 34, 26, 16, 60, 40, 30, 16, 10]):
        ws.column_dimensions[chr(65 + j)].width = w
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions

sheet("✅免费-无条件", [d for d in res if d["最终结论"] == "免费-无条件"])
sheet("✅免费-需徽章或回链", [d for d in res if d["最终结论"] == "免费-需徽章或回链"])
ws = wb.create_sheet("✅社区与内容平台(本身免费)")
ws.append(["分类", "平台", "网址", "免费说明", "匹配度", "备注", "提交状态"])
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = fill
for r in community:
    ws.append(list(r) + ["待提交"])
for j, w in enumerate([24, 32, 34, 20, 8, 40, 10]):
    ws.column_dimensions[chr(65 + j)].width = w
sheet("❓需人工确认", [d for d in res if d["最终结论"] in ("无法判断-需人工", "被拦截-需人工")])
sheet("❌已跳过(收费或失效)", [d for d in res if d["最终结论"] in ("疑似仅收费", "失效", "低质网页目录-不建议")])

out = os.path.join(BASE, "最终可免费提交平台.xlsx")
wb.save(out)
print(out)
for k in order:
    print(k, cnt.get(k, 0))
print("社区平台", len(community))
