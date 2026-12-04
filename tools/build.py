"""Gradi statični sajt Horizon u dist/. Pokretanje: python3 tools/build.py"""
import json, os, shutil, html, hashlib
from content import SITE, EMAIL, PHONE, PHONE_HREF, HERO_PTS, UI, HOUSES, ORDER, PRIVACY, rn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")
IMG = json.load(open(os.path.join(SRC, "assets/img/images.json"), encoding="utf-8"))
PLANS = {n: json.load(open(os.path.join(SRC, f"assets/plans/{n}.json"), encoding="utf-8")) for n in ("terra", "luna-ground", "luna-upper")}
LANGS = ("en", "sr")

def esc(s):
    return html.escape(s, quote=True)

def t(lang, key, **kw):
    s = UI[lang][key]
    return s.format(**kw) if kw else s

def pre(lang):
    return "/sr" if lang == "sr" else ""

def url(lang, path):
    """path bez jezika, npr. '/terra/' -> '/sr/terra/'"""
    return pre(lang) + path

# ------------------------------------------------------------------ slike
def srcset(key, fmt):
    m = IMG[key]
    return ", ".join(f"/assets/img/{key}-{w}.{fmt}?v={VER} {w}w" for w in m["widths"])

def pic(key, alt, sizes="100vw", cls="", lazy=True, priority=False, attrs="", sources=()):
    """<picture> sa AVIF i WebP; sources: dodatni (media, key) za drugačiji kadar na telefonu"""
    m = IMG[key]
    mid = [w for w in m["widths"] if w <= 1600][-1]
    extra = "".join(
        f'<source media="{media}" type="image/avif" srcset="{srcset(k, "avif")}" sizes="100vw"><source media="{media}" type="image/webp" srcset="{srcset(k, "webp")}" sizes="100vw">'
        for media, k in sources)
    load = 'loading="lazy" decoding="async"' if lazy else ('fetchpriority="high" decoding="async"' if priority else 'decoding="async"')
    return (f'<picture class="{cls}" {attrs}>{extra}<source type="image/avif" srcset="{srcset(key, "avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{srcset(key, "webp")}" sizes="{sizes}">'
            f'<img src="/assets/img/{key}-{mid}.webp?v={VER}" width="{m["w"]}" height="{m["h"]}" alt="{esc(alt)}" {load}></picture>')

# ------------------------------------------------------------------ ikone
ICON = {
    "chev_l": '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" focusable="false"><path d="M11 3L5 9l6 6"/></svg>',
    "chev_r": '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" focusable="false"><path d="M7 3l6 6-6 6"/></svg>',
    "close": '<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" focusable="false"><path d="M4 4l12 12M16 4L4 16"/></svg>',
    "check": '<svg class="check" width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true" focusable="false"><path d="M2.5 7.5l3 3 6-7"/></svg>',
    "menu": '<svg width="22" height="22" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" focusable="false"><path d="M3 8h16M3 14h16"/></svg>',
    "arrow": '<svg width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true" focusable="false"><path d="M8 24h32M28 12l12 12-12 12"/></svg>',
    "err": '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" focusable="false"><circle cx="9" cy="9" r="7.5"/><path d="M9 5v5M9 12.5v.5"/></svg>',
    "spin": '<svg class="spin" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" focusable="false"><path d="M9 2a7 7 0 1 1-7 7"/></svg>',
}

# ------------------------------------------------------------------ okvir stranice
EXT_PRELOAD = '<link rel="preload" href="/assets/fonts/manrope-latin-ext-400-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/assets/fonts/instrument-serif-latin-ext-400-normal.woff2" as="font" type="font/woff2" crossorigin>'
def head(lang, path, title, desc, og="hero", noindex=False):
    alt_en = SITE + url("en", path)
    alt_sr = SITE + url("sr", path)
    canon = alt_sr if lang == "sr" else alt_en
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    alts = "" if noindex else (f'<link rel="canonical" href="{canon}"><link rel="alternate" hreflang="en" href="{alt_en}">'
                               f'<link rel="alternate" hreflang="sr" href="{alt_sr}"><link rel="alternate" hreflang="x-default" href="{alt_en}">')
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}{alts}
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/assets/img/{og}-og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{canon}"><meta property="og:locale" content="{"sr_RS" if lang == "sr" else "en_GB"}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#141A22">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/instrument-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/manrope-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>{EXT_PRELOAD if lang == "sr" else ""}
<link rel="stylesheet" href="/assets/css/site.css?v={VER}">
<script>document.documentElement.classList.add("js")</script>
<script src="/assets/js/main.js?v={VER}" defer></script>
</head>'''

def lang_switch(lang, path):
    def a(code, label):
        cur = ' aria-current="true"' if code == lang else ""
        return f'<a class="lang__a" href="{url(code, path)}" hreflang="{code}" lang="{code}"{cur}>{code.upper()}<span class="vh"> {label}</span></a>'
    return f'<span class="lang">{a("en", "English")}{a("sr", "Srpski")}</span>'

CUR_PAGE = ' aria-current="page"'
MAILTO = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
def header(lang, path, active=None, overlay=True):
    nav = "".join(
        f'<a class="nav__a" href="{url(lang, "/" + h + "/")}"{CUR_PAGE if active == h else ""}>{HOUSES[h]["name"]}</a>' for h in ORDER)
    return f'''<a class="skip" href="#content">{t(lang, "skip")}</a>
<header class="hdr{" hdr--overlay" if overlay else ""}">
<a class="hdr__logo" href="{url(lang, "/")}">Horizon</a>
<nav class="nav" aria-label="{t(lang, "nav_main")}">{nav}<a class="nav__a" href="{url(lang, "/book/")}" data-booking>{t(lang, "book")}</a>{lang_switch(lang, path)}</nav>
<button class="hdr__menu" type="button" aria-label="{t(lang, "open_menu")}" aria-haspopup="dialog" data-open-menu>{ICON["menu"]}</button>
</header>'''

def footer(lang, path):
    links = "".join(f'<a href="{url(lang, "/" + h + "/")}">{HOUSES[h]["name"]}</a>' for h in ORDER)
    return f'''<footer class="ftr">
<div class="ftr__in">
<div class="ftr__col"><span class="ftr__logo">Horizon</span><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:{PHONE_HREF}">{PHONE}</a></div>
<nav class="ftr__col" aria-label="{t(lang, "footer_nav")}">{links}<a href="{url(lang, "/book/")}" data-booking>{t(lang, "book")}</a><a href="{url(lang, "/privacy/")}">{t(lang, "privacy")}</a></nav>
<div class="ftr__col ftr__col--end">{lang_switch(lang, path)}<p class="note">{t(lang, "concept")}</p><p class="note">{t(lang, "site_by")}</p></div>
</div>
</footer>'''

def menu_dialog(lang, path):
    links = "".join(f'<a class="menu__a" href="{url(lang, "/" + h + "/")}">{HOUSES[h]["name"]}</a>' for h in ORDER)
    return f'''<dialog class="menu" aria-label="{t(lang, "menu")}" data-menu>
<div class="menu__top"><span class="menu__logo">Horizon</span><button type="button" class="iconbtn" aria-label="{t(lang, "close_menu")}" data-close>{ICON["close"]}</button></div>
<nav class="menu__nav" aria-label="{t(lang, "nav_main")}">{links}<a class="menu__a" href="{url(lang, "/book/")}">{t(lang, "book")}</a></nav>
<div class="menu__lang">{lang_switch(lang, path)}</div>
<p class="note menu__note">{t(lang, "concept")}</p>
</dialog>'''

I18N_KEYS = ["e_summary", "e_one", "e_many", "e_name_s", "e_phone_s", "e_email_s", "e_consent_s", "thanks", "thanks_text", "thanks_of",
             "back_to", "back_close", "f_sending", "f_submit", "room_of", "tilt", "tilt_off", "tilt_denied", "you_here"]
def i18n(lang):
    d = {k: UI[lang][k] for k in I18N_KEYS}
    d["houses"] = {h: {"name": HOUSES[h]["name"], "url": url(lang, "/" + h + "/")} for h in ORDER}
    return '<script type="application/json" id="i18n">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + '</script>'

def page(lang, path, title, desc, body, og="hero", cls="", noindex=False, booking=True):
    if path == "/404/": path = "/"
    book = booking_dialog(lang) + i18n(lang) if booking else i18n(lang)
    return (head(lang, path, title, desc, og, noindex) +
            f'\n<body class="{cls}">\n{body}\n{menu_dialog(lang, path)}\n{book}\n</body>\n</html>\n')

# ------------------------------------------------------------------ forma
def form(lang, house_default="both", where="page"):
    houses = [(h, HOUSES[h]["name"]) for h in ORDER] + [("both", t(lang, "f_both"))]
    opts = "".join(f'<option value="{v}"{" selected" if v == house_default else ""}>{esc(l)}</option>' for v, l in houses)
    uid = f"{where}-{house_default}"
    return f'''<form class="form" name="viewing" method="POST" action="{url(lang, "/book/thanks/")}" data-netlify="true" netlify-honeypot="company" novalidate data-form data-lang="{lang}" data-where="{where}">
<input type="hidden" name="form-name" value="viewing">
<input type="hidden" name="lang" value="{lang}">
<p class="hp" aria-hidden="true"><label>Company <input name="company" tabindex="-1" autocomplete="off"></label></p>
<div class="form__summary" role="alert" tabindex="-1" hidden data-summary></div>
<p class="form__req">{t(lang, "req_note")}</p>
<label class="field"><span>{t(lang, "f_house")}</span><select name="house">{opts}</select></label>
<label class="field"><span>{t(lang, "f_name")}</span><input type="text" name="name" id="{uid}-name" autocomplete="name" required placeholder="{esc(t(lang, "f_name_ph"))}" aria-describedby="{uid}-name-e"></label>
<p class="field__err" id="{uid}-name-e" hidden>{ICON["err"]}<span>{t(lang, "e_name")}</span></p>
<label class="field"><span>{t(lang, "f_phone")}</span><input type="tel" name="phone" id="{uid}-phone" inputmode="tel" autocomplete="tel" required aria-describedby="{uid}-phone-h {uid}-phone-e"><small id="{uid}-phone-h">{t(lang, "f_phone_hint")}</small></label>
<p class="field__err" id="{uid}-phone-e" hidden>{ICON["err"]}<span>{t(lang, "e_phone")}</span></p>
<label class="field"><span>{t(lang, "f_email")}</span><input type="email" name="email" id="{uid}-email" autocomplete="email" placeholder="{esc(t(lang, "f_email_ph"))}" aria-describedby="{uid}-email-e"></label>
<p class="field__err" id="{uid}-email-e" hidden>{ICON["err"]}<span>{t(lang, "e_email")}</span></p>
<label class="field field--wide"><span>{t(lang, "f_when")}</span><input type="text" name="when" placeholder="{esc(t(lang, "f_when_ph"))}"></label>
<label class="field field--wide"><span>{t(lang, "f_msg")}</span><textarea name="message" rows="3" placeholder="{esc(t(lang, "f_msg_ph"))}"></textarea></label>
<label class="check field--wide"><input type="checkbox" name="consent" id="{uid}-consent" required aria-describedby="{uid}-consent-e"><span>{t(lang, "f_consent", p=url(lang, "/privacy/"))}</span></label>
<p class="field__err field--wide" id="{uid}-consent-e" hidden>{ICON["err"]}<span>{t(lang, "e_consent")}</span></p>
<div class="form__net field--wide" role="alert" hidden data-neterr><p>{t(lang, "e_net")}</p><button type="submit" class="btn btn--ghost">{t(lang, "e_retry")}</button></div>
<div class="field--wide"><button type="submit" class="btn btn--primary form__submit" data-submit><span data-label>{t(lang, "f_submit")}</span></button></div>
</form>'''

def booking_dialog(lang):
    return f'''<dialog class="booking" aria-labelledby="bk-h" data-booking-dialog>
<div class="booking__img" aria-hidden="true">{pic("hero", "", sizes="50vw")}</div>
<div class="booking__panel">
<div class="booking__top"><span class="booking__logo">Horizon</span><button type="button" class="iconbtn" aria-label="{t(lang, "close")}" data-close>{ICON["close"]}</button></div>
<h2 id="bk-h" class="booking__h" tabindex="-1" data-dialog-focus>{t(lang, "book_private")}</h2>
<p class="lead">{t(lang, "panel_lead")}</p>
{form(lang, "both", "panel")}
</div>
</dialog>'''

# ------------------------------------------------------------------ naslovna
def tags_html(tags, lang):
    return "".join(f'<span class="tag" data-x="{x}" data-y="{y}"><span class="tag__dot" aria-hidden="true"></span>{esc(lbl[lang])}</span>' for x, y, lbl in tags)

def floor_toggle(lang, cur, cls="floor"):
    def b(code, label):
        on = cur == code
        return f'<button type="button" class="sel" aria-pressed="{"true" if on else "false"}" data-floor="{code}">{ICON["check"]}{label}</button>'
    return f'<div class="{cls}" role="group" aria-label="{t(lang, "choose_floor")}">{b("ground", t(lang, "ground"))}{b("up", t(lang, "upper"))}</div>'

LAYERS = json.load(open(os.path.join(SRC, "assets/img/lift_layers.json"), encoding="utf-8"))
POLYS = json.load(open(os.path.join(SRC, "assets/img/lift_polys.json"), encoding="utf-8"))
# kratki natpisi soba koji se pojave kad se kuća podigne (tačke u slici 1920 x 1440)
LIFT_TAGS = {
    "terra": [(985, 668, {"en": "Bedrooms", "sr": "Spavaće sobe"}), (1205, 660, {"en": "Courtyard", "sr": "Dvorište"}),
              (1090, 742, {"en": "Living room", "sr": "Dnevna soba"}), (1405, 722, {"en": "Kitchen", "sr": "Kuhinja"})],
    "ground": [(1292, 893, {"en": "Living room", "sr": "Dnevna soba"}), (1478, 962, {"en": "Kitchen and spiral stair", "sr": "Kuhinja i spiralne stepenice"}),
               (1335, 1000, {"en": "Dining", "sr": "Trpezarija"}, "l"), (1262, 1078, {"en": "Pool terrace", "sr": "Terasa uz bazen"}, "l")],
    "luna": [(1150, 812, {"en": "Three bedrooms upstairs", "sr": "Tri spavaće sobe na spratu"}), (1478, 868, {"en": "Baths and closet", "sr": "Kupatila i garderober"})],
}

def home(lang):
    # prelet kamere ka kući (video), samo za kuće koje imaju klip
    fly_attrs = "".join(f' data-v{h}="/assets/video/fly_{h}.mp4?v={VER}" data-i{h}="{srcset(HOUSES[h]["hero"], "avif")}"'
                        for h in ORDER if os.path.exists(os.path.join(SRC, f"assets/video/fly_{h}.mp4")))
    fly = f'<div class="fly" data-fly{fly_attrs} hidden aria-hidden="true"><div class="fly__box"><video muted playsinline preload="none"></video></div></div>' if fly_attrs else ""
    def pos(d):
        return f'left:{d["left"]:.3f}%;top:{d["top"]:.3f}%;width:{d["width"]:.3f}%;height:{d["height"]:.3f}%'
    layers = (f'<img class="lift lift--terra" src="/assets/img/lift_terra_open.webp?v={VER}" alt="" aria-hidden="true" style="{pos(LAYERS["terra_open"])}" decoding="async">'
              f'<img class="lift-front" src="/assets/img/lift_luna_front.webp?v={VER}" alt="" aria-hidden="true" style="{pos(LAYERS["luna_front"])}" decoding="async">'
              f'<img class="lift lift--luna" src="/assets/img/lift_luna_open.webp?v={VER}" alt="" aria-hidden="true" style="{pos(LAYERS["luna_open"])}" decoding="async">'
              f'<img class="lift lift--ground" src="/assets/img/lift_luna_ground.webp?v={VER}" alt="" aria-hidden="true" style="{pos(LAYERS["luna_ground"])}" decoding="async">')
    hits = "".join(f'<a href="{url(lang, "/" + ("luna" if h == "pool" else h) + "/")}" data-hit="{"ground" if h == "pool" else h}" tabindex="-1" aria-hidden="true"><polygon points="{" ".join(f"{x},{y}" for x, y in POLYS[h])}"/></a>' for h in ("terra", "luna", "pool"))
    hit_svg = f'<svg class="home__hits" viewBox="0 0 1920 1440" preserveAspectRatio="none" aria-hidden="true">{hits}</svg>'
    tags = "".join(f'<span class="ltag ltag--{h}{" ltag--l" if len(tg) > 3 else ""}" style="left:{tg[0] / 19.2:.3f}%;top:{tg[1] / 14.40:.3f}%" aria-hidden="true"><span class="ltag__dot"></span>{esc(tg[2][lang])}</span>' for h in ("terra", "luna", "ground") for tg in LIFT_TAGS[h])
    labels = "".join(
        f'<a class="hlabel" href="{url(lang, "/" + h + "/")}" data-house="{h}" style="left:{HERO_PTS[h][0] * 100:.2f}%;top:{HERO_PTS[h][1] * 100:.2f}%"><span class="hlabel__name">{HOUSES[h]["name"]}<span class="hlabel__meta">{HOUSES[h]["meta_short"][lang]}</span></span><span class="hlabel__stem" aria-hidden="true"></span><span class="hlabel__dot" aria-hidden="true"></span></a>'
        for h in ORDER)
    houses_list = "".join(f'<a class="hlist__a" href="{url(lang, "/" + h + "/")}"><span class="hlist__name">{HOUSES[h]["name"]}</span><span class="hlist__meta">{HOUSES[h]["meta_short"][lang]} {ICON["chev_r"]}</span></a>' for h in ORDER)
    body = f'''{header(lang, "/", None, True)}
{fly}<div class="loader" data-loader><p class="loader__logo" aria-hidden="true">Horizon</p><p class="loader__sub" aria-hidden="true">Terra · Luna</p>
<div class="loader__slow" data-slow hidden><p role="status">{t(lang, "slow")}</p><p>{t(lang, "slow2")}</p><div class="btns btns--center"><a class="btn btn--ghost" href="{url(lang, "/terra/")}">Terra</a><a class="btn btn--ghost" href="{url(lang, "/luna/")}">Luna</a></div></div>
<div class="loader__bar" role="progressbar" aria-label="{t(lang, "loading")}"><span></span></div></div>
<main id="content" tabindex="-1" class="home" data-home>
<div class="home__stage" data-home-stage>
<div class="home__frame">
{pic("hero", "Horizon Quarter at blue hour: Terra and Luna on separate plots at the edge of the ridge, the lit valley below" if lang == "en" else "Horizon Quarter u plavi sat: Terra i Luna na odvojenim placevima na ivici grebena, osvetljena dolina ispod", sizes="(max-width: 699px) 930px, 100vw", cls="home__img", lazy=False, priority=True)}
{layers}
{hit_svg}
<div class="home__tags">{tags}</div>
<div class="home__labels">{labels}</div>
</div>
<div class="home__shade" aria-hidden="true"></div>
</div>
<section class="home__text" aria-labelledby="home-h">
<h1 id="home-h">{t(lang, "home_h1")}</h1>
<p class="lead home__lead">{t(lang, "home_lead")}</p>
<p class="lead home__lead-s">{t(lang, "home_lead_short")}</p>
<div class="btns home__btns">{"".join(f'<a class="btn btn--ghost" href="{url(lang, "/" + h + "/")}">{t(lang, "explore", h=HOUSES[h]["name"])}</a>' for h in ORDER)}</div>
<p class="home__hint home__hint--pointer">{t(lang, "hint_pointer")}</p>
<p class="home__hint home__hint--touch">{t(lang, "hint_touch")}</p>
</section>
<nav class="hlist" aria-label="{t(lang, "houses")}">{houses_list}</nav>
<p class="note home__note">{t(lang, "concept")}</p>
</main>'''
    title = "Horizon — Terra and Luna, two houses above the valley" if lang == "en" else "Horizon — Terra i Luna, dve kuće iznad doline"
    desc = ("Explore Terra and Luna, the last two concrete-and-glass houses on the ridge of Horizon Quarter: walk through, see the plans and book a private viewing."
            if lang == "en" else "Pogledaj Terru i Lunu, poslednje dve kuće od betona i stakla na grebenu Horizon Quarter-a: obiđi ih, pogledaj planove i zakaži privatno razgledanje.")
    return page(lang, "/", title, desc, body, "hero", "p-home")

# ------------------------------------------------------------------ planovi
def plan_block(lang, plan_key, alt, ghost=False, idx=0):
    p = PLANS[plan_key]
    W, H = p["w"], p["h"]
    labels, small = [], []
    for l in p["labels"]:
        name = rn(l["name"], lang)
        x, y = l["x"] / W * 100, l["y"] / H * 100
        if l["small"]:
            small.append(name)
            n = len(small)
            labels.append(f'<span class="pl__num" style="left:{x:.2f}%;top:{y:.2f}%;--fq:{13 / W * 100:.3f}" aria-hidden="true">{n}</span>')
        else:
            area = f'<span class="pl__area">{l["area"]} m²</span>' if l["area"] else ""
            cls = "pl__lbl" + (" pl__lbl--ghost" if ghost else "") + (" pl__lbl--out" if l["outdoor"] else "")
            labels.append(f'<span class="{cls}" style="left:{x:.2f}%;top:{y:.2f}%;--fq:{l["fs"] / W * 100:.3f};--rw:{l["rw"] / W * 100:.2f}%"><span>{esc(name)}</span>{area}</span>')
    scale = 5 * p["scale_px_per_m"] / W * 100
    legend = f'''<div class="pl__legend"><span class="pl__scale" style="--w:{scale:.2f}%"><i></i><span>0</span><span>5 m</span></span>
<span class="lg lg--wall">{t(lang, "legend_wall")}</span><span class="lg lg--glass">{t(lang, "legend_glass")}</span><span class="lg lg--out">{t(lang, "legend_out")}</span>{f'<span class="lg lg--ghost">{t(lang, "legend_ghost")}</span>' if ghost else ""}
<span class="pl__north"><svg width="14" height="20" viewBox="0 0 14 20" aria-hidden="true"><path d="M7 0 L14 20 L7 15 L0 20 Z" fill="currentColor"/></svg>{t(lang, "north")}</span></div>'''
    small_html = ""
    if small:
        small_html = f'<ol class="pl__small" aria-label="{t(lang, "small_rooms")}">' + "".join(f"<li>{esc(s)}</li>" for s in small) + "</ol>"
    return f'''<figure class="pl" data-plan="{plan_key}">
<div class="pl__draw" style="aspect-ratio:{W}/{H}"><img src="/assets/plans/{plan_key}.svg?v={VER}" width="{int(W)}" height="{int(H)}" alt="{esc(alt)}" loading="lazy">{"".join(labels)}</div>
<figcaption>{legend}{small_html}</figcaption>
</figure>'''

def plans_section(lang, house):
    h = HOUSES[house]
    if house == "terra":
        inner = plan_block(lang, "terra", h["plan_alt"][lang])
        toggle = ""
    else:
        toggle = f'''<div class="floor" role="group" aria-label="{t(lang, "choose_floor")}"><button type="button" class="sel" aria-pressed="true" aria-controls="luna-plans" data-plan-floor="ground">{ICON["check"]}{t(lang, "ground")} · 180 m²</button><button type="button" class="sel" aria-pressed="false" aria-controls="luna-plans" data-plan-floor="up">{ICON["check"]}{t(lang, "upper")} · 180 m²</button></div>'''
        inner = (f'<div id="luna-plans"><div data-plan-pane="ground">{plan_block(lang, "luna-ground", h["plan_alt"][lang])}</div>'
                 f'<div data-plan-pane="up" hidden>{plan_block(lang, "luna-upper", h["plan_up_alt"][lang], ghost=True)}</div></div>')
    return f'''{toggle}{inner}<button type="button" class="btn btn--ghost mt20" data-open-plan>{t(lang, "plan_full")}</button>'''

def plan_dialog(lang, house):
    h = HOUSES[house]
    if house == "terra":
        panes = f'<div class="pv__pane" data-pv-pane="ground">{plan_block(lang, "terra", h["plan_alt"][lang])}</div>'
        toggle = ""
    else:
        panes = (f'<div class="pv__pane" data-pv-pane="ground">{plan_block(lang, "luna-ground", h["plan_alt"][lang])}</div>'
                 f'<div class="pv__pane" data-pv-pane="up" hidden>{plan_block(lang, "luna-upper", h["plan_up_alt"][lang], ghost=True)}</div>')
        toggle = f'''<div class="floor" role="group" aria-label="{t(lang, "choose_floor")}"><button type="button" class="sel" aria-pressed="true" data-pv-floor="ground">{ICON["check"]}{t(lang, "ground")}</button><button type="button" class="sel" aria-pressed="false" data-pv-floor="up">{ICON["check"]}{t(lang, "upper")}</button></div>'''
    zoom = f'<div class="pv__zoom"><button type="button" class="iconbtn iconbtn--box" aria-label="{t(lang, "zoom_out")}" data-zoom="-1">−</button><button type="button" class="iconbtn iconbtn--box" aria-label="{t(lang, "zoom_in")}" data-zoom="1">+</button><button type="button" class="btn btn--ghost btn--sm" data-zoom="0">{t(lang, "fit")}</button></div>'
    return f'''<dialog class="pv" aria-labelledby="pv-h" data-plan-dialog>
<div class="pv__bar"><h2 id="pv-h" class="pv__h">{t(lang, "plan_title", h=h["name"])}</h2>
{zoom.replace('class="pv__zoom"', 'class="pv__zoom pv__zoom--top"')}<button type="button" class="iconbtn pv__x" aria-label="{t(lang, "plan_close")}" data-close>{ICON["close"]}</button>{f'<div class="pv__floor">{toggle}</div>' if toggle else ""}</div>
<div class="pv__area" tabindex="0" aria-label="{t(lang, "plan_title", h=h["name"])}" data-pv-area><div class="pv__canvas" data-pv-canvas>{panes}</div></div>
<div class="pv__foot"><p class="pv__help pv__help--l">{t(lang, "plan_help")}</p><p class="pv__help pv__help--s">{t(lang, "plan_help_s")}</p>{zoom.replace('class="pv__zoom"', 'class="pv__zoom pv__zoom--bottom"')}</div>
</dialog>'''

# ------------------------------------------------------------------ galerija
def gallery_html(lang, house):
    h = HOUSES[house]; n = len(h["gallery"])
    items = []
    for i, (k, cap) in enumerate(h["gallery"]):
        c = cap[lang]
        items.append(f'<figure class="gal__item{" gal__item--wide" if (n % 3 == 1 and i == 0) else ""}"><a href="/assets/img/{k}-1600.webp" class="gal__a" data-gal="{i}" aria-label="{esc(t(lang, "open_image", i=i + 1, n=n, c=c))}">{pic(k, c, sizes="(max-width: 699px) 280px, (max-width: 1100px) 50vw, 430px")}</a><figcaption>{esc(c)}</figcaption></figure>')
    return f'''<section class="gal" id="gallery" aria-labelledby="gal-h"><div class="gal__head"><h2 id="gal-h" class="gal__h">{t(lang, "gallery")}</h2><span class="gal__count">{t(lang, "photos", n=n)}</span></div>
<div class="gal__grid">{"".join(items)}</div></section>'''

def lightbox(lang, house):
    h = HOUSES[house]
    data = json.dumps([{"src": f"/assets/img/{k}-{[w for w in IMG[k]['widths'] if w <= 2400][-1]}.webp", "srcset": srcset(k, "webp"), "cap": cap[lang]} for k, cap in h["gallery"]], ensure_ascii=False)
    return f'''<dialog class="lb" aria-label="{t(lang, "gallery")} — {h["name"]}" data-lightbox>
<div class="lb__bar"><span aria-live="polite" data-lb-count></span><button type="button" class="iconbtn" aria-label="{t(lang, "gal_close")}" data-close>{ICON["close"]}</button></div>
<figure class="lb__fig"><img alt="" data-lb-img><figcaption data-lb-cap></figcaption></figure>
<button type="button" class="lb__nav lb__nav--prev" aria-label="{t(lang, "gal_prev")}" data-lb="-1">{ICON["chev_l"]}</button>
<button type="button" class="lb__nav lb__nav--next" aria-label="{t(lang, "gal_next")}" data-lb="1">{ICON["chev_r"]}</button>
<script type="application/json" data-lb-data>{data}</script>
</dialog>'''

# ------------------------------------------------------------------ stranica kuće
def above_dialog(lang, house):
    h = HOUSES[house]
    if house == "luna":
        stage = (f'<div data-above="up" hidden>{pic(h["cutaway_up"], h["cutaway_up_alt"][lang], cls="above__img")}</div>'
                 f'<div data-above="ground">{pic(h["cutaway"], h["cutaway_alt"][lang], cls="above__img")}</div>')
        toggle = floor_toggle(lang, "ground", "floor floor--full")
        text = h["panel_ground"][lang]
    else:
        stage = f'<div data-above="ground">{pic(h["cutaway"], h["cutaway_alt"][lang], cls="above__img")}</div>'
        toggle, text = "", h["panel_text"][lang]
    return f'''<dialog class="above" aria-labelledby="ab-h" data-above-dialog>
<div class="above__top"><button type="button" class="above__back" data-close>{ICON["chev_l"]}{h["name"]}</button></div>
<div class="above__stage">{stage}</div>
<div class="above__body"><h2 id="ab-h" class="above__h">{h["name"]}</h2><p class="lead" data-above-text data-ground="{esc(text)}" data-up="{esc(h.get("panel_up", {}).get(lang, text))}">{text}</p><p class="above__meta">{h["meta"][lang]}</p>{toggle}</div>
<div class="above__btns"><a class="btn btn--primary" href="{url(lang, "/" + house + "/tour/")}">{t(lang, "enter")}</a><button type="button" class="btn btn--ghost" data-close>{t(lang, "details")}</button></div>
</dialog>'''

def house_page(lang, house):
    h = HOUSES[house]
    other = [x for x in ORDER if x != house][0]
    o = HOUSES[other]
    figs = "".join(f'<div class="fig"><p class="fig__v">{t(lang, "price") if v == "PRICE" else (v.replace(",", ".") if lang == "sr" else v)}</p><p class="fig__l">{l[lang]}</p></div>' for v, l in h["figures"])
    mats = "".join(f"<li>{m}</li>" for m in h["materials"][lang])
    paras = "".join(f'<p class="lead">{p}</p>' for p in h["paras"][lang])
    body = f'''{header(lang, f"/{house}/", house, True)}
<main id="content" tabindex="-1" class="house" data-house-page="{house}">
<section class="house__hero">
{pic(h["hero"], h["hero_alt"][lang], cls="house__img", lazy=False, priority=True, sources=(("(max-width: 699px)", h["orbit"]),))}
<div class="house__shade" aria-hidden="true"></div>
<div class="house__intro">
<h1 class="house__h1">{h["name"]}</h1>
<p class="house__meta">{h["meta"][lang]}</p>
<p class="house__tag">{h["tagline"][lang]}</p>
<div class="btns house__btns"><a class="btn btn--primary" href="{url(lang, f"/{house}/tour/")}">{t(lang, "take_tour")}</a><a class="btn btn--ghost house__book" href="#contact">{t(lang, "book_private")}</a><button type="button" class="btn btn--ghost house__above" data-open-above>{t(lang, "look_above")}</button><a class="house__more" href="#details">{t(lang, "details")}</a></div>
</div>
</section>
<section class="figs" id="details" aria-label="{t(lang, "key_figures")}">{figs}</section>
<section class="wrap split">
<div class="split__plan">{plans_section(lang, house)}</div>
<div class="split__text"><h2 class="h2">{h["h2"][lang]}</h2>{paras}</div>
</section>
<div class="wrap">{gallery_html(lang, house)}</div>
<section class="wrap facts">
<div class="facts__row"><h2 class="h2">{t(lang, "materials")}</h2><ul class="facts__list">{mats}</ul></div>
<div class="facts__row"><h2 class="h2">{t(lang, "location")}</h2><p class="lead facts__p">{h["location"][lang]}</p></div>
</section>
<section class="contact" id="contact" aria-labelledby="ct-h">
<div class="wrap contact__in"><div class="contact__intro"><h2 id="ct-h" class="h2 h2--xl">{t(lang, "book_private")}</h2><p class="lead">{t(lang, "contact_lead")}</p></div>
<div class="contact__form">{form(lang, house, "page")}</div></div>
</section>
<a class="next" href="{url(lang, f"/{other}/")}">{pic(o["cutaway"], "", sizes="100vw", cls="next__img")}<span class="next__shade" aria-hidden="true"></span><span class="next__txt"><span class="next__k">{t(lang, "next_house")}</span><span class="next__name">{o["name"]}{ICON["arrow"]}</span></span></a>
</main>
{footer(lang, f"/{house}/")}
{plan_dialog(lang, house)}
{lightbox(lang, house)}
{above_dialog(lang, house)}'''
    title = f'{h["name"]} — {h["meta"][lang]} | Horizon'
    desc = h["tagline"][lang] + " " + h["paras"][lang][0]
    return page(lang, f"/{house}/", title, desc[:158].rsplit(" ", 1)[0] + "…", body, h["hero"], "p-house")

# ------------------------------------------------------------------ obilazak
def tour_page(lang, house):
    h = HOUSES[house]; rooms = h["rooms"]; n = len(rooms)
    other = [x for x in ORDER if x != house][0]
    nav = "".join(f'<a class="tnav__a" href="#{slug}" data-room-link="{i}"><span class="tnav__bar" aria-hidden="true"></span>{rn(name, lang)}</a>' for i, (slug, name, *_rest) in enumerate(rooms))
    secs = []
    for i, (slug, name, key, text, extras) in enumerate(rooms):
        ex = "".join(f'<figure class="troom__ex">{pic(k, dict((g[0], g[1][lang]) for g in h["gallery"]).get(k, ""), sizes="(max-width: 699px) 100vw, 40vw")}<figcaption>{esc(dict((g[0], g[1][lang]) for g in h["gallery"]).get(k, ""))}</figcaption></figure>' for k in extras)
        alt = dict((g[0], g[1][lang]) for g in h["gallery"]).get(key, h["hero_alt"][lang])
        secs.append(f'''<section class="troom" id="{slug}" data-room="{i}" aria-labelledby="{slug}-h">
{pic(key, alt, sizes="100vw", cls="troom__img", lazy=i > 0, priority=i == 0)}
<div class="troom__shade" aria-hidden="true"></div>
<div class="troom__txt"><p class="troom__k">{t(lang, "room_of", i=i + 1, n=n)}</p><h2 class="troom__h" id="{slug}-h">{rn(name, lang)}</h2><p class="troom__p">{text[lang]}</p></div>
{f'<div class="troom__exs">{ex}</div>' if ex else ""}
</section>''')
    more = "".join(f'<figure>{pic(k, dict((g[0], g[1][lang]) for g in h["gallery"])[k], sizes="(max-width: 699px) 100vw, 30vw")}<figcaption>{esc(dict((g[0], g[1][lang]) for g in h["gallery"])[k])}</figcaption></figure>' for k in h["more"])
    sheet_rows = "".join(f'<a class="sheet__a" href="#{slug}" data-room-link="{i}"><span>{rn(name, lang)}</span><span class="sheet__n" data-here="{t(lang, "you_here")}">{i + 1}</span></a>' for i, (slug, name, *_r) in enumerate(rooms))
    body = f'''<a class="skip" href="#content">{t(lang, "skip")}</a>
<header class="thdr">
<a class="thdr__back" href="{url(lang, "/")}">{ICON["chev_l"]}<span>Horizon</span></a>
<span class="thdr__house">{h["name"]}</span>
<span class="thdr__links"><a href="{url(lang, "/book/")}" data-booking class="thdr__book">{t(lang, "book")}</a><a href="{url(lang, f"/{house}/")}" class="thdr__skip">{t(lang, "skip_tour")}</a>{lang_switch(lang, f"/{house}/tour/")}</span>
</header>
<main id="content" tabindex="-1" class="tour" data-tour data-n="{n}">
<div class="tour__still">
<p class="tour__note" role="note">{t(lang, "still_note")} <a href="?motion=on" data-motion-on>{t(lang, "play_walk")}</a></p>
<h1 class="tour__h1">{t(lang, "room_by_room", h=h["name"])}</h1>
</div>
<nav class="tnav" aria-label="{t(lang, "rooms_in", h=h["name"])}">{nav}<a class="tnav__a tnav__a--more" href="#more"><span class="tnav__bar" aria-hidden="true"></span>{t(lang, "more_of", h=h["name"])}</a></nav>
<div class="tour__rooms">{"".join(secs)}</div>
<section class="tmore" id="more" aria-labelledby="more-h"><h2 id="more-h" class="h2">{t(lang, "more_of", h=h["name"])}</h2><div class="tmore__grid">{more}</div></section>
<section class="tend" id="end" aria-labelledby="end-h">
{pic(h["hero"], "", sizes="100vw", cls="tend__img")}
<div class="tend__in"><p class="tend__k">{t(lang, "end_finished", n=n)}</p><h2 class="tend__h" id="end-h">{t(lang, "end_title", h=h["name"])}</h2>
<div class="btns btns--center"><a class="btn btn--primary" href="{url(lang, f"/{house}/")}">{t(lang, "see_details")}</a><a class="btn btn--ghost" href="{url(lang, "/book/")}" data-booking>{t(lang, "book_private")}</a></div>
<div class="tend__links"><a href="#{rooms[0][0]}" class="ulink">{t(lang, "watch_again")}</a><a href="{url(lang, f"/{other}/")}" class="ulink">{t(lang, "next_colon", h=HOUSES[other]["name"])}</a></div></div>
</section>
<div class="thud" data-hud aria-hidden="true">
<div class="thud__prog" role="presentation">{"".join('<span></span>' for _ in range(n))}</div>
<p class="thud__scroll">{t(lang, "scroll_walk")}</p>
</div>
<p class="vh" aria-live="polite" data-room-live></p>
<div class="tmob" data-tmob>
<div class="tmob__tip" data-tip><p>{t(lang, "swipe_tip")}</p><p class="tmob__tip2">{t(lang, "swipe_tip2")}</p><button type="button" class="btn btn--ghost btn--sm" data-tip-close>{t(lang, "got_it")}</button></div>
<button type="button" class="tmob__tilt" data-tilt aria-pressed="false">{t(lang, "tilt")}</button>
<div class="tmob__bar"><button type="button" class="iconbtn iconbtn--box" aria-label="{t(lang, "prev_room")}" data-step="-1">{ICON["chev_l"]}</button><button type="button" class="btn btn--ghost tmob__rooms" aria-haspopup="dialog" data-open-sheet>{t(lang, "rooms")}</button><button type="button" class="iconbtn iconbtn--box iconbtn--primary" aria-label="{t(lang, "next_room")}" data-step="1">{ICON["chev_r"]}</button></div>
</div>
</main>
<dialog class="sheet" aria-labelledby="sh-h" data-sheet>
<div class="sheet__grip" aria-hidden="true"></div>
<div class="sheet__top"><h2 id="sh-h" class="sheet__h">{t(lang, "rooms_in", h=h["name"])}</h2><button type="button" class="iconbtn" aria-label="{t(lang, "close_rooms")}" data-close>{ICON["close"]}</button></div>
<nav aria-label="{t(lang, "rooms_in", h=h["name"])}" class="sheet__nav">{sheet_rows}</nav>
</dialog>
<p class="vh" role="status" data-tilt-status></p>
<template data-tilt-denied>{t(lang, "tilt_denied")}</template>
{footer(lang, f"/{house}/tour/")}'''
    title = f'{h["name"]} — {"tour" if lang == "en" else "obilazak"} | Horizon'
    first = h["rooms"][0][3][lang]
    desc = (f'Walk through {h["name"]} room by room: ' if lang == "en" else f'Obiđi kuću {h["name"]} prostoriju po prostoriju: ') + first[0].lower() + first[1:]
    if len(desc) > 158: desc = desc[:150].rsplit(" ", 1)[0] + "…"
    return page(lang, f"/{house}/tour/", title, desc, body, h["hero"], "p-tour")

# ------------------------------------------------------------------ ostale stranice
def book_page(lang):
    body = f'''{header(lang, "/book/", None, False)}
<main id="content" tabindex="-1" class="bookp wrap">
<h1 class="h1">{t(lang, "book_private")}</h1>
<p class="lead">{t(lang, "panel_lead")}</p>
{form(lang, "both", "bookpage")}
</main>
{footer(lang, "/book/")}'''
    return page(lang, "/book/", f'{t(lang, "book_private")} | Horizon', t(lang, "panel_lead"), body, "hero", "p-book", booking=False)

def thanks_page(lang):
    body = f'''{header(lang, "/book/thanks/", None, False)}
<main id="content" tabindex="-1" class="bookp wrap"><h1 class="h1">{t(lang, "thanks", name="").replace(", .", ".").replace(" .", ".")}</h1>
<p class="lead">{t(lang, "thanks_text", of="")}</p><div class="btns"><a class="btn btn--primary" href="{url(lang, "/")}">{t(lang, "back_home")}</a></div></main>
{footer(lang, "/book/thanks/")}'''
    return page(lang, "/book/thanks/", ("Request sent | Horizon" if lang == "en" else "Zahtev je poslat | Horizon"), t(lang, "panel_lead"), body, "hero", "p-book", noindex=True, booking=False)

def privacy_page(lang):
    secs = "".join(f'<h2 class="h3">{h}</h2><p>{p.format(email=MAILTO)}</p>' for h, p in PRIVACY[lang])
    body = f'''{header(lang, "/privacy/", None, False)}
<main id="content" tabindex="-1" class="prose">
<h1 class="h1">{t(lang, "privacy_h1")}</h1><p class="prose__date">{t(lang, "updated")}</p>{secs}
</main>
{footer(lang, "/privacy/")}'''
    return page(lang, "/privacy/", f'{t(lang, "privacy_h1")} | Horizon', PRIVACY[lang][1][1][:150].rsplit(" ", 1)[0] + "…", body, "hero", "p-privacy")

def notfound_page(lang):
    body = f'''{header(lang, "/", None, True)}
<main id="content" tabindex="-1" class="nf">
{pic("hero", "", cls="nf__img", lazy=False)}
<section class="nf__in"><p class="nf__k">{t(lang, "nf_kicker")}</p><h1 class="nf__h">{t(lang, "nf_h1")}</h1><p class="lead">{t(lang, "nf_text")}</p>
<div class="btns"><a class="btn btn--primary" href="{url(lang, "/")}">{t(lang, "back_home")}</a>{"".join(f'<a class="btn btn--ghost" href="{url(lang, "/" + h + "/")}">{t(lang, "see", h=HOUSES[h]["name"])}</a>' for h in ORDER)}</div></section>
</main>'''
    return page(lang, "/404/", f'{t(lang, "nf_kicker")} | Horizon', t(lang, "nf_text"), body, "hero", "p-nf", noindex=True)

# ------------------------------------------------------------------ izgradnja
def write(path, content):
    full = os.path.join(DIST, path.lstrip("/"))
    if full.endswith("/"):
        full += "index.html"
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

def main():
    global VER
    h = hashlib.sha1()
    for f in ("css/site.css", "js/main.js"):
        h.update(open(os.path.join(SRC, "assets", f), "rb").read())
    VER = h.hexdigest()[:8]
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(DIST, "assets"))
    os.remove(os.path.join(DIST, "assets/img/images.json"))
    for f in ("lift_layers.json", "lift_polys.json"):
        os.remove(os.path.join(DIST, "assets/img", f))
    for f in os.listdir(os.path.join(DIST, "assets/plans")):
        if f.endswith(".json"):
            os.remove(os.path.join(DIST, "assets/plans", f))
    for lang in LANGS:
        p = pre(lang)
        write(f"{p}/", home(lang))
        for house in ORDER:
            write(f"{p}/{house}/", house_page(lang, house))
            write(f"{p}/{house}/tour/", tour_page(lang, house))
        write(f"{p}/book/", book_page(lang))
        write(f"{p}/book/thanks/", thanks_page(lang))
        write(f"{p}/privacy/", privacy_page(lang))
    write("/404.html", notfound_page("en"))
    write("/sr/404.html", notfound_page("sr"))
    # sitemap + robots + redirects
    paths = ["/"] + [f"/{h}/" for h in ORDER] + [f"/{h}/tour/" for h in ORDER] + ["/book/", "/privacy/"]
    urls = []
    for pth in paths:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{url(l, pth)}"/>' for l in LANGS)
        for l in LANGS:
            urls.append(f"<url><loc>{SITE}{url(l, pth)}</loc>{alts}</url>")
    write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")
    write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    write("/_redirects", "/sr/*  /sr/404.html  404\n")
    print("ok", VER)

VER = "dev"
if __name__ == "__main__":
    main()
