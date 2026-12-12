import re,csv,glob,sys,os
from urllib.parse import urlparse
sys.path.insert(0,'.')
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'exclusions_source.py'),encoding='utf-8').read()
EXC=set(re.search(r'EXC=set\("""(.*?)"""',src,re.S).group(1).split())
EXC|=set("""github.com githubusercontent.com twitter.com x.com t.co linkedin.com facebook.com youtube.com youtu.be instagram.com medium.com google.com docs.google.com forms.gle bit.ly notion.so notion.site airtable.com discord.gg discord.com reddit.com producthunt.com ycombinator.com img.shields.io shields.io wikipedia.org apple.com apps.apple.com play.google.com chrome.google.com microsoft.com amazon.com tiktok.com t.me telegram.me buymeacoffee.com ko-fi.com patreon.com paypal.com gumroad.com stripe.com vercel.app netlify.app herokuapp.com cloudflare.com mailchimp.com substack.com typeform.com tally.so calendly.com openai.com anthropic.com huggingface.co creativecommons.org mit-license.org opensource.org sourceforge.net""".split())
def dom(u):
    d=urlparse(u).netloc.lower().split(':')[0]
    return d[4:] if d.startswith('www.') else d
have=set()
for cf in glob.glob('/home/user/claude-code-/ai-backlinks/verify/candidates*.csv'):
  for r in csv.DictReader(open(cf,encoding='utf-8-sig')):
    u=r['网址']; have.add(dom(u if u.startswith('http') else 'http://'+u))
# 也排除第一张表里的社区平台
import openpyxl
wb=openpyxl.load_workbook('/home/user/claude-code-/ai-backlinks/duo-pose免费外链平台清单.xlsx')
for ws in wb:
    for r in ws.iter_rows(min_row=2,values_only=True):
        if r and len(r)>1 and r[1]:
            for part in re.split(r'[ /]+',str(r[1])):
                if '.' in part: have.add(dom('http://'+part))
found={}
for repo in sys.argv[1:]:
    for f in glob.glob(f'/home/user/{repo}/**/*',recursive=True):
        if '/.git/' in f or not f.endswith(('.md','.csv','.json')): continue
        t=open(f,encoding='utf-8',errors='ignore').read()
        for m in re.finditer(r'\[([^\]\n]{1,80})\]\((https?://[^)\s]+)\)|(https?://[^\s)"\'<>,|\]]+)',t):
            name,u=(m.group(1),m.group(2)) if m.group(2) else (None,m.group(3))
            d=dom(u)
            if not d or '.' not in d or d in EXC or d in have or any(d.endswith('.'+e) for e in EXC): continue
            if re.search(r'\.(png|jpg|svg|gif|webp)$',u): continue
            if d not in found: found[d]=(name or d, u, repo)
w=csv.writer(open('/home/user/claude-code-/ai-backlinks/verify/'+os.environ.get('OUT','candidates_new.csv'),'w',newline='',encoding='utf-8-sig'))
w.writerow(['分类','平台','网址'])
for d,(n,u,repo) in found.items(): w.writerow(['新发现:'+repo,n,u])
print(len(found))
