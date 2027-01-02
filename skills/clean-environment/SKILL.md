---
name: clean-environment
description: >-
  Remove only this task's temporary directory under `.agents/work/` at the
  end of a pipeline run (after `full-send` merge, `full-stop` PR ready,
  or `catch-up` DROP). Require recorded ownership and a safe path.
  Never touch `docs/spec/`, `.agents/plans/`, or other worktrees.
---

# Clean Environment

Remove only the recorded `.agents/work/<task>/` after the workflow has
truly ended.

## Preconditions (hard gate)

Run **only** when the invoking workflow reaches its own terminal state.
Skip cleanup on any other exit, including prepare alone, `CONTINUE`, or a
blocked or waiting finish workflow.

In parallel work only the master can clean up. A slice handoff never
ends the task. Keep the claims ledger until all workers have stopped
and the whole task reaches its terminal state. Never remove or prune
worktrees, including finished worker worktrees. Leave retention to T3.

### Shipping (`full-send` and `full-stop` only)

1. **After `full-send` merge:** `sol-loop` returned `APPROVE` on the merged
   behavior diff, required checks and applicable PR CI are green on the merged
   head, `babysit-pr` is idle (no pending bots/threads, watcher stopped), and
   the PR is merged.
2. **After `full-stop` PR ready:** `sol-loop` returned `APPROVE` on the final
   behavior diff, required checks and applicable PR CI are green on the current
   head, `babysit-pr` is idle (`unwatch_pull_request` called in T3 Code), and
   the PR is open and ready for user merge.

### Abandoned work (`catch-up` DROP)

Require confirmed `DROP`, closure of this thread's PR and obsolete issues
where applicable, and shutdown of thread-owned resources and watchers.
Neither `sol-loop` approval nor green CI is required for DROP.

## Scope

Apply these checks to every terminal state, including DROP. Skip deletion
if any check fails or cannot be verified.

1. Use only the exact absolute folder and run ID recorded together by
   `full-prepare` for this run in the thread. If either is missing or
   ownership is uncertain, skip deletion. Never infer ownership from a slug,
   branch, or existing directory, including on standalone `full-stop` or
   `full-send`.
2. Resolve `git rev-parse --show-toplevel` to the current worktree's real
   root. Require the recorded path to equal `<root>/.agents/work/<task>`
   with one slug matching `^[a-z0-9]+(-[a-z0-9]+)*$`.
3. Check `.agents`, `.agents/work`, and `.agents/work/<task>` in order with
   `lstat`. Require real directories and reject symlinks at every level.
   If a component is absent, report nothing to remove and stop.
   Open each directory relative to its verified parent without following
   links. Keep the handles open and use handle-relative operations throughout.
4. Require the resolved target's parent to equal `<root>/.agents/work`
   exactly.
5. Use `lstat` on `.ks-kit-owner` inside the task directory.
   Require a regular file, reject symlinks, and read it without
   following links. Its entire contents must equal the recorded run ID.
   If the marker is missing, unreadable, or mismatched, skip deletion.
6. Create a fresh private quarantine directory under `.agents/work/` with
   an unpredictable name and mode `0700`. Open it without following links.
   Atomically rename the task directory into it as `task` without replacing
   any entry. If the rename fails, leave the original in place and skip
   deletion. Never copy or delete in place.
7. Use `lstat` to confirm the moved entry is a real directory with the
   same device and inode as the open task handle. Only then proceed to
   recheck `.ks-kit-owner` inside the moved directory using step 5's no-follow
   checks and require the exact recorded run ID.
   If either check fails, skip deletion and atomically restore the moved entry
   to its original name without overwriting anything. If safe restoration is
   impossible, leave it in quarantine and report its path.
8. Delete only the verified quarantined directory without following links.
   Traverse through the verified handle. Never recursively delete the original
   path or the quarantine parent. Remove the private parent only if still the
   same empty directory.

## Protected paths (never touch)

- `docs/spec/` — living capability specs stay in the repository.
- `.agents/plans/` — legacy plans stay untouched.
- `tasks/` — existing task files stay untouched.
- `.agents/work/<other-task>/` — other tasks' work directories stay untouched.
- Other git worktrees and unrelated files under `.agents/`.

## Receipt

Report the removed folder, absence, or reason for skipping in one line.
Confirm `docs/spec/`, `.agents/plans/`, and other worktrees stayed untouched.
