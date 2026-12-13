// Bundle the Markdown viewer and vendor its styles into ../docs/assets.
import { cpSync, rmSync } from "node:fs";
import { build } from "esbuild";

const out = "../docs/assets";
rmSync(`${out}/js`, { recursive: true, force: true });
await build({
  entryPoints: ["md-viewer.ts"],
  bundle: true,
  format: "esm",
  splitting: true,
  minify: true,
  target: "es2022",
  outdir: `${out}/js`,
  chunkNames: "chunks/[name]-[hash]",
});
for (const [from, to] of [
  ["katex/dist/katex.min.css", "katex.min.css"],
  ["katex/dist/fonts", "fonts"],
  ["highlight.js/styles/github-dark.min.css", "hljs.css"],
  ["github-markdown-css/github-markdown-dark.css", "github-markdown-dark.css"],
]) cpSync(`node_modules/${from}`, `${out}/css/${to}`, { recursive: true });
