#!/usr/bin/env python3
"""Автообновление nesvyatoy.com.

Что делает:
  1. Берёт список видео канала NE SVYATOY:
     - если задан ключ YT_API_KEY — через YouTube Data API (все видео, просмотры, подписчики);
     - иначе — через открытую RSS-ленту канала (15 последних видео с просмотрами).
     Можно передать готовый список: --feed файл.json
  2. Добавляет новые клипы на сайт (с обложкой), обновляет просмотры у старых.
  3. Создаёт страницы /pesni/<slug>/ для новых песен из списка песен.
  4. Вставляет счётчик Яндекс Метрики, если в analytics.json указан номер.
Запуск: python3 tools/update.py
"""
import json, os, re, sys, html, urllib.request, urllib.parse, xml.etree.ElementTree as ET, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANNEL = 'UCtOCznmeJ3lCzCF1PEtz8IQ'
DOMAIN = 'https://nesvyatoy.com'
UA = {'User-Agent': 'Mozilla/5.0 (site-updater)'}

def get(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode('utf-8')

def iso_len(d):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d or '')
    if not m: return ''
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    h += dd * 24
    return f'{h}:{mi:02d}:{s:02d}' if h else f'{mi}:{s:02d}'

def secs(d):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d or '')
    if not m: return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s

MIX_WORDS = ('сборник', 'лучшие песни', 'альбом', 'mix', 'плейлист')
def kind_of(title, sec):
    t = title.lower()
    return 'mix' if sec >= 15 * 60 or any(w in t for w in MIX_WORDS) else 'clip'

# ---------- источники ----------
def from_api(key):
    q = lambda path, **p: json.loads(get(f'https://www.googleapis.com/youtube/v3/{path}?' + urllib.parse.urlencode({**p, 'key': key})))
    ch = q('channels', part='statistics,contentDetails', id=CHANNEL)['items'][0]
    uploads = ch['contentDetails']['relatedPlaylists']['uploads']
    ids, tok = [], None
    while True:
        p = dict(part='contentDetails', playlistId=uploads, maxResults=50)
        if tok: p['pageToken'] = tok
        r = q('playlistItems', **p)
        ids += [i['contentDetails']['videoId'] for i in r['items']]
        tok = r.get('nextPageToken')
        if not tok: break
    vids = []
    for i in range(0, len(ids), 50):
        r = q('videos', part='snippet,statistics,contentDetails,status', id=','.join(ids[i:i + 50]))
        for v in r['items']:
            if v['status'].get('privacyStatus') != 'public': continue
            if v['snippet'].get('liveBroadcastContent') == 'upcoming': continue
            sec = secs(v['contentDetails']['duration'])
            vids.append({'id': v['id'], 'title': v['snippet']['title'], 'date': v['snippet']['publishedAt'][:10],
                         'views': int(v['statistics'].get('viewCount', 0)), 'duration': v['contentDetails']['duration'],
                         'short': sec <= 180 and '#shorts' in (v['snippet']['title'] + v['snippet'].get('description', '')).lower() or sec <= 60})
    st = ch['statistics']
    return vids, {'subs': int(st.get('subscriberCount', 0)), 'views': int(st.get('viewCount', 0))}

def from_rss():
    import time
    urls = [f'https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}',
            f'https://www.youtube.com/feeds/videos.xml?playlist_id=UU{CHANNEL[2:]}']
    x, err = None, None
    for attempt in range(4):
        for u in urls:
            try:
                x = get(u); break
            except Exception as e:
                err = e
        if x: break
        time.sleep(15 * (attempt + 1))
    if not x:
        raise RuntimeError(f'YouTube RSS недоступна: {err}')
    ns = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'media': 'http://search.yahoo.com/mrss/'}
    vids = []
    for e in ET.fromstring(x).findall('a:entry', ns):
        link = e.find('a:link', ns).get('href')
        st = e.find('media:group/media:community/media:statistics', ns)
        vids.append({'id': e.find('yt:videoId', ns).text, 'title': e.find('a:title', ns).text,
                     'date': e.find('a:published', ns).text[:10], 'views': int(st.get('views', 0)) if st is not None else 0,
                     'duration': '', 'short': '/shorts/' in link})
    return vids, None

# ---------- сайт ----------
def load_state(page):
    m = re.search(r'(<script type="application/json" id="state">)(.*?)(</script>)', page, re.S)
    return m, json.loads(m.group(2))

tr = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 'a b v g d e e zh z i y k l m n o p r s t u f h ts ch sh sch  y  e yu ya'.split(' ')))
def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', ''.join(tr.get(c, c) for c in t.lower())).strip('-')

def fmt_num(n):
    if n >= 1_000_000: return f'{n/1_000_000:.1f}'.replace('.', ',').replace(',0', '') + ' млн'
    if n >= 1000: return f'{n/1000:.1f}'.replace('.', ',').replace(',0', '') + ' тыс.'
    return str(n)

def save_thumb(vid):
    path = os.path.join(ROOT, 'img', vid + '.jpg')
    if os.path.exists(path): return '/img/' + vid + '.jpg'
    for q in ('maxresdefault', 'sddefault', 'hqdefault'):
        try:
            data = get(f'https://i.ytimg.com/vi/{vid}/{q}.jpg', binary=True)
            if len(data) > 5000:
                open(path, 'wb').write(data); return '/img/' + vid + '.jpg'
        except Exception:
            pass
    return ''

def song_page(S, s):
    E = html.escape
    sl = slug(s['title']); d = os.path.join(ROOT, 'pesni', sl)
    tpl_path = os.path.join(ROOT, 'pesni', 'kuda-uhodyat-goda', 'index.html')
    tpl = open(tpl_path, encoding='utf-8').read()
    head = tpl.split('<title>')[0]
    css = re.search(r'<style>.*?</style>', tpl, re.S).group(0)
    v = next((x for x in S['videos'] if x['id'] == s.get('video')), {})
    yt = f'https://www.youtube.com/watch?v={s["video"]}' if s.get('video') else ''
    ly = (s.get('lyrics') or '').strip()
    art = {x['key']: x['url'] for x in S['listen'] if x.get('url')}
    title = f'{s["title"]} — текст песни, NE SVYATOY' if ly else f'NE SVYATOY — {s["title"]}: слушать, клип'
    dsc = (f'Текст песни «{s["title"]}» NE SVYATOY. ' if ly else f'NE SVYATOY — «{s["title"]}». ') + 'Слушать на YouTube, Spotify, Apple Music и YouTube Music.'
    url = f'{DOMAIN}/pesni/{sl}/'
    meta = (f'<title>{E(title)}</title><meta name="description" content="{E(dsc)}"><link rel="canonical" href="{url}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="NE SVYATOY"><meta property="og:title" content="{E(title)}">'
            f'<meta property="og:description" content="{E(dsc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/og.jpg">'
            f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
            '<meta name="theme-color" content="#0b0b0c"><link rel="icon" href="/img/avatar.jpg"><link rel="apple-touch-icon" href="/img/avatar.jpg">'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=Manrope:wght@400;600;800&display=swap" rel="stylesheet">')
    links = ''.join(f'<a href="{E(u)}" target="_blank" rel="noopener">{n}</a>' for n, u in [('Spotify', art.get('spotify')), ('YouTube Music', art.get('ytm')), ('Apple Music', art.get('apple'))] if u)
    views = (' · ' + format(v.get('views', 0), ',').replace(',', ' ') + ' просмотров на YouTube') if v.get('views') else ''
    body = (f'<div class="w"><div class="top"><a href="/">NE SVYATOY</a><a href="/#songs" style="font:600 15px Manrope">Все песни →</a></div>'
            f'<h1>{E(s["title"])}</h1><p class="sub">NE SVYATOY · слова и музыка: Александр Шегай{views}</p>'
            + (f'<a href="{yt}" target="_blank" rel="noopener"><img class="cov" src="{E(v["img"])}" alt="NE SVYATOY — {E(s["title"])}"></a>' if v.get('img') else '')
            + f'<div class="btns">' + (f'<a class="o" href="{yt}" target="_blank" rel="noopener">▶ Смотреть клип</a>' if yt else '') + links + '</div>'
            + (f'<h2>Текст песни</h2><pre>{E(ly)}</pre>' if ly else '<p class="sub">Текст песни скоро появится.</p>')
            + '<p style="margin-top:28px"><a href="/#club">Все песни в MP3 — в закрытом клубе NE SVYATOY →</a></p></div>')
    os.makedirs(d, exist_ok=True)
    out = head + meta + css + '</head><body>' + body + '</body></html>'
    p = os.path.join(d, 'index.html')
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    if old != out:
        open(p, 'w', encoding='utf-8').write(out); return url, True
    return url, False

ANALYTICS_START, ANALYTICS_END = '<!--analytics-->', '<!--/analytics-->'
def analytics_snippet(mid):
    if not mid: return ''
    return (ANALYTICS_START + f'''<script>(function(m,e,t,r,i,k,a){{m[i]=m[i]||function(){{(m[i].a=m[i].a||[]).push(arguments)}};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){{if(document.scripts[j].src===r)return}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)}})(window,document,"script","https://mc.yandex.ru/metrika/tag.js","ym");
ym({mid},"init",{{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true,trackHash:true}});
(function(){{var G=function(g,p){{try{{ym({mid},"reachGoal",g,p)}}catch(e){{}}}};
document.addEventListener("click",function(e){{var a=e.target.closest&&e.target.closest("a");if(!a)return;var h=a.href||"",t=(a.getAttribute("aria-label")||a.title||a.textContent||"").trim().slice(0,80),m;
if(m=h.match(/(?:youtube\\.com\\/watch\\?v=|youtu\\.be\\/)([\\w-]{{11}})/))G("video_click",{{video:m[1],title:t}});
else if(/tiktok\\.com/.test(h))G("tiktok_click",{{url:h}});
else if(/tribute|t\\.me\\/tribute/i.test(h))G("club_click",{{url:h}});
else if(/t\\.me\\//.test(h))G("telegram_click",{{url:h}});
else if(/spotify|music\\.youtube|music\\.apple|amazon\\.com\\/music|yandex|vk\\.com/.test(h))G("listen_click",{{url:h}});
else if(/donationalerts/.test(h))G("donate_click",{{url:h}});}},true);
document.addEventListener("play",function(e){{if(e.target.tagName==="AUDIO")G("audio_play",{{src:(e.target.currentSrc||"").split("/").pop()}})}},true);}})();</script><noscript><div><img src="https://mc.yandex.ru/watch/{mid}" style="position:absolute;left:-9999px" alt=""></div></noscript>''' + ANALYTICS_END)

def put_analytics(page, mid):
    page = re.sub(re.escape(ANALYTICS_START) + '.*?' + re.escape(ANALYTICS_END), '', page, flags=re.S)
    snip = analytics_snippet(mid)
    return page.replace('</head>', snip + '</head>', 1) if snip else page

def main():
    args = sys.argv[1:]
    feed = args[args.index('--feed') + 1] if '--feed' in args else None
    key = os.environ.get('YT_API_KEY', '').strip()
    chan = None
    if feed:
        vids = json.load(open(feed, encoding='utf-8')); src = 'file'
    elif key:
        vids, chan = from_api(key); src = 'api'
    else:
        try:
            vids, _ = from_rss(); src = 'rss'
        except Exception as e:
            print('Пропуск: не удалось получить ленту YouTube, попробую в следующий раз.', e); return
    cfg_p = os.path.join(ROOT, 'analytics.json')
    cfg = json.load(open(cfg_p)) if os.path.exists(cfg_p) else {}
    idx_p = os.path.join(ROOT, 'index.html')
    page = open(idx_p, encoding='utf-8').read()
    m, S = load_state(page)
    have = {v['id']: v for v in S['videos']}
    added, upd = [], 0
    for v in sorted(vids, key=lambda x: x['date']):
        if v.get('short'): continue
        if v['id'] in have:
            o = have[v['id']]
            if v.get('views') and v['views'] > o.get('views', 0): o['views'] = v['views']; upd += 1
            if v.get('duration') and not o.get('len'): o['len'] = iso_len(v['duration'])
            continue
        if src == 'rss' and v['date'] < min(x['date'] for x in S['videos']): continue
        img = save_thumb(v['id'])
        nv = {'id': v['id'], 'title': v['title'], 'views': v.get('views', 0), 'date': v['date'], 'len': iso_len(v.get('duration')),
              'kind': kind_of(v['title'], secs(v.get('duration'))), 'pin': False, 'hide': False, 'img': img}
        S['videos'].insert(0, nv); have[v['id']] = nv; added.append(v['title'])
    S['videos'].sort(key=lambda x: x['date'], reverse=True)
    if chan:
        for st in S['stats']:
            if 'подписчик' in st['label']: st['value'] = fmt_num(chan['subs'])
            if 'просмотров канала' in st['label']: st['value'] = fmt_num(chan['views'])
    for st in S['stats']:
        if st['label'] == 'песен': st['value'] = str(len(S['songs']))
        if 'Куда уходят года' in st['label']:
            k = have.get('OftrhVt9E6k')
            if k: st['value'] = fmt_num(k['views'])
    js = json.dumps(S, ensure_ascii=False).replace('<', '\\u003c')
    page = page[:m.start(2)] + js + page[m.end(2):]
    page = put_analytics(page, str(cfg.get('yandex_metrika', '')).strip())
    open(idx_p, 'w', encoding='utf-8').write(page)
    # страницы песен + карта сайта
    urls, newp = [DOMAIN + '/'], 0
    for s in S['songs']:
        u, ch = song_page(S, s); urls.append(u); newp += ch
    for p in [os.path.join(ROOT, 'pesni', d, 'index.html') for d in os.listdir(os.path.join(ROOT, 'pesni'))]:
        t = open(p, encoding='utf-8').read(); t2 = put_analytics(t, str(cfg.get('yandex_metrika', '')).strip())
        if t2 != t: open(p, 'w', encoding='utf-8').write(t2)
    today = datetime.date.today().isoformat()
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    print(f'источник: {src}; новых видео: {len(added)}; обновлено просмотров: {upd}; страниц песен изменено: {newp}')
    for t in added: print('  + ', t)

if __name__ == '__main__':
    main()
