# Parallel implementation of one task

The master owns the task branch and one PR. Keep the agreed outcome,
specs, approval gates and proof rules of the named finish workflow.
Use sequential commits when coordination would cost more than it saves.

## Master before launch

1. Verify the task branch and commit the agreed specs per step 1. Read
   the agreed slices and the master's `.agents/work/<task>/claims.md`
   after verifying the recorded folder and run ID. Keep the plan and
   ledger local. The master thread alone grants or changes ownership.
   Record each decision before sending it. On resume reconcile the ledger
   with acknowledgements and actual Git state before allowing more writes.
2. Implement, commit and test the shared foundation locally. Review a
   risky shared contract before any dependent starts. If the necessary
   foundation already exists, verify that commit. Record the full local
   SHA and proof. Start a dependent only after its prerequisites are
   integrated and verified on the task branch.
3. Use `t3_thread_launch` once per authorized implementation worker, each
   a top-level T3 thread on its own branch and worktree. Pass
   `workspaceStrategy: {type: "worktree", baseRef: "<local SHA>", startFromOrigin: false}`.
   Keep `delegate_task` for short helpers such as targeted reviews. Never
   substitute a shared checkout. Without permission or support for new
   threads use the sequential path within the agreed plan. Record the
   returned thread and verify its checkout with `t3_thread_read`.

Track in the ledger each slice, thread and worktree, base SHA, claim,
frozen contracts, grant count, status, pending requests, acknowledgements
and integrated commits. Include the master's foundation and integration
paths. A worker's copy is disposable. Send the actual inputs in the brief
because ignored files and uncommitted edits do not travel with a commit.

## Worker brief

Include step 1's implementation context, the path to this protocol and
these fields in each launch. Workers inherit all irreversible-action
limits. Route any such action to the master before proceeding.

```text
masterThreadId, slice, local base SHA, dependencies already satisfied
Result, spec scenarios, decisions, risks, acceptance criteria, targeted checks
Claim (repo-relative directories ending in / or exact files), frozen paths
Other owners and reserved hotspots, approval limits, remaining proof gaps
Read this protocol. Stop and report if HEAD differs from the supplied SHA.
Return local commits to the master. No push, PR, sol-loop, babysit-pr, merge or cleanup.
```

Read outside your claim freely. Before creating, editing, deleting,
moving (both ends) or running a generator, check every output against
your grant, including ignored outputs. Do not write through links outside
it. Frozen shared read contracts override directory grants. Never grant
yourself paths, edit shared specs or refresh shared release files.

## Changing a claim

Stop **only the requester** before the disputed write. Send
`CLAIM_REQUEST` with slice, base, paths, reason, dependencies and possible
impact via `t3_thread_send` to `masterThreadId`. Wait for an explicit
grant. Siblings continue. Use direct messages for grants, ACKs and
handoffs too. A top-level return does not wake the master automatically.
Use the user as relay only if send is unavailable.

The master checks the ledger and impact first. Changing a grant within
the agreed outcome is a local implementation detail. A frozen contract
always takes Level 2 even when no one owns it.

- **Level 0 — free path within scope.** Record the grant and reply briefly.
  No architects or repeat preparation. Allow 3 fast grants per worker.
  On the fourth and later requests inspect growth first. Narrow the work,
  leave extras for follow-up or escalate a material change.
- **Level 1 — overlapping claim.** If the owner needs the file, let them
  finish their own slice. Keep the requester waiting. Verify and integrate
  the owner's commits locally, record a new verified base SHA, then grant
  the path. The requester rebases its work onto that SHA, uses it as
  the new check base, rechecks proof and only then edits the file.
  Keep each slice's work with its requester.
  If a directory owner does **not** need the file, narrow to disjoint
  exact files. Wait for ACK of the narrower claim or confirmed finished
  or paused status. Check in-flight edits before reassignment and send
  the updated claim before the owner resumes.
- **Level 2 — unresolved ownership conflict, shared contract, spec, scope
  or plan change, or uncertain impact.** Pause affected workers. Pause
  everyone only for a broken shared foundation or unknown blast radius.
  Resolve the conflict with the architects under step 1 change control,
  escalating to `NEED_USER` when required. Reconcile in-flight work, amend
  the ledger and affected briefs, verify any new foundation and rebase
  affected slices before resuming.

For every pause or narrowing request use `t3_thread_send` with
`mode: "steer"`. The worker finishes the current turn, acknowledges and
waits, even for a broken contract. Never use `t3_thread_interrupt` or
restart a live worker. Sending the request alone does not confirm a pause.

## Path checks

From the relevant worktree root use the installed
[check-claim.py](../scripts/check-claim.py) with literal paths from the
ledger. Set `FULL_SEND` to the installed skill directory and `base` to
the recorded full SHA. Repeat `--allow` and `--freeze` as needed.

```sh
python3 -B "$FULL_SEND/scripts/check-claim.py" "$base" \
  --allow api/ --allow tests/api.py --freeze api/types.py
```

The checker uses `git diff --name-only`, commit history and
`git status --porcelain` including untracked files and both sides of moves.
Exit 0 means all visible paths match, 1 lists violations and 2 means
verification failed.

Workers commit their slice and check from the assigned base before handoff.
Require a clean worker tree so proof applies to the actual commits.
The master repeats the check on that exact head before integration. Before each
`sol-loop`, `file-pr` and merge or manual handoff, check the combined
tree from its current merge base with the target against the union of
approved paths, including the master's. Freeze only contracts that must
stay unchanged across that entire range. Preserve per-worker evidence
through rebases. The union alone cannot detect a sibling's edits.
Stop on an unexpected path or Git error. Resolve it with the master and
rerun before advancing. Git cannot see ignored outputs or enforce a lock.

## Handoff and integration

Run the targeted checks and send the master the base, ordered local
commit SHAs, checked head, path check result, proof with actual outcomes
and remaining gaps. Include a short review note covering changed behavior,
where to start reading, proof and risks or dependencies. Stop writing.

The master verifies claims, commits and results, gets focused review for
complex slices and integrates the verified commits locally in dependency
order. Record the resulting SHAs. Resolve conflicts under the same ownership
rules. Check the boundaries between slices, reconcile the living specs
under change control and finish reserved hotspots.

The master alone maintains shared release metadata on the assembled tree,
including after rebases. In ks-kit update manual counts and
`release/manifest.json` as needed **first**, then run
`python3 -B release/build.py --refresh-input-pins` (writes only
`installer/pins.mjs` and `release/inventory.json`) and
`python3 -B release/build.py --check`. Review the generated diff.

Return to step 2 for one combined `sol-loop` → `file-pr` → `babysit-pr`
workflow. Keep One-way and Unknown risks visible through the final gate.
