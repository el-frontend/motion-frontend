#!/usr/bin/env node
// Run a HyperFrames command inside a video project.
//
//   npm run render -- <slug> [extra hyperframes flags]
//   npm run check  -- <slug>

import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { HF_VERSION } from "./hf.mjs";

const ROOT = resolve(import.meta.dirname, "..");
const [command, slug, ...rest] = process.argv.slice(2);

if (!slug) {
  console.error(`Usage: npm run ${command} -- <slug>`);
  process.exit(1);
}
const dir = join(ROOT, "videos", slug);
if (!existsSync(join(dir, "index.html"))) {
  console.error(`✗ videos/${slug}/index.html not found`);
  process.exit(1);
}

const extra = [...rest];
if (command === "render" && !extra.some((a) => a === "-o" || a.startsWith("--output"))) {
  extra.push("--output", join(ROOT, "out", `${slug}.mp4`));
}

const { status } = spawnSync("npx", ["--yes", `hyperframes@${HF_VERSION}`, command, ...extra], {
  cwd: dir,
  stdio: "inherit",
});
process.exit(status ?? 1);
