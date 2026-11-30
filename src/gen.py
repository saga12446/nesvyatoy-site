import json, sys, os
B = os.path.dirname(os.path.abspath(__file__))
assets = {}
ap = os.path.join(B, 'assets.json')
if os.path.exists(ap):
    assets = json.load(open(ap, encoding='utf-8'))

videos = []
for line in open(os.path.join(B, 'videos.tsv'), encoding='utf-8'):
    vid, views, date, ln, kind, title = line.rstrip('\n').split('\t', 5)
    videos.append({"id": vid, "title": title.strip(), "views": int(views), "date": date, "len": ln,
                   "kind": kind, "pin": False, "hide": False, "img": assets.get(vid + '.jpg', '')})

songs_src = [
 ("Куда уходят года", "OftrhVt9E6k"), ("Танцуй пока молодая", "gYCG_wfv9sw"),
 ("Мама, я дома", "ZetWabop1e0"), ("Не деньги остаются", "UrZj9gnW78k"),
 ("Я сам себе судья", "UqhS2GfUNRo"), ("Батя был прав", "WVyIzRtAcUs"),
 ("Зелёные и карие", "z-UqO_yrLp0"), ("Девочка в белом", "DOZWa5paYZA"),
 ("Жизнь проходит мимо", "J6wTLg3nl8I"), ("Не суди меня", "02AZ2goreUE"),
 ("Мне тебя мало", "CTLB4e1wB6w"), ("Я думал — ещё есть время", "QV6W2mvclIU"),
 ("Христос Воскрес", "et7JwWA1Q3k"), ("Брат, держись", "V1d__WksM9w"),
 ("Позвони родителям", "ZnZqrTBUoh0"), ("Мы думали — ещё успеем", "MRYwYxSzGGM"),
 ("Ты сводишь с ума", "_z063tLIbqs"), ("Куда уходят года 2 — не успел сказать", "Se6A7u68RlA"),
 ("Осень уходит", "P7zYQ-AaLiU"), ("Моя царица", "8VAvCYT52wk"),
 ("Я пью не от радости", "yaKNCIXHAQE"), ("Ты же обещал", "fGEETVQJtTc"),
 ("Чёрный ворон", "FfFyXwJt7mQ"), ("Всё или ничего", "wkzi8zDrJgE"),
 ("Уставшая красивая", "L4Zz_zNkRu8"), ("Я сам себя сделал", "St5Ej-vBbh4"),
 ("Жизнь — игра", "c5TiGtncZ2Q"), ("Ты была моим домом", "hNX4uepkruw"),
 ("Не каждый плачет вслух", "XFvOcoDX77s"), ("Двор учил молчать", "eC_Od5tJa_g"),
 ("Я пью, потому что больно", "9YlkZKNEUmA"), ("Ветер гонит тучи", "5T6o3NKvQOE"),
 ("Я тебя не забыл", "CO80j_Uxae4"), ("Один звонок", "uxYE6DrmaMo"),
 ("Я не стал тем, кем мечтал", "7-sbrCnaa8c"), ("Закат", "zDINQ-j9CU8"),
 ("Дом там, где тебя ждут", "nlDb0DZvI90"), ("Не по словам", "pZS4CE1pMak"),
 ("Мама ждёт", "x05Z8P9bPoI"), ("Цените жизнь", "bHDCK3D_WUs"),
 ("Мам, прости", "4I6ddlBJuds"), ("Папина дочка", "BIN3kMLz10Q"),
 ("Мы не просто так", "zfn2_DxTt1o"), ("Седая ночь", "lW4whyjYfX0"),
 ("Шах и мат", "MmnwLAtXmEw"), ("Мы любим тех, кто нас не любит", "qa87cGanFb8"),
 ("С 8 Марта, любимые", "8wpiciKyxyw"), ("Я выбираю своих", "GvBjdDGP_GY"),
 ("Самая красивая", "8-F-7nPtJiw"), ("Делай добро", "ZmAcjyv9Ytk"),
 ("Мы стали чужими", "w5qgG3nluKg"), ("Бумеранг не спит", "wFfx86cH44k"),
 ("Мы уже встречались", "8E01GMaaTP4"),
]
def lyr(v):
    p = os.path.join(B, 'lyrics', v + '.txt')
    return open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''
songs = [{"title": t, "video": v, "links": {"spotify": "", "ytm": "", "apple": "", "yandex": "", "vk": ""}, "audio": "", "lyrics": lyr(v)} for t, v in songs_src]

state = {
 "name": "NE SVYATOY",
 "tagline": "Не святой. Просто живой.",
 "sub": "Пою о том, что каждый носит в себе и не всегда говорит вслух: о времени, маме, отце, любви и о тех, кому не успели сказать главное.",
 "photo": assets.get('photo.jpg', ''),
 "about": "NE SVYATOY — авторский музыкальный проект Александра Шегая: слова и музыка. Песни о времени, маме, отце, любви и о том, что каждый носит внутри и не всегда говорит вслух.",
 "banner": assets.get('banner.jpg', ''), "avatar": assets.get('avatar.jpg', ''),
 "stats": [{"value": "56,3 тыс.", "label": "подписчиков на YouTube"}, {"value": "26,7 млн", "label": "просмотров канала"},
           {"value": "5,8 млн", "label": "у «Куда уходят года»"}, {"value": str(len(songs)), "label": "песен"}],
 "newDays": 30,
 "listen": [
  {"key": "spotify", "name": "Spotify", "url": "https://open.spotify.com/artist/35uL9a17iHidEdpYCWJOpT"},
  {"key": "ytm", "name": "YouTube Music", "url": "https://music.youtube.com/channel/UCVxdsuKUrWs92eyPaNNDJOQ"},
  {"key": "apple", "name": "Apple Music", "url": "https://music.apple.com/us/artist/ne-svyatoy/1875406648"},
  {"key": "amazon", "name": "Amazon Music", "url": "https://amazon.com/music/player/artists/B0GM3N8L3S/ne-svyatoy"},
  {"key": "yandex", "name": "Яндекс Музыка", "url": ""},
  {"key": "vk", "name": "VK Музыка", "url": ""},
  {"key": "youtube", "name": "YouTube", "url": "https://www.youtube.com/@ne_svyatoy08"}],
 "social": [
  {"name": "Telegram — сообщество", "url": "https://t.me/NESVYATOY_music"},
  {"name": "Telegram — сотрудничество", "url": "https://t.me/NESVYATOY_CONTACT"},
  {"name": "TikTok", "url": "https://www.tiktok.com/@nesvyatoy.official"},
  {"name": "Instagram", "url": ""},
  {"name": "YouTube NE SVYATOY", "url": "https://www.youtube.com/@ne_svyatoy08"},
  {"name": "Shorts", "url": "https://www.youtube.com/@ne_svyatoy08/shorts"},
  {"name": "Личный YouTube", "url": "https://www.youtube.com/channel/UCOEVFagbbaEc9v4HjkXC6xg"}],
 "donate": "https://www.donationalerts.com/r/nesvyatoy",
 "contact": "https://t.me/NESVYATOY_CONTACT",
 "videos": videos, "songs": songs, "soon": [],
 "club": {
  "title": "Закрытый клуб NE SVYATOY",
  "lead": "Все мои песни в одном месте. Твоя подписка — прямая поддержка: на неё я пишу новые песни и делаю клипы.",
  "perks": ["🎵 Все треки в MP3 — в машину и на телефон, без рекламы", "🎬 Клипы — скачивай и смотри когда хочешь",
            "🚀 Новые песни раньше YouTube и площадок", "📝 Тексты всех песен", "🔥 Демо и песни, которых нет нигде",
            "🗳 Ты решаешь, о чём будет следующая песня", "💬 Чат со мной и слушателями"],
  "prices": [{"period": "1 месяц", "price": "5 €", "note": ""},
             {"period": "3 месяца", "price": "13 €", "note": ""},
             {"period": "1 год", "price": "45 €", "note": "31,50 € в первый год"}],
  "url": "", "button": "Вступить в клуб",
  "fine": "Оплата через Tribute в Telegram. Отменить можно в любой момент."
 },
 "seo": {"description": "NE SVYATOY — авторские песни Александра Шегая о жизни, времени, маме и любви. Клипы, тексты песен, где слушать, песня на заказ.",
         "keywords": "NE SVYATOY, Не святой, Александр Шегай, Куда уходят года, Танцуй пока молодая, Мама я дома, песни о жизни, тексты песен"},
 "order": {
  "title": "Хочешь свою песню?",
  "lead": "Напишу песню о твоей истории: маме на юбилей, любимой на свадьбу, брату, отцу, другу. Или о том, что давно болит и просится наружу.",
  "cases": ["Маме или папе на юбилей", "На свадьбу или годовщину", "Брату, другу, сыну", "Песня о твоей истории"],
  "steps": [
   {"t": "Расскажи историю", "d": "Кому песня, какой повод, что важно сказать. Можно голосовым."},
   {"t": "Обсудим", "d": "Настроение, сроки и формат: трек, трек с клипом или лирик-видео."},
   {"t": "Пишу текст и музыку", "d": "Показываю черновик, правим вместе, пока не зацепит."},
   {"t": "Получаешь песню", "d": "Готовый трек, при желании клип для подарка или соцсетей."}],
  "button": "Обсудить песню",
  "topicTitle": "Предложи тему для песни",
  "topicText": "Есть история, которая просится в песню? Напиши. Самые сильные истории становятся новыми песнями NE SVYATOY.",
  "topicButton": "Предложить тему"
 },
 "learn": {
  "title": "Хочешь выпускать свои песни?",
  "lead": ["Не нужно быть профессиональным музыкантом или иметь идеальный голос. Главное — желание и стремление.",
           "Время не стоит на месте: сегодня свою песню можно сделать где угодно и когда угодно. Нужно только двигаться вперёд и учиться новому.",
           "Если ты давно мечтал выпускать свои песни на музыкальных площадках, делать клипы и научиться их монтировать — напиши мне. Обсудим детали и начнём работать."],
  "points": ["Выпускать свои песни на музыкальные площадки", "Создавать клипы к своим песням", "Монтировать видео", "Находить своих слушателей"],
  "formats": [
   {"t": "Курс «С нуля до релиза»", "d": "Пройдём весь путь вместе: от идеи песни до релиза на площадках и клипа на YouTube.", "tag": "Набираю первую группу"},
   {"t": "Наставничество", "d": "Лично веду тебя от начала и до конца. Индивидуальный план и поддержка на каждом шаге.", "tag": ""}],
  "cta": "Записаться",
  "ctaText": "Напиши мне: расскажи, где ты сейчас и о чём мечтаешь. Обсудим детали и подберём формат."
 }
}
ex=json.load(open(os.path.join(B,'extra.json'),encoding='utf-8'))
state['reviews']=ex['reviews']; state['reviewStats']=ex['reviewStats']; state['tiktok']=ex['tiktok']; state['club']['url']=ex['clubUrl']
js = json.dumps(state, ensure_ascii=False).replace('<', '\\u003c')
tpl = open(os.path.join(B, 'template.html'), encoding='utf-8').read()
open(os.path.join(B, '..', 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*__STATE__*/{}', js))
print('ok', len(videos), 'videos', len(songs), 'songs', 'assets', len(assets))
