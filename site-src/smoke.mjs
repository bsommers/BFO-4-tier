// Headless check of the built site in the installed Chrome. Run: npm run smoke
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { extname, join, resolve, sep } from "node:path";
import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const fixture = process.argv[2];
const site = mkdtempSync(join(tmpdir(), "o4t-site-"));
cpSync("../docs", site, { recursive: true });
if (fixture) {
  cpSync(fixture, join(site, "md-fidelity-fixture.md"));
  mkdirSync(join(site, "guide"));
  mkdirSync(join(site, "img"));
  writeFileSync(join(site, "guide/intro.md"), "# Guide\n\n## Step two\n\nText.\n");
  writeFileSync(join(site, "img/dot.svg"), '<svg xmlns="http://www.w3.org/2000/svg" width="4" height="4"/>');
}
const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml" };
const server = createServer((req, res) => {
  let path = resolve(site, "." + decodeURIComponent(new URL(req.url, "http://x").pathname));
  try {
    if (path !== site && !path.startsWith(site + sep)) throw new Error("outside");
    if (statSync(path).isDirectory()) path = join(path, "index.html");
    const body = readFileSync(path);
    res.writeHead(200, { "content-type": types[extname(path)] ?? "text/plain; charset=utf-8" });
    res.end(body);
  } catch {
    res.writeHead(404).end();
  }
}).listen(0, "127.0.0.1");
await new Promise((done) => server.once("listening", done));
const base = `http://127.0.0.1:${server.address().port}/index.html`;

const browser = await chromium.launch({ channel: "chrome" });
const page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
const problems = [];
page.on("pageerror", (e) => problems.push(String(e)));
page.on("dialog", (d) => problems.push("dialog " + d.message()));
page.on("response", (r) => r.status() >= 400 && problems.push(`${r.status()} ${r.url()}`));
const count = (selector) => page.locator(selector).count();
const open = async (doc) => {
  await page.goto(`${base}?doc=${encodeURIComponent(doc)}`);
  await page.waitForSelector("#md-body h1");
};

try {
  await page.goto(base);
  await page.waitForLoadState("networkidle");
  if (process.env.SHOT) await page.screenshot({ path: process.env.SHOT });
  await page.fill("#search", "vlan");
  assert.equal(await count(".item:visible"), 2);
  await page.fill("#search", "");
  await page.click('.pill[data-filter="rule"]');
  assert.equal(await count(".item:visible"), 4);

  for (const doc of await page.locator("[data-md]").evaluateAll((els) => [...new Set(els.map((e) => e.dataset.md))])) {
    await open(doc);
    assert.equal(await count(".md-error"), 0, doc);
  }

  if (fixture) {
    await open("md-fidelity-fixture.md");
    await page.waitForSelector("#md-body pre.mermaid svg");
    for (const s of ["table.front-matter tr", "del", "kbd", "sub", ".markdown-alert-warning svg",
      "section[data-footnotes] li", "code.language-python span.hljs-keyword", ".katex-display", "math",
      "details summary", "button.md-copy-code"]) assert.ok(await count("#md-body " + s), s);
    assert.ok((await count("#md-body th[align], #md-body th[style]")) >= 3);
    assert.equal(await count("#md-body input[type=checkbox][disabled]"), 2);
    assert.equal(await count('#md-body script, #md-body [onerror], #md-body a[href^="javascript"]'), 0);
    assert.equal(await page.evaluate(() => window.PWNED), undefined);
    assert.equal(await page.getAttribute('#md-body a:text("Guide")', "href"), "?doc=guide%2Fintro.md#step-two");
    assert.match(await page.getAttribute('#md-body a:text("source")', "href"), /github\.com\/.*\/blob\/main\/src\/main\.rs/);
    assert.match(await page.getAttribute("#md-raw", "href"), /^https:\/\/raw\.githubusercontent\.com\//);
    assert.ok(await page.getAttribute("#md-download", "download"));
    // the fixture's hostile <img src=x> is expected to 404
    problems.splice(0, problems.length, ...problems.filter((p) => !/^404 .*\/x$/.test(p)));
    await page.goto(`${base}?doc=../../etc/passwd.md`);
    assert.ok(await page.locator("#md-viewer").isHidden());
  }
  assert.deepEqual(problems, []);
  console.log("smoke PASS" + (fixture ? " (with fidelity fixture)" : ""));
} finally {
  await browser.close();
  server.close();
  rmSync(site, { recursive: true, force: true });
}
