# AGENTS.md

Project rules for every AI agent (Claude, Codex, Cursor, etc.) and for people. This file is the source of truth: `CLAUDE.md` only points here. When a new decision is made with the user, record it here.

## The project

Portfolio of Kleber Barilli: personal info, social links, work experience, projects built at companies, and personal/open source projects.

The concept is a **single-player game main menu**, inspired by the feel of the Battlefield 3 main menu: a plain vertical list, the selected item highlighted, an atmospheric background. Inspiration only: never copy the logo, name, art, fonts, sounds or exact layout of an existing game.

Audience: recruiters (including non-technical ones), engineering teams, and AI tools that recruiters use to research candidates.

Status: every screen is built and approved (home, Experience, company, Side projects, project, About, Contact, Settings), in both languages. All content is **sample content** (`sample: true`); the real content is next.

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

- **R-01 Vertical menus.** All navigation is a vertical list: main menu, project lists, and actions inside a page. No horizontal tab bars. The only horizontal control is the two-option EN / PT language toggle in the corner (R-08), which is a setting, not navigation.
- **R-02 Game and web controls.** Keyboard (↑↓ or W/S to move, Enter to select, Esc to go back), mouse and touch. Every menu item is a real link (`<a href>`).
- **R-03 Labels anyone understands.** No niche jargon (the RPG theme was dropped for this reason). A label may have a game flavor, but its purpose must be obvious.
- **R-04 No blocking intro screen.** The menu is reachable right away. The one exception is the opening splash approved by the user (`IntroSplash.astro`): about 1.5 s; any key, click or tap skips it; once per browser session; only when the session starts on the home page (`BaseLayout` marks other entry pages); none under reduced motion; never without JavaScript, with the menu already in the HTML underneath. Contact and résumé are at most one action away from the home page.
- **R-05 One page per project.** Every project has its own screen and URL: `/projects/<slug>`.
- **R-06 URLs are always English**, in kebab-case. Never use Portuguese slugs.
- **R-07 Two languages.** English at the root (`/`). Portuguese under the `/pt/` prefix with the same English slugs (`/pt/projects/<slug>`). Every page exists in both languages, and every visible text has a PT and an EN version.
- **R-08 Language choice.** A saved choice always wins (`localStorage`, key `lang`). Without a saved choice, a Portuguese browser opening an English page goes to the `/pt/` version. `/pt/` pages never redirect to English on their own, because Google crawls as en-US and must see the Portuguese pages. Two manual switches, both chosen by the user: the **EN / PT toggle in the top right corner** of every screen (`LanguageSwitch.astro`; current language underlined in orange; no flags, because a flag is a country, not a language) and the full list in **Settings**. Both are real links marked `data-lang`. Implementation: one inline script in `src/layouts/BaseLayout.astro` does the redirect and saves the choice when any `a[data-lang]` is clicked.
- **R-09 Content lives in the HTML.** Everything is readable without JavaScript, by people, Google and AI tools. The "game" layer (motion, sound, shortcuts) sits on top and is never the only way to reach content. Never ship content with the `hidden` attribute for a script to reveal: render it visible and let the script hide what a desktop does not need (see "Previews" under Inner screens).
- **R-10 SEO and AI.** Every page has a title and description per language. Canonical and hreflang (`en`, `pt-BR`, `x-default`) are already in `BaseLayout` and start working once `site` is set in `astro.config.mjs`. Still planned: sitemap, JSON-LD (`Person`, `ProfilePage`), a `robots.txt` that allows AI crawlers, and `llms.txt`.
- **R-11 Accessibility.** Visible focus, adequate contrast, and `prefers-reduced-motion` respected. Interface sound off by default. Touch targets on inner screens are at least 44 px, no text under 14 px, headings in order, and long content scrolls with the page (never inside a panel the keyboard cannot reach).
- **R-12 Motion with a reason.** Animate only in response to an action (select, open, go back). Background or ambient effects need the user's approval.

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
- Derived tokens for the right-hand panels, made only by transparency or mixing of the palette (no new hue): `--surface` (86% Night, so Steel stays above 4.5:1 over the brightest part of the scene even without the blur), `--hairline` (13% Signal white) and `--inset` (Fog into Night, behind a screenshot).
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
- The title and the menu are uppercase (`text-transform`), chosen by the user. Body text is never uppercase.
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

## Main menu (approved by the user)

Plain labels, **uppercase** (like the reference), and **no "Quit" item**. The order and slugs live in `src/navigation.ts`; labels in `src/i18n/ui.ts`.

| Item (EN / PT) | Content | URL |
| --- | --- | --- |
| Experience / Experiência | Companies and the projects built there | `/experience` |
| Side projects / Projetos pessoais | Personal projects | `/side-projects` |
| About / Sobre | Who Kleber is | `/about` |
| Contact / Contato | Email, LinkedIn, GitHub, X and résumé PDF | `/contact` |
| Settings / Configurações | Language (sound later) | `/settings` |

- Any project detail page, company or personal, lives at `/projects/<slug>`. Each company has its own page at `/experience/<company>`.
- A side project that is open source shows an **"Open source" badge** (outlined in Tracer orange, chosen by the user) and a link to its repository.
- Every screen uses `MenuScreen` (scene, language toggle, big title, key hints) and `MenuList` (the vertical menu and its keyboard controls). A screen's actions, including "Back to …", are a `MenuList` too (R-01); the item marked `back` answers to Esc.

### Inner screens: proposal A "Dossier" (approved by the user)

Title and vertical list on the left (the approved frame, `design/mockups/inner-screens.html`); translucent panels on the right. The right side follows proposal A "Dossier", approved by the user from the clickable prototype `design/mockups/rich-content/prototype.template.html` (its notes and rejected alternatives are in `design/mockups/rich-content/index.html`). Every panel uses the same parts in the same order (name, picture where one really exists, one sentence, facts, then the reading), and a part simply disappears when its content does not exist: never a placeholder, never an invented fact.

Two shapes on the right (`MenuScreen` `shape`, `Panel` `shape`):

- **Card** (previews, a company's card, Contact): short, centred beside the menu, never scrolls. A preview card holds no link on a desktop (the menu line is the link); on a phone the arrow after its name is the link, stretched over the whole card, and the name is written once in the HTML. Every card fits a 1366×768 laptop.
- **Sheet** (Project, About): starts at the top line and the **page** scrolls while the left column and the key hints stay put (sticky). There is no panel that scrolls inside itself. The arrow keys stay with the menu; Space and Page Down scroll the page.

| Screen | URL | List | Right side |
| --- | --- | --- | --- |
| Experience | `/experience` | Companies, current job first, then newest first, period on the right | Card per company (`CompanyCard`): name; "role · work mode" (the period is on the menu line; phones add it); summary as the lead; "Projects" as plain lines (name and where it runs): no thumbnails, no rules, not links |
| Company | `/experience/<company>` | Its projects, newest first, year on the right | The company's card (its summary; the left column shows only title and subtitle), then the card of the selected project (`ProjectPreview`). A company with no projects shows only its card |
| Side projects | `/side-projects` | Personal projects with the Open source badge | Card of the selected project (`ProjectPreview`) |
| Project | `/projects/<slug>` | Actions that exist: View code, Live demo, Next project, Back | Sheet: summary as the lead; the cover with its caption; then a reading column (My part, The problem, What I did, Result, Technical decisions; the optional ones only when written) beside a rail (Runs on, Stack as a short list, Links). Company and period stay in the subtitle, not in the rail. Headings go `h1` then `h2` |
| About | `/about` | Download résumé (when the PDF exists), Contact, Back | Sheet: optional photo, name, optional headline, bio, facts two per row (zero to six, any length), optional technologies, then the career (company, role, period) built from the companies, a plain table without rules |
| Contact | `/contact` | Email, LinkedIn, GitHub, X (when set), Résumé (when the PDF exists), Back | Card with every channel at once: label, address, note. Each address is one real link, written once: on a desktop it reads as text (accent underline on hover and focus) and the row of the selected menu line is heavier (weight 500, not a color); on a phone it is in the accent color with a 44 px target |

- **Project preview card:** name and Open source badge; summary as the lead; when a cover exists, the whole 16:9 cover beside a small spec (Runs on, Stack as a comma sentence); without a cover, the spec as rows. No code or live links inside previews.
- **Previews:** every card is visible in the HTML (no `hidden` attribute), so no-JS readers, crawlers and phones get all of them. On a desktop with JavaScript only the selected one shows: `BaseLayout` marks `<html class="js">`, the initially selected card carries `data-active`, and `MenuList` moves `data-active` with the selection (`[data-preview]` cards are hidden when not active; `[data-mark]` rows, such as Contact's, are only marked).
- **Screenshots** (`ProjectCover`): natural colors inside a hairline frame, fixed 16:9, cropped from the top, loaded eagerly so a swap never jumps. A light screenshot (`tone: light`) gets a Night veil: 20% in a card, 32% in a sheet. Never a generated cover or a placeholder.
- **Icons** (`Icon.astro`): one family, Lucide (ISC license), inline SVG, 16 px, Steel stroke, always beside a word, and only for a platform (phone, monitor, globe, watch, message-circle), the external-link arrow and the arrow on a phone card's name. No brand or company logos anywhere; the stack is plain text.
- **Platforms** (`Platforms.astro`): a generic device glyph beside the words, one glyph per kind of device ("iOS, Android" share the phone glyph).
- **Phones** (`max-width: 760px`): one scrolling page. On list screens every card is laid out under the menu and the whole card is the link to its item (the name's link is stretched over the card). On a company page the company card comes before the menu. Inner-screen menu lines are left aligned, the selection bar spans the width, and lines are 44 px tall (also under `pointer: coarse`); the home and Settings menus are unchanged. On sheets the rail moves above the long text.
- **Narrow panels** (tablets, zoomed desktops): the panel area is a container (`panel`); below about 600 px a panel's two columns become one.
- Text on the right never goes under 14 px (the Open source badge and the period on a menu line use `max(14px, …)`), panel paragraphs use `text-wrap: pretty`, and a long address breaks at a slash (`<wbr>`), never inside a word.
- Never show a dead link: actions and résumé items only appear when their target exists.

## Content

All content lives in `src/content/`, separate from the code, as YAML files with English and Portuguese side by side; the schema rejects an entry missing either language. Everything outside `src/content/` is code. (The user considered a single JSON file; one YAML file per item was kept because long text reads and edits better in YAML.)

- `src/content/profile.yaml`: name, optional `headline` (one line, both languages), bio, optional photo, facts, optional `skills` (main technologies, in the owner's order), email, LinkedIn, GitHub, optional X and résumé. The résumé is a PDF in `public/`, either one path for both languages or one per language (`{ en, pt }`); `null` hides every résumé link, and the build fails if a listed PDF is missing.
- `src/content/companies/<company>.yaml`: name, role, start and end year (`end: null` for the current job), work mode (optional; leave it out when unknown), summary. The file name is the URL slug.
- `src/content/projects/<slug>.yaml`: name, `company` (the company's file name; leave it out for a side project), year, `end` (leave it out for one year, `null` while ongoing; ongoing projects list first), stack (optional until known), `openSource`, `repo`, `demo`, optional `platforms` (where it runs, only shipped platforms: `ios`, `android`, `web`, `windows`, `telegram`, `iphone`, `watch`, `mac`, `vision`), optional `cover` (screenshot: `src`, `alt`, optional `caption` and `tone: light | dark`), summary, problem, solution, result, optional `part` ("My part") and optional `decisions` ("Technical decisions", each with its reason). The file name is the URL slug. Every new field is optional and the screens skip what is missing; `part`, `decisions`, `headline`, `skills`, the bio and the facts are the owner's to write.
- Images: put them next to the content (`src/content/projects/images/<slug>.png`, `src/content/images/photo.jpg`) and reference them with a relative path. An https URL also works for a project cover; both are downloaded and optimized at build time (`ProjectCover.astro`). Every image needs `alt` text in both languages.
- Schemas: `src/content.config.ts`. Queries and helpers (`getProfile`, `resumeFor`, `getCompanies`, …): `src/lib/content.ts`.
- **Sample content**: everything there now is a placeholder marked `sample: true`. Replace or delete every sample entry before the first deploy, and never invent facts about the user to fill a gap: ask.

## Code layout

- `src/pages/` holds English pages and `src/pages/pt/` the Portuguese ones, with the same file names. Pages are thin and only import their view.
- `src/views/` has one view per page, shared by both languages. The language comes from `Astro.currentLocale`.
- `src/i18n/ui.ts` holds every UI string. Its type forces Portuguese to cover every English key.
- `src/layouts/BaseLayout.astro` builds the `<head>`: SEO, hreflang and the language redirect (R-08).
- `src/styles/global.css` holds the design tokens (palette, derived panel tokens, font roles, `--hints-h`), the few global base styles and the `only-phone` / `only-desktop` helpers (760 px breakpoint).
- `src/navigation.ts` defines the main menu: order, keys and English slugs.
- `src/components/` holds reusable pieces: `MenuScreen.astro` (the frame of every screen, with `subtitle`, `intro` and `panel` slots and the card or sheet shape), `MenuList.astro` (vertical menu plus keyboard and preview script), `Panel.astro` (a card or a sheet, and the text roles inside panels), `CompanyCard.astro`, `ProjectPreview.astro`, `CardName.astro` (a card's name: text on a desktop, the card's link on a phone), `ProjectCover.astro`, `Platforms.astro`, `Icon.astro` (Lucide glyphs), `Badge.astro`, `LanguageSwitch.astro` (EN / PT corner toggle), `IntroSplash.astro` (home opening splash), `KeyHints.astro` and `SceneBackground.astro`.
- Dynamic routes (`src/pages/experience/[company].astro`, `src/pages/projects/[slug].astro` and their `/pt/` twins) only call `companyPaths()` / `projectPaths()` and render the view. `src/assets/` holds images that go through Astro's image pipeline.
- `design/` holds throwaway explorations (mockups, palette options). They are not the source of truth.

## Open decisions

- Domain, which lets us set `site` and turn on canonical, hreflang and sitemap.
- Real content: experience, projects, bio, links and the résumé PDF.

## Astro docs

Full docs: https://docs.astro.build. Read the relevant guide before working on:

- [Routing, dynamic pages and middleware](https://docs.astro.build/en/guides/routing/)
- [Astro components](https://docs.astro.build/en/basics/astro-components/)
- [Framework components (React, Svelte, etc.)](https://docs.astro.build/en/guides/framework-components/)
- [Content collections](https://docs.astro.build/en/guides/content-collections/)
- [Styling](https://docs.astro.build/en/guides/styling/)
- [Internationalization](https://docs.astro.build/en/guides/internationalization/)
