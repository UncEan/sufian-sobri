# Sufian Sobri — portfolio (Block-reference version)

Structure after https://design.block.xyz, identity from the Sufian Sobri Design System, content from the 2026 résumé.
Static HTML/CSS/JS, no dependencies. Local only (nothing is pushed anywhere).

## Run

```bash
python3 build.py                      # regenerates the six pages from content.json
python3 -m http.server 8767           # then open http://localhost:8767/index.html
```

## How the reference was mapped

| design.block.xyz | This site |
| --- | --- |
| Floating glass capsules: brand marks / primary nav (active pill) / theme toggle | "SS" mark / **About me · Work** (two items, like Home · Guidelines) / light–dark toggle. The same capsule works on phones. |
| Brand selector (left capsule): a row of brand marks; on inner pages only the current brand's mark, expanding on hover | **Project selector**: `SS` (home) + one mark per project (`01`–`06`). On the home screen the whole row is visible, so any project can be opened directly; on inner pages it collapses to the current mark and expands on hover, focus or tap. Swap a number for a logo by setting `mark` (path to an svg/png/webp) on the project in `content.json`. |
| Brand pages (Logo, Color, …) | One page per project (`project-1.html` …) with Overview / Role / Contributions / Outcome. The centre **Work** pill opens the first project. |
| Home: one centred title + small subtitle, empty screen | `index.html`, same. |
| Inner page: giant centred title, short intro, sections of 2-up cards (light + dark) with bold-title copy beneath | `about`, `journey`, `capabilities` and every project page use the same pattern. Light card = surface-alt, dark card = surface-inverse. |
| Fixed left list of topics under "Guidelines" (separate pages) | Under **About me**: About · Journey · Capabilities · Contact (separate pages). Under **Work**: the project categories (anchors on one page). |
| Fixed left list of sections; bottom capsule with progress underline on phones | Section sub-nav (highlights the section in view). Switches to the bottom capsule below 1080px. |
| Closing: none (the home hero is the whole page) | `contact.html` reuses the home hero pattern. |
| Block's typeface, logos, marks | Not used. Plus Jakarta Sans / Manrope, the "SS" wordmark and the design system's tokens. |

Measurements (page title 120, article column 921, card ratio 322:362, 80 between sections) are the reference's, expressed on its 1440 grid as a fluid unit (`--u`), with floors so text never drops below a readable size.

## Game personality (kept out of the visuals)

- Stage numbers and "Current level / Next chapter" on the Journey; "Unlocked / Locked / Next unlock" on milestones and capabilities.
- A small lit dot on each page you have explored (stored in `localStorage`, key `ss-seen`).
- Once About, Journey, Capabilities and Work have all been visited, a single quiet note ("All areas explored. +100 XP") offers a link to Contact. Shown once (`ss-done`).

## Editing

All copy, dates, capabilities, milestones and projects are in `content.json`.
Projects: add or remove entries in `projects.items` (each becomes a page and a mark); fill `title`, `category`, `role`, `duration`, `summary`, `contributions`, `outcome`, `mark`, `image` (path to a cover) and `href` (case study) — an item with an image and link renders as a finished card.
Design tokens: `assets/css/tokens.css` and `assets/css/ds-bundle.css` are the design system's files, unmodified; `site.css` only adds layout.

## To confirm before publishing

- Résumé file and LinkedIn URL are empty in `content.json` (`resume`, `linkedin`). Until set, the résumé link opens an email request and LinkedIn is hidden.
- Wording that is mine, not from the résumé: the hero subtitle, page intros, Claude's entry under Equipment, the Journey stage summaries.
- Contrast: sub-nav and meta text use `ink-muted` (70%), not Block's 35%, to stay readable.
- The glass capsules follow the reference; this is a deliberate exception to the "no glassmorphism" note in the first brief.

## Real projects and icons (18 Dec)

The six placeholder projects were replaced with four real ones in `content.json` → `projects.items`:
Be U by Bank Islam, SEAS Industrial Wall Monitor, Sankyu System, Kleptocrap. Names, roles, years and
summaries come from the earlier portfolio text; contributions are short factual lists. `outcome` is left
empty on purpose (the last section reads "Case study · Coming Soon"). No metrics are shown.

Icons live in `assets/img/marks/` and are set per project with the `mark` field:
- `be-u.svg`: the Be U app icon from `Portfolio/Icon-App-iTunes.svg` (white background removed).
- `sankyu.png`: crop of `Sankyu/Sankyu-logo.png`.
- `kleptocrap.png`: the splash-screen character, cropped from `Game/Kleptocrap1.png`.
- `seas.png`: the Air Liquide emblem. It is the client's trademark, so confirm you may show it or swap it.

To confirm: Be U year span (2023 – 2025); permission to show the Air Liquide mark and the Be U / Sankyu logos;
what the manatee icon (`Manatee-Icon.png`) belongs to (not used). Shopalot is not a project page yet.

## Home + About merged, Be U case study, placeholder system (19 Dec)

- `index.html` is one continuous page: the typographic intro fills the first screen, then "About me" follows
  (Background, Now, Play, Philosophy, Next). There is no `about.html` any more (kept in `archive/about.html.old`).
  "About me" in the nav jumps to `#about`. The left list appears once you scroll past the intro. Journey, Capabilities and Contact are still
  separate pages, linked from the end of the About section.
- The previous work (SEAS, Sankyu, Kleptocrap) was removed from the site. Its data is in `archive/removed-projects.json`
  and its images in `archive/img/`, so it can be restored.
- `project-1.html` is the Be U by Bank Islam case study, built from `content.json` → `projects.items[0].case`
  (facts, context, role, challenges, process, three features, final showcase). Edit the text there and run `python3 build.py`.
- (Superseded on 20 Dec: there are now four projects, see "Work: four projects" below.)
  Fill any of these fields in `content.json` and the page updates: `title`, `client`, `category`, `overview`, `role`, `duration`,
  `challenge`, `solution`, `image` (cover), `case` (case study text), `outcome`. Empty fields show "Project Details to Be Added".
  Add or remove an item in `projects.items` and the left selector, "More work" grids and sub-nav follow.
- Be U visuals are in `assets/img/beu/` (WebP, 2000×1250 except `beu-card` 1200×1350), cropped from the Be U design boards in
  `Portfolio/port baru/`. Blue flow-arrow lines drawn on the boards were removed from the screens; nothing else was edited or redrawn.
  `beu-savings.webp` is the Nest savings challenge shown with its spec sheet (measurement marks left in on purpose, as a handoff view).

To confirm before publishing: Bank Islam sign-off on showing these screens (they include sample data such as a referral code and RM amounts);
the Be U duration (2023 – 2025) and that you designed each feature as written; whether "helped guide a small team of designers"
should stay on the Be U page; the wording I wrote for the hero, About, challenges and process.

## Hosting (GitHub Pages)

- Repo: https://github.com/UncEan/sufian-sobri (public). Every push to `main` runs `.github/workflows/pages.yml`,
  which runs `python3 build.py` and publishes the HTML pages and `assets/`. `archive/` is git-ignored and never published.
- Custom domain: `sufiansobri.com` (the `CNAME` file). DNS at the registrar: four A records for the apex
  (185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153) and a `www` CNAME to `uncean.github.io`.
  After DNS resolves, tick "Enforce HTTPS" in the repo's Settings > Pages.
- To update: edit `content.json` (text) or add images under `assets/img/`, run `python3 build.py` to preview locally,
  commit and push. Or ask Claude in this folder: "change X in the Be U case study and push it".

## Interactive components (19 Dec)

Rebuilt from the V2 concepts, in `build.py` (`player_card`, `journey_block`, `skills_block`), `assets/css/components.css` and `assets/js/components.js`.
- **Player card** (home): the career-chapter bar is the control (Origin, Craft, Domain, Now, Next). Text in `content.json` → `profile`.
- **Journey** (About): a seven-node level path from `stages`; plays through to the current stage once when scrolled into view (skipped with reduced motion).
- **Skills** (About): four areas built from `skills.branches`; pick an area, then a skill, to see the evidence. Tools stay as one quiet line.
All three read without JavaScript, use arrow keys, Home and End, and respect reduced motion. `journey.html` and `capabilities.html` stay as the detailed pages.
LinkedIn and résumé links are not on the card yet: `person.linkedin` and `person.resume` in `content.json` are empty.

## Hero: opening scene (19 Dec)

The hero is a statement ("UX meets XP.") set in giant type around a portrait that stands on a floor line, with a lime XP orb behind it. The name sits in a small HUD bar with a "Press start" cue to the Player profile section below.
- Portrait: `assets/img/portrait.webp` is the illustrated full-body cut-out (cropped to the figure; the build reads its size automatically). To swap it, replace that file (transparent WebP or PNG, tall or square) and run `python3 build.py`. `portrait-placeholder.svg` is only the fallback when no portrait file exists.
- Hover (mouse), tap or Enter/Space on the portrait pulls focus: the type and HUD blur, the orb swells. On touch it also happens as the hero scrolls away. Reduced motion turns the transitions off.
- The Player profile is now its own section (`#profile`) between the hero and About me.

## One character, three scenes (19 Dec)
Hero, Player profile and "How I got here" share one character image (`assets/img/portrait.webp`), never duplicated.
- `assets/js/cast.js` lifts the character into a fixed layer on screens 960px and wider and blends its position between three empty slots (`.slot-hero`, `.slot-pf`, `.slot-jr`) from the scroll position. No jumps, no second copy.
- The journey marker slot glides above the active milestone; clicking, hovering, focusing or arrow-keying a milestone walks the character there. Scrolling advances the active milestone until you interact.
- Under 960px, or with reduced motion, nothing travels: the character stays in the hero and the later sections show a small head avatar.
- Milestones live in `content.json` under `chapters`: five companies (AVANA, HeyAlfred, Streamline Studios, Air Liquide, Bank Islam). Qualifications live under `education` and show as one compact row in the Player profile.
- Logos are alpha masks in `assets/img/logos/`, painted with the ink token via CSS mask: black on light, white on dark. To add one, drop a PNG whose alpha is the shape and add it to `chapters` and `LOGO_AR` in build.py.
- Skills is a capability map (`caps` in content.json): eight areas, linked where they work together (`rel`). Hover or focus previews the links; click opens an area. Add areas by editing `caps`; the layout places them on a ring.
- Every About section ends with a quiet Next link (`nx()` in build.py): Hero > Profile > Journey > Skills > Work.
- Home flow: Hero > Player profile (with education) > How I got here > Skills > closing Work CTA (the only lime section, links to the first project page) > footer. About me is the current nav item on the whole home page and returns to the top. The SS mark appears in the left capsule only on project pages.
- Open items: `person.linkedin` and `person.resume` are empty (LinkedIn is omitted, résumé falls back to an email request).

## Résumé PDF
The résumé link points to `assets/Sufian-Sobri-Resume.pdf` and downloads it. Drop the PDF at that path (same name) and rebuild/deploy; until then the link 404s. Email links to sufianbinsobri@gmail.com.

## Work: five projects, four levels, one job each (20 Dec, simplified)
Each level answers one question, so nothing is said twice:

| Level | Question | Contains |
|---|---|---|
| L1 `work.html` | What have I worked on? | Thumbnail, type of work, one line. No detail. |
| L2 `project-N.html` | What is this about? | One hero visual, the facts, the challenge, what I worked on. |
| L3 `project-N-case.html` | What did I do and how? | A short visual story with its own shape per project. |
| L4 `project-N-details.html` | What did the work look like? | Real screens and sheets only, short notes. |

| # | Project | L3 story |
|---|---|---|
| 1 | Be U Design System | Pick a colour once, text follows roles, then the parts |
| 2 | Be U Design Guideline | Three short chapters: type, colour (swatches, pairings), layout (grid explorer) |
| 3 | Be U Onboarding | Six-step path, then three things I focused on |
| 4 | Family Banking | The tension, three principles, how a request travels, permissions |
| 5 | Smart Spend | Ask, see, decide; where the money goes; no guessing |

- Copy: `content.json` -> `projects.items` (category = type of work, overview = one line, intro3/intro4). Layout: `stories.py` (`STORIES`) on helpers in `work.py`, `assets/css/work.css`, `assets/js/work.js`. Heroes on L2 use images that are not the L1 cover; L4 keeps the full sets.
- Assets: `tools/build_assets.py`, `tools/segment.py`, `tools/build_ss.py`, `tools/make_covers.py`.
- Nothing is invented and no results or metrics are claimed. The "What I worked on" lists are drawn from the source material and need the owner's confirmation. Smart Spend uses the screens' own sample figures (note: Home shows commitments of RM1,475, the verdict screens use RM450). Screens contain sample data; get Bank Islam sign-off before publishing the Be U material.
- Open: "NTBS" is kept as the source label; the Guideline has no principles or interaction chapter; LinkedIn URL empty; the old `assets/img/beu/` is unused; the `ss_compare`/`.skl*` CSS leftovers can be pruned.

## Image and screen rules (visual refinement, 20 Dec)
- **Phone screens** go through one helper, `phone()` in `stories.py`. Every screen in a sequence, pair or board shares one frame (the tallest screen's ratio). A screen is never stretched or cropped: it is top-aligned and any spare space takes its own bottom-edge colour (`phone_bg.json`, made by `tools/phone_bg.py`). Very tall scrolls stay natural.
- **Sheets and slides** are shown whole: heroes take the picture's own ratio (`hero_img`); guideline slides share one 16:9 frame (`.slide-grid .slide`). Only covers and spec-sheet windows crop, and those are built to their frame.
- **Radii** use `--radius-sm` / `--radius-md` / pill only; the device frame is `--radius-md` x 1.5. **Focus and hover** have one rule each at the end of `work.css`. Image zoom transitions share one duration (.6s).
- Project colours (Be U magenta, Smart Spend greens) are intentional per-project accents; page chrome stays on the Sufian Sobri tokens.

## Social sharing preview (20 Dec)

Every page carries Open Graph and Twitter Card tags (set once in `build.py` → `shell()`), so a pasted link
shows a large preview on WhatsApp, LinkedIn, Facebook, X, Slack and iMessage.

- Image: `assets/img/og/og-cover.jpg`, 1200×630 JPEG (~55 KB; WhatsApp drops images over ~300 KB).
  It echoes the home hero: "UX" and "XP." in ink, the portrait on the lime orb, name, title and URL.
  The face sits in the centre so WhatsApp's square thumbnail still shows it.
- Per page: `og:url` and `<link rel="canonical">` point at that page's own address; title and description
  are the page's own. The image is the same everywhere.
- To change the image: replace the file and bump `OG_V` in `build.py`, then run `python3 build.py`.
  The new `?v=` makes WhatsApp, LinkedIn and Facebook fetch it again; they otherwise cache a link's
  preview for days. LinkedIn can be refreshed by hand at linkedin.com/post-inspector, Facebook at
  developers.facebook.com/tools/debug.

## Logo and favicon (21 Dec)

The logo is the XP meter from the design system (Logos group there; full pack in the logo-pack zip).

- Files: `assets/img/brand/` holds `favicon.ico` (16/32/48), `favicon.svg`, `apple-touch-icon.png` (180),
  `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, plus `icon.svg` (header) and
  `logo-horizontal.svg` / `logo-horizontal-dark.svg` (footer). `assets/site.webmanifest` lists the app icons (it lives in assets/ because the deploy workflow only publishes *.html and assets/).
- Header: the icon is the first item in the left capsule (`.mk.mk-home`), a home link that never collapses.
  It is hidden below 760px, where the capsule sits beside the centred nav and would collide with it.
  Don't name it `.home`: that class is the hero section.
- Footer: the horizontal lockup sits before the copyright line, swapping to the dark version under `[data-theme="dark"]`.
