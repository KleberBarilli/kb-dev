/**
 * Screenshots at exact sizes, through the Chrome DevTools Protocol.
 * No dependencies: Node 22+ (global WebSocket and fetch) and an installed Chrome or Edge.
 *
 *   node design/mockups/rich-content/capture.mjs              every mock-up page in pages/manifest.json
 *   node design/mockups/rich-content/capture.mjs pt-about     only pages whose name contains "pt-about"
 *   node design/mockups/rich-content/capture.mjs --current    the site as it is today (dev server on :4321)
 *   node design/mockups/rich-content/capture.mjs --laptop     mock-ups at 1366x768, to check short screens
 *   node design/mockups/rich-content/capture.mjs --tablet     mock-ups at 1024x768 and 820x1180, between phone and desktop
 *
 * Mock-ups: shots/<name>-desktop.jpg (1440x900) and shots/<name>-phone.jpg (390x844, 2x); when the page
 * is taller than the screen, also shots/<name>-phone-full.jpg and, for pages marked `long`,
 * shots/<name>-desktop-full.jpg (the whole page).
 */
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const arg = process.argv[2];

const DESKTOP = { key: 'desktop', width: 1440, height: 900, scale: 1, mobile: false };
const PHONE = { key: 'phone', width: 390, height: 844, scale: 2, mobile: true };
const LAPTOP = { key: 'laptop', width: 1366, height: 768, scale: 1, mobile: false };
const TABLETS = [
  { key: 'tablet-wide', width: 1024, height: 768, scale: 1, mobile: false },
  { key: 'tablet', width: 820, height: 1180, scale: 1, mobile: false },
];

let pages;
let views = [DESKTOP, PHONE];
if (arg === '--current') {
  const site = 'http://localhost:4321/pt';
  pages = [
    ['experience', '/experience/'],
    ['company-full', '/experience/idealizer/'],
    ['company-empty', '/experience/mkom/'],
    ['side-projects', '/side-projects/'],
    ['project', '/projects/psicoid/'],
    ['about', '/about/'],
    ['contact', '/contact/'],
  ].map(([name, path]) => ({ name: `current-${name}`, url: site + path, long: false }));
} else {
  const manifest = JSON.parse(readFileSync(join(here, 'pages', 'manifest.json'), 'utf8'));
  const special = arg === '--laptop' || arg === '--tablet';
  const filter = special ? 'pt-' : arg;
  if (arg === '--laptop') views = [LAPTOP];
  if (arg === '--tablet') views = TABLETS;
  pages = manifest
    .filter((page) => !filter || page.name.includes(filter))
    .map((page) => ({ ...page, url: pathToFileURL(join(here, 'pages', `${page.name}.html`)).href }));
}

const browser = [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/usr/bin/google-chrome',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
].find(existsSync);
if (!browser) throw new Error('Chrome or Edge not found.');

const port = 9333;
const profile = join(tmpdir(), `kb-mockups-${process.pid}`);
const child = spawn(
  browser,
  [
    '--headless=new',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${profile}`,
    '--hide-scrollbars',
    '--no-first-run',
    '--disable-gpu',
    'about:blank',
  ],
  { stdio: 'ignore' },
);

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function target() {
  for (let i = 0; i < 50; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
      const page = list.find((entry) => entry.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {
      /* the browser is still starting */
    }
    await sleep(200);
  }
  throw new Error('The browser did not start.');
}

const socket = new WebSocket(await target());
await new Promise((resolve) => socket.addEventListener('open', resolve));
let id = 0;
const pending = new Map();
const waiters = new Map();
socket.addEventListener('message', (event) => {
  const message = JSON.parse(event.data);
  if (message.id && pending.has(message.id)) {
    const { resolve, reject } = pending.get(message.id);
    pending.delete(message.id);
    message.error ? reject(new Error(message.error.message)) : resolve(message.result);
  } else if (message.method && waiters.has(message.method)) {
    waiters.get(message.method)();
    waiters.delete(message.method);
  }
});
const send = (method, params = {}) =>
  new Promise((resolve, reject) => {
    pending.set(++id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });
const once = (method) => new Promise((resolve) => waiters.set(method, resolve));
const run = (expression) => send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });

await send('Page.enable');
await send('Runtime.enable');
// The site shows its opening splash and motion once per session; screenshots want the settled screen.
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
mkdirSync(join(here, 'shots'), { recursive: true });

async function shot(file, height, view) {
  const { data } = await send('Page.captureScreenshot', {
    format: 'jpeg',
    quality: 88,
    captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: view.width, height, scale: 1 },
  });
  writeFileSync(join(here, 'shots', file), Buffer.from(data, 'base64'));
}

const report = [];
for (const page of pages) {
  for (const view of views) {
    const metrics = { width: view.width, height: view.height, deviceScaleFactor: view.scale, mobile: view.mobile };
    await send('Emulation.setDeviceMetricsOverride', metrics);
    await send('Emulation.setTouchEmulationEnabled', { enabled: view.mobile });
    const loaded = once('Page.loadEventFired');
    await send('Page.navigate', { url: page.url });
    await loaded;
    await run('document.fonts.ready.then(() => true)');
    await sleep(400);

    // Layout facts for the report: page height, horizontal overflow, and what sticks out.
    const { result } = await run(`(() => {
      const doc = document.documentElement;
      // Compare with the emulated width, not innerWidth: a phone viewport grows to fit content that is too wide.
      const limit = ${view.width};
      const wide = [...document.querySelectorAll('body *')]
        .filter((el) => el.getBoundingClientRect().right > limit + 1 && !el.closest('.scene'))
        .slice(0, 5)
        .map((el) => el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : ''));
      const area = document.querySelector('.panel-area');
      const bottom = area ? Math.ceil(area.getBoundingClientRect().bottom) : 0;
      return { height: Math.ceil(doc.scrollHeight), overflowX: doc.scrollWidth > limit || wide.length > 0, wide, bottom };
    })()`);
    const facts = result.value;
    report.push({ page: page.name, view: view.key, ...facts });

    await shot(`${page.name}-${view.key}.jpg`, view.height, view);
    const whole = view.mobile || page.long;
    if (whole && facts.height > view.height + 8) {
      // Whole page: freeze 1vh, then draw the things fixed to the viewport once, at the top.
      await run(`(() => {
        const root = document.documentElement;
        root.style.setProperty('--vh', innerHeight / 100 + 'px');
        root.classList.add('capture-full');
      })()`);
      await send('Emulation.setDeviceMetricsOverride', { ...metrics, height: facts.height });
      await sleep(250);
      await shot(`${page.name}-${view.key}-full.jpg`, facts.height, view);
    } else {
      // The page fits now: a whole-page shot from an earlier build would show a layout that no longer exists.
      rmSync(join(here, 'shots', `${page.name}-${view.key}-full.jpg`), { force: true });
    }
  }
}

socket.close();
child.kill();
await sleep(300);
try {
  rmSync(profile, { recursive: true, force: true });
} catch {
  /* the profile folder is temporary; a locked file can stay */
}

for (const row of report) {
  const flag = row.overflowX ? `  OVERFLOW-X ${row.wide.join(', ')}` : '';
  console.log(
    `${row.page.padEnd(28)} ${row.view.padEnd(8)} page ${String(row.height).padStart(5)}  panel bottom ${String(row.bottom).padStart(5)}${flag}`,
  );
}
