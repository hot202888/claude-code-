#!/usr/bin/env python3
"""二次检查：打开提交页，看有没有可填写的提交表单、有没有付款/价格元素。"""
import json, sys, time, re, os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_free as cf
from bs4 import BeautifulSoup
PAYWORD = re.compile(r"checkout|stripe|paypal|lemonsqueezy|gumroad|buy now|pay now|\$\s?\d|€\s?\d|USD", re.I)

def one(item):
    url, page = item
    time.sleep(2)
    code, final, html = cf.fetch(page)
    r = {"检查网址": url, "提交页": page, "状态码": code}
    if not code or code >= 400:
        r["表单"] = "打不开"; return r
    soup = BeautifulSoup(html, "html.parser")
    inputs = soup.find_all(["input", "textarea"])
    urlish = [i for i in inputs if re.search(r"url|website|link|site|email|name", " ".join(str(i.get(a, "")) for a in ("type", "name", "id", "placeholder")), re.I)]
    gform = bool(re.search(r"docs\.google\.com/forms|tally\.so|typeform|airtable\.com/embed|forms\.gle", html))
    txt = " ".join(soup.get_text(" ").split())
    login = bool(cf.LOGIN.search(txt[:4000])) and not urlish
    pay = PAYWORD.search(txt)
    r["表单"] = "有提交表单" if (len(urlish) >= 2 or gform) else ("需登录后提交" if login else "未见表单")
    r["付款迹象"] = txt[max(0, pay.start()-30): pay.end()+30] if pay else ""
    return r

if __name__ == "__main__":
    items = json.load(open(sys.argv[1]))
    with ThreadPoolExecutor(4) as ex, open(sys.argv[2], "w", encoding="utf-8") as f:
        for r in ex.map(one, items):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
