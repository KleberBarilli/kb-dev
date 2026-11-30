# kb-dev

Kleber Barilli's portfolio, built as a game main menu. Made with Astro and deployed to Cloudflare (Workers, static assets only).

## Run locally

Requires Node 22.23+ and pnpm (this project does not use npm or yarn).

```sh
pnpm install
pnpm dev
```

Open `http://localhost:4321` (English) or `http://localhost:4321/pt/` (Portuguese).

## Scripts

| Command | What it does |
| --- | --- |
| `pnpm dev` | Dev server |
| `pnpm check` | Astro and TypeScript type check |
| `pnpm build` | Builds the static site into `dist/` |
| `pnpm preview` | Serves `dist/` with Astro |
| `pnpm cf:preview` | Builds and serves it with the Cloudflare runtime (`wrangler dev`) |
| `pnpm cf:deploy` | Builds and deploys to Cloudflare |

Project rules, for people and AI agents, are in [AGENTS.md](AGENTS.md).
