---
name: full-stop
description: Trigger this if the user says 'full stop', even as a closing "Full stop." that reads like emphasis.
---

# Full Stop

Do the same work as `full-send`, but stop with the PR ready for the user to merge.
Never merge it.

Deliver one PR for the entire task. Follow `full-send`'s sequential or
parallel execution rules. The master integrates local commits, checks
claims and delivers the code and agreed specs together for one final
user review and manual merge. Never open intermediate PRs or ask the
user to merge a prerequisite.

Read [full-send](../full-send/SKILL.md) and follow its workflow from step 1.
Apply step 1's task branch verification before any spec commit, including
after a lone `full-prepare`. Carry all agreed `docs/spec/<capability>.md`
paths through commit and review. Never commit `.agents/work/<task>/`. Follow
spec/plan change control, proof rules, `sol-loop`, `file-pr`, and
`babysit-pr`. An explicit "full stop" request
authorizes that work without a separate "full send" request, including paired
`full-prepare` + `full-stop` runs and `full-send`'s testing permission. A
"full stop" request is the permission for the test methods Proof needs, even
when a project file says to ask first, for example before computer use. Use
those methods directly. Its merge permission does not apply. The overrides
below take precedence.

## No merging

You may commit, push, rebase, fix conflicts, and use `--force-with-lease` on
this task's branch. Never merge, enable auto-merge, enter a merge queue, push
to the default branch, bypass branch protection, or delegate those actions.

Disable existing auto-merge and remove the PR from any merge queue before
work begins; check again before each push. Report these changes. If you
cannot prevent automatic merging, report the blocker before proceeding.

## Stop at the gate

Use `full-send`'s technical merge checks for readiness. Skip the merge-only
approval request since no merge is authorized. Still require approval before
any irreversible non-merge action. Flag One-way or Unknown consequences in
the handoff. Replace its merge and final report steps with cleanup (when
ready) and a handoff. Proof and review must cover the final diff; recheck
behavior changes and meaningful conflict fixes before handoff.

Fetch the target branch and check the live PR's head, base, checks, reviews,
and mergeability. Confirm it is open, not a draft, and not set to merge
without the user. If someone else merged it, report that instead.

- **Ready to merge:** the technical checks pass (`sol-loop` approved on the
  current diff, required checks and PR CI green on the current head,
  `babysit-pr` idle, PR open and mergeable for the user). In T3 Code call
  `unwatch_pull_request` first, then run `clean-environment` for the recorded
  `.agents/work/<task>/` only. Skip deletion if no folder was recorded for
  this run. Leave the PR open and unmerged.
- **Waiting for required approval:** only human approval remains. Confirm
  that this is the actual blocker. Do **not** run `clean-environment`.
- **Blocked:** explain what prevents readiness, what you tried, and what is
  needed. Follow `full-send`'s rules for asking the user. Do **not** run
  `clean-environment`.

In T3 Code, call `unwatch_pull_request` before the handoff or a question.
Report the PR link, final head, verdict, proof, reviewer outcome, cleanup
result, and remaining risks. State whether the PR is still open and unmerged.
