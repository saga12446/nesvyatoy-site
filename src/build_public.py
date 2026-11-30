import json, re, os, shutil, html
B=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(B,'..','public'); DOMAIN='https://nesvyatoy.com'
VERIFY='<meta name="google-site-verification" content="vln_nYxijNizBhmy1Mnr1k6YUup99dOxznCkslXGnzs" /><meta name="yandex-verification" content="cacaa99332dd7e12" />'
src=open(os.path.join(B,'..','index.html'),encoding='utf-8').read()
S=json.loads(re.search(r'<script type="application/json" id="state">(.*?)</script>',src,re.S).group(1))
css=re.search(r'<style id="css">(.*?)</style>',src,re.S).group(1)
main=re.search(r'<script id="main">(.*?)</script>',src,re.S).group(1)
# blob -> local files
rev={}
for l in open(os.path.join(B,'ids.txt')):
    n,i=l.split(); rev['/_blob/'+i]=n
os.makedirs(os.path.join(P,'img'),exist_ok=True)
def loc(u):
    if not u or not u.startswith('/_blob/'): return u
    n=rev.get(u)
    if not n: return ''
    f=os.path.join(B,'thumbs',n+'.jpg'); f=f if os.path.exists(f) else os.path.join(B,n+'.jpg')
    shutil.copy(f,os.path.join(P,'img',n+'.jpg')); return '/img/'+n+'.jpg'
for k in ('photo','avatar','banner'): S[k]=loc(S.get(k))
for v in S['videos']: v['img']=loc(v.get('img'))
for s in S['soon']: s['cover']=loc(s.get('cover'))
for s in S['songs']: s['audio']=''   # MP3 добавим отдельно
S['tiktok']=S.get('tiktok')
# allow relative image paths in the page
main=main.replace("return /^https:\\/\\//i.test(u)||u.startsWith('/_blob/')","return /^https:\\/\\//i.test(u)||u.startsWith('/_blob/')||u.startsWith('/img/')")
assert "u.startsWith('/img/')" in main
tr=dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя','a b v g d e e zh z i y k l m n o p r s t u f h ts ch sh sch  y  e yu ya'.split(' ')))
def slug(t):
    t=t.lower(); out=''.join(tr.get(c,c) for c in t); return re.sub(r'[^a-z0-9]+','-',out).strip('-')
E=html.escape
desc=S['seo']['description']
ld={"@context":"https://schema.org","@type":"MusicGroup","name":"NE SVYATOY","url":DOMAIN,"image":DOMAIN+"/og.jpg","description":desc,
    "sameAs":[x['url'] for x in S['listen']+S['social'] if x.get('url')],"founder":{"@type":"Person","name":"Александр Шегай"}}
head=lambda title,d,url: f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(d)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="NE SVYATOY"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(d)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b0c"><link rel="icon" href="/img/avatar.jpg"><link rel="apple-touch-icon" href="/img/avatar.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=Manrope:wght@400;600;800&display=swap" rel="stylesheet">'''
st=json.dumps(S,ensure_ascii=False).replace('<','\\u003c')
noscript='<noscript><h1>NE SVYATOY — '+E(S['tagline'])+'</h1><p>'+E(S['about'])+'</p><ul>'+''.join(f'<li><a href="/pesni/{slug(s["title"])}/">{E(s["title"])}</a></li>' for s in S['songs'])+'</ul></noscript>'
idx=head('NE SVYATOY — песни о жизни, клипы и тексты песен',desc,DOMAIN+'/')+VERIFY+f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script><style id="css">{css}</style></head><body><div id="app"></div>{noscript}<script type="application/json" id="state">{st}</script><script id="main">{main}</script></body></html>'
open(os.path.join(P,'index.html'),'w',encoding='utf-8').write(idx)
# song pages
views={v['id']:v for v in S['videos']}
art={x['key']:x['url'] for x in S['listen'] if x.get('url')}
pcss='''body{margin:0;background:#0b0b0c;color:#f3f3f3;font:17px/1.65 Manrope,system-ui,sans-serif}a{color:#ffb81c}.w{max-width:760px;margin:0 auto;padding:28px max(5vw,16px) 60px}
h1{font:700 clamp(34px,6vw,56px)/1.05 Oswald,sans-serif;text-transform:uppercase;margin:18px 0 8px}.top{display:flex;justify-content:space-between;align-items:center;gap:12px}.top a{text-decoration:none;font:700 20px Oswald,sans-serif;color:#f3f3f3}
.cov{width:100%;border-radius:14px;margin:16px 0}.btns{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0}.btns a{padding:10px 18px;border-radius:999px;border:1.5px solid #f3f3f3;color:#f3f3f3;text-decoration:none;font-weight:800;font-size:15px}.btns a.o{background:linear-gradient(135deg,#ffb81c,#ff6b1a);border-color:transparent;color:#140800}
pre{white-space:pre-wrap;font:inherit;background:#151518;border:1px solid #26262a;border-radius:16px;padding:22px}.sub{color:#a5a5ab}'''
urls=[DOMAIN+'/']
for s in S['songs']:
    sl=slug(s['title']); d=os.path.join(P,'pesni',sl); os.makedirs(d,exist_ok=True)
    v=views.get(s.get('video'),{}); yt=f'https://www.youtube.com/watch?v={s["video"]}' if s.get('video') else ''
    ly=s.get('lyrics','').strip()
    dsc=(f'Текст песни «{s["title"]}» NE SVYATOY. ' if ly else f'NE SVYATOY — «{s["title"]}». ')+'Слушать на YouTube, Spotify, Apple Music и YouTube Music.'
    links=''.join(f'<a href="{E(u)}" target="_blank" rel="noopener">{n}</a>' for n,u in [('Spotify',art.get('spotify')),('YouTube Music',art.get('ytm')),('Apple Music',art.get('apple'))] if u)
    body=f'''<div class="w"><div class="top"><a href="/">NE SVYATOY</a><a href="/#songs" style="font:600 15px Manrope">Все песни →</a></div>
<h1>{E(s["title"])}</h1><p class="sub">NE SVYATOY · слова и музыка: Александр Шегай{(' · '+format(v.get("views",0),",").replace(","," ")+' просмотров на YouTube') if v.get('views') else ''}</p>
{f'<a href="{yt}" target="_blank" rel="noopener"><img class="cov" src="{E(v["img"])}" alt="NE SVYATOY — {E(s["title"])}"></a>' if v.get('img') else ''}
<div class="btns">{f'<a class="o" href="{yt}" target="_blank" rel="noopener">▶ Смотреть клип</a>' if yt else ''}{links}</div>
{f'<h2>Текст песни</h2><pre>{E(ly)}</pre>' if ly else '<p class="sub">Текст песни скоро появится.</p>'}
<p style="margin-top:28px"><a href="/#club">Все песни в MP3 — в закрытом клубе NE SVYATOY →</a></p></div>'''
    title=(f'{s["title"]} — текст песни, NE SVYATOY' if ly else f'NE SVYATOY — {s["title"]}: слушать, клип')
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(head(title,dsc,f'{DOMAIN}/pesni/{sl}/')+f'<style>{pcss}</style></head><body>{body}</body></html>')
    urls.append(f'{DOMAIN}/pesni/{sl}/')
open(os.path.join(P,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n')
open(os.path.join(P,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
open(os.path.join(P,'CNAME'),'w').write('nesvyatoy.com\n')
open(os.path.join(P,'.nojekyll'),'w').write('')
print('pages',len(urls),'imgs',len(os.listdir(os.path.join(P,'img'))))
