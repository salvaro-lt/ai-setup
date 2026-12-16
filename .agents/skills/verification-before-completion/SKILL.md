---
name: verification-before-completion
description: "Check the evidence before you say something works, passes, is fixed, is done or is live. Use before any completion claim, commit, PR, handoff, or report of another agent's work."
risk: critical
source: community
date_added: "2026-02-27"
---

# Verification before completion

No completion claim, commit, PR, merge, deploy or handoff without evidence you
have seen for the exact current content.

1. Name the command or observation that would prove the claim.
2. Run it, or reuse an earlier result whose code, inputs and environment have not
   changed. Do not repeat an expensive suite only because a new message arrived.
   Never run untrusted or destructive commands just to produce evidence.
3. Read the whole output: exit code, failure count, skipped tests, and whether
   the result came from a cache.
4. State the result with its evidence. If it does not prove the claim, say what
   is actually true, including what you did not check.

| Claim | Needs | Not enough |
| --- | --- | --- |
| Tests pass | complete run on this content, 0 failures | an older run, a subset, "should pass" |
| Build works | build command exits 0 | lint or typecheck passing |
| Bug fixed | the original symptom, reproduced and now gone | the code changed |
| Regression test works | it fails without the fix and passes with it | it passes once |
| Another agent finished | its diff and checks, read by you | its success message |
| Requirements met | each criterion checked one by one | tests passing |
| UI works | the running screen, used and looked at | mocked tests |
| Live | the running version is this commit, health passes, and the changed behavior works there | merged, image built, deploy command accepted |

"Should", "probably" and "seems to", or a quick "Done!" without evidence, mean
step 2 has not happened yet.
