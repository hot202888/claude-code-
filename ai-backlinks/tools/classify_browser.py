#!/usr/bin/env python3
"""把 browser_results.jsonl 判成结论，写 verify/browser_verdicts.json。"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_free as cf
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = re.compile(r"just a moment|verify you are human|checking your browser|attention required|security check|cf-chl|enable javascript and cookies", re.I)
FORMIN = re.compile(r"url|website|link|site|email|name", re.I)
out = {}
for l in open(os.path.join(BASE, "verify", "browser_results.jsonl"), encoding="utf-8"):
    r = json.loads(l)
    t = r.get("text", "") or ""
    k = (r["url"], r["src"])
    if r.get("error") or not t:
        v, why = "打不开", (r.get("error") or "页面无内容")[:80]
    elif CH.search((r.get("title") or "") + " " + t[:1500]):
        v, why = "被拦截-需人工", "浏览器打开后仍停在人机验证页"
    else:
        form = sum(1 for i in r.get("inputs", []) if FORMIN.search(i)) >= 2 or any(re.search(r"google\.com/forms|tally\.so|typeform|airtable", s) for s in r.get("iframes", []))
        free, price, badge = cf.FREE.search(t), cf.PRICE.search(t), cf.BADGE.search(t)
        snip = lambda m: t[max(0, m.start()-40): m.end()+40]
        if free:
            v = "免费-需徽章或回链" if badge else "免费-无条件"; why = "免费:" + snip(free) + (" | 价格:" + snip(price) if price else "")
        elif form and not price:
            v, why = "有表单无价格", "浏览器渲染后看到提交表单，没有价格"
        elif price:
            v, why = "疑似仅收费", "价格:" + snip(price)
        else:
            v, why = "无法判断-需人工", "渲染后仍未见免费说明或表单"
    out["|".join(k)] = {"url": r["url"], "src": r["src"], "page": r.get("finalUrl") or r["page"], "结论": v, "依据": why[:300]}
json.dump(out, open(os.path.join(BASE, "verify", "browser_verdicts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(collections.Counter((x["src"], x["结论"]) for x in out.values()))
