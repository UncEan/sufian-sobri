#!/usr/bin/env python3
"""Builds the pages of the Block-reference portfolio from content.json.  Stdlib only:  python3 build.py
Structure follows design.block.xyz: floating capsules (mark / primary nav / theme), a single-screen home,
and inner pages = giant centred title + short intro + 2-up cards with copy beneath + a section sub-nav.
Visual identity is the Sufian Sobri Design System (tokens.css + ds-bundle.css, both unmodified)."""
import html, json, math, os

ROOT = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(ROOT, "content.json"), encoding="utf-8"))
P = C["person"]
e = html.escape

PAGES = [("journey", "Journey"), ("capabilities", "Capabilities"), ("work", "Work"), ("contact", "Contact")]
NAV = [("about", "About me"), ("work", "Work")]
ABOUT_TOPICS = [("about", "About"), ("journey", "Journey"), ("capabilities", "Capabilities"), ("contact", "Contact")]
GROUP = {"journey": "about", "capabilities": "about", "contact": "about", "work": "work"}
THEME_INIT = "try{var t=localStorage.getItem('ss-theme');if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}document.documentElement.classList.add('js')"

def slug(s):
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in s).strip("-")

PROJECTS = [dict(p, id="project-%d" % (i + 1), n="%02d" % (i + 1)) for i, p in enumerate(C["projects"]["items"])]

def href(key):
    if key == "home":
        return "index.html"
    if key == "about":
        return "index.html"
    if key == "work":
        return PROJECTS[0]["id"] + ".html" if PROJECTS else "index.html"   # "Work" jumps to the first project
    return key + ".html"

def brand_capsule(cur):
    """Left capsule (reference: brand selector). Home mark + one mark per project; collapses to the current mark on inner pages."""
    def mk(key, label, text, h, name):
        body = text
        if text.endswith((".svg", ".png", ".webp")):
            body = f'<img src="{e(text)}" alt="" width="18" height="18">'
        else:
            body = e(text)
        c = ' data-cur aria-current="page"' if key == cur else ""
        return f'<a class="mk" href="{h}" data-key="{key}" aria-label="{e(name)}" title="{e(name)}"{c}>{body}</a>'
    marks = [] if cur == "home" else [mk("home", "SS", "SS", "index.html", "Sufian Sobri, home")]
    for p in PROJECTS:
        marks.append(mk(p["id"], p["n"], p.get("mark") or p["n"], p["id"] + ".html", "Project %s: %s" % (p["n"], p["title"])))
    return f'<nav class="capsule brand{" is-home" if cur == "home" else ""}" aria-label="Portfolio">{"".join(marks)}</nav>'


# ------------------------------------------------------------------ shell
def shell(key, title, desc, body, subnav=None):
    ld = {"@context": "https://schema.org", "@type": "Person", "name": P["name"], "jobTitle": P["title"],
          "email": "mailto:" + P["email"], "address": {"@type": "PostalAddress", "addressLocality": "Shah Alam", "addressRegion": "Selangor", "addressCountry": "MY"},
          "worksFor": {"@type": "Organization", "name": "Bank Islam Malaysia Berhad"}}
    grp = "work" if key.startswith("project-") else GROUP.get(key)
    cur = key if key.startswith("project-") else "home"
    nav = "".join(
        f'<li><a href="{href(k)}" data-group="{k}"' + (' aria-current="page"' if (k == grp or (key == "home" and k == "about")) else "") + f'>{t}</a></li>' for k, t in NAV)
    sub = ""
    if grp == "about":
        items = "".join(
            f'<li><a href="{href(k)}" data-page="{k}"' + (' aria-current="page" class="on"' if k == key else "") + f'>{t}</a></li>' for k, t in ABOUT_TOPICS)
        sub = f'<nav class="subnav" aria-label="About me topics"><ul>{items}</ul><span class="subnav-bar" aria-hidden="true"><span></span></span></nav>'
    elif subnav:
        items = "".join(f'<li><a href="#{i}">{e(l)}</a></li>' for i, l in subnav)
        sub = f'<nav class="subnav" aria-label="On this page"><ul>{items}</ul><span class="subnav-bar" aria-hidden="true"><span></span></span></nav>'
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='16' fill='%23121212'/%3E%3Ccircle cx='16' cy='16' r='6' fill='%2382ff1f'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Manrope:wght@600;700&display=swap">
<link rel="stylesheet" href="assets/css/tokens.css">
<link rel="stylesheet" href="assets/css/ds-bundle.css">
<link rel="stylesheet" href="assets/css/site.css?v={ASSET_V}">
<link rel="stylesheet" href="assets/css/components.css?v={ASSET_V}">
<link rel="stylesheet" href="assets/css/story.css?v={ASSET_V}">
<script>{THEME_INIT}</script>
<script type="application/ld+json">{json.dumps(ld)}</script>
</head>
<body class="ss-root" data-page="{key}">
<a class="skip" href="#main">Skip to content</a>
<header class="bar">
{brand_capsule(cur)}
<nav class="capsule primary" aria-label="Primary">
<ul>{nav}</ul>
</nav>
<button class="capsule theme" type="button" aria-label="Switch to dark mode">
<svg class="i-sun" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="10" cy="10" r="3.4" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M4.3 15.7l1.4-1.4M14.3 5.7l1.4-1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
<svg class="i-moon" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M16.5 11.6A6.6 6.6 0 0 1 8.4 3.5a6.6 6.6 0 1 0 8.1 8.1z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
</button>
</header>
{sub}
{body}
<div class="toast" role="status" aria-live="polite" hidden><p><strong>All areas explored.</strong> +100 XP</p><a class="ss-action" href="contact.html"><span>Say hello</span><span aria-hidden="true">Say hello</span></a></div>
<script src="assets/js/site.js?v={ASSET_V}" defer></script>
<script src="assets/js/components.js?v={ASSET_V}" defer></script>
<script src="assets/js/cast.js?v={ASSET_V}" defer></script>
</body>
</html>
"""

def page_header(key):
    return (f'<header class="page-head"><h1 class="page-title">{dict(PAGES)[key]}</h1>'
            f'<p class="page-intro">{e(C["intros"][key])}</p></header>')

def paras(items):
    return "".join(f"<p>{e(t)}</p>" for t in items)

def card(inner, tone="light", cap="", bottom=""):
    cap_h = f'<span class="c-cap">{e(cap)}</span>' if cap else ""
    bot_h = f'<span class="c-bot">{e(bottom)}</span>' if bottom else ""
    return f'<div class="card {tone}">{cap_h}<div class="c-mid">{inner}</div>{bot_h}</div>'

def entry(cardhtml, title, body_html, meta=""):
    m = f'<p class="meta">{meta}</p>' if meta else ""
    return f'<article class="entry reveal">{cardhtml}<div class="copy"><h2 class="sec-title">{e(title)}</h2>{body_html}{m}</div></article>'

def section(sid, label, entries_html, cls=""):
    return f'<section class="sec" id="{sid}" aria-label="{e(label)}"><div class="entries {cls}">{entries_html}</div></section>'


# ------------------------------------------------------------------ interactive components (V2 concepts, rebuilt)
def skills_block():
    """Skills: four areas as large type. Select one to see its skills, then a skill to see the evidence."""
    S = C["skills"]
    br = {b["id"]: b for b in S["branches"]}
    groups = [("product", "Product", br["product"]["blurb"], br["product"]["nodes"]),
              ("craft", "Craft", br["craft"]["blurb"], br["craft"]["nodes"]),
              ("systems", "Systems", "Make consistency the default, and raise the bar for the whole team.", br["systems"]["nodes"] + br["leadership"]["nodes"]),
              ("play", "Play", br["play"]["blurb"], br["play"]["nodes"])]
    tabs, panels = "", ""
    for gi, (gid, name, blurb, nodes) in enumerate(groups):
        sel = gi == 0
        tabs += (f'<li role="presentation"><button class="skl-g" role="tab" id="sg-{gid}" aria-controls="sp-{gid}" aria-selected="{str(sel).lower()}" tabindex="{0 if sel else -1}" type="button">'
                 f'{e(name)}<i aria-hidden="true"></i></button></li>')
        chips, evid = "", ""
        for ni, nd in enumerate(nodes):
            on = ni == 0
            nxt = nd["state"] != "unlocked"
            chips += (f'<li><button class="skl-chip{" next" if nxt else ""}" type="button" aria-pressed="{str(on).lower()}" aria-controls="se-{nd["id"]}">{e(nd["name"])}</button></li>')
            used = "Used at: " + ", ".join(e(a) for a in nd["appears"])
            evid += (f'<div class="skl-ev" id="se-{nd["id"]}"{"" if on else " hidden"}><p>{e(nd["evidence"])}</p><p class="skl-used">{used}</p></div>')
        panels += (f'<div class="skl-panel{" on" if sel else ""}" role="tabpanel" id="sp-{gid}" aria-labelledby="sg-{gid}"><p class="skl-blurb">{e(blurb)}</p>'
                   f'<ul class="skl-chips" role="list">{chips}</ul><div class="skl-evs">{evid}</div></div>')
    tools = " · ".join(e(n) for n, _ in S["tools"])
    return (f'<section class="sec" id="skills" aria-label="Skills"><div class="wide reveal"><div class="skl" data-skl>'
            f'<div class="skl-main"><h2 class="sec-title">Skills</h2><p class="skl-intro">Four areas, no scores. Pick one, then a skill, to see where it was used.</p>'
            f'<ul class="skl-groups" role="tablist" aria-orientation="vertical" aria-label="Skill areas">{tabs}</ul></div>'
            f'<div class="skl-side">{panels}<p class="skl-tools"><span>Tools</span>{tools}</p>'
            f'<p><a class="more" href="capabilities.html">Evidence for every skill</a></p></div></div></div></section>')



def img_size(path):
    """Width and height of a PNG or WebP (stdlib only), so the portrait reserves its space."""
    import struct
    d = open(path, "rb").read(64)
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", d[16:24])
    if d[:4] == b"RIFF" and d[8:12] == b"WEBP":
        k = d[12:16]
        if k == b"VP8X":
            return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
        if k == b"VP8L":
            b = int.from_bytes(d[21:25], "little"); return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
        if k == b"VP8 ":
            return struct.unpack("<HH", d[26:30])[0] & 0x3FFF, struct.unpack("<HH", d[26:30])[1] & 0x3FFF
    return 800, 1000

def portrait():
    """Portrait for the hero. Drop a transparent assets/img/portrait.webp (or .png) next to the placeholder and rebuild."""
    for ext in ("webp", "png"):
        if os.path.exists(os.path.join(ROOT, "assets", "img", "portrait." + ext)):
            pth = "assets/img/portrait." + ext
            return pth, "Illustrated portrait of Sufian Sobri: glasses, black turtleneck, khaki trousers, hands in pockets.", False, img_size(os.path.join(ROOT, pth))
    return "assets/img/portrait-placeholder.svg", "Portrait placeholder. The real portrait goes here.", True, (800, 1000)

AR = "597 / 1880"   # width / height of the cropped portrait, used to reserve its box

def cast_html():
    """The one character. It lives in the hero slot; on wide screens components.js lifts it into a fixed layer and
    moves it between the hero, profile and journey slots as you scroll (never two copies)."""
    src, alt, ph, (iw, ih) = portrait()
    return (f'<button class="cast" type="button" data-cast aria-pressed="false" aria-label="Start: go to the player profile">'
            f'<span class="cast-orb" aria-hidden="true"><i></i></span><span class="cast-meets" aria-hidden="true">meets</span>'
            f'<img src="{e(src)}" alt="{e(alt)}" width="{iw}" height="{ih}" decoding="async" fetchpriority="high"></button>')

def _asset_v():
    import hashlib
    h = hashlib.md5()
    for rel in ("css/site.css", "css/components.css", "css/story.css", "js/site.js", "js/components.js", "js/cast.js"):
        with open(os.path.join(ROOT, "assets", rel), "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:8]

ASSET_V = _asset_v()

def avatar_html():
    src, _, _, (iw, ih) = portrait()
    return f'<span class="avatar" aria-hidden="true"><img src="{e(src)}" alt="" width="{iw}" height="{ih}" loading="lazy" decoding="async"></span>'

def hero_scene():
    """Opening scene: the statement is set in giant type behind the character, who stands on the floor line.
    Hover (or tap, or Enter) on the character pulls focus: the type and HUD blur, the XP orb swells."""
    arrow = '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 2.5v11M3.5 9L8 13.5 12.5 9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return (f'<section class="hero2" aria-labelledby="h1" data-hero style="--ar:{AR}">'
            f'<div class="h-type" aria-hidden="true"><span class="w-ux">UX</span><span class="w-meets">meets</span><span class="w-xp">XP.</span></div>'
            f'<div class="slot slot-hero">{cast_html()}</div>'
            f'<h1 class="vh" id="h1">{e(P["name"])} \u2014 UX meets XP</h1></section>')

def nx(target, label):
    arrow = '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M2 8h11M8.5 3.5L13 8l-4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return f'<div class="nx-row"><a class="nx" href="#{target}"><span class="nx-k">Next</span><i aria-hidden="true">{arrow}</i><span class="nx-l">{e(label)}</span></a></div>'

def profile_section():
    """Chapter 01. The character arrives in the left slot; the profile fades in around it. Education sits here as one compact row."""
    PR = C["profile"]
    hl = "".join(f"<li>{e(x)}</li>" for x in PR["highlights"])
    n_at = len(PR["attributes"])
    attrs = "".join(f'<div class="pf-at{" is-now" if a["label"] == "Now" else ""}{" is-next" if a["label"] == "Next" else ""}"><dt><i>{i + 1:02d}</i>{e(a["label"])}</dt><dd>{e(a["kicker"])}</dd></div>' for i, a in enumerate(PR["attributes"]))
    edu = "".join(f'<li><b>{e(x["title"])}</b><span>{e(x["school"])} \u00b7 {e(x["years"])}</span></li>' for x in C["education"])
    resume = P["resume"] or f"mailto:{P['email']}?subject=R%C3%A9sum%C3%A9%20request"
    links = f'<li><a href="{e(resume)}"{" download" if P["resume"] else ""}>{"Download résumé (PDF)" if P["resume"] else "Request résumé"}</a></li>'
    if P["linkedin"]:
        links += f'<li><a href="{e(P["linkedin"])}" rel="noopener">LinkedIn</a></li>'
    links += f'<li><a href="mailto:{e(P["email"])}">Email</a></li>'
    return (f'<section class="profile" id="profile" aria-labelledby="pf-name" style="--ar:{AR}"><div class="pf-wrap">'
            f'<div class="pf-stage"><div class="slot slot-pf" aria-hidden="true"></div></div>'
            f'<div class="pf-copy"><p class="chap" style="--k:0"><span>01</span>Player profile</p>'
            f'<h2 class="pf-name" id="pf-name" style="--k:1">{avatar_html()}{e(P["name"])}</h2>'
            f'<p class="pf-role" style="--k:2">{e(PR["role"])}</p>'
            f'<p class="pf-now" style="--k:2">{e(PR["level"])} since {e(PR["since"])} \u00b7 {e(PR["location"])}</p>'
            f'<ul class="pf-hl" role="list" style="--k:3">{hl}</ul>'
            f'<dl class="pf-attrs" style="--k:4">{attrs}</dl>'
            f'<div class="pf-edu" style="--k:5"><p class="pf-edu-h">Education</p><ul role="list">{edu}</ul></div>'
            f'</div></div>{nx("journey", "How I got here")}</section>')

def logo_html(ch):
    return (f'<span class="logo" role="img" aria-label="{e(ch["name"])} logo" '
            f'style="--m:url(../img/logos/{ch["logo"]}.png);--lw:{ch["w"]}%;--la:{LOGO_AR[ch["logo"]]}"></span>')

LOGO_AR = {"avana": "573 / 125", "heyalfred": "548 / 148", "streamline": "569 / 191", "airliquide": "900 / 187", "bankislam": "567 / 140"}

def journey_section():
    """Chapter 02: five companies on one path. Hover, focus or tap one to read it; the character walks to it."""
    CH = C["chapters"]
    cur = next(i for i, x in enumerate(CH) if x["state"] == "current")
    items = ""
    for i, ch in enumerate(CH):
        on = i == cur
        pts = "".join(f"<li>{e(x)}</li>" for x in ch["points"])
        link = f'<a class="more" href="{e(ch["link"]["href"])}">{e(ch["link"]["label"])}</a>' if ch["link"] else ""
        items += (f'<li class="ms{" on" if on else ""}" style="--c:{i + 1};--i:{i}">'
                  f'<button class="ms-btn" type="button" id="ms-b{i}" aria-expanded="{str(on).lower()}" aria-controls="ms-p{i}">'
                  f'<span class="ms-dot">{ch["no"]}</span><span class="ms-vis is-logo">{logo_html(ch)}</span>'
                  f'<span class="ms-years">{e(ch["years"])}</span><span class="ms-org">{e(ch["name"])}</span><span class="ms-role">{e(ch["role_line"])}</span>'
                  f'<span class="ms-line">{e(ch["line"])}</span></button>'
                  f'<div class="ms-more" id="ms-p{i}" role="region" aria-labelledby="ms-b{i}"><h3>{e(ch["name"])}</h3>'
                  f'<ul class="mm-pts" role="list">{pts}</ul>'
                  f'<div class="mm-side">{link}</div></div></li>')
    return (f'<section class="jrn" id="journey" aria-labelledby="jrn-title" data-jrn data-cur="{cur}"><div class="jrn-wrap">'
            f'<header class="jrn-head"><p class="chap"><span>02</span>The journey</p><h2 class="jrn-title" id="jrn-title">{avatar_html()}How I got here</h2>'
            f'<p class="jrn-hint">Five companies, one path. Hover or tap one.</p></header>'
            f'<div class="jrn-rail"><div class="jrn-line" aria-hidden="true"><i></i></div><div class="slot slot-jr" aria-hidden="true"></div>'
            f'<ol class="jrn-list" style="--ar:{AR}">{items}</ol></div></div>{nx("skills", "Skills")}</section>')

def skills_section():
    """Skills as a capability map: eight areas, connected where they work together. Hover to see the links, click to open one."""
    caps = C["caps"]
    byid = {x["id"]: x for x in caps}
    n = len(caps)
    pos = {}
    for i, x in enumerate(caps):
        th = math.radians(-90 + 360 / n * i)
        pos[x["id"]] = (50 + 36 * math.cos(th), 50 + 37 * math.sin(th))
    edges = []
    for x in caps:
        for r in x["rel"]:
            k = tuple(sorted((x["id"], r)))
            if k not in edges:
                edges.append(k)
    spokes = "".join(f'<line class="cap-spoke" x1="50" y1="50" x2="{pos[x["id"]][0]:.1f}" y2="{pos[x["id"]][1]:.1f}" data-a="{x["id"]}" data-b="hub"/>' for x in caps)
    lines = "".join(f'<line class="cap-edge" x1="{pos[a][0]:.1f}" y1="{pos[a][1]:.1f}" x2="{pos[b][0]:.1f}" y2="{pos[b][1]:.1f}" data-a="{a}" data-b="{b}"/>' for a, b in edges)
    nodes, panels = "", ""
    for i, x in enumerate(caps):
        px, py = pos[x["id"]]
        nodes += (f'<button class="cap-node" type="button" id="cn-{x["id"]}" data-id="{x["id"]}" data-rel="{" ".join(x["rel"])}" aria-pressed="false" aria-controls="cp-{x["id"]}" '
                  f'style="--x:{px:.1f}%;--y:{py:.1f}%;--i:{i}"><span>{e(x["name"])}</span></button>')
        chips = "".join(f"<li>{e(t)}</li>" for t in x["skills"])
        rel = "".join(f'<button type="button" class="cap-go" data-go="{r}">{e(byid[r]["name"])}</button>' for r in x["rel"])
        panels += (f'<div class="cap-panel" id="cp-{x["id"]}" data-id="{x["id"]}" role="region" aria-labelledby="cn-{x["id"]}">'
                   f'<h3>{e(x["name"])}</h3><p class="cap-blurb">{e(x["blurb"])}</p><ul class="cap-chips" role="list">{chips}</ul>'
                   f'<p class="cap-ev">{e(x["evidence"])}</p><p class="cap-used">Used at: {e(", ".join(x["used"]))}</p>'
                   f'<div class="cap-rel"><span>Works with</span>{rel}</div></div>')
    return (f'<section class="cap" id="skills" aria-labelledby="cap-title" data-cap><div class="cap-wrap">'
            f'<header class="cap-head"><p class="chap"><span>03</span>Capabilities</p><h2 class="jrn-title" id="cap-title">What I do</h2>'
            f'<p class="jrn-hint">Eight areas, no scores. Hover to see how they connect, click to open one.</p></header>'
            f'<div class="cap-grid"><div class="cap-map" role="group" aria-label="Capability map">'
            f'<svg class="cap-svg" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{spokes}{lines}</svg>'
            f'<span class="cap-hub" aria-hidden="true"><b>Design</b></span>{nodes}</div>'
            f'<div class="cap-side" aria-live="polite">{panels}<p class="cap-more"><a class="more" href="capabilities.html">Evidence for every skill</a></p></div></div>'
            f'</div>{nx("work", "My work")}</section>')

def work_cta():
    """The closing invitation of About me: the only section in the lime accent. The showcase itself lives on the project pages."""
    arrow = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    feat = PROJECTS[0]
    return (f'<section class="wcta" id="work" aria-labelledby="wcta-title"><span class="wcta-ss" aria-hidden="true">SS</span><div class="wcta-in">'
            f'<h2 class="wcta-title" id="wcta-title">Explore<br>what I\u2019ve made.</h2>'
            f'<a class="wcta-link" href="{feat["id"]}.html"><span>Explore my work</span><i aria-hidden="true">{arrow}</i></a></div></section>')

def footer_html():
    resume = P["resume"] or f"mailto:{P['email']}?subject=R%C3%A9sum%C3%A9%20request"
    links = f'<li><a href="{e(resume)}"{" download" if P["resume"] else ""}>{"Download résumé (PDF)" if P["resume"] else "Request résumé"}</a></li>'
    if P["linkedin"]:
        links += f'<li><a href="{e(P["linkedin"])}" rel="noopener">LinkedIn</a></li>'
    links += f'<li><a href="mailto:{e(P["email"])}">Email</a></li>'
    return (f'<footer class="ft"><p>© 2026 {e(P["name"])}. Built on the Sufian Sobri Design System.</p>'
            f'<ul role="list" aria-label="Links">{links}</ul></footer>')

def float_cta():
    """Two floating actions on the About page: download the résumé, send an email. Hi-vis green, icon first."""
    dl = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3.5v11m0 0l-4.2-4.2M12 14.5l4.2-4.2M4.5 15.5v3a2 2 0 002 2h11a2 2 0 002-2v-3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ml = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="3.5" y="5.5" width="17" height="13" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4.5 7.5l7.5 5.5 7.5-5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    resume = P["resume"] or f"mailto:{P['email']}?subject=R%C3%A9sum%C3%A9%20request"
    rl = "Download résumé" if P["resume"] else "Request résumé"
    return (f'<nav class="fcta" aria-label="Contact actions">'
            f'<a class="fcta-a" href="{e(resume)}"{" download" if P["resume"] else ""} aria-label="{e(rl)} (PDF)">{dl}<span>{e(rl)}</span></a>'
            f'<a class="fcta-a" href="mailto:{e(P["email"])}" aria-label="Email Sufian">{ml}<span>Email</span></a></nav>')

def home():
    sub = [("profile", "Profile"), ("journey", "Journey"), ("skills", "Skills"), ("work", "Work")]
    body = f'<main id="main">{hero_scene()}<div id="about">{profile_section()}{journey_section()}{skills_section()}</div>{work_cta()}</main>{footer_html()}{float_cta()}'
    return shell("home", "Sufian Sobri \u2014 Product designer \u00b7 UX meets XP",
                 "Sufian Sobri is a Lead Product Designer at Bank Islam: product design, UI/UX and design systems, with a background in game technology.", body, sub)

# ------------------------------------------------------------------ journey
def journey():
    sections = []
    n = 0
    for era_i, (era, sub) in enumerate(C["eras"]):
        stages = [s for s in C["stages"] if s["era"] == era_i]
        ents = []
        for s in stages:
            tone = "dark" if s["state"] == "current" else "light"
            state = {"done": "", "current": "Current level", "next": "Next chapter"}[s["state"]]
            cap = f"Stage {s['no']}" + (f" · {state}" if state else "")
            inner = f'<p class="c-big">{e(s["org"])}</p><p class="c-role">{e(s["role"])}</p>'
            cardh = card(inner, tone, cap, s["when"])
            if s["state"] == "next":
                cardh = cardh.replace('class="card light"', 'class="card light dashed"')
            blocks = ""
            for b in s["blocks"]:
                blocks += "".join(f"<p>{e(x)}</p>" for x in b["items"])
            skills = f'<p class="meta">Skills gained: {", ".join(e(k) for k in s["skills"])}</p>' if s.get("skills") else ""
            ents.append(f'<article class="entry reveal">{cardh}<div class="copy"><h2 class="sec-title">{e(s["summary"])}</h2>{blocks}{skills}</div></article>')
        sections.append(f'<section class="sec" id="{slug(era)}" aria-label="{e(era)}: {e(sub)}"><div class="entries">{"".join(ents)}</div></section>')
    rows = ""
    for m in C["milestones"]:
        rows += f'<li class="row reveal"><span class="yr">{e(m["year"])}</span><div><h3>{e(m["title"])}</h3><p>{e(m["text"])}</p></div><span class="tag"><i class="dot on" aria-hidden="true"></i>Unlocked</span></li>'
    rows += '<li class="row locked reveal"><span class="yr">Next</span><div><h3>Game design in practice</h3><p>The next milestone to earn.</p></div><span class="tag"><i class="dot" aria-hidden="true"></i>Locked</span></li>'
    sections.append(f'<section class="sec" id="milestones" aria-label="Milestones"><div class="wide"><div class="copy wide-copy"><h2 class="sec-title">Milestones</h2></div><ul class="rows" role="list">{rows}</ul></div></section>')
    sub = [(slug(era), era) for era, _ in C["eras"]] + [("milestones", "Milestones")]
    body = f'<main id="main" class="inner">{page_header("journey")}<div class="sections">{"".join(sections)}</div></main>'
    return shell("journey", "Journey — Sufian Sobri", C["intros"]["journey"], body, sub)

# ------------------------------------------------------------------ capabilities
def capabilities():
    S = C["skills"]
    sections = []
    for b in S["branches"]:
        pair = '<div class="pair">' + card(f'<p class="c-big">{e(b["name"])}</p>', "light", "Ability") + card(f'<p class="c-mid-text">{e(b["blurb"])}</p>', "dark", f'{len(b["nodes"])} listed') + "</div>"
        ents = ""
        for nd in b["nodes"]:
            locked = nd["state"] != "unlocked"
            tag = f'<i class="dot{"" if locked else " on"}" aria-hidden="true"></i>' + ("Next unlock" if locked else "Unlocked")
            used = "Appears in: " + ", ".join(e(a) for a in nd["appears"])
            ents += (f'<article class="entry reveal{" is-locked" if locked else ""}"><div class="copy"><h2 class="sec-title">{e(nd["name"])}</h2>'
                     f'<p>{e(nd["evidence"])}</p><p class="meta">{used}</p><p class="state">{tag}</p></div></article>')
        sections.append(f'<section class="sec" id="{b["id"]}" aria-label="{e(b["name"])}"><div class="wide reveal">{pair}</div><div class="entries text">{ents}</div></section>')
    tools = "".join(f'<article class="entry reveal"><div class="copy"><h2 class="sec-title">{e(n)}</h2><p>{e(d)}</p></div></article>' for n, d in S["tools"])
    eq_a = card("<p class='c-big'>Equipment</p>", "light", "Tools")
    eq_b = card("<p class='c-mid-text'>" + e(S["intro"]) + "</p>", "dark", "Note")
    sections.append(f'<section class="sec" id="equipment" aria-label="Equipment"><div class="wide reveal"><div class="pair">{eq_a}{eq_b}</div></div><div class="entries text">{tools}</div></section>')
    sub = [(b["id"], b["name"]) for b in S["branches"]] + [("equipment", "Equipment")]
    body = f'<main id="main" class="inner">{page_header("capabilities")}<div class="sections">{"".join(sections)}</div></main>'
    return shell("capabilities", "Capabilities — Sufian Sobri", C["intros"]["capabilities"], body, sub)

# ------------------------------------------------------------------ work
def fig(src, alt, cls="", eager=False):
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<figure class="fig {cls}"><img src="{e(src)}" alt="{e(alt)}" width="2000" height="1250" {load} decoding="async"></figure>'

def more_work(cur):
    """Reusable 'More work' grid: every project except the current one."""
    items = ""
    for q in PROJECTS:
        if q["id"] == cur:
            continue
        if q.get("image"):
            cardh = f'<div class="card light has-img"><img src="{e(q["image"])}" alt="" width="1200" height="1350" loading="lazy" decoding="async"></div>'
            meta = f'{e(q["category"])} · Featured project'
        else:
            cardh = card(f"<p class='c-big'>{e(q['category'])}</p>", "light dashed", "Selected Work", q.get("cta") or "Case Study Coming Soon")
            meta = f'{e(q["category"])} · {e(q.get("cta") or "Case Study Coming Soon")}'
        items += (f'<a class="entry more reveal" href="{q["id"]}.html">{cardh}<div class="copy"><h3 class="sec-title">{e(q["title"])}</h3><p class="meta">{meta}</p></div></a>')
    return (f'<section class="sec" id="more" aria-label="More work"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">More work</h2>'
            f'<p class="meta">Case studies are being added. Every project follows the same structure.</p></div></div><div class="entries">{items}</div></section>')

def case_page(p):
    k = p["case"]
    facts = "".join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in k["facts"])
    s = []
    s.append(f'<section class="sec" id="overview" aria-label="Overview">{fig(p["cover"], p["cover_alt"], eager=True)}<dl class="facts reveal">{facts}</dl></section>')
    s.append(f'<section class="sec" id="context" aria-label="Context"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">Context</h2>{paras(k["context"])}</div></div></section>')
    roles = "".join(f'<article class="entry reveal"><div class="copy"><h3 class="sec-title">{e(t)}</h3><p>{e(d)}</p></div></article>' for t, d in k["role"])
    s.append(f'<section class="sec" id="role" aria-label="My role"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">My role</h2><p>{e(k["role_lead"])}</p></div></div>'
             f'<div class="entries text">{roles}</div><div class="wide"><div class="copy wide-copy"><p class="meta">{e(k["role_note"])}</p></div></div></section>')
    ch = ""
    for i, (t, d) in enumerate(k["challenges"], 1):
        tone = "dark" if i in (2, 3) else "light"
        cardh = card("<p class='c-big'>%02d</p>" % i, tone, "Challenge")
        ch += f'<article class="entry reveal">{cardh}<div class="copy"><h3 class="sec-title">{e(t)}</h3><p>{e(d)}</p></div></article>'
    s.append(f'<section class="sec" id="challenges" aria-label="Design challenges"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">Design challenges</h2></div></div><div class="entries">{ch}</div></section>')
    rows = "".join(f'<li class="row reveal"><span class="yr">{i:02d}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for i, (t, d) in enumerate(k["process"], 1))
    s.append(f'<section class="sec" id="process" aria-label="Design process"><div class="wide"><div class="copy wide-copy"><h2 class="sec-title">Design process</h2></div><ol class="rows steps" role="list">{rows}</ol></div></section>')
    s.append('<section class="sec" id="features" aria-label="Selected features"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">Selected features</h2>'
             '<p class="meta">Three features, picked for depth rather than coverage.</p></div></div></section>')
    for f in k["features"]:
        det = "".join(f"<li>{e(x)}</li>" for x in f["details"])
        s.append(f'<section class="sec feature" id="{f["id"]}" aria-label="{e(f["title"])}"><div class="wide reveal"><p class="eyebrow">{e(f["n"])}</p><h3 class="feat-title">{e(f["title"])}</h3>'
                 f'<div class="copy wide-copy"><p>{e(f["desc"])}</p></div></div>{fig(f["img"], f["alt"])}'
                 f'<div class="cols3 reveal"><div class="copy"><h4 class="sec-title">Design challenge</h4><p>{e(f["challenge"])}</p></div>'
                 f'<div class="copy"><h4 class="sec-title">My contribution</h4><p>{e(f["contribution"])}</p></div>'
                 f'<div class="copy"><h4 class="sec-title">Key details</h4><ul class="plain">{det}</ul></div></div></section>')
    fin = k["final"]
    s.append(f'<section class="sec" id="showcase" aria-label="Final showcase"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">{e(fin["title"])}</h2><p>{e(fin["text"])}</p></div></div>'
             f'{fig(fin["img"], fin["alt"], "dark")}<div class="wide"><div class="copy wide-copy"><p class="meta">{e(k["note"])}</p></div></div></section>')
    s.append(more_work(p["id"]))
    sub = [("overview", "Overview"), ("context", "Context"), ("role", "My role"), ("challenges", "Challenges"), ("process", "Process"),
           ("features", "Features"), ("showcase", "Showcase"), ("more", "More work")]
    head = (f'<header class="page-head"><p class="eyebrow">Featured project · {e(p["category"])}</p><h1 class="page-title long">{e(p["title"])}</h1>'
            f'<p class="page-intro">{e(p["overview"])}</p></header>')
    return head, "".join(s), sub

def placeholder_page(p):
    def blk(t, txt, hint=""):
        v = f"<p>{e(txt)}</p>" if txt else f'<p class="meta">{e(hint or "Project Details to Be Added")}</p>'
        return f'<article class="entry reveal"><div class="copy"><h3 class="sec-title">{e(t)}</h3>{v}</div></article>'
    def wide(sid, label, txt, hint=""):
        v = f"<p>{e(txt)}</p>" if txt else f'<p class="meta">{e(hint or "Project Details to Be Added")}</p>'
        return f'<section class="sec" id="{sid}" aria-label="{e(label)}"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">{e(label)}</h2>{v}</div></div></section>'
    cover = (f'<div class="card light has-img"><img src="{e(p["image"])}" alt="" loading="lazy" decoding="async"></div>' if p.get("image")
             else card("<p class='c-big'>Selected Work</p>", "light", "Cover visual", "Project cover to be added"))
    info = card(f"<p class='c-big'>{e(p['title'])}</p><p class='c-role'>{e(p['category'])}</p>", "dark", "Project " + p["n"], p.get("cta") or "Case Study Coming Soon")
    s = [f'<section class="sec" id="overview" aria-label="Overview"><div class="wide reveal"><div class="pair">{cover}{info}</div>'
         f'<div class="copy wide-copy"><h2 class="sec-title">Project overview</h2>' + (f"<p>{e(p['overview'])}</p>" if p.get("overview") else '<p class="meta">Project Details to Be Added</p>') +
         f'<p class="state"><i class="dot" aria-hidden="true"></i>{e(p.get("cta") or "Case Study Coming Soon")}</p></div></div></section>']
    s.append('<section class="sec" id="details" aria-label="Project details"><div class="entries text">'
             + blk("Company or client", p.get("client")) + blk("Project category", p["category"]) + blk("My role", p.get("role")) + blk("Project duration", p.get("duration")) + '</div></section>')
    s.append(wide("challenge", "Design challenge", p.get("challenge")))
    s.append(wide("solution", "Solution summary", p.get("solution")))
    s.append(wide("casestudy", "Case study", p.get("case") if isinstance(p.get("case"), str) else "", "Case study content to be added"))
    s.append(wide("outcomes", "Project outcomes", p.get("outcome"), "To be added when available"))
    s.append(more_work(p["id"]))
    sub = [("overview", "Overview"), ("details", "Details"), ("challenge", "Challenge"), ("solution", "Solution"), ("casestudy", "Case study"), ("outcomes", "Outcomes"), ("more", "More work")]
    head = f'<header class="page-head"><p class="eyebrow">Selected Work · {e(p["category"])}</p><h1 class="page-title long">{e(p["title"])}</h1><p class="page-intro">Project Details to Be Added</p></header>'
    return head, "".join(s), sub

def project_pages():
    pages = {}
    for p in PROJECTS:
        head, secs, sub = case_page(p) if p.get("status") == "featured" else placeholder_page(p)
        body = f'<main id="main" class="inner">{head}<div class="sections">{secs}</div></main>'
        pages[p["id"]] = shell(p["id"], f'{p["title"]} — Sufian Sobri', p.get("overview") or f'{p["category"]}: case study coming soon.', body, sub)
    return pages

# ------------------------------------------------------------------ contact
def contact():
    resume = P["resume"] or f"mailto:{P['email']}?subject=R%C3%A9sum%C3%A9%20request"
    rl = "Download résumé (PDF)" if P["resume"] else "Request résumé"
    def act(label, h, extra=""):
        return f'<li><a class="ss-action" href="{e(h)}"{extra}><span>{e(label)}</span><span aria-hidden="true">{e(label)}</span></a></li>'
    links = act("Email", "mailto:" + P["email"])
    if P["linkedin"]:
        links += act("LinkedIn", P["linkedin"], ' rel="noopener"')
    links += act(rl, resume, " download" if P["resume"] else "") + act("Call", "tel:" + P["phone_tel"])
    body = f"""<main id="main" class="home"><section class="hero" aria-labelledby="h1">
<h1 class="hero-title" id="h1">Contact</h1>
<p class="hero-subtitle">{e(C['intros']['contact'])}</p>
<a class="hero-mail" href="mailto:{P['email']}">{P['email']}</a>
<ul class="hero-links" role="list">{links}</ul>
<p class="fine">© 2026 {P['name']}. Built on the Sufian Sobri Design System.</p>
</section></main>"""
    return shell("contact", "Contact — Sufian Sobri", C["intros"]["contact"], body)

if __name__ == "__main__":
    out = {"index": home(), "journey": journey(), "capabilities": capabilities(), "contact": contact()}
    out.update(project_pages())
    for k, v in out.items():
        with open(os.path.join(ROOT, k + ".html"), "w", encoding="utf-8") as f:
            f.write(v)
    print("built", ", ".join(k + ".html" for k in out))
