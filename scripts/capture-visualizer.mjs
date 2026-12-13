// Retake the README and site screenshots from a running Ontology Graph Visualizer.
// In the visualizer: pnpm install && pnpm build && pnpm exec vite preview --port 4178
// Here: npm i --no-save playwright-core && node scripts/capture-visualizer.mjs
// Needs Chrome (CHROME=path) and ImageMagick. Views were taken at visualizer commit d28fef1.
import { execFileSync } from "node:child_process";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const url = process.env.VISUALIZER_URL ?? "http://127.0.0.1:4178/";
const out = fileURLToPath(new URL("../docs/assets/screenshots/", import.meta.url));
const raw = mkdtempSync(join(tmpdir(), "shots-"));
const browser = await chromium.launch({
  executablePath: process.env.CHROME ?? "/usr/bin/google-chrome",
  args: ["--use-angle=gl", "--enable-gpu", "--ignore-gpu-blocklist"],
});

async function click(page, text) {
  const exact = new RegExp(`^\\s*${text.replace(/[()&]/g, "\\$&")}\\s*$`, "i");
  await page.locator("button, [role=tab]").filter({ hasText: exact }).first().click();
  await page.waitForTimeout(400);
}

async function shoot(name, { preset, zoomOut, select }) {
  const page = await browser.newPage({
    viewport: { width: 1600, height: 1000 },
    deviceScaleFactor: 2,
    reducedMotion: "reduce",
  });
  await page.goto(url);
  await page.addStyleTag({ content: "body{margin:0}" });
  await page.waitForTimeout(1500);
  if (preset) {
    await click(page, "Stack & KGs");
    await page.getByTestId(`load-preset-${preset}`).click();
    await click(page, "Analytics");
  }
  for (const label of ["neon", "Outer Space", "Neon Glow", "Edge Labels (L)", "Lenticular"]) {
    await click(page, label);
  }
  for (let i = 0; i < zoomOut; i += 1) await click(page, "-");
  await page.waitForTimeout(1500);
  if (select) await page.mouse.click(...select);
  await page.waitForTimeout(2000);
  const png = join(raw, `${name}.png`);
  await page.screenshot({ path: png });
  execFileSync("convert", [png, "-resize", "1920x", "-quality", "90", `${out}${name}.webp`]);
  await page.close();
}

await shoot("software", { preset: "saas-cloud-devsecops-4tier", zoomOut: 3 });
await shoot("hotel", { zoomOut: 1 });
// The point is Mobile Key #441 at this viewport and zoom; move it if the layout changes.
await shoot("inspect", { zoomOut: 1, select: [684, 828] });
await browser.close();
