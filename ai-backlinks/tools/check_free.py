#!/usr/bin/env python3
"""自动检查目录站是否能免费提交。

输入: candidates.csv (列: 分类,平台,网址)
输出: results.jsonl (可断点续跑, 已检查过的会跳过)

判断依据只来自公开页面的文字，属于启发式判断，结果分为:
  免费-无条件 / 免费-需徽章或回链 / 疑似仅收费 / 失效 / 被拦截-需人工 / 无法判断-需人工
"""
import csv, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
CA = "/root/.ccr/ca-bundle.crt"
VERIFY = CA if os.path.exists(CA) else True
TIMEOUT = 20

SUBMIT_HINT = re.compile(r"submit|add[-_ ]?(your[-_ ]?)?(tool|product|site|startup|app|listing)|list[-_ ]?your|get[-_ ]?listed|launch|suggest|pricing|advertis|提交|收录|投稿|自荐", re.I)
FREE = re.compile(
    r"free (submission|listing|launch|tier|basic|forever)|(submit|list|launch)[^.]{0,30}\bfor free|submission is free"
    r"|\bfree\b\s*(\$\s?0|forever|/ ?forever)|\$\s?0(\.00)?(?![.,]?\d)|100% free|at no cost|"
    r"免费(提交|收录|发布)|무료", re.I)
PRICE = re.compile(r"(\$|€|£|USD|¥|￥)\s?\d{1,4}(\.\d{2})?|\d{1,4}\s?(USD|美元|元)\b|one[- ]time (payment|fee)|per month|/\s?mo(nth)?\b|checkout|buy now|paypal|stripe\.com|lemonsqueezy|gumroad", re.I)
BADGE = re.compile(r"(add|place|display|embed|put)[^.]{0,30}badge|badge (on|to) your|backlink (to|verification)|backlink to (us|our)|link (back )?to (us|our site)|embed (our|the) (badge|widget)|reciprocal|徽章|回链", re.I)
PARKED = re.compile(r"domain (is )?for sale|buy this domain|this domain may be for sale|parked (free|domain)|domain has expired|sedo|dan\.com|hugedomains", re.I)
CHALLENGE = re.compile(r"just a moment|cf-challenge|attention required|captcha|access denied|checking your browser", re.I)
LOGIN = re.compile(r"sign in|log ?in|sign up|create (an )?account|注册|登录", re.I)

S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept-Language": "en,zh;q=0.8"})


DELAY = float(os.environ.get("DELAY", "0"))


def fetch(url):
    time.sleep(DELAY)
    try:
        r = S.get(url, timeout=TIMEOUT, verify=VERIFY, allow_redirects=True)
        return r.status_code, r.url, r.text[:600_000]
    except requests.RequestException as e:
        return None, url, type(e).__name__


def text_of(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    return soup, " ".join(soup.get_text(" ").split())


def norm(u):
    u = u.strip()
    if not u.startswith("http"):
        u = "https://" + u.split(" ")[0]
    return u


def check(row):
    url = norm(row["网址"])
    out = dict(row, 检查网址=url, 状态码=None, 结论=None, 依据="", 提交页="", 检查时间=time.strftime("%Y-%m-%d %H:%M"))
    code, final, html = fetch(url)
    out["状态码"] = code
    if code is None:
        out["结论"], out["依据"] = "失效", f"无法连接({html})"
        return out
    if code in (404, 410) or code >= 500 and code != 503:
        # 直接给的提交页 404 时，再试首页
        home = f"{urlparse(url).scheme}://{urlparse(url).netloc}/"
        if home != url:
            code2, final, html = fetch(home)
            if code2 and code2 < 400:
                code = code2
        if code in (404, 410) or code >= 500 and code != 503:
            out["结论"], out["依据"] = "失效", f"HTTP {code}"
            return out
    if code in (401, 403, 429, 503) or CHALLENGE.search(html[:5000]) and len(html) < 20000:
        out["结论"], out["依据"] = "被拦截-需人工", f"HTTP {code}/人机验证"
        return out
    soup, txt = text_of(html)
    if PARKED.search(txt[:3000]):
        out["结论"], out["依据"] = "失效", "域名停放/出售"
        return out
    # 找提交页和价格页
    links = []
    for a in soup.find_all("a", href=True):
        label = (a.get_text(" ") or "") + " " + a["href"]
        if SUBMIT_HINT.search(label):
            h = urljoin(final, a["href"])
            if urlparse(h).netloc.endswith(urlparse(final).netloc.replace("www.", "")) and h not in links:
                links.append(h)
    if not links:
        base = f"{urlparse(final).scheme}://{urlparse(final).netloc}"
        for g in ("/submit", "/submit-tool", "/submit-your-tool", "/add", "/pricing"):
            links.append(base + g)
    # 只用提交页/价格页的文字判断；如果给的网址本身就是提交页，也算进去
    first_is_submit = bool(SUBMIT_HINT.search(urlparse(url).path))
    pages = [(final, txt)]
    for h in links[:4]:
        c, f2, h2 = fetch(h)
        if c and c < 400 and f2.rstrip("/") != final.rstrip("/"):
            pages.append((f2, text_of(h2)[1]))
    sub = pages[1:] + ([pages[0]] if first_is_submit else [])
    alltxt = " ".join(t for _, t in sub)
    sub_pages = [p for p, _ in sub]
    out["提交页"] = " ".join(sub_pages[:3])
    free = FREE.search(alltxt)
    price = PRICE.search(alltxt)
    badge = BADGE.search(alltxt)
    ev = []
    if free:
        ev.append("免费:" + alltxt[max(0, free.start() - 30): free.end() + 30])
    if price:
        ev.append("价格:" + alltxt[max(0, price.start() - 30): price.end() + 30])
    if badge:
        ev.append("徽章:" + alltxt[max(0, badge.start() - 20): badge.end() + 20])
    out["依据"] = " | ".join(ev)[:400]
    if free and badge:
        out["结论"] = "免费-需徽章或回链"
    elif free:
        out["结论"] = "免费-无条件"
    elif price and sub_pages:
        out["结论"] = "疑似仅收费"
    elif not sub_pages:
        out["结论"] = "无法判断-需人工"
        out["依据"] = "未找到提交入口" + (",首页提示需登录" if LOGIN.search(txt) else "")
    else:
        out["结论"] = "无法判断-需人工"
    return out


def main(inp, outp, workers=12):
    done = set()
    if os.path.exists(outp):
        for line in open(outp, encoding="utf-8"):
            try:
                done.add(json.loads(line)["检查网址"])
            except Exception:
                pass
    rows = [r for r in csv.DictReader(open(inp, encoding="utf-8-sig")) if norm(r["网址"]) not in done]
    if os.environ.get("ONLY_BLOCKED"):  # 复查：只挑之前被拦截的
        import glob as _g
        prev = {}
        for f in sorted(_g.glob(os.path.join(os.path.dirname(outp), "results*.jsonl"))):
            if f == outp: continue
            for l in open(f, encoding="utf-8"):
                d = json.loads(l); prev[d["检查网址"]] = d["结论"]
        rows = [r for r in rows if prev.get(norm(r["网址"])) == "被拦截-需人工"]
    print(f"待检查 {len(rows)} 个, 已完成 {len(done)} 个", flush=True)
    with open(outp, "a", encoding="utf-8") as f, ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(check, r) for r in rows]
        for i, fu in enumerate(as_completed(futs), 1):
            try:
                res = fu.result()
            except Exception as e:  # 单个站出错不影响整体
                continue
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
            f.flush()
            if i % 50 == 0:
                print(f"{i}/{len(rows)}", flush=True)
    print("完成", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12)
