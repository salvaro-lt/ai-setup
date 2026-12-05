# Work source: Bebras (GitHub issues)

Use this mode when `.agents/cook.config.md` has `work_source: bebras`, or when
the user asks to take a GitHub issue ("sdlc #123", "take the next issue"). The
issue is the request, and a person moved it to `Ready`, so it is already
approved work. `ROADMAP.md` and repository-local tickets are not the queue.

Contract: `bebras work` in salvaro-lt/bebras (issue #95, milestone M21). Call
every command with `--json` and read `ok`, `data` and
`error.code/message/fix`. Never parse the human output. Exit code 0 means
`ok: true` only.

## Preflight

1. `bebras whoami --json` and `bebras work --help` must work. If `bebras work`
   is missing, stop and tell the user that Bebras M21 is required. Do not fall
   back to `ROADMAP.md`, `gh issue list` or a local ticket.
2. `bebras machine status --json` must report `status: "approved"`.
   - `machine_not_registered`: run `bebras machine register --json`, then stop
     and ask the founder to approve the machine in Bebras.
   - `machine_not_approved`: stop and ask for approval.

   Never work around either error.

## Claim

`bebras work next --claim --agent "<this thread's link>" --json` hands out the
next free `Ready` issue of the working directory's repository (or `--repo
NAME`). Queue order: `Priority` (P0 → P3), milestone, oldest issue.

- `data.claim` has `id`, `heartbeatEverySec` (900) and `staleAfterSec` (7200).
  `data.item` has `repo`, `number`, `url`, `title`, `body`, `priority`,
  `milestone.title` and `milestone.description`. Bebras has already set
  `Status: In Progress`, filled `Agent` and `Machine`, and commented on the
  issue.
- `data: null` without `reason`: the queue is empty. Report it and stop.
- `data: null` with `reason` and `limit.code` of `repo_limit` or
  `machine_limit`: a claim limit is reached. Report it and stop; never retry in
  a loop.
- `error.code` of `machine_not_registered` or `machine_not_approved`: stop and
  tell the user, as in Preflight.

Bebras cannot claim a named issue. `bebras work list --json` shows the queue
order, and `bebras work check <repo>#<n> --json` says whether an issue is in
it (`inQueue`, `why`). When the user names an issue that is not the next one,
say so and offer the next one. Never claim work outside Bebras: no
`gh issue edit --add-assignee`, no project field edits, no second agent on the
same issue.

## While working

- Name `<repo>-<n>-<slug>` (for example `bebras-107-app-field`). Branch
  `feat/<repo>-<n>-<slug>` from the repository's default branch. Artifacts stay
  in `.sdlc/<name>/`.
- **Heartbeat** with `bebras work heartbeat <repo>#<n> --claim <id> --json` at
  least every `data.claim.heartbeatEverySec`: before long test runs, after each
  verification layer, and before each review round. A claim without a
  heartbeat for 2 hours goes back to the queue and someone else may take it.
- `error.code` `claim_expired` on any command: the claim is gone. Stop at
  once. Do not push and do not merge. Comment on the PR that the work was
  released, then send the final report.
- **Blocked** (a missing secret, an undecided product question, an external
  account, a risky action the issue does not approve): comment with
  `bebras work comment <repo>#<n> --body "<question>" --json`, then run
  `bebras work release <repo>#<n> --claim <id> --reason "<what>" --blocked
  "<question or missing thing>" --json` and stop. The issue stays out of the
  queue until a person clears `Blocked Reason`. Never guess past a blocker.
- **Giving the work back** without a blocker (wrong, duplicated or already
  done): `bebras work release <repo>#<n> --claim <id> --reason "<what>"
  --json`.

## Ship

- The PR description contains `Closes <owner>/<repo>#<n>`, so the merge closes
  the issue.
- **Done.** File the PR, then run
  `bebras work done <repo>#<n> --claim <id> --pr <url> --json`. This ends the
  claim and moves the issue to `Review` with the PR link in a comment, so
  nobody takes it while you babysit and merge the PR.
- `data.github: "pending"` only means GitHub is lagging: Bebras finishes the
  field and comment writes itself.
- After the merge, check that the issue closed.
- If the PR is closed without merging, the claim is already over. Comment why,
  then run `bebras work update <repo>#<n> --status Ready --json` to put the
  issue back in the queue. This is the one case where an agent moves work to
  `Ready`: it was `Ready` before the claim.

## New or changed work

Scope found while working, follow-ups and bugs become new issues:
`bebras work create --repo <repo> --milestone "<existing title>" --priority
<P0-P3> --title "<outcome>" --body-file <spec.md> --status Backlog --json`.
Never create a milestone; propose one in a comment on the current issue. Only a
person moves new work to `Ready`.
