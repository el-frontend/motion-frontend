#!/usr/bin/env node
// Print every style pack with the one-line description from its frame.md frontmatter.

import { readFileSync, readdirSync } from "node:fs";
import { join, resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "..");
const dirs = readdirSync(join(ROOT, "styles"), { withFileTypes: true }).filter(
  (d) => d.isDirectory() && !d.name.startsWith("_"),
);

for (const d of dirs) {
  const md = readFileSync(join(ROOT, "styles", d.name, "frame.md"), "utf8");
  const summary = md.match(/^description:\s*(.+)$/m)?.[1] ?? "";
  console.log(`${d.name.padEnd(18)} ${summary}`);
}
