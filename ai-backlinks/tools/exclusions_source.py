import csv,re
from urllib.parse import urlparse
def dom(u):
    u=u.strip()
    if '://' not in u: u='http://'+u
    d=urlparse(u).netloc.lower().split(':')[0]
    return d[4:] if d.startswith('www.') else d
existing=set()
for rows in D.values():
    for r in rows:
        for part in re.split(r'[ /]+',r[1]):
            if '.' in part: existing.add(dom(part))
EXC=set("""techcrunch.com cnet.com mashable.com theverge.com e27.co venturebeat.com buzzfeednews.com readwrite.com yourstory.com engadget.com fastcompany.com pcmag.com zdnet.com arstechnica.com geekwire.com digitaltrends.com thenextweb.com businessinsider.in makeuseof.com webrazzi.com eu-startups.com slate.com androidauthority.com infoworld.com kotaku.com pocket-lint.com lifehack.org appleinsider.com techhive.com techdirt.com siliconangle.com betakit.com morningbrew.com pocketgamer.com inc42.com arcticstartup.com pando.com springwise.com tech.co business2community.com americaninno.com tech.eu techli.com inside.com teachonline.ca techpluto.com boingboing.net fark.com addictivetips.com merchantmaverick.com cloudwards.net techinasia.com gartner.com pitchbook.com tracxn.com spiceworks.com itcentralstation.com businessinsider.com entrepreneur.com forbes.com inc.com lifehacker.com wired.com dzone.com toucharcade.com moddb.com indiegamereviewer.com salesforce.com pipedrive.com shopify.com stripe.com airtable.com plausible.io indiamart.com angi.com local.com rapidapi.com integrately.com programmableweb.com lovable.app madewithbolt.com madewithlovable.com builtwith.com junia.ai poper.ai selljam.ai taprefer.com kobble.io useplunk.com zenvoice.io futurepedia.io toolify.ai theresanaiforthat.com topai.tools aitools.fyi magicbox.tools aiwith.me whatsthebigdata.com poweredbyai.app aichief.com opentools.ai aiagentstore.ai aitoptools.com ebool.com aistage.net ai-bot.cn press.farm fiverr.com fatjoe.com loganix.com featured.com podcastguests.com listingbott.com stork.ai aitoolhunt.com startupvalley.news kickstarter.com udemy.com teachable.com gum.co lemonsqueezy.com wa.me wa.link amzn.to sjv.io ytimg.com website-files.com anchor.fm transistor.fm pod.link ramen.fm bootstrapped.fm mfmpod.com tropicalmba.com microconf.com momtestbook.com productideasbook.com 30x500.com stackingthebricks.com swipefiles.com marketingexamples.com producthabits.com saasplaybook.com startupsfortherestofus.com zerotosold.com zerotomillionsaas.com doingcontentright.com devmarketing.xyz thebootstrappedfounder.com levels.io hitenism.com alexwest.co jakobgreenfeld.com guillaumemoubeche.com recipefortoday.com readmake.com ramenclub.so saasclub.io brightlocal.com whitespark.ca yext.com uberall.com synup.com birdeye.com resellerratings.com sitejabber.com knowem.com medsci.cn feishu.cn hackmd.io sharethis.com try-hubspot.com partnerlinks.io stackoverflow.com star-history.com coolors.co iconbuddy.com colorsandfonts.com pika.style tinyimg.cc qrcode.ing speedmeter.app pulsetic.com pirsch.io dashcam.io clobbr.app codesnap.dev charmui.com hydrozen.io faqpopup.com salespopup.io poopup.co litefeedback.com cocomail.io detachless.com byedispute.com gdprvalidator.eu suremeet.io searchsocket.com competitoresearch.com rankonbing.com backlinkgpt.com outrank.so outblog.me rankspro.io referralapi.com modalcast.com ghostkode.com scaletozeroaws.com static.app webspot.app xhost.live unicornplatform.com chromekit.dev indie-starter.dev larafast.com nextjet.dev staarter.dev stablepush.dev shipaifast.com launchfa.st rapidlaunch.it swiftylaun.ch wrapfa.st fastfluttertemplate.com boilermat.es liveupx.com picassoapp.ca iasurmesure.com linezine.com neonrev.com marvinbot.com thankjohn.com daito.io flows.sh aiheadshothub.com astronuts.io createanything.com code.market hypedesk.io connectively.us revelichq.com spreadtheworld.net indiebites.com snowball.club stackmention.com tapmention.com firstocontact.com founderpath.com smartmoneymatch.com letsventure.com gust.com angel.co wellfound.com angellist.com microacquire.com valuer.ai growjo.com getlatka.com index.co coindoo.com coinscribble.com pressnotify.com presshunt.co gov.in org.vn mactrast.com theiphoneappreview.com appspy.com bestappsforkids.com androidappsreview.com askyourandroid.com apprater.net appsmirror.com theapplegoogle.com appreviewcentral.net thatappshow.com appsthunder.com appysmarts.com appsmamma.com appsolite.com appvita.com appiod.com appolicious.com appszoom.com appradar.com salestoolsai.top byblosai.com orbic.ai genpage.ai makelanding.ai saaspromo.com versily.com adsby.co trustedby.ai stackviv.ai trustlist.ai insur-tech.com fintechnews.sq discovercrm.com thestartupvideos.com storyfied.com bloombuzz.in viralindiandiary.com web3canvas.com recipefortoday.com spacebandits.io under1000mrr.tools jonapr.com submissionwebdirectory.cor telegra.ph scamadviser.com sitelike.org similarsitesearch.com webwiki.com callupcontact.com brownbook.net merchantcircle.com indianyellowpages.com discoverourtown.com cabinetm.com coopcommerce.com bufferapps.com textlinkdirectory.com a1bookmarks.com directory-free.com""".split())
def norm_price(p):
    return {"Free":"清单标注免费","Freemium":"有免费档(只用免费档)","":"未标注,提交前确认"}.get(p,None)
KW=re.compile(r'(^|[^a-z])ai([^a-z]|$)|ai[a-z]*\.|^ai|tool|prompt|design|artist|creat|gpt|agent',re.I)
seen=set(existing); extra={"补充-AI目录":[],"补充-创业与产品目录":[],"补充-评测与社区平台":[]}
def add(sheet,name,d,url,dr,lt,price,src,note=""):
    if not d or d in seen or d in EXC: return
    seen.add(d)
    try: drn=float(dr)
    except: drn=-1
    fit="中" if (sheet=="补充-AI目录" or KW.search(name+" "+d)) else "低"
    extra[sheet].append((drn,(name,url or d,price,lt or "未注明",fit,"清单来源:"+src+("；DR "+dr if dr else ""),note)))
# 1. free-ai-directories (repo 标题即“免费”)
for line in open('/home/user/submitaitools/Free-AI-Directories/README.md',encoding='utf-8'):
    m=re.match(r'\|\s*([^|]+?)\s*\|\s*\[[^\]]*\]\(([^)]+)\)\s*\|\s*\[Submit\]\(([^)]+)\)\s*\|\s*([^|]*)\|',line)
    if m:
        n,u,s,dr=m.groups(); n=n.replace('✨','').strip()
        add("补充-AI目录",n,dom(u),s.strip(),dr.strip(),"","清单标注免费","Free-AI-Directories")
# 2. mezmer90
for x in csv.DictReader(open('/home/user/mezmer90/saas-directories/saas-directories.csv',encoding='utf-8')):
    p=norm_price(x['pricing'])
    if p is None: continue
    cat=x['category']; sh={"AI directory":"补充-AI目录","Review / comparison":"补充-评测与社区平台","Community / launch":"补充-评测与社区平台"}.get(cat,"补充-创业与产品目录")
    lt=x['link_type'] if x['link_type'] in("Dofollow","Nofollow") else ""
    add(sh,x['name'],dom(x['domain']),x['url'],x['domain_rating'],lt,p,"mezmer90/saas-directories",x['phase'].split('—')[-1].strip())
# 3. best-of-ai
for line in open('/home/user/best-of-ai/ai-directories/README.md',encoding='utf-8'):
    m=re.match(r'\s*-\s*\[([^\]]+)\]\((https?://[^)]+)\)\s*-?\s*(.*)',line)
    if m:
        n,u,desc=m.groups()
        if 'github.com' in u: continue
        add("补充-AI目录",n,dom(u),u,"","","未标注,提交前确认","best-of-ai/ai-directories",desc[:60])
for k in extra:
    extra[k]=[r for _,r in sorted(extra[k],key=lambda t:-t[0])]
