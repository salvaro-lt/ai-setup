---
name: definition-of-done
description: >-
  Definition of done for a change in any repository: classify what the diff
  touches, run the repo's CI checks, review what CI cannot
  catch, list the docs to update, and end with a mergeable / not-mergeable
  verdict. Use when the user asks "is this ready", "prepare a PR", "run the
  checks", "what do I need to update", or before committing or filing a PR;
  `sdlc` Phase 4 and `full-send` "Prove it" use it.
---

# Definition of done

Turns "run the checks CI runs" into a fixed sequence. Run everything from the
repo root. Report the actual output, including failures, never a summary of
it. Read-only: this skill never commits, pushes, or runs anything with
`--write`, `--yes`, a deploy, or a migration.

## 1. Classify the change

```sh
git fetch origin --quiet
base=$(git merge-base HEAD "origin/$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name)")
git diff --name-status "$base"   # committed
git status --short               # uncommitted and untracked
```

Read the repository's `AGENTS.md` first. Its layout, commands and checks win over
the examples below; treat a path here as "the file that plays this role".

Mark every row that applies. Each marked row adds its steps. When a
path belongs to a stack area, also load that area's skill (`nextjs`,
`business-module`, …) and apply its "Checks" or "Checklist" section.

| Touches | Extra steps |
| --- | --- |
| Anything the user sees (`app/**`, `components/**`, `apps/**`, UI packages) | the repository's own UI skills, or `impeccable` (context step, `polish`, detector) where it has none; screenshots at desktop and phone widths, light and dark |
| A new user-facing string | it is in the language the repository requires; where there is a message catalog, every locale has the key |
| A migration or schema change | it is additive, so the previous release still runs on the new schema; tested on existing rows in a disposable database. Otherwise rollback is impossible and the owner decides |
| An API contract, route or generated client | the contract, generated files and every consumer are updated together, or the change is additive |
| A business module (system-core `src/<id>/**`, or `modules/index.ts` in an app) | `business-module` checklist: permissions and subroles, the six required tests, AI tool rules; run the `module-verify` skill |
| `package.json` exports, `src/*/index.ts` in system-core | the public API changed: the pack check passes, the change is additive or the PR says what breaks |
| `env.ts`, `lib/server-env.ts`, `.env.example` | every new key is in `.env.example` and the README env table; no value committed |
| `.github/workflows/**` | permissions and triggers unchanged unless intended; README workflow section updated |
| `scripts/**`, CLI code | `--help` / usage text matches the flags; README command table updated |
| Tests only | they fail without the change they guard (or say why that cannot be shown) |

## 2. Run the checks

Find the commands in the repo, do not guess them: the CI workflow under
`.github/workflows/` first, then `AGENTS.md`, then the `package.json` scripts
(often one `verify` script). A typical app runs:

```sh
pnpm typecheck
pnpm lint
pnpm test
pnpm build
```

Run them one at a time so the failing one is unambiguous. Paste failing lines
verbatim.

**Pre-existing failures.** If a check fails, check whether the base fails the
same way. Do not stash; use a worktree:
`git worktree add --detach /tmp/dod-base "$base"`, link `node_modules`, run the
check there, then `git worktree remove /tmp/dod-base`. A change may not add
failures. List pre-existing ones separately and say they remain.

## 3. Review what CI cannot catch

- The diff contains only the intended change: no stray files, debug output,
  `.env`, lockfile churn without a dependency change, or unrelated reformat.
- No secrets, tokens, client names, client domains or client IDs (system-core
  and modules must stay client-neutral).
- Renamed or removed exports, permissions, routes or env keys: every caller
  updated (`grep -rn` the old name). Permission IDs never change meaning.
- Every behaviour change has evidence you saw this session: a test that
  failed first, or a run of the app.
- The PR stays one thing: refactors, dependency bumps and the feature are
  separate commits at least, separate PRs when large.

## 4. Docs in the same change

- `README.md`, `INTEGRATION.md`, command and env tables, counts.
- Any skill (`.agents/skills/*/SKILL.md`) or `AGENTS.md` / `CLAUDE.md` line
  that describes the changed behaviour.
- `docs/decisions.md`: one dated line for a decision or trap the next change
  will hit.

Run the `docs-drift-check` skill, when installed, if unsure which documents mention the
changed command, path or behaviour.

## 5. Verdict

End with:

```md
**Verdict:** mergeable | not mergeable
| Check | Result | Key line |
| --- | --- | --- |
| pnpm typecheck | pass | |
| pnpm test | FAIL (new) | `export.test.ts > empty state: expected …` |

**Remaining:** exact commands or edits, in order.
```

"Mergeable" needs every check passing or failing only as it does on the base,
every marked row's steps done, and no open item in section 3.

Mergeable is not done. This skill only checks and reports; whoever is finishing
the change continues with `full-send`, as far as its authority section allows.

## Guardrail: pre-push hook

A repo with no hook and no CI job for its checks is a finding.
[scripts/pre-push](scripts/pre-push) is a template that runs the same checks
before every push and **fails only on failures the base does not have**, so it
works in repos with existing lint debt. Install it in the target repo:

```sh
mkdir -p .githooks && cp <skills>/definition-of-done/scripts/pre-push .githooks/pre-push
chmod +x .githooks/pre-push
git config core.hooksPath .githooks   # or a "prepare" script in package.json
```

Edit its `CHECKS` list to match the CI workflow. Bypass once with
`SKIP_PRE_PUSH=1 git push` or `git push --no-verify`, and say so when you do.
