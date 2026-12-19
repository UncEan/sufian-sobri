"""Per-project storytelling for the Work portfolio (Levels 2-4). Imported lazily by work.py.

Every project has its own builder, composition and interaction style, on the shared components of work.py / work.css:
  project-1  Be U Design System      Design System Showcase          spec sheets, token chain, type scale, component library
  project-2  Be U Design Guideline   Editorial Design Documentation  chapters, swatches, contrast, Do / Don't, grid explorer
  project-3  Be U Onboarding 2.0     Interactive Product Journey     journey stages, screen filmstrips, error branches
  project-4  Family Banking          Product UX Case Study           tension, personas, two-account approval loop, annotated screens
  project-5  Smart Spend             Fintech Experience              Without / With comparison

Only what the supplied source material shows is stated. Nothing is invented: where a source is short, the page is short."""
import json, os
import work as W

e = W.e
svg, ICON, chips, img, sec = W.svg, W.ICON, W.chips, W.img, W.sec
IMG = "assets/img/"


# ---------------------------------------------------------------- shared small components
def lb(src, alt, cap, group, inner=None, cls=""):
    inner = inner or img(src, alt)
    return f'<a class="{cls}" href="{e(src)}" data-lb data-lb-group="{group}" data-caption="{e(cap)}">{inner}</a>'


def heading(sid, label, sub="", split_html=""):
    s = f'<p class="wk-sub">{e(sub)}</p>' if sub else ""
    return f'<div class="wk-sh{" split" if split_html else ""}"><h2 class="wk-h" id="{sid}-h">{e(label)}</h2>{s}{split_html}</div>'


def block(sid, label, inner, cls="", sub="", split_html=""):
    return (f'<section id="{sid}" class="wk-sec reveal {cls}" aria-labelledby="{sid}-h">{heading(sid, label, sub, split_html)}{inner}</section>')


def strip(items):
    """Big figures with a label (every figure is counted from the supplied files)."""
    li = "".join(f'<li><b>{e(n)}</b><span>{e(t)}</span></li>' for n, t in items)
    return f'<ul class="st-strip" role="list">{li}</ul>'


def seg(sid, labels, panes, cls="", label="Choose a view", keys=None):
    """Segmented control + panes. Without JS every pane is shown. keys: optional hash names so other pages can link to a pane."""
    keys = keys or [str(i) for i in range(len(labels))]
    bt = "".join(f'<button type="button" data-to="{sid}-{i}" data-key="{keys[i]}" aria-pressed="{"true" if i == 0 else "false"}">{e(l)}</button>' for i, l in enumerate(labels))
    ps = "".join(f'<div class="seg-pane" id="{sid}-{i}" data-pane>{p}</div>' for i, p in enumerate(panes))
    return f'<div class="seg {cls}" data-seg><div class="seg-bar" role="group" aria-label="{e(label)}">{bt}</div><div class="seg-panes">{ps}</div></div>'


def phone(src, alt, cap="", group="", w=None):
    pw, ph = W.webp_size(src)
    im = f'<img src="{e(src)}" alt="{e(alt)}" width="{pw}" height="{ph}" loading="lazy" decoding="async">'
    inner = lb(src, alt, cap or alt, group or "ph", im, "ph-a") if group else im
    return f'<figure class="ph"><div class="ph-f">{inner}</div>' + (f'<figcaption>{e(cap)}</figcaption>' if cap else "") + '</figure>'


def seq(sid, steps, group, cls=""):
    """Step-by-step screen sequence. steps: [(title, text, [(src, alt)...])]. Buttons, arrows and keys step through it; without JS all steps are listed."""
    items = ""
    for i, (t, d, ims) in enumerate(steps, 1):
        ph = "".join(phone(s, a, a if "dual" in cls else "", group) for s, a in ims)
        items += (f'<li class="sq-step" data-label="{e(t)}"><div class="sq-view n{len(ims)}">{ph}</div>'
                  f'<div class="sq-txt"><span class="sq-n">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></div></li>')
    return f'<div class="seq {cls}" data-seq aria-label="Screen sequence, {len(steps)} steps"><ol class="sq-list" role="list">{items}</ol></div>'


def spec(stem, label, group, folder="ds", note=""):
    src = f"{IMG}{folder}/{stem}.webp"
    w_, h_ = W.webp_size(src)
    tall = h_ / w_ > 0.75
    return (f'<figure class="spec{" tall" if tall else ""}"><a class="spec-win" href="{e(src)}" data-lb data-lb-group="{group}" data-caption="{e(label)}">'
            f'<img src="{e(src)}" alt="Spec sheet: {e(label)}" width="{w_}" height="{h_}" loading="lazy" decoding="async"><span class="wk-zoom">{svg(ICON["plus"], 16)}Enlarge</span></a>'
            f'<figcaption><strong>{e(label)}</strong>{("<span>" + e(note) + "</span>") if note else ""}</figcaption></figure>')


def tabs_area(tabs, aria="Views", cls=""):
    """tabs: [(id, label, html)] using the shared ARIA tab behaviour in work.js (hash deep links)."""
    bt = "".join(f'<button type="button" role="tab" id="tab-{i}" data-tab="{i}" aria-controls="panel-{i}" aria-selected="{"true" if n == 0 else "false"}"{"" if n == 0 else " tabindex=-1"}>{e(l)}</button>'
                 for n, (i, l, _) in enumerate(tabs))
    ps = "".join(f'<div id="panel-{i}" class="tabpanel" role="tabpanel" aria-labelledby="tab-{i}"><h3 class="sr-only">{e(l)}</h3>{h}</div>' for i, l, h in tabs)
    return f'<div class="wk-gal {cls}" data-tabs><div class="tablist" role="tablist" aria-label="{e(aria)}">{bt}</div>{ps}</div>'


def quiet(sid, label, lead, notes):
    ls = "".join(f"<li>{e(n)}</li>" for n in notes)
    return block(sid, label, f'<div class="wk-quiet"><p>{e(lead)}</p><ul role="list">{ls}</ul></div>')


# ================================================================ 01 BE U DESIGN SYSTEM
DS_FAMILIES = [
    ("found", "Foundations", "Colour tokens, type styles, spacing and layout grids.", [
        ("tok-primitives-1", "Colour primitives: Magenta, White, Violet"), ("tok-primitives-2", "Colour primitives: Beige, Red, Yellow"),
        ("tok-primitives-3", "Colour primitives: Green, Blue"), ("tok-core-light", "Core tokens, light"), ("tok-core-dark", "Core tokens, dark"),
        ("tok-semantic", "Semantic tokens"), ("tok-extensions", "Semantic extensions"),
        ("display", "Display"), ("heading", "Heading"), ("paragraph", "Paragraph"), ("label", "Label"),
        ("spacers", "Spacers"), ("layout_normal", "Layout grids, normal"), ("layout_compact", "Layout grids, compact")]),
    ("act", "Actions", "Buttons, pills, tags and badges.", [
        ("button_light", "Button"), ("button-groups", "Button groups"), ("icon-button_light", "Icon button"), ("pills_light", "Pills"), ("large", "Tag"), ("badge", "Badge"), ("badge-1", "Badge, variations")]),
    ("inp", "Inputs", "Fields, pickers and file drop.", [
        ("input---text-field", "Text field"), ("input---text-area", "Text area"), ("input---password-field", "Password field"), ("input---pin-code", "PIN code"),
        ("input---search", "Search"), ("input---select", "Select"), ("input---country", "Country"), ("input---stepper", "Stepper"), ("input---file-drop", "File drop"),
        ("input---field-group", "Field group"), ("time-picker", "Time picker"), ("time-picker-1", "Time picker, variations"),
        ("elements", "Elements: pinwheel and overlay"), ("elements-1", "Elements: pinwheel and scroller"), ("elements-2", "Elements: calendar, day and date"),
        ("elements-3", "Elements: calendar, week and month"), ("elements-4", "Elements: month and year header")]),
    ("ctl", "Controls", "Switch, check, radio, rating, paging and tabs.", [
        ("control", "Control"), ("star-rating", "Star rating"), ("page-control", "Page control"), ("tabs", "Tabs")]),
    ("nav", "Navigation", "Bars, menus, headers and breadcrumbs.", [
        ("navbar", "Navigation bar"), ("side-navigation", "Side navigation"), ("breadcrumbs", "Breadcrumbs"), ("menu", "Menu"), ("headers", "Header"), ("sheet-header", "Sheet header")]),
    ("con", "Content", "Cards, tiles, lists, avatars and banners.", [
        ("card", "Card"), ("tile_light", "Tile"), ("list-item_core", "List item, core"), ("list-item_control", "List item, control"), ("list-heading", "List heading"),
        ("avatars", "Avatar"), ("banner", "Banner"), ("marketing-banner", "Marketing banner")]),
    ("fb", "Feedback", "Snackbars, tooltips, progress, empty states and sheets.", [
        ("snackbars", "Snackbars"), ("tooltip", "Tooltip"), ("progress", "Progress"), ("progress---listed", "Progress, listed"), ("progress---steps", "Progress, steps"),
        ("empty-state", "Empty state"), ("modal-sheet", "Modal sheet")]),
]

TYPE_SCALE = [
    ("Display", "display", "Inter Semi Bold", [("Large", "96 / 112"), ("Medium", "52 / 64"), ("Small", "44 / 52")]),
    ("Heading", "heading", "Inter Semi Bold", [("XX Large", "40 / 52"), ("X Large", "36 / 44"), ("Large", "32 / 40"), ("Medium", "28 / 36"), ("Small", "24 / 32")]),
    ("Paragraph", "paragraph", "Inter Regular", [("Large", "18 / 28"), ("Medium", "16 / 24"), ("Small", "14 / 20"), ("XSmall", "12 / 14")]),
    ("Label", "label", "Inter Medium", [("Large", "18 / 24"), ("Medium", "16 / 20"), ("Small", "14 / 16"), ("XSmall", "12 / 16")]),
]

# Core roles from the "Core Light / Core Dark" token sheet; hex values are the matching primitives printed on the colour sheet.
CORE = [
    ("accent", "Magenta 500", "Magenta 400", "#CC0D5A"), ("accent2", "Blue 500", "Blue 700", "#237AF9"), ("negative", "Red 500", "Red 400", "#FF5D6E"),
    ("warning", "Yellow 500", "Yellow 400", "#FFC82C"), ("positive", "Green 500", "Green 400", "#1AA062"), ("primary-Brand", "Beige 500", "Beige 500", "#F9EFE8"),
]


def ds_assert_complete():
    have = {f[:-5] for f in os.listdir(os.path.join(W.ROOT, IMG, "ds")) if f.endswith(".webp")}
    listed = {s for _, _, _, items in DS_FAMILIES for s, _ in items}
    assert have == listed, f"design-system sheets not listed: {have - listed}; listed but missing: {listed - have}"


def ds_total():
    return sum(len(i) for _, _, _, i in DS_FAMILIES)


def ds_l2(p):
    ds_assert_complete()
    total = ds_total()
    cover = W.preview(p["cover"], p["cover_alt"], "A selection of the Be U spec sheets: colour primitives, button, tile and card", "ds-hero")
    hero = (f'<section id="overview" class="wk-sec ds-hero" aria-label="Overview"><div class="ds-hero-copy"><p class="ds-kicker">Design system showcase</p>'
            f'<h2 class="ds-big">Tokens first,<br>then every component.</h2><p class="wk-lead">{e(p["overview"])}</p>'
            f'{strip([(str(total - 6), "spec sheets"), ("8", "colour ramps"), ("3", "token tiers"), (str(len(DS_FAMILIES) - 1), "component families")])}</div>'
            f'<div class="ds-hero-img">{lb(p["cover"], p["cover_alt"], p["cover_alt"], "ds-hero", img(p["cover"], p["cover_alt"], "", True), "wk-hero")}</div></section>')
    glance = "".join(f'<div class="wk-gl">{svg(ICON[["product", "building", "user", "clock"][i]], 20)}<dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in enumerate(p["facts"]))
    # architecture: foundations -> components
    arch = ('<ol class="ds-arch" role="list">'
            '<li><b>01</b><h3>Primitives</h3><p>Eight colour ramps, ten steps each, with contrast ratios printed on every swatch.</p></li>'
            '<li><b>02</b><h3>Core and semantic tokens</h3><p>Roles such as accent, negative and textPrimary, each mapped to a primitive for light and dark.</p></li>'
            '<li><b>03</b><h3>Type, spacing and grids</h3><p>Display, Heading, Paragraph and Label styles; spacers; layout grids for small, medium and large screens.</p></li>'
            f'<li class="end"><b>04</b><h3>Components</h3><p>{total - 14} spec sheets in {len(DS_FAMILIES) - 1} families, from buttons and inputs to sheets and progress.</p></li></ol>')
    # component library explorer
    fb = "".join(f'<button type="button" data-fam="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(l)}<b>{n}</b></button>'
                 for k, l, n in [("all", "All", total)] + [(k, l, len(i)) for k, l, d, i in DS_FAMILIES])
    cards = ""
    for k, l, d, items in DS_FAMILIES:
        for stem, name in items:
            src = f"{IMG}ds/{stem}.webp"
            cards += (f'<li data-fam="{k}"><a href="{src}" data-lb data-lb-group="ds-lib" data-caption="{e(l)} · {e(name)}"><span class="lib-th">{img(src, "Spec sheet: " + name)}</span>'
                      f'<span class="lib-n">{e(name)}</span><span class="lib-f">{e(l)}</span></a></li>')
    lib = block("library", "Component library", f'<div class="lib-filter" role="group" aria-label="Filter by family" data-libfilter>{fb}</div>'
                f'<p class="wk-sub" id="lib-count" aria-live="polite" data-all="{total}">{total} sheets and sections shown. Select one to enlarge it.</p><ul class="lib-grid" role="list">{cards}</ul>',
                sub="Filter by family, then open any sheet in the viewer.")
    found = "".join(f'<li><a class="wk-hl-a" href="{p["id"]}-details.html#{t}"><span class="wk-hl-img">{img(f"{IMG}ds/{s}.webp", "")}</span><span class="wk-hl-t"><strong>{e(a)}</strong><span>{e(b)}</span></span>'
                    f'<span class="wk-hl-go">Inspect {svg(ICON["arrow"], 16)}</span></a></li>'
                    for t, s, a, b in [("colour", "tok-core-light", "Colour tokens", "Primitives, core and semantic, light and dark."),
                                       ("type", "heading", "Type styles", "Display, Heading, Paragraph and Label."),
                                       ("spacing", "layout_normal", "Spacing and grids", "Spacers and layout grids for three screen sizes.")])
    foundations = block("foundations", "Foundations", f'<ul class="wk-hls n3" role="list">{found}</ul>')
    inner = (hero + f'<dl class="wk-glance">{glance}</dl>' + block("architecture", "Architecture", arch, sub="How the sheets build on each other.") + lib + foundations)
    sub = [("overview", "Overview"), ("architecture", "Architecture"), ("library", "Library"), ("foundations", "Foundations")]
    return inner, sub


def ds_l3(p):
    # 1 token chain
    rows = "".join(
        f'<li><button type="button" class="tc-row" data-role="{r}" aria-pressed="{"true" if i == 0 else "false"}"><i style="background:{hx}"></i><span>{e(r)}</span></button></li>' for i, (r, lt, dk, hx) in enumerate(CORE))
    panes = ""
    for i, (r, lt, dk, hx) in enumerate(CORE):
        panes += (f'<div class="tc-pane" data-for="{r}"{"" if i == 0 else " hidden"}><ol class="tc-chain" role="list"><li><span class="tc-k">Core token</span><b>{e(r)}</b></li>'
                  f'<li class="tc-ar" aria-hidden="true">{svg(ICON["arrow"], 20)}</li><li><span class="tc-k">Light</span><b>{e(lt)}</b></li><li class="tc-ar" aria-hidden="true">{svg(ICON["arrow"], 20)}</li>'
                  f'<li class="sw"><i style="background:{hx}"></i><span class="tc-k">Primitive value</span><b>{hx}</b></li></ol>'
                  f'<p class="tc-dark"><span class="tc-k">Dark mode</span>{e(r)} → <b>{e(dk)}</b></p></div>')
    chain = (f'<div class="tc" data-tc><ul class="tc-list" role="list" aria-label="Core tokens">{rows}</ul><div class="tc-out">{panes}'
             f'<p class="wk-note">Roles and their primitives are read from the Core Light and Core Dark token sheets. Hex values are the matching primitives on the colour sheet.</p></div></div>')
    tokens = block("tokens", "Tokens: from primitive to meaning", f'<p class="wk-lead">Colour is defined once as primitives, named by role in the core tokens, then given a purpose in the semantic tokens.</p>{chain}'
                   + seg("tier", ["Primitives", "Core", "Semantic", "Extensions"],
                         [spec("tok-primitives-1", "Primitives: Magenta, White, Violet", "ds-tier", note="Each step prints its contrast ratio"),
                          f'<div class="two-spec">{spec("tok-core-light", "Core, light", "ds-tier")}{spec("tok-core-dark", "Core, dark", "ds-tier")}</div>',
                          spec("tok-semantic", "Semantic: content, text and background", "ds-tier", note="Light and dark sets"),
                          spec("tok-extensions", "Semantic extensions: background and stroke", "ds-tier")], "tier", "Token tier"),
                   cls="ds-tokens")
    # 2 type
    panes_t = []
    for name, stem, fam, rows_ in TYPE_SCALE:
        tr = "".join(f'<li><span>{e(n)}</span><b>{e(v)}</b></li>' for n, v in rows_)
        panes_t.append(f'<div class="ts"><div class="ts-meta"><p class="wk-k">{e(name)} · {e(fam)}</p><p class="ts-note">Font size / line height, in pixels</p>'
                       f'<ul class="ts-list" role="list">{tr}</ul></div>{spec(stem, name + " styles", "ds-type")}</div>')
    typo = block("type", "Type: four roles", '<p class="wk-lead">Interfaces use two typefaces: Inter for text and Roboto Mono for numerals. Four roles carry every size.</p>'
                 + seg("ty", [t[0] for t in TYPE_SCALE], panes_t, "ty", "Type role"), cls="ds-type")
    # 3 spacing
    space = block("spacing", "Spacing and layout grids", '<p class="wk-lead">Spacers set the gaps between elements. Layout grids cover three screen sizes: small, medium and large.</p>'
                  f'<div class="two-spec">{spec("spacers", "Spacers", "ds-space")}{spec("layout_normal", "Layout grids, normal", "ds-space", note="Small 320–599 · Medium 600–1135 · Large 1136 and up")}</div>')
    # 4 how a component is specified
    anat = ('<div class="ds-anat">'
            f'<article>{spec("button_light", "Button", "ds-anat", note="Primary, Secondary and Tertiary, in Big, Medium and Small")}<p>Buttons come in three emphasis levels and several sizes, shown with their states.</p></article>'
            f'<article>{spec("tile_light", "Tile", "ds-anat", note="Enable, Pressed, Loading, Disable")}<p>Tiles are specified in four states, side by side.</p></article>'
            f'<article>{spec("banner", "Banner", "ds-anat", note="Yellow, red, blue and green")}<p>Banners come in four colours, one for each kind of message.</p></article></div>')
    comp = block("components", "Components: one sheet each", '<p class="wk-lead">Each component has its own sheet that lays out its variants and states, so the same part is built the same way every time.</p>' + anat)
    # 5 families
    fam = "".join(f'<li><b>{len(i)}</b><h3>{e(l)}</h3><p>{e(d)}</p></li>' for k, l, d, i in DS_FAMILIES[1:])
    fams = block("families", f"{len(DS_FAMILIES) - 1} component families", f'<ul class="ds-fams" role="list">{fam}</ul>')
    inner = tokens + typo + space + comp + fams + quiet("scope", "What this showcase covers", "These are the spec sheets as supplied.",
                                                         ["No usage statistics, adoption figures or before-and-after comparisons are shown.", "The sheets use sample content."])
    sub = [("tokens", "Tokens"), ("type", "Type"), ("spacing", "Spacing"), ("components", "Components"), ("families", "Families"), ("scope", "Scope")]
    return inner, sub


def ds_l4(p):
    ds_assert_complete()
    tabs = []
    for k, l, d, items in DS_FAMILIES:
        if k == "found":
            col = [i for i in items if i[0].startswith("tok-")]
            typ = [i for i in items if i[0] in ("display", "heading", "paragraph", "label")]
            spc = [i for i in items if i[0] in ("spacers", "layout_normal", "layout_compact")]
            for tid, lab, its in [("colour", "Colour tokens", col), ("type", "Type", typ), ("spacing", "Spacing and grids", spc)]:
                tabs.append((tid, lab, f'<ul class="spec-grid" role="list">{"".join("<li>" + spec(s, n, "ds-" + tid) + "</li>" for s, n in its)}</ul>'))
        else:
            tabs.append((k, l, f'<p class="wk-sub">{e(d)}</p><ul class="spec-grid" role="list">{"".join("<li>" + spec(s, n, "ds-" + k) + "</li>" for s, n in items)}</ul>'))
    gal = block("screens", "Spec sheets", tabs_area(tabs, "Spec sheet families", "spec-gal") + '<p class="wk-sub">Tall sheets show their top. Select one to enlarge it, then zoom and drag to read the detail.</p>')
    inner = gal
    return inner, [("screens", "Spec sheets")]


# ================================================================ 02 BE U DESIGN GUIDELINE
GL_COLOURS = [
    ("Be U Magenta", "#CC0D5A", "Primary", "RGB 204 / 13 / 90 · PMS 18-1945 TCX"), ("Dark Violet", "#101025", "Secondary", "RGB 16 / 16 / 37"),
    ("Ash White", "#FCFCFC", "Secondary", "Supporting neutral"), ("Violet", "#272757", "Secondary", "Supporting"), ("Fuchsia", "#D63D7B", "Secondary", "RGB 214 / 61 / 123"),
    ("Beige", "#F9EFE8", "Accent and feedback", "Accent"), ("Blue", "#237AF9", "Accent and feedback", "Feedback"), ("Red", "#FF5D6E", "Accent and feedback", "Alert"),
    ("Yellow", "#FFC82C", "Accent and feedback", "Alert"), ("Green", "#1AA062", "Accent and feedback", "Feedback"),
]
GL_DONTS = [
    "Do not use Be U Magenta as a full background when it reduces readability or overwhelms the layout.", "Do not combine colours that fail accessibility contrast requirements.",
    "Do not use Fuchsia as a primary background or dominant colour.", "Do not apply multiple vibrant colours together in a way that creates visual noise.",
    "Do not use colour purely for decoration without a functional purpose.", "Do not rely on colour alone to indicate status, errors, or meaning.",
    "Do not alter, tint, or create unofficial variations of core Be U colours.", "Do not introduce new colours outside the approved palette.",
]
GL_PAIRS = [("TEXT", "#FFFFFF", "#CC0D5A", "White on Be U Magenta", "PASS, AA (5.43:1)"), ("TEXT", "#FFFFFF", "#101025", "White on Dark Violet", "PASS, AAA (18.23:1)"),
            ("TEXT", "#CC0D5A", "#FCFCFC", "Be U Magenta on Ash White", "PASS, AA (5.43:1)"), ("TEXT", "#101025", "#FCFCFC", "Dark Violet on Ash White", "PASS, AA (5.43:1)")]
GL_TYPE = [("fonts", "Fonts"), ("typeface", "Typeface weights"), ("weights-bold", "Bold and Semi Bold"), ("weights-regular", "Medium, Regular and Roboto Mono"), ("anatomy-1", "Anatomy: roles and line height"),
           ("anatomy-2", "Anatomy: spacing and size"), ("usage", "Usage"), ("typesettings", "Typesettings"), ("incorrect", "Incorrect usage"), ("legibility", "Legibility"),
           ("emphasis", "Using typography to create emphasis"), ("overrides", "Component overrides"), ("mono", "Roboto Mono")]
GL_COLOUR = [("frame-1", "Primary colour"), ("frame-2", "Secondary colours"), ("frame-3", "Colour modes"), ("frame-4", "Accessibility"), ("frame-5", "Incorrect usage"), ("frame-6", "Accent and feedback colours")]
GL_LAYOUT = [("container", "Container dimensions"), ("container-1", "Spacing interval"), ("container-2", "Mobile layout specifications"), ("container-3", "Component system spacing"), ("container-4", "Web layout specification")]
GRID = [("Desktop", "1440 and up", 96), ("Standard desktop", "1280–1439", 64), ("Tablet", "768–1279", 32), ("Mobile", "767 and below", 16)]


def gl_slide(stem, label, group, folder="gl"):
    src = f"{IMG}{folder}/{stem}.webp"
    return lb(src, "Guideline slide: " + label, label, group, img(src, "Guideline slide: " + label, "slide-img"), "slide")


def swatches():
    out = ""
    for n, hx, grp, d in GL_COLOURS:
        dark = n in ("Be U Magenta", "Dark Violet", "Violet", "Fuchsia", "Blue", "Green")
        out += (f'<li><button type="button" class="sw-b{" dk" if dark else ""}" style="--c:{hx}" data-copy="{hx}" aria-label="Copy {e(n)} {hx}"><span class="sw-g">{e(grp)}</span>'
                f'<strong>{e(n)}</strong><span class="sw-h">{hx}</span><span class="sw-d">{e(d)}</span><span class="sw-c" aria-live="polite"></span></button></li>')
    return f'<ul class="swatches" role="list">{out}</ul>'


def grid_explorer():
    panes = []
    for name, rng, m in GRID:
        cols = "".join("<i></i>" for _ in range(12))
        panes.append(f'<div class="gx"><div class="gx-frame" style="--m:{m}"><div class="gx-cols">{cols}</div></div>'
                     f'<dl class="gx-spec"><div><dt>Breakpoint</dt><dd>{e(name)}</dd></div><div><dt>Screen width</dt><dd>{e(rng)} px</dd></div><div><dt>Side margins</dt><dd>{m} px</dd></div>'
                     f'<div><dt>Columns</dt><dd>12</dd></div><div><dt>Gutter</dt><dd>24 px</dd></div><div><dt>Max content width</dt><dd>1200–1280 px</dd></div></dl></div>')
    return seg("gx", [g[0] for g in GRID], panes, "gx-seg", "Breakpoint")


def gl_l2(p):
    toc = [("typography", "01", "Typography", f"{len(GL_TYPE)} slides", "Inter and Roboto Mono, roles, hierarchy, emphasis and legibility.", "typesettings"),
           ("colour", "02", "Colour", f"{len(GL_COLOUR)} slides", "A primary colour, supporting colours, feedback colours and accessibility.", "frame-1"),
           ("layout", "03", "Layout and spacing", f"{len(GL_LAYOUT)} slides", "A 4-based spacing interval, mobile layout and a 12-column web grid.", "container-2")]
    TH = {"typesettings": "type/typesettings"}
    chap = "".join(f'<li><a href="{p["id"]}-case.html#{i}"><span class="ch-n">{n}</span><span class="ch-img">{img(f"{IMG}gl/{TH.get(t, t)}.webp", "")}</span><span class="ch-t"><strong>{e(a)}</strong><em>{e(c)}</em><span>{e(d)}</span></span>'
                   f'<span class="wk-hl-go">Read the chapter {svg(ICON["arrow"], 16)}</span></a></li>' for i, n, a, c, d, t in toc)
    hero = (f'<section id="overview" class="wk-sec gl-hero" aria-label="Overview"><div class="gl-hero-copy"><p class="gl-kicker">Editorial design documentation</p>'
            f'<h2 class="gl-big">One voice,<br><em>one look,</em><br>written down.</h2><p class="wk-lead">{e(p["overview"])}</p></div>'
            f'<figure class="gl-hero-fig">{lb(p["cover"], p["cover_alt"], p["cover_alt"], "gl-hero", img(p["cover"], p["cover_alt"], "", True), "wk-hero")}</figure></section>')
    glance = "".join(f'<div class="wk-gl">{svg(ICON[["product", "building", "user", "clock"][i]], 20)}<dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in enumerate(p["facts"]))
    rules = [("Typeface", "Inter", "Roboto Mono for numerals"), ("Primary colour", "#CC0D5A", "Be U Magenta"), ("Contrast", "AA / AAA", "Pairings are labelled in the guideline"),
             ("Spacing", "4", "Base interval, in pixels"), ("Web grid", "12", "Columns, 24 px gutter"), ("Mobile margin", "16", "Left and right, in pixels")]
    rl = "".join(f'<li><span class="rl-k">{e(a)}</span><b>{e(b)}</b><span>{e(c)}</span></li>' for a, b, c in rules)
    inner = (hero + f'<dl class="wk-glance">{glance}</dl>' + block("contents", "Contents", f'<ol class="gl-toc" role="list">{chap}</ol>', sub=f"{len(GL_TYPE) + len(GL_COLOUR) + len(GL_LAYOUT)} documentation slides in three chapters.")
             + block("rules", "The rules at a glance", f'<ul class="gl-rules" role="list">{rl}</ul>', sub="Key values, as printed in the guideline."))
    return inner, [("overview", "Overview"), ("contents", "Contents"), ("rules", "Rules")]


def gl_l3(p):
    # Chapter 1 typography
    def spread(stem, label, takeaway, group, doit=None, flip=False):
        d = f'<p class="gl-take">{e(takeaway)}</p>'
        return f'<article class="gl-spread{" flip" if flip else ""}"><div class="gl-spread-t"><p class="wk-k">{e(label)}</p>{d}</div>{gl_slide(stem, label, group, "gl/type")}</article>'
    t1 = ('<div class="gl-quote"><p>“We can just <em>Be U.</em>”</p><span>The typesetting principle, as the slide sets it.</span></div>'
          + spread("fonts", "Fonts", "Inter is the primary typeface for product, marketing and CRM. Roboto Mono carries numerals.", "gl-type")
          + spread("anatomy-1", "Anatomy", "Four roles define every style: Display, Heading, Label and Paragraph. Line height is the type size multiplied by 1.45, rounded to a multiple of 4.", "gl-type", flip=True)
          + spread("legibility", "Legibility", "For long-form text use Paragraph Medium or Large. Paragraph Small is for limited use cases only.", "gl-type")
          + spread("emphasis", "Emphasis", "Use Inter Semi Bold or Bold for large titles and key headings. Avoid it for long paragraphs or body text.", "gl-type", flip=True)
          + spread("overrides", "Component overrides", "Default sizes are used throughout the interface. Variations are for stronger contrast or highlighting a specific element.", "gl-type")
          + spread("mono", "Roboto Mono", "Monospaced numerals keep amounts aligned: every character takes the same horizontal width.", "gl-type", flip=True))
    ch1 = block("typography", "01  Typography", t1, cls="gl-chap")
    # Chapter 2 colour
    pairs = "".join(f'<li style="--bg:{bg};--fg:{fg}"><span class="pr-t">{t}</span><span class="pr-l">{e(l)}</span><span class="pr-r">{e(r)}</span></li>' for t, fg, bg, l, r in GL_PAIRS)
    donts = "".join(f'<li><figure>{img(f"{IMG}gl/dont-{i}.webp", "Incorrect usage example: " + t)}<figcaption><i aria-hidden="true">{svg(ICON["close"], 14)}</i>{e(t)}</figcaption></figure></li>' for i, t in enumerate(GL_DONTS, 1))
    c2 = ('<p class="wk-lead">Be U Magenta is the key brand colour, used with restraint to keep contrast and legibility. For maximum readability, Dark Violet paired with White is prioritised.</p>'
          '<p class="wk-k">Select a swatch to copy its hex value</p>' + swatches()
          + seg("use", ["Correct pairings", "Incorrect usage"],
                [f'<p class="wk-note">Each pairing carries the pass level printed in the guideline.</p><ul class="pairs" role="list">{pairs}</ul>',
                 f'<p class="wk-note">The eight uses the guideline does not permit. Colour must always support hierarchy, clarity and accessibility.</p><ul class="donts" role="list">{donts}</ul>'], "use", "Colour usage"))
    ch2 = block("colour", "02  Colour", c2, cls="gl-chap")
    # Chapter 3 layout
    ladder = "".join(f'<li style="--s:{n}px"><i></i><span>{n}</span></li>' for n in (16, 24, 36, 48, 64))
    l3 = ('<p class="wk-lead">Spacing grows in increments of four, from a root size of 4 with a ratio of 1.125 (major second), on a baseline grid.</p>'
          f'<div class="gl-two"><div><p class="wk-k">Core container sizes, in pixels</p><ol class="gl-ladder" role="list">{ladder}</ol></div>'
          '<div class="gl-mob"><p class="wk-k">Mobile layout</p><ul role="list"><li><b>44</b><span>Navigation bar height</span></li><li><b>16</b><span>Left and right margin</span></li><li><b>64</b><span>Artwork column</span></li></ul></div></div>'
          '<p class="wk-k">Web layout: choose a breakpoint</p>' + grid_explorer())
    ch3 = block("layout", "03  Layout and spacing", l3, cls="gl-chap")
    inner = ch1 + ch2 + ch3
    return inner, [("typography", "Typography"), ("colour", "Colour"), ("layout", "Layout")]


def gl_l4(p):
    def grid(items, folder, grp):
        return f'<ul class="slide-grid" role="list">{"".join("<li>" + gl_slide(s, n, grp, folder) + f"<p>{e(n)}</p></li>" for s, n in items)}</ul>'
    tabs = [("typography", "Typography", grid(GL_TYPE, "gl/type", "gl-t")), ("colour", "Colour", grid(GL_COLOUR, "gl", "gl-c")), ("layout", "Layout and spacing", grid(GL_LAYOUT, "gl", "gl-l")),
            ("examples", "Incorrect usage", f'<ul class="donts big" role="list">{"".join(f"<li><figure>{img(f"{IMG}gl/dont-{i}.webp", t)}<figcaption>{e(t)}</figcaption></figure></li>" for i, t in enumerate(GL_DONTS, 1))}</ul>')]
    return block("screens", "Documentation slides", tabs_area(tabs, "Guideline chapters", "slide-gal") + '<p class="wk-sub">Select a slide to read it full size.</p>'), [("screens", "Slides")]


# ================================================================ 03 BE U ONBOARDING 2.0
def O(stem, n):
    return f"{IMG}ob/{stem}-{n:02d}.webp"


# (board stem, screens, title, one-line description) in journey order
OB_STAGES = [
    ("start", "Start", "Splash and product selection",
     "The app opens on “Your Money, Your Way” with Log in and Sign up. New users select one of four products to proceed, then read a short product sheet with an Open account button.",
     [("splash-screen", 1, "Splash: Log in or Sign up"), ("product-selection", 1, "Select one to proceed"), ("product-selection", 2, "Be U Qard Saving Account-i"), ("product-selection", 3, "Be U Al-Awfar")]),
    ("prepare", "Prepare", "Know what you need before you start",
     "A preparation screen lists what is needed: availability, eKYC and PIDM protection. Open account stays disabled until the user confirms they are an eligible 18-year-old Malaysian.",
     [("product-selection-preparation-qsa", 1, "Here is everything you need"), ("product-selection-preparation-qsa", 2, "Eligibility confirmed, Open account enabled"),
      ("product-selection-preparation-aa", 1, "Al-Awfar: what you need"), ("product-selection-preparation-aa", 2, "Al-Awfar: what to know and provide")]),
    ("register", "Register", "Registration in small steps",
     "One question per screen: full name and MyKad number, mobile number, a one-time password, email, a second one-time password, then a passcode. The keyboard matches the field.",
     [("registration", 5, "Name and MyKad number"), ("registration", 7, "Mobile number"), ("registration", 9, "One-time password"), ("registration", 11, "Email"), ("registration", 13, "One-time password by email"), ("registration", 15, "Create your passcode")]),
    ("about", "About you", "Customer information",
     "Race, religion, marital status and the purpose of the account, then employment type, sector, occupation and annual income. Next stays disabled until each field is filled.",
     [("customer-information", 1, "About you"), ("customer-information", 5, "Personal details completed"), ("customer-information", 6, "Employment details"), ("customer-information", 10, "Employment completed")]),
    ("verify", "Verify", "eKYC with MyKad and face",
     "Verify identity with MyKad and a selfie: allow camera access, capture the front and back of the card, then the face. A verifying screen follows. Details are confirmed on the next screen.",
     [("ekyc", 1, "Verify your identity"), ("ekyc", 2, "Allow camera access"), ("ekyc", 3, "Front of card"), ("ekyc", 5, "Back of card"), ("ekyc", 7, "Capture your face"), ("jumio-details", 1, "Confirm your details")]),
    ("refer", "Referral", "Referral code",
     "A referral code can be entered, with a How it works explainer: share, open an account, earn rewards. A success animation follows a valid code.",
     [("referral-code", 1, "Referral code"), ("referral-code", 2, "Keyboard open"), ("referral-code", 3, "Code entered"), ("referral-code", 4, "Verifying")]),
    ("card", "Debit card", "Choose a debit card",
     "Swipe through card designs, confirm the mailing address, agree to the RM12 debit card fee and apply.",
     [("application-debit-card", 1, "Choose your design"), ("application-debit-card", 2, "Fantastic choice"), ("application-debit-card", 3, "Mailing address"), ("application-debit-card", 6, "Debit card fee"), ("application-debit-card", 7, "Application successful")]),
    ("activate", "Activate", "Activate with a first transfer",
     "Account activation is a first transfer from the customer’s own bank account: enter an amount, choose a bank, proceed through FPX, and see the transfer succeed.",
     [("account-activation", 1, "Enter amount"), ("account-activation", 3, "Amount entered"), ("account-activation", 4, "Bank chosen"), ("account-activation", 5, "Bank sign-in via FPX"), ("account-activation", 6, "Transfer successful")]),
]

# Level 4: every screen, grouped by board. (stem, count, board title, group tab, captions or None)
OB_BOARDS = [
    ("splash-screen", 1, "Splash screen", "start"), ("product-selection", 5, "Product selection", "start"),
    ("product-selection-preparation-qsa", 2, "Product selection preparation: Qard Savings", "start"), ("product-selection-preparation-aa", 2, "Product selection preparation: Al-Awfar", "start"),
    ("registration", 15, "Registration", "registration"), ("customer-information", 11, "Customer information", "registration"),
    ("ekyc", 8, "eKYC", "verification"), ("jumio-details", 2, "Jumio details", "verification"), ("referral-code", 4, "Referral code", "verification"),
    ("application-debit-card", 7, "Application debit card", "card"), ("ntbs", 4, "NTBS", "card"), ("ntbs-application-debit-card", 6, "NTBS application debit card", "card"),
    ("account-activation", 6, "Account activation", "activation"),
    ("registration-error", 7, "Registration error", "errors"), ("ekyc-error", 3, "eKYC error: manual snap", "errors"), ("referral-code-error", 1, "Referral code error", "errors"),
    ("transfer-unsuccessfull", 1, "Transfer unsuccessful", "errors"), ("unmatch", 4, "Unmatch", "errors"),
]
OB_TABS = [("start", "Start and product"), ("registration", "Registration"), ("verification", "Verification and referral"), ("card", "Debit card"), ("activation", "Activation"), ("errors", "Error and edge states")]
OB_PREVIEW = [("Splash", "splash-screen", 1), ("Product", "product-selection", 1), ("Prepare", "product-selection-preparation-qsa", 1), ("Register", "registration", 5), ("About you", "customer-information", 1),
              ("eKYC", "ekyc", 1), ("Referral", "referral-code", 1), ("Debit card", "application-debit-card", 1), ("Activate", "account-activation", 1)]


def ob_l2(p):
    stage_chips = "".join(f'<li><a href="{p["id"]}-case.html#{k}"><span>{i:02d}</span>{e(lab)}</a></li>' for i, (k, lab, *_r) in enumerate(OB_STAGES, 1))
    steps = [(a, f"Step {i} of {len(OB_PREVIEW)} of the journey.", [(O(s, n), f"{a} screen")]) for i, (a, s, n) in enumerate(OB_PREVIEW, 1)]
    hero = (f'<section id="overview" class="wk-sec ob-hero" aria-label="Overview"><div class="ob-hero-copy"><p class="ob-kicker">Interactive product journey</p>'
            f'<h2 class="ob-big">From a first tap to an active account.</h2><p class="wk-lead">{e(p["overview"])}</p>'
            f'{strip([("8", "journey stages"), ("89", "screens"), ("5", "error and edge flows")])}</div>'
            f'<div class="ob-hero-prev" aria-label="Journey preview"><p class="wk-k">Step through the journey</p>{seq("obp", steps, "ob-prev", "compact")}</div></section>')
    glance = "".join(f'<div class="wk-gl">{svg(ICON[["product", "building", "user", "clock"][i]], 20)}<dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in enumerate(p["facts"]))
    objectives = block("objectives", "Objectives", '<ol class="wk-chs" role="list">'
                       '<li class="wk-ch"><span class="wk-ch-n">01</span><h3>Choose, then understand</h3><p>A first-time user can choose a product and see what is needed before starting.</p></li>'
                       '<li class="wk-ch"><span class="wk-ch-n">02</span><h3>Verify and finish</h3><p>Identity is checked with eKYC, and the account is activated with a first transfer.</p></li>'
                       '<li class="wk-ch"><span class="wk-ch-n">03</span><h3>Regulated, in plain language</h3><p>Eligibility, suitability and protection rules are stated clearly without making opening an account feel like paperwork.</p></li>'
                       '<li class="wk-ch"><span class="wk-ch-n">04</span><h3>A bank that does not feel like a bank</h3><p>Interviews with students, gig workers and young earners found banking apps formal and impersonal.</p></li></ol>')
    stages = block("stages", "The journey, stage by stage", f'<ol class="ob-chips" role="list">{stage_chips}</ol>', sub="Each stage opens in the case study, with its screens.")
    products = block("products", "Products you can open", chips(["Be U Qard Saving Account-i", "Be U Al-Awfar", "Be U Term Deposit-i", "Be U Personal Financing-i"], "wk-tags big"))
    inner = hero + f'<dl class="wk-glance">{glance}</dl>' + objectives + stages + products
    return inner, [("overview", "Overview"), ("objectives", "Objectives"), ("stages", "Stages"), ("products", "Products")]


def ob_l3(p):
    panes = []
    for k, lab, title, desc, shots in OB_STAGES:
        fs = "".join(f'<li class="fs-s">{phone(O(s, n), cap, cap, "ob-stage-" + k)}</li>' for s, n, cap in shots)
        panes.append(f'<div class="ob-stage"><div class="ob-stage-t"><p class="wk-k">Stage</p><h3>{e(title)}</h3><p>{e(desc)}</p></div><ol class="filmstrip" role="list" tabindex="0" aria-label="{e(title)} screens. Scroll sideways.">{fs}</ol></div>')
    # anchor ids so every stage can be linked
    rail = seg("obj", [f"{i:02d}  {lab}" for i, (k, lab, *_r) in enumerate(OB_STAGES, 1)], panes, "ob-rail", "Journey stage", [st[0] for st in OB_STAGES])
    journey = block("journey", "The journey", rail, cls="ob-journey", sub="Choose a stage. Scroll the screens sideways and select one to enlarge it.")
    decisions = block("decisions", "Design decisions", '<ul class="wk-inss two" role="list">'
                      '<li class="wk-ins"><span class="wk-ch-n">01</span><h3>Know before you start</h3><p>A preparation screen lists what is needed before the first question.</p></li>'
                      '<li class="wk-ins"><span class="wk-ch-n">02</span><h3>No guesswork on eligibility</h3><p>Open account stays disabled until the user confirms they are eligible.</p></li>'
                      '<li class="wk-ins"><span class="wk-ch-n">03</span><h3>One question at a time</h3><p>Registration asks for a single thing per screen, and numeric keypads appear for numbers.</p></li>'
                      '<li class="wk-ins"><span class="wk-ch-n">04</span><h3>Waiting is shown</h3><p>One-time passwords show when another can be requested, and Next shows a countdown on the details confirmation.</p></li>'
                      '<li class="wk-ins"><span class="wk-ch-n">05</span><h3>A personal choice</h3><p>The debit card design is chosen by swiping through the options.</p></li>'
                      '<li class="wk-ins"><span class="wk-ch-n">06</span><h3>Errors handled</h3><p>Registration, eKYC, referral codes, details that do not match and failed transfers each have their own screens.</p></li></ul>')
    err_rows = [("Registration", "Under 18, wrong or locked one-time password, invalid email, mismatched passcode, too many tries", "registration-error", 1),
                ("eKYC", "Manual snap, when automatic capture of the card or face does not complete", "ekyc-error", 1),
                ("Referral code", "Invalid referral code, try again, with no limit on tries", "referral-code-error", 1),
                ("Details unmatch", "A mismatch between the name and MyKad number is stopped with a message", "unmatch", 2),
                ("Transfer", "Transfer unsuccessful: use an account in your own name, and retry", "transfer-unsuccessfull", 1)]
    er = "".join(f'<li><a href="{p["id"]}-details.html#errors"><span class="er-th">{img(O(s, n), "")}</span><span class="er-t"><strong>{e(a)}</strong><span>{e(b)}</span></span></a></li>' for a, b, s, n in err_rows)
    errors = block("errors", "When things go wrong", f'<ul class="ob-errors" role="list">{er}</ul>', sub="Five error and edge flows are designed alongside the main path.")
    inner = journey + decisions + errors + quiet("outcome", "Outcomes", "No results or metrics are shown for this project.",
                                                 ["Be U was built by a wider team. Every screen shown comes from my own working files.", "Screens contain sample data.", "The previous onboarding experience was not part of the supplied material, so no comparison is shown."])
    return inner, [("journey", "Journey"), ("decisions", "Decisions"), ("errors", "Errors"), ("outcome", "Outcomes")]


def ob_l4(p):
    tabs = []
    for tid, lab in OB_TABS:
        boards = [b for b in OB_BOARDS if b[3] == tid]
        html_ = ""
        for stem, count, title, _t in boards:
            shots = "".join(f'<li>{phone(O(stem, i), f"{title}, screen {i} of {count}", f"{i} of {count}", "ob4-" + stem)}</li>' for i in range(1, count + 1))
            board = f"{IMG}ob/board-{stem}.webp"
            html_ += (f'<section class="ob-board"><div class="ob-board-h"><h4>{e(title)}</h4><span>{count} screen{"s" if count != 1 else ""}</span>'
                      f'<a class="wk-btn sm" href="{board}" data-lb data-lb-group="ob4-board" data-caption="{e(title)}: original board">{svg(ICON["layout"], 16)}Original board</a></div>'
                      f'<ul class="ob-grid" role="list">{shots}</ul></section>')
        tabs.append((tid, lab, html_))
    return block("screens", "All screens", tabs_area(tabs, "Journey stages", "ob-gal") + '<p class="wk-sub">Select a screen to enlarge it. Boards are shown as designed, including notes.</p>'), [("screens", "Screens")]


# ================================================================ 04 FAMILY BANKING
F = lambda n, i: f"{IMG}fb/{n}-{i:02d}.webp"


def fb_l2(p):
    hero = (f'<section id="overview" class="wk-sec fb-hero" aria-label="Overview"><div class="fb-hero-copy"><p class="fb-kicker">Product UX case study</p>'
            f'<h2 class="fb-big">Control <em>≠</em> full access.<br>Autonomy <em>≠</em> zero visibility.</h2><p class="wk-lead">{e(p["overview"])}</p></div>'
            f'<div class="fb-hero-img">{lb(p["cover"], p["cover_alt"], p["cover_alt"], "fb-hero", img(p["cover"], p["cover_alt"], "", True), "wk-hero")}</div></section>')
    glance = "".join(f'<div class="wk-gl">{svg(ICON[["product", "building", "user", "clock"][i]], 20)}<dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in enumerate(p["facts"]))
    personas = block("people", "Two people, one tension", '<div class="fb-pers">'
                     '<article class="fb-per"><p class="fb-who"><b>A</b>Ahmad</p><p class="wk-k">Needs</p><p>Reduced spousal conflict, through clear shared expense visibility.</p>'
                     '<p class="wk-k">Control vs autonomy</p><p>Oversight of joint spending without micromanaging personal purchases.</p></article>'
                     '<article class="fb-per b"><p class="fb-who"><b>A</b>Aisyah</p><p class="wk-k">Needs</p><p>Comprehensive coverage, so nothing essential gets overlooked.</p>'
                     '<p class="wk-k">Control vs autonomy</p><p>Complete control over essentials while preserving her mother’s independence.</p></article></div>')
    feats = [("Approvals", "A parent approves or denies a request, from one list.", F("approval", 3), "approval"), ("Permission settings", "A monthly allowance, a weekly limit and permissions for each family member.", F("permission-settings", 2), "permissions"),
             ("Request permission", "A family member asks for money, with an amount, a reason and a date.", F("request-permission", 6), "request"), ("Payment over limit", "Scan and pay stops at the limit and offers a request.", F("payment-exceed-limit", 3), "limit")]
    ft = "".join(f'<li><a href="{p["id"]}-details.html#{t}"><span class="ft-ph">{img(s, "")}</span><span class="ft-t"><strong>{e(a)}</strong><span>{e(b)}</span></span><span class="wk-hl-go">Inspect {svg(ICON["arrow"], 16)}</span></a></li>' for a, b, s, t in feats)
    features = block("features", "Key features, as designed", f'<ul class="fb-feats" role="list">{ft}</ul>', sub="Four flows across a main account and a supplementary account.")
    inner = hero + f'<dl class="wk-glance">{glance}</dl>' + personas + features
    return inner, [("overview", "Overview"), ("people", "People"), ("features", "Features")]


def fb_l3(p):
    both = lambda t, items: f'<div class="fb-why-c"><h3>{e(t)}</h3><ul role="list">{"".join("<li>" + e(i) + "</li>" for i in items)}</ul></div>'
    why = block("why", "Why this matters for design", seg("why", ["Only control", "Only autonomy", "Both"],
                [both("If we design only for control", ["Apps feel strict, stressful, and cold", "Users resist using them", "Family conflict increases"]),
                 both("If we design only for autonomy", ["Users feel anxious", "Important things get missed", "Trust breaks when problems happen"]),
                 '<div class="fb-why-c both"><h3>Good design supports</h3><ul role="list"><li>Shared visibility (summaries, patterns)</li><li>Adjustable permissions</li><li>Clear roles</li><li>Evolution over time</li></ul></div>'],
                "fb-why", "Design for"), sub="Choose what the design leans on.")
    pr = [("Independence with visibility", "People keep control with the right level of awareness."), ("Trust grows over time", "Access and permissions evolve as needs change."), ("Keep things simple", "Shared money feels clear, not overwhelming.")]
    pc = "".join(f'<li class="wk-ins"><span class="wk-ch-n">{i:02d}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>' for i, (a, b) in enumerate(pr, 1))
    strat = block("strategy", "Strategy: three principles", f'<ul class="wk-inss" role="list">{pc}</ul>'
                  '<div class="fb-addr"><div><p class="wk-k">This addresses</p><ul role="list"><li>Control anxiety</li><li>Security concerns</li><li>Different comfort levels with money management</li></ul></div>'
                  '<div class="avoid"><p class="wk-k">This avoids</p><ul role="list"><li>Full shared accounts</li><li>Constant monitoring</li><li>One-size-fits-all setups</li></ul></div></div>'
                  '<p class="wk-lead">Role-based validation (caregiver, planner, dependent) captures emotional fit, not just usability. Users are prioritised by responsibility and emotional risk, starting with those who carry the most financial weight, then designed for across life stages.</p>')
    ideas = ["Family dashboard with spending summaries instead of transaction lists", "Accounts that evolve as users grow: Teen → Young Adult → Independent", "Real-time notifications for transparent communication and decisions among family members",
             "Customisable user profiles for each family member’s needs and permissions", "Adaptive suggestions and summaries based on user behaviour", "An educational section on financial literacy and responsible money management",
             "Automated allocation of funds for family goals", "A simulation feature to teach financial decision-making and its consequences", "A shared family calendar for financial milestones and important dates"]
    il = "".join(f'<li><span>{i:02d}</span>{e(t)}</li>' for i, t in enumerate(ideas, 1))
    explore = block("explore", "UX exploration: nine ideas", f'<ol class="fb-ideas" role="list">{il}</ol>', sub="From the brainstorm, before the flows were designed.")
    loop = [("A payment goes over the limit", "Fatimah scans a QR code. RM250 is more than her account limit of RM50, so a warning shows and a snackbar offers Request now.", [(F("payment-exceed-limit", 3), "Fatimah: payment over the limit")]),
            ("She asks for permission", "A new request takes an amount, a reason and a date. Request now is disabled until the amount is entered.", [(F("request-permission", 6), "Fatimah: new request with an amount")]),
            ("Waiting for approval", "The request is sent. A screen says Sending request, waiting for your parent’s approval.", [(F("payment-exceed-limit", 4), "Fatimah: sending request")]),
            ("Ahmad sees a pending request", "The Approvals list shows one pending request from Fatimah for new headphones, RM200.", [(F("approval", 2), "Ahmad: approvals list")]),
            ("He approves or denies", "Deny or Approve sits under the request. Approving shows Transaction approved.", [(F("approval", 3), "Ahmad: deny or approve"), (F("approval", 4), "Ahmad: transaction approved")]),
            ("Everything is caught up", "With no requests left, the list shows All caught up.", [(F("approval", 5), "Ahmad: all caught up")])]
    flow = block("flow", "The approval loop", seq("loop", loop, "fb-loop", "dual"), sub="Step through a request from a supplementary account to the main account.")
    perm = block("permissions", "Permissions that grow", '<div class="fb-perm">'
                 f'<div class="fb-perm-ph">{phone(F("permission-settings", 2), "Permission settings for Fatimah, a supplementary account", "Fatimah, supplementary", "fb-perm")}{phone(F("permission-settings", 3), "Permission settings for Waifu, the main account", "Waifu, main account", "fb-perm")}</div>'
                 '<div class="fb-perm-t"><p class="wk-lead">Each member has a monthly allowance, a weekly spending limit and permissions to view all transactions, send money or manage budgeting.</p>'
                 '<p class="wk-callout"><b>Evolving permissions</b>“Adjust these settings as Fatimah grows and demonstrates responsibility.”</p>'
                 '<p class="wk-note">The principle “trust grows over time” shows up directly in the screen: a supplementary account has a weekly limit and fewer permissions, and a main account has more.</p></div></div>')
    inner = why + strat + explore + flow + perm + quiet("outcome", "Outcomes and learnings", "This case study does not include outcomes or metrics.",
                                                        ["The material is a brainstorm and four designed flows.", "Screens contain sample data and names."])
    return inner, [("why", "Why"), ("strategy", "Strategy"), ("explore", "Explore"), ("flow", "Flow"), ("permissions", "Permissions"), ("outcome", "Outcomes")]


FB_TABS = [
    ("approval", "Approval", "Main account", "approval", 5, [
        ("Home with the Approvals action", [(82, 26, "An Approvals action on the home screen with a badge for pending requests."), (14, 57, "Quick actions list family members and bills, below this month’s spending.")]),
        ("Approvals, one pending request", []), ("Deny or Approve", [(50, 41, "Deny and Approve sit directly under the request they affect.")]), ("Transaction approved", []), ("All caught up", [])],
        ["The home screen carries the family balance, this month’s spending by category, quick actions and recent activity.", "Approvals follow the request from pending, to approved, to an empty state."]),
    ("permissions", "Permission settings", "Main account", "permission-settings", 3, [
        ("Family members", [(86, 32, "Weekly spending, shown against each supplementary member’s limit.")]),
        ("Fatimah, supplementary", [(50, 47, "A weekly spending limit with a slider, RM100 of RM500."), (50, 75, "Evolving Permissions: settings change as the member grows.")]), ("Waifu, main account", [])],
        ["Family members are listed as Spouse and Supplementary, with weekly spending against a limit.", "Fatimah’s sheet has Budget and Limits, with a monthly allowance and a weekly limit, then Permissions."]),
    ("request", "Request permission", "Supplementary account", "request-permission", 7, [
        ("Home, waiting for approval", [(50, 34, "A banner shows the request is waiting for a parent’s approval.")]), ("Requests: pending", []), ("Requests: approved", []), ("Requests: declined", []),
        ("New request, empty", []), ("New request, filled", []), ("Request sent", [])],
        ["Requests are sorted into Pending, Approved and Declined.", "A new request takes an amount, a reason and a need-by date."]),
    ("limit", "Payment over limit", "Supplementary account", "payment-exceed-limit", 5, [
        ("Scan and pay", []), ("Enter amount", [(50, 44, "The account limit is stated under the amount.")]), ("Over the limit", [(50, 44, "The amount shows over the limit, with Pay Now still available.")]),
        ("Sending request", []), ("Payment completed", [])],
        ["The limit is shown under the amount field before the user pays.", "Going over the limit offers a request to the parent."]),
]


def fb_l4_tabs(p):
    tabs = []
    for tid, lab, acct, stem, count, caps, dets in FB_TABS:
        screens = []
        for i, (cap, pins) in enumerate(caps, 1):
            screens.append({"img": F(stem, i), "alt": f"{acct}, {lab}: {cap}", "n": f"{i:02d}", "t": cap, "pins": [{"x": x, "y": y, "t": t} for x, y, t in pins]})
        tabs.append({"id": tid, "label": lab, "screens": screens, "details": [(acct, d) for d in dets[:1]] + [("In this flow", d) for d in dets[1:]],
                     "board": f"{IMG}fb/board-{stem}.webp", "board_alt": f"{acct}, {lab}: original artboard", "wrap": count > 5})
    return tabs


# ================================================================ 05 SMART SPEND
SS_ROWS = [("User manually checks balance, bills, and recent spending", "AI analyses all context in one step"), ("Bank = information provider", "Bank = financial decision partner"),
           ("User carries the reasoning burden", "User gets context at the moment of decision")]
SS = lambda n, i: f"{IMG}ss/{n}-{i:02d}.webp"

# Figures exactly as printed on the Assess screens (sample data). Nothing here is interpolated.
SS_VERDICTS = [
    dict(k="800", amt="RM800", tag="Comfortable", cls="ok", head="Your purchase looks manageable", after="RM2,450", free="RM1,250", parts=[800, 450, 750, 1250], short=None, shot=1),
    dict(k="1200", amt="RM1,200", tag="Consider", cls="mid", head="This purchase would tighten things up", after="RM2,050", free="RM850", parts=[1200, 450, 750, 850], short=None, shot=2),
    dict(k="2800", amt="RM2,800", tag="Not recommended", cls="no", head="This purchase looks risky right now", after="RM450", free="", parts=[2800, 450, 750, 0], short="RM750", shot=3),
]
SS_STAGES = [
    ("understand", "Understand", "Home to the question",
     "Home shows the available balance split into committed and free, based on bills due before the next income. A card asks “Planning a purchase?” and opens Smart Spend, where the person enters an amount, what it is for and when they plan to buy it.",
     [(SS("understand", 1), "Home: available balance, upcoming commitments and next income"), (SS("understand", 2), "Smart Spend: Can I afford this?")]),
    ("explore", "Explore", "See the money after the purchase",
     "“Why this looks manageable” lays out the money after the purchase: current balance, the purchase, upcoming commitments, estimated everyday spending and what remains. An AI explanation sits beneath it, other amounts can be tried, and Compare scenarios sets two amounts side by side with the difference in buffer.",
     [(SS("explore", 1), "Why this looks manageable: money after this purchase"), (SS("explore", 2), "Compare scenarios: RM800 against RM1,200")]),
    ("assess", "Assess", "Four possible answers",
     "The answer is a verdict with a reason: Comfortable, Consider, Not recommended, or Insufficient data when bills are not linked and there is not enough history. Each one explains itself and offers a next step.",
     [(SS("assess", i), a) for i, a in enumerate(["Comfortable: your purchase looks manageable", "Consider: this purchase would tighten things up", "Not recommended: this purchase looks risky right now",
                                                  "Insufficient data: we need a little more information"], 1)]),
]


def ss_compare(big=False):
    wo = "".join(f'<li>{e(a)}</li>' for a, b in SS_ROWS)
    wi = "".join(f'<li>{e(b)}</li>' for a, b in SS_ROWS)
    return seg("ss", ["Without Smart Spend", "With Smart Spend"], [f'<ol class="ss-rows" role="list">{wo}</ol>', f'<ol class="ss-rows with" role="list">{wi}</ol>'], "ss-seg" + (" big" if big else ""), "Compare")


def ss_stage_panes():
    panes = []
    for sid, lab, sub, txt, ims in SS_STAGES:
        ph = "".join(phone(src, alt, alt.split(":")[0], "ss-" + sid) for src, alt in ims)
        panes.append(f'<div class="ss-stage"><div class="ss-stage-t"><p class="wk-k">{e(sub)}</p><h3>{e(lab)}</h3><p>{e(txt)}</p>'
                     f'<a class="wk-btn sm" href="project-5-details.html#{sid}">Inspect these screens{svg(ICON["arrow"], 16)}</a></div><div class="ss-stage-ph n{len(ims)}">{ph}</div></div>')
    return seg("ssg", [f"{i}  {l}" if False else l for _, l, _, _, _ in SS_STAGES], panes, "ss-seg ss-stages", "Stage", keys=[x[0] for x in SS_STAGES])


def ss_viz():
    """Where RM3,250 goes, for the three amounts the Assess screens show. Bars share one scale (RM4,000) so the shortfall is visible."""
    SCALE = 4000
    names = ["This purchase", "Committed", "Everyday", "Free"]
    cl = ["bp", "bc", "be", "bf"]
    panes = []
    for v in SS_VERDICTS:
        segs = "".join(f'<i class="{c}" style="flex:{n} 0 0" title="{nm} RM{n:,}"></i>' for c, nm, n in zip(cl, names, v["parts"]) if n)
        leg = "".join(f'<li><i class="{c}"></i>{nm}<b>RM{n:,}</b></li>' for c, nm, n in zip(cl, names, v["parts"]) if n)
        tot = sum(v["parts"])
        pad = f'<i class="pad" style="flex:{SCALE - tot} 0 0"></i>' if tot < SCALE else ""
        mark = f'<span class="ss-bal" style="left:{3250 / SCALE * 100:.2f}%"><b>Balance RM3,250</b></span>'
        res = (f'<p class="ss-short">Short by <b>{v["short"]}</b>. This purchase would use more than your balance plus upcoming needs.</p>' if v["short"]
               else f'<p class="ss-free">Free after this purchase <b>{v["free"]}</b></p>')
        panes.append(f'<div class="ss-viz {v["cls"]}"><div class="ss-v-h"><span class="ss-chip {v["cls"]}">{e(v["tag"])}</span><h3>{e(v["head"])}</h3></div>'
                     f'<div class="ss-bar-w"><div class="ss-bar" role="img" aria-label="Where RM3,250 goes if {v["amt"]} is spent">{segs}{pad}</div>{mark}</div>'
                     f'<ul class="ss-leg" role="list">{leg}</ul>{res}'
                     f'<dl class="ss-tiles"><div><dt>After purchase</dt><dd class="{v["cls"]}">{v["after"]}</dd></div><div><dt>Upcoming commitments</dt><dd>RM450</dd></div><div><dt>Est. everyday spending</dt><dd>RM750</dd></div></dl></div>')
    return seg("ssv", [f"Spend {v['amt']}" for v in SS_VERDICTS], panes, "ss-seg", "Amount")


def ss_l2(p):
    hero = (f'<section id="overview" class="wk-sec ss-hero" aria-label="Overview"><div class="ss-hero-copy"><p class="ss-kicker">Fintech experience</p>'
            f'<h2 class="ss-big">“Can I afford this?” <mark>Answered before you spend.</mark></h2><p class="wk-lead">{e(p["overview"])}</p>'
            f'{strip([("3", "stages"), ("8", "screens"), ("4", "verdicts")])}</div>'
            f'<div class="ss-hero-img">{lb(p["cover"], p["cover_alt"], p["cover_alt"], "ss-hero", img(p["cover"], p["cover_alt"], "", True), "wk-hero")}</div></section>')
    glance = "".join(f'<div class="wk-gl">{svg(ICON[["product", "building", "user", "clock"][i]], 20)}<dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in enumerate(p["facts"]))
    stages = block("stages", "Three stages", ss_stage_panes(), sub="Understand the question, explore the money after the purchase, then assess the answer.", cls="ss-stagesec")
    comp = block("compare", "Without and with", ss_compare(True), sub="The shift in one switch.", cls="ss-compare")
    inner = hero + f'<dl class="wk-glance">{glance}</dl>' + stages + comp
    return inner, [("overview", "Overview"), ("stages", "Stages"), ("compare", "Compare")]


def ss_l3(p):
    idea = block("idea", "The idea", '<div class="wk-statement"><p>The bank stops being <mark>a place to look things up</mark> and becomes <mark>a partner at the moment of decision</mark>.</p>'
                 '<p class="two">Smart Spend brings balance, bills and recent spending together, so the reasoning is done for the person, not by them.</p></div>')
    flow = [("Home asks the question", "Available RM3,250 is split into committed and free. “Planning a purchase?” invites the person to check before they spend.", [(SS("understand", 1), "Home")]),
            ("An amount, a purpose, a date", "RM800 for a new phone, today. The figures compare against the cash position on that date.", [(SS("understand", 2), "Can I afford this?")]),
            ("The money after this purchase", "Balance, purchase, commitments and everyday spending add up to an estimated RM1,250 remaining, with an AI explanation.", [(SS("explore", 1), "Why this looks manageable")]),
            ("What if it were more?", "Two amounts side by side: RM800 leaves a RM1,250 buffer, RM1,200 leaves RM850, which is RM400 less.", [(SS("explore", 2), "Compare scenarios")]),
            ("A verdict with a reason", "Comfortable, Consider, Not recommended, or Insufficient data. Each states why, shows where the money goes and offers a next step.", [(SS("assess", 1), "Comfortable"), (SS("assess", 2), "Consider")])]
    journey = block("journey", "From question to verdict", seq("ssj", flow, "ss-j", "ss-flow"), sub="Step through the screens in order.", cls="ss-story")
    viz = block("numbers", "Where the money goes", ss_viz(), sub="The three amounts the Assess screens show, drawn from their own figures (sample data).", cls="ss-vizsec")
    lack = ('<div class="ss-nodata"><div><span class="ss-chip none">Insufficient data</span><h3>When there is not enough to say</h3>'
            '<p>If bills are not linked and there is little transaction history, Smart Spend does not guess. It lists what it knows (current balance, this purchase), what is missing (upcoming commitments, recent spending pattern) and asks the person to review commitments.</p></div>'
            f'<div class="ss-nodata-ph">{phone(SS("assess", 4), "Insufficient data: we need a little more information", "", "ss-nd")}</div></div>')
    nodata = block("limits", "When the data is thin", lack, cls="ss-nodsec")
    shifts = ""
    for i, ((a, b), lab) in enumerate(zip(SS_ROWS, ["Effort", "The bank’s role", "Reasoning"]), 1):
        shifts += (f'<article class="ss-shift"><p class="ss-n">{i:02d}<span>{e(lab)}</span></p><div class="ss-from"><span>Without</span><p>{e(a)}</p></div>'
                   f'<div class="ss-ar" aria-hidden="true">{svg(ICON["arrow"], 28)}</div><div class="ss-to"><span>With Smart Spend</span><p>{e(b)}</p></div></article>')
    shifts = block("shifts", "Three shifts", f'<div class="ss-shifts">{shifts}</div>', cls="ss-story", sub="Each row moves a piece of work from the person to the product.")
    inner = idea + journey + viz + nodata + shifts + quiet("scope", "Scope of this case study", "The material is eight screens and a Without / With comparison.",
                                                          ["No usage results or metrics are shown. Every figure on these pages is sample data from the screens.", "Screens come from my own working files."])
    return inner, [("idea", "Idea"), ("journey", "Journey"), ("numbers", "Numbers"), ("limits", "Thin data"), ("shifts", "Shifts"), ("scope", "Scope")]


SS_TABS = [
    ("understand", "Understand", "Home and question", "understand", [
        ("Home", [(90, 14, "Available balance, split into committed and free, based on bills due before the next income."), (78, 37, "Planning a purchase? A single button, Check a purchase, starts Smart Spend.")]),
        ("Can I afford this?", [(62, 27, "The amount, shown in large type."), (92, 44, "What is it for: a text field with quick choices (New phone, Holiday, New laptop, Big purchase)."), (92, 95, "Check my spending, once an amount is entered.")])],
        ["The home screen carries available balance, upcoming commitments, recent transactions and the next income.", "The question asks for an amount, a purpose and a date, and says it compares against the cash position on that date."]),
    ("explore", "Explore", "Money after the purchase", "explore", [
        ("Why this looks manageable", [(94, 45, "Estimated remaining: RM1,250, until the next income on 1 Sep."), (94, 60, "AI explains, in a sentence, why the remaining balance gives a buffer."), (94, 77, "Try another amount: RM1,000, RM1,800, RM1,200 or RM1,500.")]),
        ("Compare scenarios", [(50, 31, "RM800 against RM1,200: each bar shows buffer left (RM1,250 and RM850)."), (94, 66, "Difference: RM400 less buffer.")])],
        ["The breakdown lists current balance, the purchase, upcoming commitments and estimated everyday spending.", "Compare scenarios ends with Done and Change amount."]),
    ("assess", "Assess", "Four verdicts", "assess", [
        ("Comfortable", [(46, 16, "The verdict, as a label."), (90, 36, "Where RM3,250 goes: this purchase, everyday, committed and free."), (94, 76, "Why this looks manageable.")]),
        ("Consider", [(46, 16, "Amber: the buffer is smaller than usual."), (90, 36, "The same bar with RM1,200 spent, leaving RM850 free.")]),
        ("Not recommended", [(94, 50, "Short by RM750: the purchase would use more than the balance plus upcoming needs.")]),
        ("Insufficient data", [(97, 59, "Upcoming commitments and recent spending pattern are marked Missing."), (93, 89, "Review commitments, or Skip for now.")])],
        ["Each verdict has its own colour and a reason, and offers Explore another amount or See breakdown.", "Insufficient data names what is known and what is missing, rather than guessing."]),
]


def ss_l4_tabs(p):
    tabs = []
    for tid, lab, sub, stem, caps, dets in SS_TABS:
        screens = [{"img": SS(stem, i), "alt": f"{lab}: {cap}", "n": f"{i:02d}", "t": cap, "pins": [{"x": x, "y": y, "t": t} for x, y, t in pins]} for i, (cap, pins) in enumerate(caps, 1)]
        tabs.append({"id": tid, "label": lab, "screens": screens, "details": [(sub, d) for d in dets[:1]] + [("In this stage", d) for d in dets[1:]],
                     "board": f"{IMG}ss/board-{stem}.webp", "board_alt": f"{lab}: original artboard"})
    return tabs


L4_TABS = {"project-4": fb_l4_tabs, "project-5": ss_l4_tabs}


# ================================================================ dispatch
STORIES = {
    "project-1": (ds_l2, ds_l3, ds_l4), "project-2": (gl_l2, gl_l3, gl_l4), "project-3": (ob_l2, ob_l3, ob_l4),
    "project-4": (fb_l2, fb_l3, None), "project-5": (ss_l2, ss_l3, None),
}
