// Retake the article screenshots from this project's export, not the visualizer's sample.
// Build the visualizer outside its checkout ($OGV_DIR), in an empty directory:
//   git -C "$OGV_DIR" archive 76f39d7 | tar -x
//   pnpm install --frozen-lockfile && pnpm build && pnpm exec vite preview --port 4178
// Then, at the root of this repository:
//   uv run o4t export
//   uv run o4t export --overlay docs/class/exercises/07/solution --out output/hotel-spa.json
//   npm i --no-save --prefix . playwright-core && node scripts/capture-article.mjs
// Needs Chrome (CHROME=path), ImageMagick, and a TMPDIR with a short path.
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const url = process.env.VISUALIZER_URL ?? "http://127.0.0.1:4178/";
const root = fileURLToPath(new URL("..", import.meta.url));
const out = join(root, "docs/assets/article");
const hotel = join(root, "output/hotel-4tier.json");
const spa = join(root, "output/hotel-spa.json");
// Graph labels that the export has and the built-in sample does not.
const hotelText = ["Rules R1-R4", "Tag Vocabulary"];
const spaText = [...hotelText, "tier3-spa", "spa-ops"];

mkdirSync(out, { recursive: true });
const raw = mkdtempSync(join(tmpdir(), "article-"));
const browser = await chromium.launch({
  executablePath: process.env.CHROME ?? "/usr/bin/google-chrome",
  args: ["--use-angle=gl", "--enable-gpu", "--ignore-gpu-blocklist"],
});

async function click(page, name) {
  await page.getByRole("button", { name, exact: true }).first().click();
  await page.waitForTimeout(400);
}

async function load(file, expected) {
  const page = await browser.newPage({
    viewport: { width: 1600, height: 1000 },
    deviceScaleFactor: 2,
    reducedMotion: "reduce",
  });
  await page.goto(url);
  await page.addStyleTag({ content: "body{margin:0}" });
  await page.locator('header input[type="file"]').setInputFiles(file);
  await page.waitForTimeout(2000);
  const banner = page.getByTestId("visualizer-alert-banner");
  if (await banner.isVisible()) throw new Error(`visualizer error: ${await banner.innerText()}`);
  for (const text of expected) {
    if (!(await page.getByText(text).first().isVisible())) {
      throw new Error(`"${text}" is not on the page: the export is not loaded`);
    }
  }
  return page;
}

// Click across the viewport until any node is selected, then walk the inspector's
// edge buttons to the wanted node, so no node position is written down here.
async function select(page, file, target) {
  const scene = JSON.parse(readFileSync(file, "utf8"));
  const label = new Map(scene.nodes.map((node) => [node.id, node.label]));
  const inspector = page.getByTestId("node-inspector-body");
  const box = await page.getByTestId("ontology-viewport").boundingBox();
  for (let row = 3; row <= 17 && !(await inspector.isVisible()); row += 1) {
    for (let column = 3; column <= 17 && !(await inspector.isVisible()); column += 1) {
      await page.mouse.click(box.x + (box.width * column) / 20, box.y + (box.height * row) / 20);
      await page.waitForTimeout(100);
    }
  }
  if (!(await inspector.isVisible())) throw new Error("no node could be selected in the viewport");
  const title = await page.getByText(/^Node Inspector: /).first().innerText();
  const start = scene.nodes.find((node) => title === `Node Inspector: ${node.label}`);
  if (!start) throw new Error(`the selected node is not in the export: ${title}`);
  const paths = new Map([[start.id, []]]);
  for (const id of paths.keys()) {
    for (const edge of scene.edges) {
      for (const [from, to, button] of [
        [edge.source, edge.target, `—[${edge.predicate}]→ ${label.get(edge.target)}`],
        [edge.target, edge.source, `${label.get(edge.source)} —[${edge.predicate}]→`],
      ]) {
        if (from === id && label.has(to) && !paths.has(to)) paths.set(to, [...paths.get(id), button]);
      }
    }
  }
  if (!paths.has(target)) throw new Error(`no edges lead from ${start.id} to ${target}`);
  for (const button of paths.get(target)) await click(page, button);
  await page.getByText(`Node Inspector: ${label.get(target)}`, { exact: true }).first().waitFor();
}

async function shoot(page, name) {
  await page.waitForTimeout(2000);
  const png = join(raw, `${name}.png`);
  await page.screenshot({ path: png });
  execFileSync("convert", [png, "-resize", "1920x", "-quality", "90", join(out, `${name}.webp`)]);
  await page.close();
}

try {
  let page = await load(hotel, hotelText);
  await click(page, "Edge Labels (L)");
  await click(page, "Zoom out");
  await click(page, "Zoom out");
  await shoot(page, "hotel-tiers");

  page = await load(hotel, hotelText);
  await select(page, hotel, "MobileKey_441");
  // The inspector scrolls after 520px, which would cut off the lineage.
  await page.addStyleTag({ content: '[data-testid="node-inspector-body"]{max-height:none!important}' });
  // Without planes the tier plate captions do not cover this close view.
  await click(page, "Planes (P)");
  await click(page, "Zoom out");
  await shoot(page, "mobile-key");

  page = await load(spa, spaText);
  // The appointment's edges are the links from the new domain to the hotel.
  await select(page, spa, "Appointment_5001");
  await click(page, "Iso");
  await click(page, "Edge Labels (L)");
  await click(page, "Zoom in");
  await shoot(page, "spa-domain");
} finally {
  await browser.close();
  rmSync(raw, { recursive: true, force: true });
}
