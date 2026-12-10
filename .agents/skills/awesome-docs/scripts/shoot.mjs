#!/usr/bin/env node
// Render an awesome-docs HTML file the way Phase 5 needs:
// desktop + phone, light + dark, JavaScript off, reduced motion, and a print PDF.
// Reports horizontal overflow, console errors and failed requests.
//
//   node shoot.mjs <file.html> [--out <dir>] [--quick]
//
// Needs Playwright. It is found from: the PLAYWRIGHT_PATH env var, a normal
// import, or the npx cache. If none works:  npx -y playwright@1.65.2 install chromium
//   and then:  npm i -g playwright@1.65.2   (or set PLAYWRIGHT_PATH to its folder)
import { existsSync, mkdirSync, readdirSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const file = args.find((a) => !a.startsWith("--"));
if (!file || !existsSync(file)) {
  console.error("usage: node shoot.mjs <file.html> [--out <dir>] [--quick]");
  process.exit(2);
}
const outIdx = args.indexOf("--out");
const out = path.resolve(outIdx > -1 ? args[outIdx + 1] : path.join(path.dirname(file), "shots"));
const quick = args.includes("--quick");
mkdirSync(out, { recursive: true });

async function loadPlaywright() {
  const tries = [];
  if (process.env.PLAYWRIGHT_PATH) tries.push(pathToFileURL(path.join(process.env.PLAYWRIGHT_PATH, "index.mjs")).href);
  tries.push("playwright");
  const npx = path.join(homedir(), ".npm", "_npx");
  if (existsSync(npx)) {
    for (const d of readdirSync(npx)) {
      const p = path.join(npx, d, "node_modules", "playwright", "index.mjs");
      if (existsSync(p)) tries.push(pathToFileURL(p).href);
    }
  }
  for (const t of tries) {
    try { return await import(t); } catch {}
  }
  console.error("Playwright not found. Run: npx -y playwright@1.65.2 install chromium && npm i -g playwright@1.65.2");
  process.exit(3);
}

const { chromium } = await loadPlaywright();
const url = pathToFileURL(path.resolve(file)).href;
const browser = await chromium.launch();
const report = { file, shots: [], problems: [] };

const shots = [
  { name: "desktop-light", width: 1440, height: 900, scheme: "light" },
  { name: "desktop-dark", width: 1440, height: 900, scheme: "dark" },
  { name: "phone-light", width: 390, height: 844, scheme: "light", mobile: true },
  { name: "phone-dark", width: 390, height: 844, scheme: "dark", mobile: true },
  { name: "phone-nojs", width: 390, height: 844, scheme: "light", mobile: true, js: false },
  { name: "desktop-reduced", width: 1440, height: 900, scheme: "light", reduced: true },
].filter((s) => !quick || s.name.startsWith("desktop-light") || s.name.startsWith("phone-light"));

for (const s of shots) {
  const ctx = await browser.newContext({
    viewport: { width: s.width, height: s.height },
    deviceScaleFactor: s.mobile ? 2 : 1,
    isMobile: !!s.mobile,
    hasTouch: !!s.mobile,
    colorScheme: s.scheme,
    reducedMotion: s.reduced ? "reduce" : "no-preference",
    javaScriptEnabled: s.js !== false,
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("requestfailed", (r) => errors.push(`request failed: ${r.url()}`));
  await page.goto(url, { waitUntil: "networkidle" }).catch(() => page.goto(url));
  // The template stores the theme toggle in localStorage; keep the emulated scheme.
  await page.evaluate(() => { try { localStorage.removeItem("doc-theme"); } catch {} });
  if (s.js !== false) {
    // scroll through so every reveal fires, then settle at the top
    await page.evaluate(async () => {
      const step = innerHeight * 0.7;
      for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
        scrollTo({ top: y, behavior: "instant" });
        await new Promise((r) => setTimeout(r, 140));
      }
      scrollTo({ top: 0, behavior: "instant" });
    });
    await page.waitForTimeout(1600);
    const unrevealed = await page.evaluate(() =>
      [...document.querySelectorAll("[data-reveal]")].filter((el) => !el.classList.contains("is-in") && el.offsetParent).length);
    if (unrevealed) report.problems.push(`${s.name}: ${unrevealed} [data-reveal] block(s) never revealed after scrolling`);
  }
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  if (overflow > 1) report.problems.push(`${s.name}: page scrolls sideways by ${overflow}px`);
  if (s.js === false) {
    const hidden = await page.evaluate(() =>
      [...document.querySelectorAll("main *")].filter((el) => {
        const cs = getComputedStyle(el);
        return el.textContent.trim() && (cs.opacity === "0" || cs.visibility === "hidden");
      }).length);
    if (hidden) report.problems.push(`${s.name}: ${hidden} element(s) with text are invisible without JS`);
  }
  for (const e of errors) report.problems.push(`${s.name}: ${e}`);
  const first = path.join(out, `${s.name}-first-screen.png`);
  const full = path.join(out, `${s.name}-full.png`);
  await page.screenshot({ path: first });
  await page.screenshot({ path: full, fullPage: true });
  report.shots.push(first, full);
  await ctx.close();
}

if (!quick) {
  const ctx = await browser.newContext({ colorScheme: "light" });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: "networkidle" }).catch(() => page.goto(url));
  await page.emulateMedia({ media: "print" });
  const pdf = path.join(out, "print.pdf");
  await page.pdf({ path: pdf, format: "A4", printBackground: true });
  report.shots.push(pdf);
  await ctx.close();
}

await browser.close();
writeFileSync(path.join(out, "report.json"), JSON.stringify(report, null, 2));
console.log(`shots: ${out}`);
for (const p of report.problems) console.log(`  PROBLEM  ${p}`);
console.log(`  ${report.shots.length} file(s), ${report.problems.length} problem(s)`);
process.exit(report.problems.length ? 1 : 0);
