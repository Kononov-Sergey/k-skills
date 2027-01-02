---
name: sol-loop
description: Use when the user says "sol loop".
---

If a step requires `preferred-models` and it is missing, report that dependency and pause that step. Do not substitute models.

# sol-loop

Review code changes before or after filing a PR. Fix confirmed issues
within scope and push back on unsupported findings. `sol-loop` reviews only
and never runs `clean-environment`. Shipping cleanup requires `APPROVE`.
An independent `catch-up` DROP follows its own cleanup gate.

## Budget

- Default: 3 rounds total. Round 1 is full. Later rounds check only
  changed code and open findings.
- Extend to 5 only for security, permissions, auth, data loss, or
  state/concurrency, while a blocker or should stays open with evidence. Or when
  the user asks.
- Stop early if a round returns only nits. Declined nits and comment,
  doc, or format-only fixes need no new round.
- One reviewer only. The reviewer must not start subagents or reviewers.
- Keep a ledger: id, severity, outcome, usage if returned. Never guess it.

## 1. Scope

Run `git status --short`. Do not stash, discard, or include unrelated
changes. Limit review to the change paths if they separate cleanly.
Otherwise stop and ask.

Find the base after `git fetch origin`:

- PR: `gh pr view <n> --json baseRefName,headRefOid`. Check out the branch
  only if clean. Confirm `HEAD` is the PR head, or ahead only by this
  change. Base: `git merge-base HEAD origin/<baseRefName>`.
- Local: `git merge-base HEAD origin/<default-branch>`. No remote: a base
  the user names, or `HEAD` for uncommitted changes only.

The change is base to working tree in those paths, with untracked files.
Use one diff command all rounds. State intent and out-of-scope in 1-2
sentences. Reuse current CI and local evidence per the
[proof rules](../full-send/SKILL.md#proof). Pass the tested revision,
coverage and actual status. Distinguish planned PR CI from skipped,
missing or pre-existing failures. Fix known breakage in scope. For
local-only work, check uncovered behavior directly.

Pass every agreed `docs/spec/<capability>.md` path and its requirements
(`SHALL`, `WHEN`/`THEN`, `ADDED`/`MODIFIED`/`REMOVED`) to the reviewer.
Check the full list against the prepare handoff and flag missing specs.
Include decisions (`Dn`), original material risks and TODO checks with
actual status from `.agents/work/<task>/plan.md` and
`.agents/work/<task>/todo.md` when available. No spec or planning files
are required for standalone review.

### Other open PRs

In a finish workflow run this comparison only in the master's final
`sol-loop` on the combined change. Repeat on re-entry after a fix or
rebase changes behavior. Skip it in worker checks and targeted reviews.

List the repository's open PRs across all pages, excluding this task's
own PR. Compare intent, changed paths and shared contracts. Inspect diffs
for duplicate work, incompatible assumptions or integration conflicts.
Pass links, affected paths, evidence and consequences to the reviewer.
Distinguish harmless overlap from a concrete failure. Report a coverage
gap if access is incomplete or there is no remote. Never treat a failed
lookup as an empty list. Leave other PRs untouched.

## 2. Select the reviewer

Read [preferred-models](../preferred-models/SKILL.md). Check authorship,
risk and reversibility against the current diff before each round. Use
the roster's single assigned reviewer and effort. Record provider, model id
and effort per round. If unavailable, stop with review pending. Never switch
models to work around a quota or access failure.

Use `delegate_task` every round (`role: "review"`, `mode: "async"`). Save
`taskId`. New `clientRequestId` per round. `childThreadId` is storage, not
the next target. Do not use `t3_thread_send`, `create_threads`, or
`t3_thread_launch` for review.

If T3 tools are not listed, try one direct capability call. Outside T3,
use only a reviewer configured for the selected provider, model and effort.
Keep its ID. If this is impossible, report the blocker.

Keep scoped files unchanged during review. Wait for the notice without
polling. Timeout, error or silence leaves review pending. Cancel any failed
run still active before a retry on the same model for a transient error.

Read [ponytail-review](../ponytail-review/SKILL.md) for its rubric and
carry the relevant criteria in the existing review brief. Default to
`full`. At `off`, omit the Ponytail criteria. Keep the existing verdict
format and round budget.

Round 1 brief (T3 children get no history):

```
Review only. Do not edit, commit, push, comment on PRs, clean up, or start subagents.
Repo: <abs path> Base: <sha> Intent: <intent> Out of scope: <scope> Checks: <results>
Specs (if any): <each docs/spec/<capability>.md path and its SHALL / WHEN-THEN / ADDED-MODIFIED-REMOVED>
Plan/TODO (if any): <.agents/work/<task>/plan.md + todo.md decisions and check status>
Integration: <slice boundaries and checks, relevant open PR evidence or gaps>
Check interactions across slices and any concrete conflict with other PRs.
Reuse supplied results for unchanged inputs. Do not duplicate CI or parent
checks. Request a focused check only for a specific remaining uncertainty.
Original risks if any: <case → decision / expected result → check and status>
See: git diff <base> [-- <paths>]; git status --short (read untracked).
Assume this diff contains at least one subtle bug or edge case until proven otherwise.
Read surrounding code. Find bugs, broken callers, mismatch with intent.
When spec and/or plan are supplied, check all three alignments explicitly:
1) Code vs Spec: every SHALL and WHEN/THEN scenario across all agreed specs
   (ADDED/MODIFIED/REMOVED) is implemented and proven. Flag missing behavior,
   wrong behavior, or undocumented behavior drift.
2) Code vs Plan: implementation matches agreed plan decisions (Dn), boundaries,
   and TODO checks without unapproved scope/plan deviations.
3) Spec vs Plan: all agreed specs and the plan agree. Flag any
   mismatch between docs/spec/ and .agents/work/<task>/plan.md or todo.md.
Trace each supplied case through real callers and assertions. Would the
check catch the original failure? Flag dropped cases, contradictions and
missing proof with the input, expected vs actual outcome and location.
Distinguish absent coverage from a valid check pending CI. Never count
skipped or pending checks as passed. Name any unverified cases in the verdict.
Audit new/edited tests for "lying tests": tautological assertions (e.g. testing a constant against itself), UI tests that read source text instead of rendering, or over-mocked tests that hide real failures.
Skip style unless it hides a bug. Hold to the smallest change. Flag code,
tests, or guards the intent does not need. When Ponytail is enabled, trace callers,
callees and relevant tests. Check security, data integrity, expected load,
proof for risky behavior, performance and unnecessary scope. Give concrete
failure cases. Prefer reuse. Respect a documented shortcut whose limit still
holds and preserves required behavior. Missing coverage for risky behavior
is a should. A covered case awaiting PR CI alone is not a finding.
Security or data loss in intended use is a blocker. Small speed
or simplification gains and out-of-scope findings are nits.
blocker = intended case wrong. should = real bug callers will hit, in intent. nit = rest.
Reply:
VERDICT: APPROVE or CHANGES
S1 [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion> (stable ids)
```

## 3. Answer findings

Check each finding and severity yourself. Judge impact within scope and
at expected load, including affected callers.
Treat unrelated paths and minor costs as nits.

- Agree: smallest fix. Prefer delete or narrow over new lock, cache,
  helper, or option. Fix the case that happened. Add one focused test
  that fails without the fix, if intent needs it. If fixing a finding
  requires changing an agreed spec, scope, or plan decision (not just a
  local implementation detail), get approval from latest Astra (`xhigh`)
  and Neon (`xhigh`) first; if not approved, escalate `NEED_USER` via
  `interview-me`.
- Disagree: say why, with evidence (file:line, test, output).
- Out of scope or nit: decline in one line. List as follow-up.

Update the ledger and `git diff --shortstat <base>`. After fixes, update
only affected evidence and pass its status into the next round. No rerun
for a new round alone. If review grew the diff, cut first. Do not agree
just to end the loop.

## 4. Next round

Start one only if budget remains and a blocker or should is open, behavior code
changed, or approval does not cover the current behavior diff. Use a fresh
`delegate_task` in T3, or follow up the saved native ID. Send the round 1 brief,
the ledger (`fixed:` / `disagree:` / `declined:` + evidence), the same base
diff, and the change since last round. Tell the reviewer: open ids and changed code only.
Mark each old id `resolved` or `still open: <reason>`.

## 5. Stop and ship

Agreed: APPROVE on the current behavior diff, no blocker or should open,
no concern of your own. Stuck: an item stays disputed after two replies,
or budget ends. Show both sides in 2-3 lines each. The user decides.
Budget end is not approval. Code approval may precede planned CI.
Report pending verification separately and never claim merge readiness
until the applicable checks pass on the current head.

Never run `clean-environment` inside `sol-loop`. If `sol-loop` fails,
hits budget without `APPROVE`, or stays pending/disputed, leave
`.agents/work/<task>/` intact (no cleanup).

Do not push during the loop. Push after agreement only if the user asked
to push, ship, or update the PR. If you push to a PR, add above the model
blurb:

`Reviewed with sol-loop: <N> rounds with <actual model(s) by round>. Verdict: approved`.

Add `on <effort>` only if verified.

Report: rounds, model, what the reviewer found, diff size before/after, fixed and
declined findings with reasons, usage if exposed (else say not), pushed or not.
