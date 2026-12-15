// Run the visualizer's own loader on a scene file, writing nothing into its checkout.
// Usage: node load_scene.mjs <visualizer checkout> <scene.json> <cache directory>
// Prints "ok" and exits 0, or prints why the loader refused the file and exits 1.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [checkout, file, cacheDir] = process.argv.slice(2);
const root = resolve(checkout);
const require = createRequire(join(root, "package.json"));
const vite = await import(pathToFileURL(require.resolve("vite")));
const server = await vite.createServer({
  root,
  configFile: false,
  cacheDir: resolve(cacheDir),
  logLevel: "error",
  server: { middlewareMode: true, hmr: false, watch: null, ws: false },
  optimizeDeps: { noDiscovery: true, include: [] },
});
try {
  const { parseJsonIr } = await server.ssrLoadModule("/src/ingest/loader.ts");
  const result = parseJsonIr(readFileSync(file, "utf8"));
  console.log(result.ok ? "ok" : result.error);
  process.exitCode = result.ok ? 0 : 1;
} finally {
  await server.close();
}
