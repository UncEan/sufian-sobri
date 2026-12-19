#!/usr/bin/env python3
"""Builds the pages of the Block-reference portfolio from content.json.  Stdlib only:  python3 build.py
Structure follows design.block.xyz: floating capsules (mark / primary nav / theme), a single-screen home,
and inner pages = giant centred title + short intro + 2-up cards with copy beneath + a section sub-nav.
Visual identity is the Sufian Sobri Design System (tokens.css + ds-bundle.css, both unmodified)."""
import html, json, os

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
        return "index.html#about"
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
    marks = [mk("home", "SS", "SS", "index.html", "Sufian Sobri, home")]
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
        f'<li><a href="{href(k)}" data-group="{k}"' + (' aria-current="page"' if k == grp else "") + f'>{t}</a></li>' for k, t in NAV)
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
<link rel="stylesheet" href="assets/css/site.css">
<link rel="stylesheet" href="assets/css/components.css">
<link rel="stylesheet" href="assets/css/story.css">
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
<script src="assets/js/site.js" defer></script>
<script src="assets/js/components.js" defer></script>
<script src="assets/js/story.js" defer></script>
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

def hero_scene():
    """Opening scene: the statement is set in giant type behind a portrait that stands on the floor line.
    Hover (or tap, or Enter) on the portrait pulls focus: the type and the HUD blur, the XP orb swells."""
    src, alt, ph, (iw, ih) = portrait()
    arrow = '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 2.5v11M3.5 9L8 13.5 12.5 9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return (f'<section class="hero2" aria-labelledby="h1" data-hero{" data-placeholder" if ph else ""}>'
            f'<div class="h-orb" aria-hidden="true"><i></i></div>'
            f'<div class="h-type" aria-hidden="true"><span class="w-ux">UX</span><span class="w-meets">meets</span><span class="w-xp">XP.</span></div>'
            f'<button class="h-portrait" type="button" aria-pressed="false" aria-label="Bring the portrait into focus">'
            f'<img src="{e(src)}" alt="{e(alt)}" width="{iw}" height="{ih}" decoding="async" fetchpriority="high"></button>'
            f'<div class="h-hud"><h1 class="h-name" id="h1">{e(P["name"])}<span class="vh"> \u2014 UX meets XP</span></h1>'
            f'<a class="h-start" href="#profile"><span>Press start</span><i aria-hidden="true">{arrow}</i></a></div></section>')

def story_section():
    """Chapter 01 (the player) and chapter 02 (the journey) as ONE scene.
    The character, the floor line and the lime orb are shared: scrolling lowers the floor into the career path,
    the character shrinks and walks onto the selected stage. Flat (stacked) layout on phones, tablets and reduced motion."""
    PR, ST = C["profile"], C["stages"]
    cur = next(i for i, s in enumerate(ST) if s["state"] == "current")
    src, alt, ph, (iw, ih) = portrait()
    arrow = '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 2.5v11M3.5 9L8 13.5 12.5 9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    attrs = ""
    for i, a in enumerate(PR["attributes"]):
        on = i == PR["current"]
        attrs += (f'<li class="st-attr{" on" if on else ""}"><h3><button type="button" class="st-ab" id="sab{i}" aria-expanded="{str(on).lower()}" aria-controls="sa{i}">'
                  f'<span class="st-an">{i + 1:02d}</span><span class="st-al">{e(a["label"])}</span><span class="st-ak">{e(a["kicker"])}</span><i aria-hidden="true"></i></button></h3>'
                  f'<div class="st-at" id="sa{i}" role="region" aria-labelledby="sab{i}"><p>{e(a["text"])}</p></div></li>')
    nodes, panels = "", ""
    for i, s in enumerate(ST):
        sel = i == cur
        nodes += (f'<li style="--i:{i}" role="presentation"><button class="nd{" next" if s["state"] == "next" else ""}" role="tab" id="jt{i}" aria-controls="jp{i}" '
                  f'aria-selected="{str(sel).lower()}" tabindex="{0 if sel else -1}" type="button" data-no="{s["no"]}">'
                  f'<span class="nd-dot">{s["no"]}</span><span class="nd-lbl">{e(s["short"])}</span></button></li>')
        blocks = "".join(f'<div><h4>{e(bk["h"])}</h4><ul>' + "".join(f"<li>{e(x)}</li>" for x in bk["items"]) + "</ul></div>" for bk in s["blocks"])
        skills = "".join(f"<li>{e(k)}</li>" for k in s["skills"])
        panels += (f'<article class="st-panel{" on" if sel else ""}" role="tabpanel" id="jp{i}" aria-labelledby="jt{i}">'
                   f'<div class="sp-a"><p class="sp-kick">Stage {s["no"]} \u00b7 {e(C["eras"][s["era"]][0])}</p><h3 class="sp-org">{e(s["org"])}</h3>'
                   f'<p class="sp-role">{e(s["role"])}</p><p class="sp-when">{e(s["when"])}</p><p class="sp-sum">{e(s["summary"])}</p></div>'
                   f'<div class="sp-b">{blocks}</div><div class="sp-c"><h4>Skills gained</h4><ul role="list">{skills}</ul></div></article>')
    total = ST[-1]["no"]
    img = f'<img src="{e(src)}" alt="" width="{iw}" height="{ih}" decoding="async" loading="lazy">'
    return (f'<section class="story" id="profile" data-story data-cur="{cur}" aria-labelledby="st-title">'
            f'<span class="st-anchor" id="journey"></span><div class="st-stage">'
            f'<div class="st-line" aria-hidden="true"></div>'
            f'<div class="st-char" aria-hidden="true"><span class="st-orb"></span>{img}</div>'
            # chapter 01
            f'<div class="st-p"><p class="st-chap"><span>01</span>The player</p>'
            f'<h2 class="st-title" id="st-title">Player profile</h2>'
            f'<p class="st-role">{e(PR["role"])}</p><p class="st-line-t">{e(PR["line"])}</p>'
            f'<p class="st-fact">{e(P["name"])} \u00b7 {e(PR["location"])} \u00b7 {e(PR["level"])} since {e(PR["since"])}</p>'
            f'<ul class="st-attrs" role="list">{attrs}</ul>'
            f'<button type="button" class="st-go" data-to="1"><span>Continue to the journey</span><i aria-hidden="true">{arrow}</i></button></div>'
            # the walk between the chapters (flat layout only)
            f'<div class="st-conn" aria-hidden="true"><i></i></div>'
            # chapter 02
            f'<div class="st-j"><div class="st-jh"><div><p class="st-chap"><span>02</span>The journey</p>'
            f'<h2 class="st-title st-jt"><span class="st-avatar" aria-hidden="true">{img}</span>How I got here</h2></div>'
            f'<div class="st-jr"><p class="st-intro">{e(C["intros"]["journey"])}</p><div class="st-ctl">'
            f'<span class="st-count" aria-live="polite">Stage <b data-count>{ST[cur]["no"]}</b> of {total}</span>'
            f'<button type="button" class="st-btn" data-prev aria-label="Previous stage">\u2190</button><button type="button" class="st-btn" data-next aria-label="Next stage">\u2192</button>'
            f'<button type="button" class="st-back" data-to="0">Back to the player</button></div></div></div>'
            f'<ul class="st-track" role="tablist" aria-label="Career stages" style="--sel:{cur}">{nodes}</ul>'
            f'<div class="st-pw" tabindex="0" role="region" aria-label="Stage detail">{panels}</div>'
            f'<p class="st-foot"><a class="more" href="journey.html">Full journey and milestones</a></p></div>'
            # chapter progress (pinned layout only)
            f'<nav class="st-prog" aria-label="Chapters"><button type="button" data-to="0" aria-current="true"><b>01</b> The player</button>'
            f'<span class="st-pbar" aria-hidden="true"><i></i></span><button type="button" data-to="1"><b>02</b> The journey</button></nav>'
            f'</div></section>')

# ------------------------------------------------------------------ home + about (one continuous page)
def home():
    H, A = C["hero"], C["about"]
    chevron = '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 6l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    wide = lambda sid, label, title, body: (f'<section class="sec" id="{sid}" aria-label="{e(label)}"><div class="wide reveal"><div class="copy wide-copy">'
                                            f'<h2 class="sec-title">{e(title)}</h2>{body}</div></div></section>')
    secs = [wide("now", "Now", "Now", paras(A["now"])),
            skills_block()]
    side = "Outside work: " + ", ".join(e(s) for s in A["sidequests"][:-1]) + " and " + e(A["sidequests"][-1]) + "."
    def act(label, h):
        return f'<li><a class="ss-action" href="{h}"><span>{e(label)}</span><span aria-hidden="true">{e(label)}</span></a></li>'
    links = act("Journey", "journey.html") + act("Capabilities", "capabilities.html") + act("Contact", "contact.html")
    secs.append(f'<section class="sec" id="next" aria-label="Next chapter"><div class="wide reveal"><div class="copy wide-copy"><h2 class="sec-title">Next chapter</h2>'
                f'<p>{e(A["ambition"])}</p><p class="meta">{side}</p><ul class="more-links" role="list" aria-label="{e(A["more"])}">{links}</ul></div></div></section>')
    about_html = (f'<section class="inner about-flow" id="about" aria-labelledby="about-title"><header class="page-head"><h2 class="page-title" id="about-title">About me</h2>'
                  f'<p class="page-intro">{e(A["intro"])}</p></header><div class="sections">{"".join(secs)}</div></section>')
    sub = [("journey", "Journey"), ("now", "Now"), ("skills", "Skills"), ("next", "Next")]
    body = f'<main id="main">{hero_scene()}{story_section()}{about_html}</main>'
    return shell("home", "Sufian Sobri — Product designer · UX meets XP",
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
    rl = "Download résumé" if P["resume"] else "Request résumé"
    def act(label, h, extra=""):
        return f'<li><a class="ss-action" href="{e(h)}"{extra}><span>{e(label)}</span><span aria-hidden="true">{e(label)}</span></a></li>'
    links = act("Email", "mailto:" + P["email"])
    if P["linkedin"]:
        links += act("LinkedIn", P["linkedin"], ' rel="noopener"')
    links += act(rl, resume) + act("Call", "tel:" + P["phone_tel"])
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
