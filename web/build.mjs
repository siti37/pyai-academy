import { build } from "esbuild";
import fs from "node:fs";
import path from "node:path";

const root = path.dirname(new URL(import.meta.url).pathname);
// Handle URL-encoded characters like %23 (#) on POSIX paths
const decodedRoot = decodeURIComponent(root);
const distDir = path.join(decodedRoot, "dist");
const assetsDir = path.join(distDir, "assets");

fs.rmSync(distDir, { recursive: true, force: true });
fs.mkdirSync(assetsDir, { recursive: true });

await build({
  entryPoints: [path.join(decodedRoot, "src", "main.tsx")],
  bundle: true,
  minify: true,
  sourcemap: false,
  format: "esm",
  target: ["es2020"],
  outdir: assetsDir,
  entryNames: "app",
  loader: { ".ts": "ts", ".tsx": "tsx", ".css": "css" },
  define: {
    "process.env.NODE_ENV": '"production"',
  },
});

const html = `<!doctype html>
<html lang="ru">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Питон и ИИ — интерактивный курс с нуля до LLM-приложений</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap"
      rel="stylesheet"
    />
    <link rel="stylesheet" href="/assets/app.css" />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/assets/app.js"></script>
  </body>
</html>
`;

fs.writeFileSync(path.join(distDir, "index.html"), html, "utf-8");
console.log("Frontend built successfully into", distDir);
