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
        if n == 1:
            continue          # the Work overview is not part of the project dock
        cur = ' aria-current="page"' if n == level else ""
        items += (f'<li><a class="ld" href="{lvl_url(pid, n)}" data-level="{n}"{cur} title="Level {n - 1}: {e(long_)}{(" · " + e(p["title"])) if p and n > 1 else ""}">'
                  f'{svg(ICON[ic], 20)}<span class="ld-n" aria-hidden="true">0{n - 1}</span><span class="ld-t">{e(short)}</span>'
                  f'<span class="sr-only"> (Level {n - 1} of 3: {e(long_)})</span></a></li>')
    prev = (f'<a class="ld-arrow" href="{lvl_url(pid, level - 1)}" data-level="{level - 1}" aria-label="Previous level: {e(LEVELS[level - 2][2])}" title="Previous level">{svg(ICON["back"], 18)}</a>'
            if level > 2 else f'<span class="ld-arrow off" aria-hidden="true">{svg(ICON["back"], 18)}</span>')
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
    # The Work overview is where a level is chosen; inside a project there are three levels, numbered 1 to 3.
    ey = ("Select project" if level == 1 else f'Level 0{level - 1} of 03') + f' · {LEVELS[level - 1][2]}' + (f' · {eyebrow_extra}' if eyebrow_extra else "")
    cr = crumbs(level, p) if level > 1 else ""
    cls = "page-title" if level == 1 else "page-title long"
    return (f'<header class="page-head wk-head">{cr}<p class="eyebrow">{e(ey)}</p><h1 class="{cls}">{e(title)}</h1>'
            + (f'<p class="page-intro">{e(intro)}</p>' if intro else "") + '</header>')

def band(level, p):
    """End-of-page hand-over: previous level on the left, next level on the right."""
    pid = (p or G["PROJECTS"][0])["id"]
    arrow = svg(ICON["arrow"], 22)
    if level == 1:
        pv = ""
        nx = (f'<a class="lb next" href="{lvl_url(pid, 2)}"><span class="lb-k">Start here · Level 1</span>'
              f'<span class="lb-t">Project overview</span><i>{arrow}</i></a>')
    else:
        pv = (f'<a class="lb prev" href="{lvl_url(pid, level - 1)}"><span class="lb-k">{"Back · Select project" if level == 2 else f"Previous · Level {level - 2}"}</span>'
              f'<span class="lb-t">{e(LEVELS[level - 2][2])}</span></a>')
        if level < 4:
            nx = (f'<a class="lb next" href="{lvl_url(pid, level + 1)}"><span class="lb-k">Next · Level {level}</span>'
                  f'<span class="lb-t">{e(LEVELS[level][2])}</span><i>{arrow}</i></a>')
        else:
            nx = (f'<a class="lb next" href="work.html"><span class="lb-k">Back · Select project</span>'
                  f'<span class="lb-t">All projects</span><i>{arrow}</i></a>')
    return f'<nav class="lband reveal" aria-label="Level navigation">{pv}{nx}</nav>'

def page(key, level, p, title, desc, body, sub=None):
    attrs = f' data-work data-level="{level}"' + (f' data-project="{p["id"]}"' if p else "")
    # The level dock lives inside a project only; the Work overview (level 1) has none. A single space keeps the Work assets loading.
    return G["shell"](key, title, desc, body, sub, dock=dock(level, p) if p else " ", body_attrs=attrs)

def chips(items, cls="wk-tags"):
    return f'<ul class="{cls}" role="list">' + "".join(f"<li>{e(t)}</li>" for t in items) + "</ul>"

def img(src, alt, cls="", eager=False, size=None):
    w, h = size or webp_size(src)
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" src="{e(src)}" alt="{e(alt)}" width="{w}" height="{h}" {load} decoding="async">'

# ------------------------------------------------------------------ Level 1: all four projects
def level1():
    """Level 1: what have I worked on? A thumbnail, the kind of work, one line."""
    PR = G["PROJECTS"]
    cards = ""
    for p in PR:
        cards += (f'<li class="wk-proj" data-project="{p["id"]}"><a class="wp-main" href="{p["id"]}.html" aria-label="Open {e(p["title"])}">'
                  f'<span class="wp-media">{img(p["cover"], p["cover_alt"], "wp-img", p is PR[0])}'
                  f'<span class="wp-n">{p["n"]}</span><span class="wp-over"><span class="wc-open">Open project {svg(ICON["arrow"], 16)}</span></span></span>'
                  f'<span class="wp-cat">{e(p["category"])}</span><strong class="wp-t">{e(p["title"])}</strong>'
                  f'<span class="wp-d">{e(p["overview"])}</span></a></li>')
    grid = (f'<section id="projects" class="wk-all" aria-label="Projects"><ul class="wk-projs" role="list">{cards}</ul></section>')
    body = (f'<main id="main" class="inner wk">{head(1, None, "Work", G["C"]["intros"]["work"])}'
            f'<div class="wk-wrap">{grid}</div></main>')
    return page("work", 1, None, "Work — Sufian Sobri",
                "Five design projects by Sufian Sobri: the Be U Design System, the Be U Design Guideline, Be U Onboarding, Family Banking and Smart Spend.", body,
                [("projects", "Projects")])

def sec(sid, label, inner, cls=""):
    return f'<section id="{sid}" class="wk-sec reveal {cls}" aria-labelledby="{sid}-h"><div class="wk-sh"><h2 class="wk-h" id="{sid}-h">{e(label)}</h2></div>{inner}</section>'

# ------------------------------------------------------------------ Level 2: project overview
def stories():
    import stories as ST
    return ST.STORIES

def level2(p):
    inner, sub = stories()[p["id"]][0](p)
    body = (f'<main id="main" class="inner wk">{head(2, p, p["title"], "", p["category"])}'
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
