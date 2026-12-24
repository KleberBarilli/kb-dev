# AGENTS.md

Project rules for every AI agent (Claude, Codex, Cursor, etc.) and for people. This file is the source of truth: `CLAUDE.md` only points here. When a new decision is made with the user, record it here.

## The project

Portfolio of Kleber Barilli: personal info, social links, work experience, projects built at companies, and personal/open source projects.

The concept is a **single-player game main menu**, inspired by the feel of the Battlefield 3 main menu: a plain vertical list, the selected item highlighted, an atmospheric background. Inspiration only: never copy the logo, name, art, fonts, sounds or exact layout of an existing game.

Audience: recruiters (including non-technical ones), engineering teams, and AI tools that recruiters use to research candidates.

Status: the second design (v2, approved by the user in December 2026) is built for every screen, in both languages. Experience, projects and contact links are real. The bio is a draft (`sample: true` in `profile.yaml`) and some content is still to come (see Open decisions).

## Language

- **Everything in the repository is in English**: code, identifiers, file names, URLs, comments, docs (this file, `CLAUDE.md`, `README.md`, design notes) and commit messages.
- Portuguese appears only in user-facing content (UI strings, project descriptions, bio, etc.), and every Portuguese text has an English version.
- Commit messages: short, simple and objective, in English. One line in the imperative ("Add language switch"), no body unless something truly needs explaining.

## Commands

Always use **pnpm**. Never npm or yarn, and never create `package-lock.json` or `yarn.lock`.

| Command | Use |
| --- | --- |
| `pnpm install` | Install dependencies |
| `pnpm astro dev --background` | Start the dev server in the background (preferred for agents) |
| `pnpm astro dev status` / `logs` / `stop` | Manage the background server |
| `pnpm check` | Type check (Astro + TypeScript) |
| `pnpm build` | Static build into `dist/` |
| `pnpm cf:preview` | Build and serve it with the Cloudflare runtime (`wrangler dev`) |
| `pnpm cf:deploy` | Deploy to Cloudflare. Run only when the user asks |

pnpm blocks dependency install scripts. To allow one, add it to `allowBuilds` in `pnpm-workspace.yaml`, and only when it really needs it.

Before handing over any change: `pnpm check` and `pnpm build` pass, and the page works at `/` and at `/pt/`.

## Stack

- **Astro 7**, strict TypeScript, static output.
- **Cloudflare Workers with static assets**, free plan. Config lives in `wrangler.jsonc`; there is no Worker script.
- **TypeScript 6** on purpose: `astro check` does not support TypeScript 7 yet.
- Zero JavaScript by default. Interactivity (shortcuts, sounds, transitions) ships as islands, only where needed.
- No UI or CSS framework yet (Svelte, React, Tailwind, etc.). Ask the user before adding one.

## Product rules

- **R-01 Vertical menus.** Menus and lists are vertical: the main menu, companies, projects, contact channels, settings, and the page links in the footer. No horizontal tab bars and no side menu on inner screens: the way out is one back arrow on top. Rows of small actions (contact marks on the home screen, a project's links, the EN / PT toggle) are not menus.
- **R-02 Game and web controls.** Keyboard (↑↓ or W/S to move, ←→ to change an option or walk a row, Enter to select, Esc to go back), mouse and touch. Everything works by keyboard alone, with Tab too. Every menu item is a real link (`<a href>`). Going back restores the scroll position and the item that was selected.
- **R-03 Labels anyone understands.** No niche jargon (the RPG theme was dropped for this reason). A label may have a game flavor, but its purpose must be obvious.
- **R-04 No blocking intro screen.** The menu is reachable right away. The one exception is the opening splash approved by the user (`IntroSplash.astro`): about 1.5 s; any key, click or tap skips it; once per browser session; only when the session starts on the home page (`BaseLayout` marks other entry pages); none under reduced motion or easy reading; never without JavaScript, with the menu already in the HTML underneath. Contact and résumé are at most one action away from the home page.
- **R-05 One page per project.** Every project has its own screen and URL: `/projects/<slug>`.
- **R-06 URLs are always English**, in kebab-case. Never use Portuguese slugs.
- **R-07 Two languages.** English at the root (`/`). Portuguese under the `/pt/` prefix with the same English slugs (`/pt/projects/<slug>`). Every page exists in both languages, and every visible text has a PT and an EN version.
- **R-08 Language choice.** A saved choice always wins (`localStorage`, key `lang`). Without a saved choice, a Portuguese browser opening an English page goes to the `/pt/` version. `/pt/` pages never redirect to English on their own, because Google crawls as en-US and must see the Portuguese pages. Two manual switches, both chosen by the user: the **EN / PT toggle in the top right corner** of every screen (`TopBar.astro`; current language underlined in orange; no flags, because a flag is a country, not a language) and the Language line in **Settings**. Both are real links marked `data-lang`. Implementation: one inline script in `src/layouts/BaseLayout.astro` does the redirect and saves the choice when any `a[data-lang]` is clicked.
- **R-09 Content lives in the HTML.** Everything is readable without JavaScript, by people, Google and AI tools. The "game" layer (motion, sound, shortcuts) sits on top and is never the only way to reach content. Never ship content with the `hidden` attribute for a script to reveal: render it visible and let CSS and scripts add to it. The one exception is the options in Settings that only a script can apply: they show when scripts run.
- **R-10 SEO and AI.** Every page has a title and description per language. Canonical and hreflang (`en`, `pt-BR`, `x-default`) are already in `BaseLayout` and start working once `site` is set in `astro.config.mjs`. Still planned: sitemap, JSON-LD (`Person`, `ProfilePage`), a `robots.txt` that allows AI crawlers, and `llms.txt`.
- **R-11 Accessibility.** Visible focus, adequate contrast, and `prefers-reduced-motion` respected. No sound. Touch targets are at least 44 px, no text under 14 px, sizes in `rem` so Settings can scale them, headings in order, a skip link on every page, and long content scrolls with the page.
- **R-12 Motion with a reason.** Animate only in response to an action (select, open, go back, scroll). Ambient effects need the user's approval; approved so far: the home scene and the two logo rows on About. Motion is opt-in in the CSS: write it under `html[data-motion='full']`, which `BaseLayout` sets only when the system and Easy reading allow motion.

## Visual identity

### Palette: A "Night operation" (chosen by the user)

Defined in `src/styles/global.css`. Components use the role tokens, never raw hex values.

| Role token | Color | Hex | Use |
| --- | --- | --- | --- |
| `--bg` | Night | `#070B11` | Page background |
| `--haze` | Fog | `#1E3247` | Background atmosphere (the scene's light) |
| `--text` | Signal white | `#EAF0F5` | Text |
| `--text-muted` | Steel | `#8796A6` | Secondary text |
| `--accent` | Tracer orange | `#F0731E` | Key hints, links, focus and the Open source badge only |
| `--selection-bg` / `--selection-text` | Signal white / Night | | Selected menu item: a light bar with dark text |

- The interface itself is white, like the reference. Orange is a sparse signature, never a fill for large areas or the selection bar.
- Contrast on `--bg`: text 17.2:1, secondary text 6.5:1, accent 6.7:1. Keep any new pairing at 4.5:1 or more for text.
- Derived tokens, made only by mixing the palette (no new hue): `--line` (14% Signal white), `--text-soft`, `--tone-company` (26% Fog into Night, the company strip) and `--tone-footer` (42% Fog into Night).
- High contrast (Settings) swaps `--bg`, `--text-muted` and `--line` only.
- The option comparison is kept in `design/palettes/options.html`.

### Font: Saira (chosen by the user)

Three widths of one family, self-hosted through Astro's fonts API (`fonts` in `astro.config.mjs`): files are downloaded at build time and served from our domain, never from Google at runtime. License: SIL Open Font License.

| Role token | Family | Weights | Use |
| --- | --- | --- | --- |
| `--font-display` | Saira Condensed | 700 | The name and big titles |
| `--font-menu` | Saira Semi Condensed | 500, 600 | Menu items and headings |
| `--font-body` | Saira | 400, 500 | Reading text (the page default) |

- Use the role tokens, never the `--font-saira-*` variables or family names directly.
- Need another weight? Add it to the family in `astro.config.mjs`; don't load extra weights "just in case".
- `BaseLayout` preloads only what the first screen shows (700 display, 600 menu, 400 body).
- Titles and menus are uppercase, chosen by the user. Write `text-transform: var(--case)` and `line-height: var(--leading, <value>)`, never fixed values, so Easy reading can turn capitals off and open the lines. Body text is never uppercase.
- The option comparison is kept in `design/fonts/options.html`.

### Logo: "KB" cut by the tracer trail (logo A, chosen by the user)

The initials in Saira Condensed 700, cut through the middle by the orange light trail from the background scene. The cut is a real transparent gap, so the logo works on any background.

- Built from code: `design/brand/build_logo.py` converts the real glyph outlines to paths and writes `src/assets/brand/kb-logo.svg` (letters use `currentColor`, the trail `--accent`), `public/favicon.ico` and `public/apple-touch-icon.png`. Run it after `pnpm build` with `python -I design/brand/build_logo.py`, then build again so `dist/` picks up the new icons; never hand-edit those files.
- **Tab icon (favicon A, chosen by the user):** at 16 px the cut logo was unreadable, so the tab icon is "KB" intact with the orange trail as a solid bar underneath, drawn per size (16, 32, 48 px in `favicon.ico`) with the font's hinting so stems land on whole pixels. There is deliberately **no SVG favicon**: browsers prefer it over the ICO and scale it down into a blur.
- The home screen icon (180 px) keeps the full cut logo, which reads fine at that size.
- Comparisons are kept in `design/mockups/logo-intro.html` (logos and animations) and `design/mockups/favicon-options.html` (tab icons).

### Opening splash: "Tracer" (chosen by the user)

`src/components/IntroSplash.astro`, rendered first on the home page. On a Night screen, the trail crosses from left to right along the logo's cut and reveals the logo as its head passes; the logo holds, then the splash fades into the menu while the scene settles (about 1.5 s). The rules are in R-04.

### Home background: data center scene (approved by the user)

The user plans to replace this scene another day, with the same colors. Until then:

Decided by the user: an **original 3D scene** of a **data center aisle** at night, with **subtle motion**. The v1 render was approved.

- The scene is built entirely from code: `design/background/datacenter.py` (Blender 5.2, EEVEE). Tweak the script and re-render; never hand-edit a `.blend` file. The render command is in the script's docstring and writes straight to `src/assets/backgrounds/datacenter.png`. Any new render needs the user's approval before it replaces the approved one.
- Composition: the aisle vanishes on the right two thirds; the left side stays dark and out of focus because the menu sits there. Keep it that way in any change.
- Light: blue-white glow at the end of the aisle (scattering in fog), LED status lights, and one Tracer orange light trail. No other colors.
- Motion: a slow camera drift on the image plus fog drifting over it, both in CSS. Everything stops under `prefers-reduced-motion`.
- On the site: `src/components/SceneBackground.astro`. The PNG goes through Astro's image pipeline (AVIF with WebP fallback, 640 to 1920 px wide, quality "high"); the largest AVIF is about 28 KB. Never ship the raw PNG. `sizes` accounts for portrait screens, where the image is cropped by height.
- Prototype with the menu: `design/mockups/home-background.html` (open it in a browser, or serve the repo root with the `design-files` entry in `.claude/launch.json`).

## Design decisions belong to the user

- Never pick colors, fonts, background, menu labels or copy about the user on your own. Propose options and wait for a choice.
- Use only the palette above. Don't add new colors without asking.
- The first mockup was rejected as "slop". Avoid: giant initials or background watermarks, diagonal stripes, gradient covers, scanlines, glowing dots, invented numbers and stats, tracked-out all-caps labels above every block, and any effect that does not serve the content.

## Screens (v2, approved by the user)

The visual reference is the approved prototype: https://claude.ai/artifact/6rGHKtvQ7u8GVmKvyKTejD. Its "Notas" tab, hash routing and copied data are prototype-only. The menu reference is **Battlefield 3 only**. Don't reopen the choices below without the user.

Main menu, uppercase, no "Quit" item and **no icons**. Order and slugs live in `src/navigation.ts`, labels in `src/i18n/ui.ts`.

| Screen (EN / PT) | URL | What it shows |
| --- | --- | --- |
| Home | `/` | Name and menu as one block, hung from the top left: the selection bar is as wide as the name. Fixed sizes that stop growing, never centred. Bottom bar: key hints on the left, contact marks on the right (icon only, name on hover and focus) |
| Experience / Experiência | `/experience` | A toned strip per company (name, role, period, summary); its projects below on the page color, text left, screens right, a line between them. Each company has an anchor (`#idealizer`); there are no company pages |
| Side projects / Projetos pessoais | `/side-projects` | Text left, screens right; each project stays pinned while the next slides over it. Open source ones have the badge |
| Project | `/projects/<slug>` | Name, one sentence, links; the screens; problem, what I did and result beside the screens that show them; then, when they exist, my part, technical decisions, more screens and the stack; last, the next project |
| About / Sobre | `/about` | Photo and short text; two rows of logos (companies, technologies) moving opposite ways; "Outside code" |
| Contact / Contato | `/contact` | Every channel as a menu line with its mark: WhatsApp, Calendly, email, LinkedIn, GitHub, X, résumé |
| Settings / Configurações | `/settings` | Language, text size, contrast, Easy reading. No sound and no motion setting: motion follows the system |

- **Inner screens** (`PageLayout`): a sticky bar with the back arrow, WhatsApp and EN / PT; a plain title; the content; the footer. No title band and no sentence under the title.
- **One left line** (`--gutter`) for titles, text and menu labels; the selection bar reaches past it.
- **Screens** (`Stage.astro`): straight on the page color, never on a field of color, always sharp (sources at least 2200 px wide for web and 960 px for phones). The arrangement comes from the pictures: wide ones get a browser frame, tall ones a phone frame. A project without screens shows its logo, or the problem in large type: never a placeholder.
- **Logos and marks are allowed** in three places: contact channels, the technology row and the company row. One color at rest; a company logo shows its own colors under the pointer. A company without a file is written out. Sources and licenses are in `src/data/marks.ts`. Interface glyphs are Lucide (`Icon.astro`).
- **Logo rows** (`LogoRow.astro`): a plain list in the HTML. With motion allowed they move, stop on hover, focus or tap, and show the name. No pause button (the user's choice): each row is one Tab stop, and ←→ walk through it.
- **Booking** is only a link to Calendly, never a calendar on the page.
- **Footer** (`SiteFooter.astro`): its own tone, small buttons for direct contact, Profiles and Pages columns. No "back to top". Contact shows only its last line.
- **Page changes** are real navigations with native view transitions (styles in `global.css`; turned on by an inline rule first in the `<head>`, and names set, in `BaseLayout`): the menu line becomes the title, a project's screens fly into its page. No client router.
- **Settings** are saved in `localStorage` (`settings`) and applied before the first paint as `data-size`, `data-contrast` and `data-read` on `<html>`.
- **Phones** (`max-width: 760px`): one column, screens above or below the text, key hints hidden on touch.
- Never show a dead link or an empty section: Calendly, résumé, photo and "Outside code" only appear when they exist.

## Content

All content lives in `src/content/`, separate from the code, as YAML files with English and Portuguese side by side; the schema rejects an entry missing either language. Everything outside `src/content/` is code. (The user considered a single JSON file; one YAML file per item was kept because long text reads and edits better in YAML.)

- `src/content/profile.yaml`: name, bio (one entry per paragraph), optional photo (4:5), optional `interests` ("Outside code": title, sentence, image), optional `technologies` (names that have a mark in `src/data/marks.ts`, in the owner's order), WhatsApp (digits only), Calendly, email, LinkedIn, GitHub, optional X and résumé. `null` in WhatsApp, Calendly or résumé hides every link to it. The résumé is a PDF in `public/`, one path for both languages or one per language (`{ en, pt }`); the build fails if a listed PDF is missing.
- `src/content/companies/<company>.yaml`: name, optional `logo` (file and height in rem), role, start and end year (`end: null` for the current job), work mode (leave it out when unknown), summary. The file name is the anchor on Experience. Compasso goes by **Compass** today.
- `src/content/projects/<slug>.yaml`: name, `company` (the company's file name; leave it out for a side project), `order` (position in its list), year, `end` (leave it out for one year, `null` while ongoing), stack, `openSource`, `repo`, `demo`, `platforms` (only shipped ones: `ios`, `android`, `web`, `windows`, `telegram`, `iphone`, `watch`, `mac`, `vision`), `screens`, `logo` (stands in for missing screens), summary, problem, solution, result, optional `part` ("My part") and `decisions`. The file name is the URL slug. The screens skip what is missing; `part`, `decisions`, the bio and the interests are the owner's to write.
- `screens` in a project: `cover` (lists and the top of its page), optional `story` (exactly three: beside the problem, the solution and the result) and optional `more` (the row at the end). Each has one to three `images` and an `alt` in both languages. An image is one path, or `{ en, pt }` when the product exists in both languages.
- Images go next to the content (`src/content/projects/images/<slug>-web.webp`, `src/content/companies/images/<company>.webp`) and are optimized at build time.
- Schemas: `src/content.config.ts`. Queries and helpers (`getProfile`, `getCompanies`, `getSideProjects`, …): `src/lib/content.ts`. Contact channels, in one list for the whole site: `src/lib/contact.ts`.
- **Sample content**: an entry marked `sample: true` is not final. Replace every one before the first deploy, and never invent facts about the user to fill a gap: ask.

## Code layout

- `src/pages/` holds English pages and `src/pages/pt/` the Portuguese ones, with the same file names. Pages are thin and only import their view.
- `src/views/` has one view per page, shared by both languages. The language comes from `Astro.currentLocale`.
- `src/i18n/ui.ts` holds every UI string. Its type forces Portuguese to cover every English key.
- `src/layouts/BaseLayout.astro` builds the `<head>`: SEO, hreflang, and the inline scripts that must run before the first paint: visitor settings, language redirect (R-08) and page transition names. `PageLayout.astro` is the frame of the inner screens.
- `src/styles/global.css` holds the design tokens (palette, derived tones, font roles, layout), what the visitor's settings change, the base styles and the few shared pieces (`.split`, `.btn`, `.badge`, `.go`, `.keys`).
- `src/navigation.ts` defines the main menu: order, keys and English slugs.
- `src/components/` holds reusable pieces: `TopBar`, `SiteFooter`, `Menu` (the vertical menu), `ProjectCover` and `Stage` (a project's screens), `LogoRow`, `ContactIcon`, `Mark`, `Icon`, `Go`, `IntroSplash` and `SceneBackground`.
- `src/scripts/` holds what several components share: `menu.ts` (keyboard and pointer for `[data-menu]` lists) and `keys.ts` (small helpers). A script used by one component stays in it.
- `src/data/marks.ts` holds the contact and technology marks.
- The dynamic route `src/pages/projects/[slug].astro` and its `/pt/` twin only call `projectPaths()` and render the view. `src/assets/` holds images that go through Astro's image pipeline.
- `design/` holds throwaway explorations (mockups, palette options). They are not the source of truth.

## Open decisions

- Domain, which lets us set `site` and turn on canonical, hreflang and sitemap.
- Content still to come from the user; hidden until it exists, never invented: Calendly link, logos of Compass and ICS AI, photo, final bio, interests, "My part" in each project, what was done at MKOM, screens of the other companies' work and a Betty screenshot.

## Astro docs

Full docs: https://docs.astro.build. Read the relevant guide before working on:

- [Routing, dynamic pages and middleware](https://docs.astro.build/en/guides/routing/)
- [Astro components](https://docs.astro.build/en/basics/astro-components/)
- [Framework components (React, Svelte, etc.)](https://docs.astro.build/en/guides/framework-components/)
- [Content collections](https://docs.astro.build/en/guides/content-collections/)
- [Styling](https://docs.astro.build/en/guides/styling/)
- [Internationalization](https://docs.astro.build/en/guides/internationalization/)
