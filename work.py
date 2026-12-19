"""Work portfolio: four connected levels per project.  Imported by build.py (python3 build.py), stdlib only.

  Level 1  work.html                 Portfolio overview   (discover projects)
  Level 2  project-N.html            Project overview     (understand the project)
  Level 3  project-N-case.html       Case study           (understand the design process)
  Level 4  project-N-details.html    Detailed exploration (inspect the actual design work)

Content lives in content.json (projects.items[*].case for the writing, .work for the visual structure).
Projects without content (02-07) get the same four pages as honest placeholders: nothing is invented."""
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

def live(p):
    return p.get("status") == "featured"

def title_of(p):
    """Level 1 and breadcrumbs use the short title: the project name, or the category for projects still to come."""
    return p["title"] if live(p) else p["category"]

# ------------------------------------------------------------------ shared navigation
def dock(level, p):
    """Persistent four-level navigation: one identifiable icon per level, current level marked, previous / next at the ends."""
    pid = (p or G["PROJECTS"][0])["id"]
    items = ""
    for n, short, long_, ic, purpose in LEVELS:
        cur = ' aria-current="page"' if n == level else ""
        items += (f'<li><a class="ld" href="{lvl_url(pid, n)}" data-level="{n}"{cur} title="Level {n}: {e(long_)}">'
                  f'{svg(ICON[ic], 20)}<span class="ld-n" aria-hidden="true">0{n}</span><span class="ld-t">{e(short)}</span>'
                  f'<span class="sr-only"> (Level {n} of 4: {e(long_)})</span></a></li>')
    prev = (f'<a class="ld-arrow" href="{lvl_url(pid, level - 1)}" data-level="{level - 1}" aria-label="Previous level: {e(LEVELS[level - 2][2])}" title="Previous level">{svg(ICON["back"], 18)}</a>'
            if level > 1 else f'<span class="ld-arrow off" aria-hidden="true">{svg(ICON["back"], 18)}</span>')
    nxt = (f'<a class="ld-arrow" href="{lvl_url(pid, level + 1)}" data-level="{level + 1}" aria-label="Next level: {e(LEVELS[level][2])}" title="Next level">{svg(ICON["arrow"], 18)}</a>'
           if level < 4 else f'<span class="ld-arrow off" aria-hidden="true">{svg(ICON["arrow"], 18)}</span>')
    return f'<nav class="ldock" aria-label="Portfolio levels">{prev}<ol class="ld-list">{items}</ol>{nxt}</nav>'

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
        nx = (f'<a class="lb next" href="{lvl_url(pid, 2)}" data-lvl="2"><span class="lb-k">Start here · Level 2</span>'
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

# ------------------------------------------------------------------ Level 1
def level1():
    PR = G["PROJECTS"]
    f = PR[0]
    w = f["work"]
    thumbs = [("Overview", f["cover"], f'{f["id"]}.html', f["cover_alt"])]
    for t in w["tabs"][:3]:
        thumbs.append((t["label"], t["board"], f'{f["id"]}-details.html#{t["id"]}', t["board_alt"]))
    th = "".join(
        f'<button type="button" class="wf-th" data-src="{e(s)}" data-href="{e(h)}" data-alt="{e(a)}" data-caption="{e(l)}"'
        f'{attr("aria-pressed", "true" if i == 0 else "false")}>{img(s, "", size=None)}<span>{e(l)}</span></button>'
        for i, (l, s, h, a) in enumerate(thumbs))
    feat = (f'<section class="wk-feat reveal" id="featured" aria-labelledby="feat-t"><div class="wf-copy">'
            f'<p class="wk-chip on">Featured project · {e(f["category"])}</p>'
            f'<h2 class="wf-title" id="feat-t">{e(f["title"])}</h2><p class="wf-lead">{e(f["overview"])}</p>'
            f'{chips(w["tags"])}'
            f'<dl class="wk-meta"><div><dt>Role</dt><dd>{e(f["role"])}</dd></div><div><dt>Duration</dt><dd>{e(f["duration"])}</dd></div></dl>'
            f'<div class="wf-cta"><a class="wk-btn solid" href="{f["id"]}.html" data-lvl="2"><span>Open project</span>{svg(ICON["arrow"], 18)}</a>'
            f'<a class="wk-btn" href="{f["id"]}-case.html" data-lvl="3">Case study</a>'
            f'<a class="wk-btn" href="{f["id"]}-details.html" data-lvl="4">Screens</a></div></div>'
            f'<div class="wf-media"><a class="wf-view" href="{f["id"]}.html" aria-label="Open {e(f["title"])}">'
            f'{img(f["cover"], f["cover_alt"], "wf-img", True)}<span class="wf-cap">Overview</span></a>'
            f'<div class="wf-thumbs" role="group" aria-label="Preview the project">{th}</div></div></section>')
    guide = ""
    for n, short, long_, ic, purpose in LEVELS:
        cur = n == 1
        href = "#featured" if cur else lvl_url(f["id"], n)
        guide += (f'<li><a class="wk-lv{" cur" if cur else ""}" href="{href}"{"" if cur else attr("data-lvl", n)}{attr("aria-current", "page") if cur else ""}>'
                  f'<span class="wk-lv-ic">{svg(ICON[ic], 24)}</span><span class="wk-lv-n">Level 0{n}</span>'
                  f'<strong>{e(long_)}</strong><span class="wk-lv-p">{e(purpose)}</span>'
                  f'<span class="wk-lv-go">{"You are here" if cur else "Open on " + e(title_of(f))}</span></a></li>')
    levels = (f'<section class="wk-levels reveal" aria-labelledby="lv-t"><div class="wk-sh"><h2 class="wk-h" id="lv-t">Four levels, one structure</h2>'
              f'<p class="wk-sub">Every project is organised the same way. Use the icons at the bottom of the screen to move between levels.</p></div>'
              f'<ol class="wk-lvs" role="list">{guide}</ol></section>')
    soon_n = sum(1 for q in PR if not live(q))
    cards = ""
    for q in PR:
        if live(q):
            pills = "".join(f'<span>{svg(ICON[ic], 14)}{e(sh)}</span>' for n, sh, lg, ic, pu in LEVELS[1:])
            cards += (f'<li class="wk-card live" data-status="live"><a href="{q["id"]}.html"><span class="wc-n">{q["n"]}</span>'
                      f'<span class="wc-st"><i class="dot on" aria-hidden="true"></i>Featured</span>'
                      f'{img(q["image"], "", "wc-img", size=(1200, 1350))}'
                      f'<span class="wc-over"><span class="wc-pills">{pills}</span><span class="wc-open">Open project {svg(ICON["arrow"], 16)}</span></span>'
                      f'<span class="wc-cap"><span class="wc-cat">{e(q["category"])}</span><strong>{e(q["title"])}</strong></span></a></li>')
        else:
            pills = "".join(f'<span>{svg(ICON[ic], 14)}{e(sh)}</span>' for n, sh, lg, ic, pu in LEVELS[1:])
            cards += (f'<li class="wk-card soon" data-status="soon"><a href="{q["id"]}.html"><span class="wc-n">{q["n"]}</span>'
                      f'<span class="wc-st"><i class="dot" aria-hidden="true"></i>{e(q.get("cta") or "Case Study Coming Soon")}</span>'
                      f'<span class="wc-big" aria-hidden="true">{q["n"]}</span>'
                      f'<span class="wc-over"><span class="wc-pills">{pills}</span><span class="wc-open">View structure {svg(ICON["arrow"], 16)}</span></span>'
                      f'<span class="wc-cap"><span class="wc-cat">Selected work</span><strong>{e(q["category"])}</strong></span></a></li>')
    allp = (f'<section class="wk-all reveal" aria-labelledby="all-t"><div class="wk-sh split"><h2 class="wk-h" id="all-t">All projects</h2>'
            f'<div class="wk-filter" role="group" aria-label="Filter projects">'
            f'<button type="button" data-f="all" aria-pressed="true">All <b>{len(PR)}</b></button>'
            f'<button type="button" data-f="live" aria-pressed="false">Featured <b>{len(PR) - soon_n}</b></button>'
            f'<button type="button" data-f="soon" aria-pressed="false">Coming soon <b>{soon_n}</b></button></div></div>'
            f'<ul class="wk-grid" role="list">{cards}</ul>'
            f'<p class="wk-sub" role="status" aria-live="polite" id="wk-count">Case studies are being added. Every project follows the same four levels.</p></section>')
    body = (f'<main id="main" class="inner wk">{head(1, None, "Work", G["C"]["intros"]["work"])}'
            f'<div class="wk-wrap">{feat}{levels}{allp}{band(1, None)}</div></main>')
    return page("work", 1, None, "Work — Sufian Sobri",
                "Selected work by Sufian Sobri: a portfolio organised in four levels, from overview to detailed design.", body)

# ------------------------------------------------------------------ placeholders (projects 02-07)
def pend(t, hint="To be added"):
    return f'<article class="wk-pend"><h3>{e(t)}</h3><p>{e(hint)}</p></article>'

def soon_head_extra(p):
    return f'<p class="wk-soon"><i class="dot" aria-hidden="true"></i>{e(p.get("cta") or "Case Study Coming Soon")}</p>'

def example_link():
    f = G["PROJECTS"][0]
    return (f'<aside class="wk-example reveal"><p>Want to see a finished project? <a href="{f["id"]}.html">Be U by Bank Islam</a> '
            f'follows this exact structure, from overview to detailed screens.</p></aside>')

def soon2(p):
    facts = [("Company or client", p.get("client")), ("Project category", p["category"]), ("My role", p.get("role")), ("Duration", p.get("duration"))]
    ic = ["building", "product", "user", "clock"]
    tiles = "".join(
        f'<div class="wk-gl{"" if v else " empty"}">{svg(ICON[ic[i]], 20)}<dt>{e(k)}</dt><dd>{e(v) if v else "To be added"}</dd></div>'
        for i, (k, v) in enumerate(facts))
    blocks = pend("Design challenge") + pend("Solution summary") + pend("Project outcomes", "To be added when available")
    body = (f'<main id="main" class="inner wk">{head(2, p, title_of(p), "Case study coming soon. This page will hold the project overview.")}'
            f'<div class="wk-wrap"><section id="overview" class="wk-sec reveal" aria-label="Overview">{soon_head_extra(p)}'
            f'<div class="wk-cover empty"><span>Project cover to be added</span></div><dl class="wk-glance">{tiles}</dl></section>'
            f'<section id="story" class="wk-sec reveal" aria-label="Project story"><div class="wk-pends">{blocks}</div></section>'
            f'{example_link()}{band(2, p)}</div></main>')
    return page(p["id"], 2, p, f'{title_of(p)} — Sufian Sobri', f'{p["category"]}: case study coming soon.', body,
                [("overview", "Overview"), ("story", "Story")])

def soon3(p):
    body = (f'<main id="main" class="inner wk">{head(3, p, title_of(p), "Case study coming soon.")}'
            f'<div class="wk-wrap"><section id="case" class="wk-sec reveal" aria-label="Case study">{soon_head_extra(p)}'
            f'<div class="wk-pends">{pend("Case study", "Case study content to be added")}</div></section>'
            f'{example_link()}{band(3, p)}</div></main>')
    return page(p["id"] + "-case", 3, p, f'{title_of(p)}: case study — Sufian Sobri', f'{p["category"]}: case study coming soon.', body,
                [("case", "Case study")])

def soon4(p):
    body = (f'<main id="main" class="inner wk">{head(4, p, title_of(p), "Design details coming soon.")}'
            f'<div class="wk-wrap"><section id="details" class="wk-sec reveal" aria-label="Details">{soon_head_extra(p)}'
            f'<div class="wk-pends">{pend("Detailed design", "Project Details to Be Added")}</div></section>'
            f'{example_link()}{band(4, p)}</div></main>')
    return page(p["id"] + "-details", 4, p, f'{title_of(p)}: details — Sufian Sobri', f'{p["category"]}: project details to be added.', body,
                [("details", "Details")])

# ------------------------------------------------------------------ Level 2: project overview (Be U)
def sec(sid, label, inner, cls=""):
    return f'<section id="{sid}" class="wk-sec reveal {cls}" aria-labelledby="{sid}-h"><div class="wk-sh"><h2 class="wk-h" id="{sid}-h">{e(label)}</h2></div>{inner}</section>'

def level2(p):
    k, w = p["case"], p["work"]
    fi = ["product", "building", "user", "clock"]
    glance = "".join(f'<div class="wk-gl">{svg(ICON[fi[i]], 20)}<dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in enumerate(k["facts"]))
    hero = (f'<section id="overview" class="wk-sec" aria-label="Overview"><a class="wk-hero" href="{e(p["cover"])}" data-lb data-lb-group="hero" data-caption="{e(p["cover_alt"])}">'
            f'{img(p["cover"], p["cover_alt"], "", True)}<span class="wk-zoom">{svg(ICON["plus"], 16)}Enlarge</span></a>'
            f'<dl class="wk-glance">{glance}</dl>{chips(w["tags"])}</section>')
    prods = "".join(f"<li>{e(x)}</li>" for x in w["products"])
    ctx = sec("context", "Context",
              f'<div class="wk-two"><div class="wk-text">{"".join(f"<p>{e(x)}</p>" for x in k["context"])}</div>'
              f'<div class="wk-prod"><p class="wk-k">Islamic-finance products in the app</p><ul role="list">{prods}</ul></div></div>')
    roles = "".join(
        f'<li class="wk-role">{svg(ICON[w["role_icons"][i]], 22)}<h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(k["role"]))
    role = sec("role", "My role", f'<p class="wk-lead">{e(k["role_lead"])}</p><ul class="wk-roles" role="list">{roles}</ul><p class="wk-note">{e(k["role_note"])}</p>')
    chs = "".join(f'<li class="wk-ch"><span class="wk-ch-n">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(k["challenges"], 1))
    chal = sec("challenges", "Key challenges", f'<ol class="wk-chs" role="list">{chs}</ol>')
    hl = ""
    for h in w["highlights"]:
        hl += (f'<li class="wk-hl"><a href="{p["id"]}-details.html#{h["tab"]}">'
               f'<span class="wk-hl-img">{img(h["thumb"], "", size=None)}</span>'
               f'<span class="wk-hl-t"><strong>{e(h["title"])}</strong><span>{e(h["line"])}</span></span>'
               f'<span class="wk-hl-go">View screens {svg(ICON["arrow"], 16)}</span></a></li>')
    more = "".join(f"<li>{e(x)}</li>" for x in w["more_contrib"])
    contrib = sec("highlights", "Key contributions",
                  f'<ul class="wk-hls" role="list">{hl}</ul><div class="wk-also"><p class="wk-k">Also</p><ul role="list">{more}</ul></div>')
    fin = k["final"]
    show = sec("showcase", "The solution at a glance",
               f'<a class="wk-show" href="{e(fin["img"])}" data-lb data-lb-group="show" data-caption="{e(fin["alt"])}">{img(fin["img"], fin["alt"])}'
               f'<span class="wk-zoom">{svg(ICON["plus"], 16)}Enlarge</span></a>'
               f'<p class="wk-note">{e(fin["text"])}</p>')
    notes = "".join(f"<li>{e(x)}</li>" for x in w["notes"][:2])
    outc = sec("outcome", "Outcomes", f'<div class="wk-quiet"><p>No results or metrics are shown for this project.</p><ul role="list">{notes}</ul></div>')
    sub = [("overview", "Overview"), ("context", "Context"), ("role", "Role"), ("challenges", "Challenges"), ("highlights", "Contributions"), ("showcase", "Solution"), ("outcome", "Outcomes")]
    body = (f'<main id="main" class="inner wk">{head(2, p, p["title"], p["overview"], p["category"])}'
            f'<div class="wk-wrap">{hero}{ctx}{role}{chal}{contrib}{show}{outc}{band(2, p)}</div></main>')
    return page(p["id"], 2, p, f'{p["title"]} — Sufian Sobri', p["overview"], body, sub)

# ------------------------------------------------------------------ Level 3: case study (Be U)
def shot_url(w, name):
    for t in w["tabs"]:
        for s in t["screens"]:
            if s["img"].endswith("/" + name + ".webp"):
                return s["img"], s["alt"], s["t"]
    return "", "", ""

def feature_story(p, f):
    w = p["work"]
    fl = w["flows"][f["id"]]
    tab = next(t for t in w["tabs"] if t["id"] == {"savings": "nest"}.get(f["id"], f["id"]))
    first = None
    if f["id"] == "savings":
        sc = tab["screens"][0]
        first = (sc["img"], sc["alt"], sc["t"])
        dots = "".join(f'<li{attr("class", "end") if i in (0, 7) else ""}><span>{i + 1}</span></li>' for i in range(8))
        badges = "".join(f"<li>{e(b)}</li>" for b in fl["badges"])
        diagram = (f'<div class="flow track8"><p class="wk-k">{e(fl["label"])}: eight steps</p><ol class="t8" role="list">{dots}</ol>'
                   f'<p class="wk-k">Badges</p><ul class="wk-tags" role="list">{badges}</ul></div>')
    else:
        stps = ""
        for s in fl["steps"]:
            if s.get("shot"):
                src, alt, cap = shot_url(w, s["shot"])
                pressed = "true" if first is None else "false"
                if first is None:
                    first = (src, alt, cap)
                stps += (f'<li><button type="button" class="fs" data-src="{e(src)}" data-alt="{e(alt)}" data-caption="{e(cap)}" aria-pressed="{pressed}">{e(s["t"])}</button></li>')
            else:
                stps += f'<li><span class="fs plain">{e(s["t"])}</span></li>'
        st = ""
        if fl.get("states"):
            st = (f'<p class="wk-k">{e(fl["states_label"])}</p>' + chips(fl["states"], "wk-tags warn"))
        diagram = f'<div class="flow"><p class="wk-k">{e(fl["label"])}</p><ol class="fl" role="list">{stps}</ol><p class="wk-sub">Select a step to preview its screen.</p>{st}</div>'
    src, alt, cap = first
    w2, h2 = webp_size(src)
    prev = (f'<figure class="fx"><a class="fx-a" href="{e(src)}" data-lb data-lb-group="fx-{f["id"]}" data-caption="{e(cap)}">'
            f'<img class="fx-img" src="{e(src)}" alt="{e(alt)}" width="{w2}" height="{h2}" loading="lazy" decoding="async"></a>'
            f'<figcaption class="fx-cap">{e(cap)}</figcaption></figure>')
    cmp_ = (f'<div class="wk-cmp"><div class="wk-cmp-a"><p class="wk-k">The challenge</p><p>{e(f["challenge"])}</p></div>'
            f'<div class="wk-cmp-arrow" aria-hidden="true">{svg(ICON["arrow"], 22)}</div>'
            f'<div class="wk-cmp-b"><p class="wk-k">What I designed</p><p>{e(f["contribution"])}</p></div></div>')
    return (f'<section id="{f["id"]}" class="wk-sec wk-feature reveal" aria-labelledby="{f["id"]}-h"><div class="wk-fx-copy">'
            f'<p class="wk-k">{e(f["n"])}</p><h2 class="wk-h" id="{f["id"]}-h">{e(f["title"])}</h2><p class="wk-lead">{e(f["desc"])}</p>'
            f'{diagram}{cmp_}<p><a class="wk-link" href="{p["id"]}-details.html#{tab["id"]}">Inspect these screens {svg(ICON["arrow"], 16)}</a></p></div>{prev}</section>')

def level3(p):
    k, w = p["case"], p["work"]
    problem = sec("problem", "The problem",
                  f'<div class="wk-statement"><p>Traditional banking apps feel <mark>formal and impersonal</mark>, and give little help with <mark>planning or saving toward goals</mark>.</p>'
                  f'<p class="two">Banking also comes with eligibility, suitability and protection rules. They have to stay clear without turning account opening into paperwork.</p></div>')
    ins = "".join(f'<li class="wk-ins"><span class="wk-ch-n">{n}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for n, t, d in w["insights"])
    shaped = "".join(f"<li>{e(x)}</li>" for x in w["shaped"])
    research = sec("research", "Research and insights",
                   f'<div class="wk-who"><p class="wk-k">Interviews with</p>{chips(w["interviewed"], "wk-tags big")}</div>'
                   f'<p class="wk-k">Three gaps they pointed to</p><ul class="wk-inss" role="list">{ins}</ul>'
                   f'<div class="wk-shaped"><p class="wk-k">What the research shaped</p><ul role="list">{shaped}</ul></div>')
    cards = "".join(
        f'<li class="wk-step"><span class="wk-step-n">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(k["process"], 1))
    proc = (f'<section id="process" class="wk-sec reveal" aria-labelledby="process-h"><div class="wk-sh split"><h2 class="wk-h" id="process-h">Design process</h2>'
            f'<div class="wk-trk-ctl" aria-label="Scroll the process"><button type="button" class="wk-rnd" data-trk="-1" aria-label="Previous step">{svg(ICON["back"], 18)}</button>'
            f'<button type="button" class="wk-rnd" data-trk="1" aria-label="Next step">{svg(ICON["arrow"], 18)}</button></div></div>'
            f'<div class="wk-trk" data-track tabindex="0" aria-label="Design process, six steps. Scroll sideways."><ol role="list">{cards}</ol></div>'
            f'<p class="wk-sub">Six steps, scroll sideways on a small screen.</p></section>')
    feats = "".join(feature_story(p, f) for f in k["features"])
    system = sec("system", "Design system",
                 f'<div class="wk-line"><p>Interfaces were built from one set of documented components, with readable type and contrast, so a growing number of screens, states and errors stayed consistent.</p>'
                 f'<a class="wk-link" href="{p["id"]}-details.html#system">See the components and spacing scale {svg(ICON["arrow"], 16)}</a></div>')
    pipe = "".join(f'<li><span>{i}</span>{e(x)}</li>' for i, x in enumerate(w["handoff"], 1))
    hand = sec("handoff", "Collaboration and handoff",
               f'<ol class="wk-pipe" role="list">{pipe}</ol><p class="wk-note">{e(k["role_note"])}</p>')
    notes = "".join(f"<li>{e(x)}</li>" for x in w["notes"][1:2])
    res = sec("results", "Results and impact", f'<div class="wk-quiet"><p>No results or metrics are shown for this project.</p><ul role="list">{notes}</ul></div>')
    sub = [("problem", "Problem"), ("research", "Research"), ("process", "Process")] + [(f["id"], f["title"].split(" and ")[0].replace("Nest savings challenge", "Nest").replace("Onboarding 2.0", "Onboarding")) for f in k["features"]] + [("system", "System"), ("handoff", "Handoff"), ("results", "Results")]
    sub = [(a, {"onboarding": "Onboarding", "referral": "Referral", "savings": "Nest"}.get(a, b)) for a, b in sub]
    body = (f'<main id="main" class="inner wk">{head(3, p, p["title"], "How the design came together: the problem, the research, the process and three features in depth.", "Case study")}'
            f'<div class="wk-wrap">{problem}{research}{proc}{feats}{system}{hand}{res}{band(3, p)}</div></main>')
    return page(p["id"] + "-case", 3, p, f'{p["title"]}: case study — Sufian Sobri',
                f'Case study: {p["overview"]}', body, sub)

# ------------------------------------------------------------------ Level 4: detailed exploration (Be U)
def gallery_panel(p, t, first):
    shots = ""
    for s in t["screens"]:
        w_, h_ = webp_size(s["img"])
        pins = ""
        notes = ""
        for i, pn in enumerate(s["pins"], 1):
            pins += f'<button type="button" class="pin" style="left:{pn["x"]}%;top:{pn["y"]}%" data-note="{e(pn["t"])}" aria-label="Annotation {i}: {e(pn["t"])}">{i}</button>'
            notes += f"<li>{e(pn['t'])}</li>"
        det = (f'<details class="shot-notes"><summary>Annotations <b>{len(s["pins"])}</b></summary><ol role="list">{notes}</ol></details>' if s["pins"] else "")
        shots += (f'<li class="shot" style="--ar:{w_ / h_:.4f}"><figure><div class="shot-fig"><a href="{e(s["img"])}" data-lb data-lb-group="{t["id"]}" data-caption="{e(s["n"] + " · " + s["t"])}">'
                  f'<img src="{e(s["img"])}" alt="{e(s["alt"])}" width="{w_}" height="{h_}" loading="{"eager" if first else "lazy"}" decoding="async"></a>{pins}</div>'
                  f'<figcaption><span>{e(s["n"])}</span>{e(s["t"])}</figcaption></figure>{det}</li>')
    dets = ""
    if t["details"]:
        dets = ('<div class="wk-acc"><p class="wk-k">Interaction details</p>' + "".join(
            f'<details><summary>{e(a)}<i aria-hidden="true">{svg(ICON["plus"], 16)}</i></summary><p>{e(b)}</p></details>' for a, b in t["details"]) + "</div>")
    board = (f'<a class="wk-btn sm" href="{e(t["board"])}" data-lb data-lb-group="board-{t["id"]}" data-caption="{e(t["board_alt"])}">{svg(ICON["layout"], 16)}View original artboard</a>')
    return (f'<div id="panel-{t["id"]}" class="tabpanel" role="tabpanel" aria-labelledby="tab-{t["id"]}">'
            f'<h3 class="sr-only">{e(t["label"])}</h3>'
            f'<div class="g-tools"><span class="g-count">{len(t["screens"])} screens</span>{board}</div>'
            f'<ul class="shots" role="list">{shots}</ul>{dets}</div>')

def level4(p):
    w = p["work"]
    tabs = "".join(
        f'<button type="button" role="tab" id="tab-{t["id"]}" data-tab="{t["id"]}" aria-controls="panel-{t["id"]}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else attr("tabindex", "-1")}>{e(t["label"])}</button>'
        for i, t in enumerate(w["tabs"]))
    panels = "".join(gallery_panel(p, t, i == 0) for i, t in enumerate(w["tabs"]))
    gal = (f'<section id="screens" class="wk-sec reveal" aria-labelledby="screens-h"><div class="wk-sh split"><h2 class="wk-h" id="screens-h">Screens</h2>'
           f'<button type="button" class="wk-sw" data-annot aria-pressed="true"><span class="wk-sw-t" aria-hidden="true"><i></i></span>Annotations</button></div>'
           f'<div class="wk-gal annot" data-tabs><div class="tablist" role="tablist" aria-label="Feature">{tabs}</div>{panels}</div>'
           f'<p class="wk-sub">Select a screen to enlarge and zoom. Numbered dots point to details.</p></section>')
    sp = "".join(f'<li style="--s:{n}px"><i></i><span>{n}</span></li>' for n in w["spacing"])
    comps = "".join(f"<li>{e(c)}</li>" for c in w["components"])
    system = sec("system", "Design system",
                 f'<div class="wk-two sys"><div><p class="wk-k">Documented components</p><ul class="wk-comps" role="list">{comps}</ul>'
                 f'<p class="wk-note">One set of components covers the growing number of screens, states and errors, with readable type and contrast.</p></div>'
                 f'<div><p class="wk-k">Spacing scale, in pixels</p><ol class="wk-sp" role="list">{sp}</ol>'
                 f'<p class="wk-note">From the spec sheet for the Nest challenge. <a class="wk-link" href="#nest" data-open-tab="nest">See the spec sheet</a></p></div></div>')
    notes = "".join(f"<li>{e(x)}</li>" for x in w["notes"])
    nts = sec("notes", "Notes", f'<div class="wk-quiet"><ul role="list">{notes}</ul></div>')
    body = (f'<main id="main" class="inner wk">{head(4, p, p["title"], "The actual design work, screen by screen, with short notes on what each one does.", "Details")}'
            f'<div class="wk-wrap">{gal}{system}{nts}{band(4, p)}</div></main>')
    sub = [("screens", "Screens"), ("system", "System"), ("notes", "Notes")]
    return page(p["id"] + "-details", 4, p, f'{p["title"]}: details — Sufian Sobri', f'Screens and design details: {p["overview"]}', body, sub)

# ------------------------------------------------------------------ entry point
def pages():
    out = {"work": level1()}
    for p in G["PROJECTS"]:
        if live(p) and p.get("work"):
            out[p["id"]] = level2(p)
            out[p["id"] + "-case"] = level3(p)
            out[p["id"] + "-details"] = level4(p)
        else:
            out[p["id"]] = soon2(p)
            out[p["id"] + "-case"] = soon3(p)
            out[p["id"] + "-details"] = soon4(p)
    return out
