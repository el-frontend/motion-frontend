#!/usr/bin/env node
// Scaffold a new video project under videos/<slug> with a chosen style pack.
//
//   npm run new -- <slug> --style <style-id> [--format landscape|portrait|square] [--duration 30]

import { execFileSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { parseArgs } from "node:util";
import { HF_VERSION } from "./hf.mjs";

const ROOT = resolve(import.meta.dirname, "..");
const FORMATS = {
  landscape: [1920, 1080],
  portrait: [1080, 1920],
  square: [1080, 1080],
};

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    style: { type: "string", short: "s" },
    format: { type: "string", short: "f", default: "landscape" },
    duration: { type: "string", short: "d", default: "30" },
  },
});

const slug = positionals[0];
const styles = readdirSync(join(ROOT, "styles"), { withFileTypes: true })
  .filter((d) => d.isDirectory() && !d.name.startsWith("_"))
  .map((d) => d.name);

if (!slug || !/^[a-z0-9][a-z0-9-]*$/.test(slug)) {
  fail("Usage: npm run new -- <slug-kebab-case> --style <style> [--format landscape|portrait|square] [--duration 30]");
}
if (!values.style || !styles.includes(values.style)) {
  fail(`--style must be one of: ${styles.join(", ")}`);
}
if (!FORMATS[values.format]) fail(`--format must be one of: ${Object.keys(FORMATS).join(", ")}`);

const dir = join(ROOT, "videos", slug);
if (existsSync(dir)) fail(`videos/${slug} already exists`);
mkdirSync(join(ROOT, "videos"), { recursive: true });

execFileSync(
  "npx",
  ["--yes", `hyperframes@${HF_VERSION}`, "init", slug, "--example", "blank", "--non-interactive", "--resolution", values.format],
  { cwd: join(ROOT, "videos"), stdio: "inherit", env: { ...process.env, HYPERFRAMES_SKIP_SKILLS: "1" } },
);

// The style is copied as frame.md — the design spec HyperFrames skills read as brand truth.
// Copying (not linking) means later edits to the style never change an old video.
mkdirSync(join(dir, "assets"), { recursive: true });
cpSync(join(ROOT, "styles", values.style, "frame.md"), join(dir, "frame.md"));
// Brand assets (local fonts, logos) ship with the style and land in assets/brand/.
const styleAssets = join(ROOT, "styles", values.style, "assets");
if (existsSync(styleAssets)) cpSync(styleAssets, join(dir, "assets", "brand"), { recursive: true });

const [width, height] = FORMATS[values.format];
const template = readFileSync(join(ROOT, "templates", "brief.md"), "utf8");
writeFileSync(
  join(dir, "brief.md"),
  template
    .replaceAll("{{slug}}", slug)
    .replaceAll("{{style}}", values.style)
    .replaceAll("{{format}}", `${values.format} (${width}x${height})`)
    .replaceAll("{{duration}}", values.duration),
);
writeFileSync(join(dir, "script.md"), readFileSync(join(ROOT, "templates", "script.md"), "utf8"));

console.log(`\n✓ videos/${slug} creado con estilo "${values.style}" (${width}x${height})`);
console.log(`  Siguiente: rellena videos/${slug}/brief.md o pídele a Claude: /video ${slug}`);

function fail(msg) {
  console.error(`✗ ${msg}`);
  process.exit(1);
}
