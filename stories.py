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


try:
    PHONE_BG = json.load(open(os.path.join(W.ROOT, "phone_bg.json")))
except OSError:
    PHONE_BG = {}


def ratio(src):
    pw, ph = W.webp_size(src)
    return ph / pw


def phone(src, alt, cap="", group="", w=None, frame=None):
    """One device screen. `frame` is the height/width ratio of the shared frame for its sequence: every screen in the
    sequence gets the same frame, the screen keeps its own proportions and any spare space takes its own background colour."""
    pw, ph = W.webp_size(src)
    im = f'<img src="{e(src)}" alt="{e(alt)}" width="{pw}" height="{ph}" loading="lazy" decoding="async">'
    inner = lb(src, alt, cap or alt, group or "ph", im, "ph-a") if group else im
    fr = ""
    if frame and ph / pw <= frame + 0.005:
        fr = f' class="ph-f fixed" style="--fr:{frame:.3f};--bg:{PHONE_BG.get(src, "#fff")}"'
    return f'<figure class="ph"><div{fr or " class=ph-f"}>{inner}</div>' + (f'<figcaption>{e(cap)}</figcaption>' if cap else "") + '</figure>'


def frame_of(srcs):
    """Shared frame ratio for a set of screens: the tallest of them, so none is cropped or stretched. Very tall scrolls stay natural."""
    r = max(ratio(s) for s in srcs)
    return r if r <= 2.62 else None


def seq(sid, steps, group, cls=""):
    """Step-by-step screen sequence. steps: [(title, text, [(src, alt)...])]. Buttons, arrows and keys step through it; without JS all steps are listed."""
    items = ""
    fr = frame_of([s for _, _, ims in steps for s, _ in ims])
    for i, (t, d, ims) in enumerate(steps, 1):
        ph = "".join(phone(s, a, a if "dual" in cls else "", group, frame=fr) for s, a in ims)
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
    gal = block("screens", "The sheets", tabs_area(tabs, "Spec sheet families", "spec-gal") + '<p class="wk-sub">Select a sheet to enlarge it.</p>')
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


def gl_l4(p):
    def grid(items, folder, grp):
        return f'<ul class="slide-grid" role="list">{"".join("<li>" + gl_slide(s, n, grp, folder) + f"<p>{e(n)}</p></li>" for s, n in items)}</ul>'
    tabs = [("typography", "Typography", grid(GL_TYPE, "gl/type", "gl-t")), ("colour", "Colour", grid(GL_COLOUR, "gl", "gl-c")), ("layout", "Layout and spacing", grid(GL_LAYOUT, "gl", "gl-l")),
            ("examples", "Incorrect usage", f'<ul class="donts big" role="list">{"".join(f"<li><figure>{img(f"{IMG}gl/dont-{i}.webp", t)}<figcaption>{e(t)}</figcaption></figure></li>" for i, t in enumerate(GL_DONTS, 1))}</ul>')]
    return block("screens", "The slides", tabs_area(tabs, "Guideline chapters", "slide-gal") + '<p class="wk-sub">Select a slide to read it.</p>'), [("screens", "Slides")]


# ================================================================ 03 BE U ONBOARDING 2.0
def O(stem, n):
    return f"{IMG}ob/{stem}-{n:02d}.webp"


# (board stem, screens, title, one-line description) in journey order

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


def ob_l4(p):
    tabs = []
    for tid, lab in OB_TABS:
        boards = [b for b in OB_BOARDS if b[3] == tid]
        html_ = ""
        for stem, count, title, _t in boards:
            fr = frame_of([O(stem, i) for i in range(1, count + 1)])
            shots = "".join(f'<li>{phone(O(stem, i), f"{title}, screen {i} of {count}", f"{i} of {count}", "ob4-" + stem, frame=fr)}</li>' for i in range(1, count + 1))
            board = f"{IMG}ob/board-{stem}.webp"
            html_ += (f'<section class="ob-board"><div class="ob-board-h"><h4>{e(title)}</h4><span>{count} screen{"s" if count != 1 else ""}</span>'
                      f'<a class="wk-btn sm" href="{board}" data-lb data-lb-group="ob4-board" data-caption="{e(title)}: original board">{svg(ICON["layout"], 16)}Original board</a></div>'
                      f'<ul class="ob-grid" role="list">{shots}</ul></section>')
        tabs.append((tid, lab, html_))
    return block("screens", "All screens", tabs_area(tabs, "Journey stages", "ob-gal") + '<p class="wk-sub">Select a screen to enlarge it.</p>'), [("screens", "Screens")]


# ================================================================ 04 FAMILY BANKING
F = lambda n, i: f"{IMG}fb/{n}-{i:02d}.webp"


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


# ================================================================ simple page pieces (Levels 2 and 3)
def hero(cls, kicker, headline, lead, visual):
    """Level 2 hero: one headline, one sentence, one visual."""
    return (f'<section id="overview" class="wk-sec {cls}-hero" aria-label="Overview"><div class="{cls}-hero-copy"><p class="{cls}-kicker">{e(kicker)}</p>'
            f'<h2 class="{cls}-big">{headline}</h2><p class="wk-lead">{e(lead)}</p></div><div class="{cls}-hero-img">{visual}</div></section>')


def hero_img(src, alt, group):
    """A sheet or slide shown whole: the frame takes the picture's own proportions, so nothing is cropped."""
    pw, ph = W.webp_size(src)
    return (f'<a class="wk-hero" style="aspect-ratio:{pw} / {ph}" href="{e(src)}" data-lb data-lb-group="{group}" data-caption="{e(alt)}">'
            f'{img(src, alt, "", True)}<span class="wk-zoom">{svg(ICON["plus"], 16)}Enlarge</span></a>')


def hero_phones(srcs, group):
    fr = frame_of([s for s, _ in srcs])
    return '<div class="hero-ph">' + "".join(phone(s, a, "", group, frame=fr) for s, a in srcs) + '</div>'


def glance(p):
    return '<dl class="wk-glance">' + "".join(f'<div class="wk-gl">{svg(ICON[["product", "building", "user", "clock"][i]], 20)}<dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in enumerate(p["facts"])) + '</dl>'


def about(challenge, worked):
    """The challenge, and what I worked on. Plain words, two short columns."""
    li = "".join(f"<li>{e(w)}</li>" for w in worked)
    return (f'<section id="about" class="wk-sec reveal st-two" aria-label="The challenge and my work"><div><p class="wk-k">The challenge</p><p class="st-lead">{e(challenge)}</p></div>'
            f'<div><p class="wk-k">What I worked on</p><ul class="st-list" role="list">{li}</ul></div></section>')


def points(items):
    """Three plain points: a number, a short title, one line."""
    li = "".join(f'<li><b>{i:02d}</b><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(items, 1))
    return f'<ol class="st-points" role="list">{li}</ol>'


def grid_explorer():
    panes = []
    for name, rng, m in GRID:
        cols = "".join("<i></i>" for _ in range(12))
        panes.append(f'<div class="gx"><div class="gx-frame" style="--m:{m}"><div class="gx-cols">{cols}</div></div>'
                     f'<p class="gx-line"><b>{e(name)}</b> · screens {e(rng)} px wide · {m} px side margins · 12 columns</p></div>')
    return seg("gx", [g[0] for g in GRID], panes, "gx-seg", "Screen size")


# ================================================================ 01 BE U DESIGN SYSTEM: how I created a consistent foundation
def ds_l2(p):
    ds_assert_complete()
    hero_ = hero("ds", "Design system", "One foundation<br>for every screen.", "Colours, text styles, spacing and ready-made parts that every Be U screen is built from.",
                 hero_img(f"{IMG}ds/tok-primitives-2.webp", "Colour ramps from the Be U design system: Beige, Red and Yellow", "ds-hero"))
    ab = about("As an app grows, the same button or colour can drift apart from screen to screen. A shared foundation keeps them the same.",
               ["Colours, with light and dark versions", "Text styles and spacing", "Layout grids for phones, tablets and desktop", "Ready-made parts: buttons, inputs, cards, navigation and more"])
    return hero_ + glance(p) + ab, [("overview", "Overview"), ("about", "Challenge")]


def ds_l3(p):
    rows = "".join(f'<li><button type="button" class="tc-row" data-role="{r}" aria-pressed="{"true" if i == 0 else "false"}"><i style="background:{hx}"></i><span>{e(r)}</span></button></li>' for i, (r, lt, dk, hx) in enumerate(CORE))
    panes = ""
    for i, (r, lt, dk, hx) in enumerate(CORE):
        panes += (f'<div class="tc-pane" data-for="{r}"{"" if i == 0 else " hidden"}><ol class="tc-chain" role="list"><li><span class="tc-k">Name used in screens</span><b>{e(r)}</b></li>'
                  f'<li class="tc-ar" aria-hidden="true">{svg(ICON["arrow"], 20)}</li><li class="sw"><i style="background:{hx}"></i><span class="tc-k">Light mode colour</span><b>{e(lt)}</b></li></ol>'
                  f'<p class="tc-dark"><span class="tc-k">Dark mode</span><b>{e(dk)}</b></p></div>')
    chain = f'<div class="tc" data-tc><ul class="tc-list" role="list" aria-label="Colour names">{rows}</ul><div class="tc-out">{panes}</div></div>'
    one = block("colour", "Pick a colour once", '<p class="wk-lead">Every colour has a job name, like “accent” or “negative”. Screens use the name, so light and dark mode each get the right colour.</p>' + chain, cls="ds-tokens")
    two_ = [spec(s, n, "ds-text", note=nt) for s, n, nt in [("heading", "Heading", "Large titles"), ("paragraph", "Paragraph", "Reading text"), ("label", "Label", "Buttons and small text")]]
    text = block("text", "Text follows four roles", '<p class="wk-lead">Display, Heading, Paragraph and Label. Pick the role, and the size and spacing come with it.</p>'
                 f'<ul class="spec-grid three" role="list">{"".join("<li>" + x + "</li>" for x in two_)}</ul>')
    parts = [spec(s, n, "ds-parts", note=nt) for s, n, nt in [("banner", "Banner", "Four colours for four kinds of message"), ("snackbars", "Snackbar", "A quick message that fades away"), ("empty-state", "Empty state", "What to show when there is nothing yet")]]
    comp = block("parts", "Then the parts", '<p class="wk-lead">Buttons, cards, inputs and navigation are built from the same colours and text. Each part has one sheet showing its versions.</p>'
                 f'<ul class="spec-grid three" role="list">{"".join("<li>" + x + "</li>" for x in parts)}</ul>'
                 f'<p class="st-more"><a class="wk-btn sm" href="{p["id"]}-details.html">See all {ds_total() - 6} sheets{svg(ICON["arrow"], 16)}</a></p>')
    return one + text + comp, [("colour", "Colour"), ("text", "Text"), ("parts", "Parts")]


# ================================================================ 02 BE U DESIGN GUIDELINE: how I helped the team design consistently
def gl_l2(p):
    hero_ = hero("gl", "Design guideline", "One way to design,<br><em>written down.</em>", "Simple rules for type, colour and layout, so everyone on the team makes the same choices.",
                 hero_img(f"{IMG}gl/frame-6.webp", "Guideline slide: accent and feedback colours", "gl-hero"))
    ab = about("A design system only works when everyone uses it the same way. The team needed the rules in one clear place.",
               ["Type: which font, and when to use each style", "Colour: the main brand colour, supporting colours and safe pairings", "Layout: spacing, margins and grids", "Examples of what not to do"])
    ch = [("typography", "01", "Typography", "Which fonts to use, and how to make text easy to read."), ("colour", "02", "Colour", "One main colour, used with care."), ("layout", "03", "Layout and spacing", "Small steps in spacing and a 12-column grid.")]
    rows = "".join(f'<li><a href="{p["id"]}-case.html#{i}"><span class="ch-n">{n}</span><span class="ch-t"><strong>{e(a)}</strong><span>{e(d)}</span></span><span class="wk-hl-go">Read {svg(ICON["arrow"], 16)}</span></a></li>' for i, n, a, d in ch)
    chap = block("chapters", "Three chapters", f'<ol class="gl-toc plain" role="list">{rows}</ol>')
    return hero_ + glance(p) + ab + chap, [("overview", "Overview"), ("about", "Challenge"), ("chapters", "Chapters")]


def gl_l3(p):
    t = (f'<article class="gl-spread"><div class="gl-spread-t"><p class="gl-take">Inter for text, Roboto Mono for numbers. Four roles (Display, Heading, Label and Paragraph) cover every size.</p></div>'
         f'{gl_slide("fonts", "Fonts", "gl-type", "gl/type")}</article>')
    ch1 = block("typography", "Typography: one typeface", t, cls="gl-chap")
    pairs = "".join(f'<li style="--bg:{bg};--fg:{fg}"><span class="pr-t">{tt}</span><span class="pr-l">{e(l)}</span><span class="pr-r">{e(r)}</span></li>' for tt, fg, bg, l, r in GL_PAIRS)
    c2 = ('<p class="wk-lead">Be U Magenta is the main colour. It is used with care so text stays easy to read, and Dark Violet on White is the safest pairing.</p>'
          '<p class="wk-k">Select a swatch to copy its colour code</p>' + swatches() + '<p class="wk-k">Safe pairings</p>' + f'<ul class="pairs" role="list">{pairs}</ul>')
    ch2 = block("colour", "Colour: one main colour", c2, cls="gl-chap")
    ladder = "".join(f'<li style="--s:{n}px"><i></i><span>{n}</span></li>' for n in (16, 24, 36, 48, 64))
    l3 = ('<p class="wk-lead">Spacing grows in small steps of four. On the web, content sits on a 12-column grid that adjusts to the screen.</p>'
          f'<ol class="gl-ladder" role="list" aria-label="Spacing sizes in pixels">{ladder}</ol><p class="wk-k">Choose a screen size</p>' + grid_explorer())
    ch3 = block("layout", "Layout: small steps", l3, cls="gl-chap")
    return ch1 + ch2 + ch3 + f'<p class="st-more"><a class="wk-btn sm" href="{p["id"]}-details.html">See every slide{svg(ICON["arrow"], 16)}</a></p>', [("typography", "Typography"), ("colour", "Colour"), ("layout", "Layout")]


# ================================================================ 03 BE U ONBOARDING: how I improved getting started
def ob_l2(p):
    hero_ = hero("ob", "Onboarding", "Opening an account,<br>one small step at a time.", "From the first tap to a bank account that is ready to use.",
                 hero_phones([(O("splash-screen", 1), "The first screen: Your Money, Your Way"), (O("account-activation", 4), "The last step: a first transfer from your own bank account")], "ob-hero"))
    ab = about("Opening a bank account usually means long forms and unfamiliar rules. Interviews with students, gig workers and young earners found banking apps formal and impersonal.",
               ["The whole journey: choosing a product, registering, verifying identity and activating", "Plain-language screens that explain what is needed", "Error screens for when something goes wrong"])
    prods = block("products", "Four products you can open", chips(["Be U Qard Saving Account-i", "Be U Al-Awfar", "Be U Term Deposit-i", "Be U Personal Financing-i"], "wk-tags big"))
    return hero_ + glance(p) + ab + prods, [("overview", "Overview"), ("about", "Challenge"), ("products", "Products")]


def ob_l3(p):
    steps = [("Choose a product", "Start with one of four products, then read a short summary.", O("product-selection", 1), "Select one to proceed"),
             ("See what you need", "A checklist comes first: what to prepare, and who can apply.", O("product-selection-preparation-qsa", 1), "Here is everything you need"),
             ("Register", "One question per screen, with the right keyboard for each answer.", O("registration", 5), "Name and MyKad number"),
             ("Prove it is you", "Scan the MyKad and take a selfie. Each step is explained as it happens.", O("ekyc", 3), "Capturing the front of the MyKad"),
             ("Choose a debit card", "Swipe through card designs and pick one you like.", O("application-debit-card", 1), "Choose your design"),
             ("Activate", "A first transfer from your own bank account opens the account.", O("account-activation", 1), "Enter the transfer amount")]
    path = block("journey", "The path", seq("obj", [(a, b, [(s, alt)]) for a, b, s, alt in steps], "ob-path", ""), sub="Six steps. Use the arrows to move through them.", cls="ob-journey")
    pts = block("focus", "What I focused on", points([("Know before you start", "A short checklist shows what is needed, so nobody is surprised halfway."),
                                                       ("One thing at a time", "Each screen asks one question. Forms feel shorter, and mistakes are easy to spot."),
                                                       ("Help when it goes wrong", "Errors have their own screens, with a clear next step.")]))
    return path + pts, [("journey", "Path"), ("focus", "Focus")]


# ================================================================ 04 FAMILY BANKING: how I designed banking for families
def fb_l2(p):
    hero_ = hero("fb", "Family banking", "Shared money,<br><em>without the tension.</em>", "One main account, accounts for family members, and clear rules for who can do what.",
                 hero_phones([(F("approval", 1), "Main account home screen"), (F("request-permission", 1), "Family member home screen")], "fb-hero"))
    ab = about("Families share money, but not everything. One person wants to see where it goes. Another wants some independence.",
               ["A main account and accounts for family members", "Requests and approvals, from one list", "Spending limits and permissions for each person"])
    pers = block("people", "Who it is for", '<div class="fb-pers"><article class="fb-per"><p class="fb-who"><b>A</b>Ahmad</p><p>Wants to see how the family spends, without checking every purchase.</p></article>'
                 '<article class="fb-per b"><p class="fb-who"><b>A</b>Aisyah</p><p>Wants her mother’s essentials covered, while letting her stay independent.</p></article></div>')
    return hero_ + glance(p) + ab + pers, [("overview", "Overview"), ("about", "Challenge"), ("people", "People")]


def fb_l3(p):
    line = block("idea", "The idea", '<p class="fb-line">Being in control does not mean seeing everything.<br>Being independent does not mean being invisible.</p>')
    pts = block("principles", "Three principles", points([("Independence, with visibility", "People keep control, and still know what is going on."), ("Trust grows over time", "Access and permissions change as needs change."),
                                                          ("Keep it simple", "Shared money should feel clear, not overwhelming.")]))
    loop = [("A payment goes over the limit", "Fatimah scans a QR code. RM250 is more than her RM50 limit, so a warning shows and she can ask for permission.", [(F("payment-exceed-limit", 3), "Fatimah: payment over the limit")]),
            ("She asks", "A request needs an amount, a reason and a date.", [(F("request-permission", 6), "Fatimah: new request")]),
            ("Her parent sees it", "The request appears in the Approvals list.", [(F("approval", 2), "Ahmad: approvals list")]),
            ("One tap to decide", "Approve or deny, right under the request.", [(F("approval", 3), "Ahmad: deny or approve"), (F("approval", 4), "Ahmad: transaction approved")])]
    flow = block("flow", "How a request travels", seq("loop", loop, "fb-loop", "dual"), sub="Use the arrows to follow one request.")
    perm = block("permissions", "Permissions that grow", '<div class="fb-perm">'
                 f'<div class="fb-perm-ph">{phone(F("permission-settings", 2), "Permission settings for Fatimah, a supplementary account", "Fatimah", "fb-perm", frame=frame_of([F("permission-settings", 2), F("permission-settings", 3)]))}{phone(F("permission-settings", 3), "Permission settings for Waifu, the main account", "Waifu", "fb-perm", frame=frame_of([F("permission-settings", 2), F("permission-settings", 3)]))}</div>'
                 '<div class="fb-perm-t"><p class="wk-lead">Each person has a monthly allowance and a weekly limit. The main account decides who can see, send or budget.</p>'
                 '<p class="wk-callout"><b>Evolving permissions</b>“Adjust these settings as Fatimah grows and demonstrates responsibility.”</p></div></div>')
    return line + pts + flow + perm, [("idea", "Idea"), ("principles", "Principles"), ("flow", "Request"), ("permissions", "Permissions")]


# ================================================================ 05 SMART SPEND: how I made money easier to understand
def ss_l2(p):
    hero_ = hero("ss", "Fintech", "“Can I afford this?”<br><mark>Answered before you spend.</mark>", "Smart Spend looks at your balance, bills and spending, then tells you how a purchase would affect you.",
                 hero_phones([(SS("understand", 2), "The question: Can I afford this?"), (SS("assess", 1), "The answer: this purchase looks manageable")], "ss-hero"))
    ab = about("Before a big purchase, people check their balance, their bills and their recent spending, one by one.",
               ["A question: how much, for what, and when", "A clear answer with the reason behind it", "What to show when there is not enough information"])
    comp = block("compare", "What changed", ss_compare(True), sub="Switch to see the same three moments with Smart Spend.", cls="ss-compare")
    return hero_ + glance(p) + ab + comp, [("overview", "Overview"), ("about", "Challenge"), ("compare", "What changed")]


def ss_compare(big=False):
    wo = "".join(f'<li>{e(a)}</li>' for a, b in SS_ROWS)
    wi = "".join(f'<li>{e(b)}</li>' for a, b in SS_ROWS)
    return seg("ss", ["Without Smart Spend", "With Smart Spend"], [f'<ol class="ss-rows" role="list">{wo}</ol>', f'<ol class="ss-rows with" role="list">{wi}</ol>'], "ss-seg" + (" big" if big else ""), "Compare")


def ss_l3(p):
    steps = [("Ask", "Enter how much, what it is for and when. That is all Smart Spend needs.", [(SS("understand", 2), "Can I afford this?")]),
             ("See", "The money after the purchase, laid out line by line, plus a plain explanation. Compare two amounts side by side.", [(SS("explore", 1), "Why this looks manageable"), (SS("explore", 2), "Compare scenarios")]),
             ("Decide", "A clear verdict, with colour and a reason: Comfortable, Consider, Not recommended.", [(SS("assess", 1), "Comfortable"), (SS("assess", 3), "Not recommended")])]
    flow = block("journey", "Ask, see, decide", seq("ssj", steps, "ss-j", "ss-flow dual"), sub="Use the arrows to step through.", cls="ss-story")
    viz = block("numbers", "Where the money goes", ss_viz(), sub="The three amounts from the screens (sample data).", cls="ss-vizsec")
    lack = ('<div class="ss-nodata"><div><span class="ss-chip none">Insufficient data</span><h3>When it cannot tell, it says so</h3>'
            '<p>If bills are not linked and there is little history, Smart Spend does not guess. It shows what it knows, what is missing, and asks to review commitments.</p></div>'
            f'<div class="ss-nodata-ph">{phone(SS("assess", 4), "Insufficient data: we need a little more information", "", "ss-nd")}</div></div>')
    return flow + viz + block("limits", "No guessing", lack, cls="ss-nodsec"), [("journey", "Steps"), ("numbers", "Numbers"), ("limits", "No guessing")]


# ================================================================ dispatch
STORIES = {
    "project-1": (ds_l2, ds_l3, ds_l4), "project-2": (gl_l2, gl_l3, gl_l4), "project-3": (ob_l2, ob_l3, ob_l4),
    "project-4": (fb_l2, fb_l3, None), "project-5": (ss_l2, ss_l3, None),
}
