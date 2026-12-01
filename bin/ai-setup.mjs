#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, "..");
const args = process.argv.slice(2);
const cmd = args[0];

if (!cmd || cmd === "-h" || cmd === "--help") {
  console.log(`@salvaro/ai-setup

Usage:
  npx github:salvaro-lt/ai-setup init --packs core,postgres-nextjs
  npx github:salvaro-lt/ai-setup sync [--packs ...] [--with-workflow]
  npx github:salvaro-lt/ai-setup prune-worktrees [--apply] [--delete-merged-branches]
  npx github:salvaro-lt/ai-setup check [skills-dir]
`);
  process.exit(0);
}

let script;
let scriptArgs;
if (cmd === "init" || cmd === "sync") {
  script = resolve(repoRoot, "scripts/sync-skills");
  // When invoked via npx from github:salvaro-lt/ai-setup, default to local bundled source unless --source is passed
  const hasSource = args.some((a) => a === "--source" || a.startsWith("--source="));
  scriptArgs = hasSource ? args : [...args, "--source", repoRoot];
} else if (cmd === "prune-worktrees") {
  script = resolve(repoRoot, "scripts/prune-worktrees");
  scriptArgs = args.slice(1);
} else if (cmd === "check") {
  script = resolve(repoRoot, "scripts/check-skills");
  scriptArgs = args.slice(1);
} else {
  console.error(`Unknown command: ${cmd}`);
  process.exit(1);
}

const res = spawnSync("python3", [script, ...scriptArgs], { stdio: "inherit" });
process.exit(res.status ?? 1);
