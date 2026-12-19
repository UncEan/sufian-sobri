"""Work portfolio: four connected levels per project.  Imported by build.py (python3 build.py), stdlib only.

  Level 1  work.html                 Portfolio overview   (the four projects)
  Level 2  project-N.html            Project overview     (understand the project)
  Level 3  project-N-case.html       Case study           (understand the design process)
  Level 4  project-N-details.html    Detailed exploration (inspect the actual design work)

Five independent projects (content.json -> projects.items for the facts; stories.py for the storytelling). Each project has its own builder per
level, so every project tells its own story with its own composition on shared components. Nothing is invented: a short source gives a short page."""
import html, os, re, struct

e = html.escape
G = {}          # build.py's globals (shell, PROJECTS, C, ...), set by init()

def init(g):
    G.update(g)

ROOT = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ small helpers
def webp_size(rel):
    """(width, height) of a .webp from its header, so images reserve their space before they load."""
    try:
        with open(os.path.join(ROOT, rel), "rb") as f:
            d = f.read(40)
        k = d[12:16]
        if k == b"VP8 ":
            return struct.unpack("<HH", d[26:30])[0] & 0x3FFF, struct.unpack("<HH", d[26:30])[1] & 0x3FFF
        if k == b"VP8L":
            b = struct.unpack("<I", d[21:25])[0]
            return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
        if k == b"VP8X":
            return (d[24] | d[25] << 8 | d[26] << 16) + 1, (d[27] | d[28] << 8 | d[29] << 16) + 1
    except OSError:
        pass
    return 2000, 1250

def svg(body, size=20, cls=""):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{body}</svg>')

ICON = {
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/>',
    "layout": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 9.5h18M9.5 9.5V20"/>',
    "layers": '<path d="M12 3.5l9 4.8-9 4.8-9-4.8z"/><path d="M3 12.2l9 4.8 9-4.8M3 16.2l9 4.8 9-4.8"/>',
    "components": '<path d="M12 2.6l3.4 3.4L12 9.4 8.6 6zM12 14.6l3.4 3.4-3.4 3.4-3.4-3.4zM5.6 8.6L9 12l-3.4 3.4L2.2 12zM18.4 8.6L21.8 12l-3.4 3.4-3.4-3.4z"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.6 8.4l-2 5.2-5.2 2 2-5.2z"/>',
    "screen": '<rect x="3.5" y="4" width="17" height="12" rx="2.5"/><path d="M8 20h8M12 16v4"/>',
    "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.5 1.1 1.3 1.1 2.1v.1h5v-.1c0-.8.4-1.6 1.1-2.1A6 6 0 0 0 12 3z"/>',
    "cursor": '<path d="M5 4l13.5 5.6-5.7 2.1L10.5 17.5z"/>',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    "system": '<path d="M12 2.6l3.4 3.4L12 9.4 8.6 6zM12 14.6l3.4 3.4-3.4 3.4-3.4-3.4zM5.6 8.6L9 12l-3.4 3.4L2.2 12zM18.4 8.6L21.8 12l-3.4 3.4-3.4-3.4z"/>',
    "people": '<circle cx="9" cy="8.5" r="3"/><circle cx="17" cy="9.5" r="2.4"/><path d="M3.5 19c.5-3.2 2.8-5 5.5-5s5 1.8 5.5 5M15.5 14.2c2.4-.5 4.6.9 5 4.3"/>',
    "handoff": '<path d="M4 12h12M11 6l6 6-6 6"/><path d="M20.5 5v14"/>',
    "arrow": '<path d="M4 12h15M13 6l6 6-6 6"/>',
    "back": '<path d="M20 12H5M11 6l-6 6 6 6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "minus": '<path d="M5 12h14"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "reset": '<path d="M4 12a8 8 0 1 0 2.6-5.9M4 4v4.5h4.5"/>',
    "product": '<rect x="4" y="3.5" width="16" height="17" rx="3"/><path d="M8 8.5h8M8 12.5h8M8 16.5h4"/>',
    "building": '<path d="M4 20.5h16M6 20.5V9l6-5 6 5v11.5M10 20.5v-5h4v5"/>',
    "user": '<circle cx="12" cy="8.5" r="3.6"/><path d="M5 20c.6-3.6 3.5-5.6 7-5.6s6.4 2 7 5.6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
}

LEVELS = [
    (1, "Portfolio", "Portfolio overview", "grid", "Discover projects"),
    (2, "Overview", "Project overview", "layout", "Understand the project"),
    (3, "Case study", "Project case study", "layers", "Understand the design process"),
    (4, "Details", "Detailed exploration", "components", "Inspect the actual design work"),
]

def lvl_url(pid, n):
    return {1: "work.html", 2: f"{pid}.html", 3: f"{pid}-case.html", 4: f"{pid}-details.html"}[n]

def attr(name, val):
    return f' {name}="{val}"'

def title_of(p):
    return p["title"]

# ------------------------------------------------------------------ shared navigation
def dock(level, p):
    """Persistent four-level navigation: one identifiable icon per level, current level marked, previous / next at the ends."""
    pid = (p or G["PROJECTS"][0])["id"]
    items = ""
    for n, short, long_, ic, purpose in LEVELS:
        cur = ' aria-current="page"' if n == level else ""
        items += (f'<li><a class="ld" href="{lvl_url(pid, n)}" data-level="{n}"{cur} title="Level {n}: {e(long_)}{(" · " + e(p["title"])) if p and n > 1 else ""}">'
                  f'{svg(ICON[ic], 20)}<span class="ld-n" aria-hidden="true">0{n}</span><span class="ld-t">{e(short)}</span>'
                  f'<span class="sr-only"> (Level {n} of 4: {e(long_)})</span></a></li>')
    prev = (f'<a class="ld-arrow" href="{lvl_url(pid, level - 1)}" data-level="{level - 1}" aria-label="Previous level: {e(LEVELS[level - 2][2])}" title="Previous level">{svg(ICON["back"], 18)}</a>'
            if level > 1 else f'<span class="ld-arrow off" aria-hidden="true">{svg(ICON["back"], 18)}</span>')
    nxt = (f'<a class="ld-arrow" href="{lvl_url(pid, level + 1)}" data-level="{level + 1}" aria-label="Next level: {e(LEVELS[level][2])}" title="Next level">{svg(ICON["arrow"], 18)}</a>'
           if level < 4 else f'<span class="ld-arrow off" aria-hidden="true">{svg(ICON["arrow"], 18)}</span>')
    lab = f'Levels of {p["title"]}' if p else "Portfolio levels"
    return f'<nav class="ldock" aria-label="{e(lab)}">{prev}<ol class="ld-list">{items}</ol>{nxt}</nav>'

def crumbs(level, p):
    t = [f'<a href="work.html">Work</a>']
    if p:
        if level == 2:
            t.append(f'<span aria-current="page">{e(title_of(p))}</span>')
        else:
            t.append(f'<a href="{p["id"]}.html">{e(title_of(p))}</a>')
            t.append(f'<span aria-current="page">{e(LEVELS[level - 1][2])}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<i aria-hidden="true">/</i>'.join(t) + '</nav>'

def head(level, p, title, intro, eyebrow_extra=""):
    ey = f'Level 0{level} of 04 · {LEVELS[level - 1][2]}' + (f' · {eyebrow_extra}' if eyebrow_extra else "")
    cr = crumbs(level, p) if level > 1 else ""
    cls = "page-title" if level == 1 else "page-title long"
    return (f'<header class="page-head wk-head">{cr}<p class="eyebrow">{e(ey)}</p><h1 class="{cls}">{e(title)}</h1>'
            f'<p class="page-intro">{e(intro)}</p></header>')

def band(level, p):
    """End-of-page hand-over: previous level on the left, next level on the right."""
    pid = (p or G["PROJECTS"][0])["id"]
    arrow = svg(ICON["arrow"], 22)
    if level == 1:
        pv = ""
        nx = (f'<a class="lb next" href="{lvl_url(pid, 2)}"><span class="lb-k">Start here · Level 2</span>'
              f'<span class="lb-t">Project overview</span><i>{arrow}</i></a>')
    else:
        pv = (f'<a class="lb prev" href="{lvl_url(pid, level - 1)}"><span class="lb-k">Previous · Level {level - 1}</span>'
              f'<span class="lb-t">{e(LEVELS[level - 2][2])}</span></a>')
        if level < 4:
            nx = (f'<a class="lb next" href="{lvl_url(pid, level + 1)}"><span class="lb-k">Next · Level {level + 1}</span>'
                  f'<span class="lb-t">{e(LEVELS[level][2])}</span><i>{arrow}</i></a>')
        else:
            nx = (f'<a class="lb next" href="work.html"><span class="lb-k">Back to Level 1</span>'
                  f'<span class="lb-t">All projects</span><i>{arrow}</i></a>')
    return f'<nav class="lband reveal" aria-label="Level navigation">{pv}{nx}</nav>'

def page(key, level, p, title, desc, body, sub=None):
    attrs = f' data-work data-level="{level}"' + (f' data-project="{p["id"]}"' if p else "")
    return G["shell"](key, title, desc, body, sub, dock=dock(level, p), body_attrs=attrs)

def chips(items, cls="wk-tags"):
    return f'<ul class="{cls}" role="list">' + "".join(f"<li>{e(t)}</li>" for t in items) + "</ul>"

def img(src, alt, cls="", eager=False, size=None):
    w, h = size or webp_size(src)
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" src="{e(src)}" alt="{e(alt)}" width="{w}" height="{h}" {load} decoding="async">'

# ------------------------------------------------------------------ Level 1: all four projects
def level1():
    PR = G["PROJECTS"]
    cards = ""
    for p in PR:
        pills = "".join(f'<span>{svg(ICON[ic], 14)}{e(sh)}</span>' for n, sh, lg, ic, pu in LEVELS[1:])
        if p["cover"]:
            media = img(p["cover"], p["cover_alt"], "wp-img", p is PR[0])
        else:
            media = f'<span class="wp-type" aria-hidden="true"><span>Bank = information provider</span><i></i><b>Bank = financial decision partner</b></span>'
        cards += (f'<li class="wk-proj" data-project="{p["id"]}"><a class="wp-main" href="{p["id"]}.html" aria-label="Open {e(p["title"])}">'
                  f'<span class="wp-media">{media}'
                  f'<span class="wp-n">{p["n"]}</span><span class="wp-over"><span class="wc-pills">{pills}</span><span class="wc-open">Open project {svg(ICON["arrow"], 16)}</span></span></span>'
                  f'<span class="wp-cat">{e(p["category"])}</span><strong class="wp-t">{e(p["title"])}</strong>'
                  f'<span class="wp-d">{e(p["overview"])}</span></a>'
                  f'{chips(p["tags"])}'
                  f'<div class="wp-go"><a class="wk-btn solid sm" href="{p["id"]}.html">Overview{svg(ICON["arrow"], 16)}</a>'
                  f'<a class="wk-btn sm" href="{p["id"]}-case.html">Case study</a><a class="wk-btn sm" href="{p["id"]}-details.html">Details</a></div></li>')
    grid = (f'<section id="projects" class="wk-all" aria-labelledby="all-t"><div class="wk-sh"><h2 class="wk-h" id="all-t">Five projects</h2>'
            f'<p class="wk-sub">Each one is its own story, with its own overview, case study and details.</p></div>'
            f'<ul class="wk-projs" role="list">{cards}</ul></section>')
    guide = ""
    for n, short, long_, ic, purpose in LEVELS:
        cur = n == 1
        guide += (f'<li><div class="wk-lv{" cur" if cur else ""}"><span class="wk-lv-ic">{svg(ICON[ic], 24)}</span><span class="wk-lv-n">Level 0{n}</span>'
                  f'<strong>{e(long_)}</strong><span class="wk-lv-p">{e(purpose)}</span>'
                  f'<span class="wk-lv-go">{"You are here" if cur else "Inside every project"}</span></div></li>')
    levels = (f'<section class="wk-levels reveal" aria-labelledby="lv-t"><div class="wk-sh"><h2 class="wk-h" id="lv-t">How each project is explored</h2>'
              f'<p class="wk-sub">Open a project, then use the icons at the bottom of the screen to move between its overview, case study and details.</p></div>'
              f'<ol class="wk-lvs" role="list">{guide}</ol></section>')
    body = (f'<main id="main" class="inner wk">{head(1, None, "Work", G["C"]["intros"]["work"])}'
            f'<div class="wk-wrap">{grid}{levels}</div></main>')
    return page("work", 1, None, "Work — Sufian Sobri",
                "Five design projects by Sufian Sobri: the Be U Design System, the Be U Design Guideline, Be U Onboarding 2.0, Family Banking and Smart Spend.", body,
                [("projects", "Projects")])

# ------------------------------------------------------------------ block renderers (shared by Levels 2-4)
def sec(sid, label, inner, cls=""):
    return f'<section id="{sid}" class="wk-sec reveal {cls}" aria-labelledby="{sid}-h"><div class="wk-sh"><h2 class="wk-h" id="{sid}-h">{e(label)}</h2></div>{inner}</section>'

def pend(t, hint="To be added"):
    return f'<article class="wk-pend"><h3>{e(t)}</h3><p>{e(hint)}</p></article>'

def shot_of(p, name):
    for t in p["l4"]["tabs"]:
        for s in t["screens"]:
            if s["img"].endswith("/" + name + ".webp"):
                return s["img"], s["alt"], s["t"]
    return "", "", ""

def tab_first(p, tid):
    t = next(t for t in p["l4"]["tabs"] if t["id"] == tid)
    s = t["screens"][0]
    return s["img"], s["alt"], s["t"]

def preview(src, alt, cap, group):
    w2, h2 = webp_size(src)
    return (f'<figure class="fx"><a class="fx-a" href="{e(src)}" data-lb data-lb-group="{group}" data-caption="{e(cap)}">'
            f'<img class="fx-img" src="{e(src)}" alt="{e(alt)}" width="{w2}" height="{h2}" loading="lazy" decoding="async"></a>'
            f'<figcaption class="fx-cap">{e(cap)}</figcaption></figure>')

def cmp_(ch, co):
    return (f'<div class="wk-cmp"><div class="wk-cmp-a"><p class="wk-k">The challenge</p><p>{e(ch)}</p></div>'
            f'<div class="wk-cmp-arrow" aria-hidden="true">{svg(ICON["arrow"], 22)}</div>'
            f'<div class="wk-cmp-b"><p class="wk-k">What I designed</p><p>{e(co)}</p></div></div>')

def b_text(p, b):
    inner = (f'<div class="wk-two"><div class="wk-text">{"".join(f"<p>{e(x)}</p>" for x in b["paras"])}</div>'
             f'<div class="wk-prod"><p class="wk-k">{e(b["aside"]["title"])}</p><ul role="list">{"".join(f"<li>{e(x)}</li>" for x in b["aside"]["list"])}</ul></div></div>')
    return sec(b["id"], b["label"], inner)

def b_roles(p, b):
    items = "".join(f'<li class="wk-role">{svg(ICON[ic], 22)}<h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d, ic in b["items"])
    return sec(b["id"], b["label"], f'<p class="wk-lead">{e(b["lead"])}</p><ul class="wk-roles" role="list">{items}</ul><p class="wk-note">{e(b["note"])}</p>')

def b_guides(p, b):
    items = "".join(f'<li class="wk-role">{svg(ICON[ic], 22)}<h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d, ic in b["items"])
    return sec(b["id"], b["label"], f'<ul class="wk-roles" role="list">{items}</ul>')

def b_cards(p, b):
    items = "".join(f'<li class="wk-ch"><span class="wk-ch-n">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(b["items"], 1))
    return sec(b["id"], b["label"], f'<ol class="wk-chs" role="list">{items}</ol>')

def b_tiles(p, b):
    items = "".join(f'<li class="wk-ins"><span class="wk-ch-n">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(b["items"], 1))
    return sec(b["id"], b["label"], f'<ul class="wk-inss two" role="list">{items}</ul>')

def b_highlights(p, b):
    hl = "".join(
        f'<li class="wk-hl"><a href="{p["id"]}-details.html#{h["tab"]}"><span class="wk-hl-img">{img(h["thumb"], "", size=None)}</span>'
        f'<span class="wk-hl-t"><strong>{e(h["title"])}</strong><span>{e(h["line"])}</span></span>'
        f'<span class="wk-hl-go">View screens {svg(ICON["arrow"], 16)}</span></a></li>' for h in b["items"])
    return sec(b["id"], b["label"], f'<ul class="wk-hls n{len(b["items"])}" role="list">{hl}</ul>')

def b_show(p, b):
    return sec(b["id"], b["label"],
               f'<a class="wk-show" href="{e(b["img"])}" data-lb data-lb-group="show" data-caption="{e(b["alt"])}">{img(b["img"], b["alt"])}'
               f'<span class="wk-zoom">{svg(ICON["plus"], 16)}Enlarge</span></a><p class="wk-note">{e(b["text"])}</p>')

def b_quiet(p, b):
    notes = "".join(f"<li>{e(x)}</li>" for x in b["list"])
    lead = f'<p>{e(b["lead"])}</p>' if b.get("lead") else ""
    return sec(b["id"], b["label"], f'<div class="wk-quiet">{lead}<ul role="list">{notes}</ul></div>')

def b_pending(p, b):
    return sec(b["id"], b["label"], f'<p class="wk-lead">{e(b["lead"])}</p><div class="wk-pends">{"".join(pend(t) for t in b["list"])}</div>')

def b_statement(p, b):
    return sec(b["id"], b["label"], f'<div class="wk-statement"><p>{b["text"]}</p><p class="two">{e(b["sub"])}</p></div>')

def b_insights(p, b):
    ins = "".join(f'<li class="wk-ins"><span class="wk-ch-n">{n}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for n, t, d in b["items"])
    shaped = "".join(f"<li>{e(x)}</li>" for x in b["shaped"])
    return sec(b["id"], b["label"],
               f'<div class="wk-who"><p class="wk-k">Interviews with</p>{chips(b["who"], "wk-tags big")}</div>'
               f'<p class="wk-k">{e(b["gaps"])}</p><ul class="wk-inss two" role="list">{ins}</ul>'
               f'<div class="wk-shaped"><p class="wk-k">What the research shaped</p><ul role="list">{shaped}</ul></div>')

def b_components(p, b):
    comps = "".join(f"<li>{e(c)}</li>" for c in b["list"])
    sp = "".join(f'<li style="--s:{n}px"><i></i><span>{n}</span></li>' for n in b["spacing"])
    return sec(b["id"], b["label"],
               f'<p class="wk-lead">{e(b["lead"])}</p><div class="wk-two sys"><div><p class="wk-k">Components</p><ul class="wk-comps" role="list">{comps}</ul></div>'
               f'<div><p class="wk-k">Spacing scale, in pixels</p><ol class="wk-sp" role="list">{sp}</ol><p class="wk-note">{e(b["note"])}</p></div></div>')

def b_track(p, b):
    cards = "".join(f'<li class="wk-step"><span class="wk-step-n">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(b["steps"], 1))
    n = len(b["steps"])
    return (f'<section id="{b["id"]}" class="wk-sec reveal" aria-labelledby="{b["id"]}-h"><div class="wk-sh split"><h2 class="wk-h" id="{b["id"]}-h">{e(b["label"])}</h2>'
            f'<div class="wk-trk-ctl" aria-label="Scroll the steps"><button type="button" class="wk-rnd" data-trk="-1" aria-label="Previous step">{svg(ICON["back"], 18)}</button>'
            f'<button type="button" class="wk-rnd" data-trk="1" aria-label="Next step">{svg(ICON["arrow"], 18)}</button></div></div>'
            f'<div class="wk-trk" data-track tabindex="0" aria-label="{n} steps. Scroll sideways."><ol role="list">{cards}</ol></div></section>')

def b_pipeline(p, b):
    pipe = "".join(f'<li><span>{i}</span>{e(x)}</li>' for i, x in enumerate(b["steps"], 1))
    return sec(b["id"], b["label"], f'<ol class="wk-pipe" role="list">{pipe}</ol><p class="wk-note">{e(b["note"])}</p>')

def b_feature(p, b):
    """A flow with clickable steps that preview the matching screen, plus the challenge and what was designed."""
    fl = b["flow"]
    first = None
    stps = ""
    for s in fl["steps"]:
        if s.get("shot"):
            src, alt, cap = shot_of(p, s["shot"])
            if first is None:
                first = (src, alt, cap)
            stps += f'<li><button type="button" class="fs" data-src="{e(src)}" data-alt="{e(alt)}" data-caption="{e(cap)}" aria-pressed="{"true" if first[0] == src and first[2] == cap and not stps else "false"}">{e(s["t"])}</button></li>'
        else:
            stps += f'<li><span class="fs plain">{e(s["t"])}</span></li>'
    first = first or tab_first(p, b["tab"])
    st = f'<p class="wk-k">{e(fl["states_label"])}</p>' + chips(fl["states"], "wk-tags warn") if fl.get("states") else ""
    hint = '<p class="wk-sub">Select a step to preview its screen.</p>'
    diagram = f'<div class="flow"><p class="wk-k">{e(fl["label"])}</p><ol class="fl" role="list">{stps}</ol>{hint}{st}</div>'
    return (f'<section id="{b["id"]}" class="wk-sec wk-feature reveal" aria-labelledby="{b["id"]}-h"><div class="wk-fx-copy">'
            f'<h2 class="wk-h" id="{b["id"]}-h">{e(b["label"])}</h2><p class="wk-lead">{e(b["desc"])}</p>{diagram}{cmp_(b["challenge"], b["contribution"])}'
            f'<p><a class="wk-link" href="{p["id"]}-details.html#{b["tab"]}">Inspect these screens {svg(ICON["arrow"], 16)}</a></p></div>'
            f'{preview(*first, "fx-" + b["id"])}</section>')

def b_incontext(p, b):
    src, alt, cap = tab_first(p, b["tab"])
    diagram = f'<div class="flow"><p class="wk-k">{e(b["chips_label"])}</p>{chips(b["chips"], "wk-tags big")}</div>'
    return (f'<section id="{b["id"]}" class="wk-sec wk-feature reveal" aria-labelledby="{b["id"]}-h"><div class="wk-fx-copy">'
            f'<h2 class="wk-h" id="{b["id"]}-h">{e(b["label"])}</h2><p class="wk-lead">{e(b["desc"])}</p>{diagram}{cmp_(b["challenge"], b["contribution"])}'
            f'<p><a class="wk-link" href="{p["id"]}-details.html#{b["tab"]}">Inspect this screen {svg(ICON["arrow"], 16)}</a></p></div>'
            f'{preview(src, alt, cap, "fx-" + b["id"])}</section>')

def b_practice(p, b):
    out = ""
    for i, it in enumerate(b["items"], 1):
        src, alt, cap = shot_of(p, it["shot"])
        out += (f'<article class="wk-feature wk-pr"><div class="wk-fx-copy"><p class="wk-k">{i:02d} · {e(it["principle"])}</p><h3 class="wk-h3">{e(it["title"])}</h3>'
                f'{cmp_(it["challenge"], it["contribution"])}</div>{preview(src, alt, cap, "pr-" + b["id"])}</article>')
    return sec(b["id"], b["label"], f'<div class="wk-prs">{out}</div>')

BLOCKS = {"text": b_text, "roles": b_roles, "guides": b_guides, "cards": b_cards, "tiles": b_tiles, "highlights": b_highlights, "show": b_show,
          "quiet": b_quiet, "pending": b_pending, "statement": b_statement, "insights": b_insights, "components": b_components,
          "track": b_track, "pipeline": b_pipeline, "feature": b_feature, "incontext": b_incontext, "practice": b_practice}

def run(p, blocks):
    html_ = "".join(BLOCKS[b["type"]](p, b) for b in blocks)
    SHORT = {"problem": "Problem", "research": "Research", "standards": "Standards", "practice": "In practice", "handoff": "Handoff", "todo": "To add",
             "outcome": "Outcomes", "components": "Components", "process": "Process", "incontext": "In context", "referral": "Journey", "onboarding": "Flow",
             "dashboard": "Dashboard", "ux": "UX", "context": "Context", "role": "Role", "challenges": "Challenges", "highlights": "Screens",
             "showcase": "Applied", "guides": "Standards", "system": "System", "notes": "Notes"}
    sub = [(b["id"], SHORT.get(b["id"], b["label"])) for b in blocks]
    return html_, sub

# ------------------------------------------------------------------ Level 2: project overview
def stories():
    import stories as ST
    return ST.STORIES

def level2(p):
    inner, sub = stories()[p["id"]][0](p)
    body = (f'<main id="main" class="inner wk">{head(2, p, p["title"], p["overview"], p["category"])}'
            f'<div class="wk-wrap">{inner}{band(2, p)}</div></main>')
    return page(p["id"], 2, p, f'{p["title"]} — Sufian Sobri', p["overview"], body, sub)

# ------------------------------------------------------------------ Level 3: case study
def level3(p):
    inner, sub = stories()[p["id"]][1](p)
    body = (f'<main id="main" class="inner wk">{head(3, p, p["title"], p["intro3"], "Case study")}'
            f'<div class="wk-wrap">{inner}{band(3, p)}</div></main>')
    return page(p["id"] + "-case", 3, p, f'{p["title"]}: case study — Sufian Sobri', f'Case study: {p["overview"]}', body, sub)

# ------------------------------------------------------------------ Level 4: detailed exploration
def gallery_panel(p, t, first, single):
    shots = ""
    for s in t["screens"]:
        w_, h_ = webp_size(s["img"])
        pins = notes = ""
        for i, pn in enumerate(s["pins"], 1):
            pins += f'<button type="button" class="pin" style="left:{pn["x"]}%;top:{pn["y"]}%" data-note="{e(pn["t"])}" aria-label="Annotation {i}: {e(pn["t"])}">{i}</button>'
            notes += f"<li>{e(pn['t'])}</li>"
        det = (f'<details class="shot-notes"><summary>Annotations <b>{len(s["pins"])}</b></summary><ol role="list">{notes}</ol></details>' if s["pins"] else "")
        shots += (f'<li class="shot" style="--ar:{w_ / h_:.4f}"><figure><div class="shot-fig"><a href="{e(s["img"])}" data-lb data-lb-group="{t["id"]}" data-caption="{e(s["n"] + " · " + s["t"])}">'
                  f'<img src="{e(s["img"])}" alt="{e(s["alt"])}" width="{w_}" height="{h_}" loading="{"eager" if first else "lazy"}" decoding="async"></a>{pins}</div>'
                  f'<figcaption><span>{e(s["n"])}</span>{e(s["t"])}</figcaption></figure>{det}</li>')
    dets = ""
    if t["details"]:
        dets = ('<div class="wk-acc"><p class="wk-k">Details</p>' + "".join(
            f'<details><summary>{e(a)}<i aria-hidden="true">{svg(ICON["plus"], 16)}</i></summary><p>{e(b)}</p></details>' for a, b in t["details"]) + "</div>")
    board = (f'<a class="wk-btn sm" href="{e(t["board"])}" data-lb data-lb-group="board-{t["id"]}" data-caption="{e(t["board_alt"])}">{svg(ICON["layout"], 16)}View original artboard</a>')
    return (f'<div id="panel-{t["id"]}" class="tabpanel" role="tabpanel" aria-labelledby="tab-{t["id"]}">'
            f'<h3 class="sr-only">{e(t["label"])}</h3>'
            f'<div class="g-tools"><span class="g-count">{len(t["screens"])} screen{"s" if len(t["screens"]) != 1 else ""}</span>{board}</div>'
            f'<ul class="shots{" one" if len(t["screens"]) == 1 else ""}{" wrap" if t.get("wrap") else ""}" role="list">{shots}</ul>{dets}</div>')

def level4(p):
    ST = stories()[p["id"]][2]
    if ST:
        inner, sub = ST(p)
        body = (f'<main id="main" class="inner wk">{head(4, p, p["title"], p["intro4"], "Details")}'
                f'<div class="wk-wrap">{inner}{band(4, p)}</div></main>')
        return page(p["id"] + "-details", 4, p, f'{p["title"]}: details — Sufian Sobri', f'Screens and design details: {p["overview"]}', body, sub)
    import stories as S2
    tabs_ = S2.L4_TABS[p["id"]](p)
    tabs = "".join(
        f'<button type="button" role="tab" id="tab-{t["id"]}" data-tab="{t["id"]}" aria-controls="panel-{t["id"]}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else attr("tabindex", "-1")}>{e(t["label"])}</button>'
        for i, t in enumerate(tabs_))
    panels = "".join(gallery_panel(p, t, i == 0, len(tabs_) == 1) for i, t in enumerate(tabs_))
    tl = f'<div class="tablist" role="tablist" aria-label="Screens">{tabs}</div>'
    gal = (f'<section id="screens" class="wk-sec reveal" aria-labelledby="screens-h"><div class="wk-sh split"><h2 class="wk-h" id="screens-h">Screens</h2>'
           f'<button type="button" class="wk-sw" data-annot aria-pressed="true"><span class="wk-sw-t" aria-hidden="true"><i></i></span>Annotations</button></div>'
           f'<div class="wk-gal annot" data-tabs>{tl}{panels}</div>'
           f'<p class="wk-sub">Select a screen to enlarge and zoom. Numbered dots point to details.</p></section>')
    body = (f'<main id="main" class="inner wk">{head(4, p, p["title"], p["intro4"], "Details")}'
            f'<div class="wk-wrap">{gal}{band(4, p)}</div></main>')
    return page(p["id"] + "-details", 4, p, f'{p["title"]}: details — Sufian Sobri', f'Screens and design details: {p["overview"]}', body, [("screens", "Screens")])

# ------------------------------------------------------------------ entry point
def pages():
    out = {"work": level1()}
    for p in G["PROJECTS"]:
        out[p["id"]] = level2(p)
        out[p["id"] + "-case"] = level3(p)
        out[p["id"] + "-details"] = level4(p)
    return out
