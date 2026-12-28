---
name: planning-and-task-breakdown
description: >-
  Internal Full `full-prepare` step that turns a candidate spec and dossier
  into a temporary draft breakdown in `.agents/work/<task>/draft-breakdown.md`
  for Astra and Neon. Not a standalone workflow.
---

# Planning and Task Breakdown (Internal Full Prepare Step)

Turn the supplied candidate spec and `full-prepare` dossier
into a structured draft breakdown for Astra (`xhigh`) and Neon (`xhigh`) to
review and decide.

## Invocation boundary

- Invoked **only** as an internal step of Full `full-prepare`, immediately
  after drafting the capability spec and before architect proposals.
- **Not a side route:** do not run standalone, do not run in Lite
  `full-prepare`, and do not run directly after lone `spec-driven-development`
  (planning requires separate authorization for `full-prepare`).
- **Read-only on product code:** never edit product code or commit files.

## Output file (draft only)

Write **only** the temporary draft breakdown inside the current worktree:

`.agents/work/<task>/draft-breakdown.md`

- `<task>` is the lowercase hyphenated ASCII task slug from `full-prepare`.
- Never write `tasks/plan.md`, `tasks/todo.md`, or `.agents/plans/`.
- Never write official `plan.md` or `todo.md` here — official
  `.agents/work/<task>/plan.md` and `.agents/work/<task>/todo.md` are written
  by `full-prepare` **only after** Astra and Neon agree.
- Never commit anything under `.agents/work/`.
- Before writing, check whether `.agents/work/<task>/` already holds an
  unfinished plan/TODO for different work; if so, stop and ask instead of
  overwriting.

## Process

1. **Read inputs:** use the candidate spec supplied by Full `full-prepare`
   as the authoritative requirements. Read `docs/spec/<capability>.md` only
   as prior living context when that file already exists. For a capability
   map, include every supplied candidate and label its scenarios by capability.
   Also read the dossier (`FACTS`, `CONSTRAINTS`, `TESTS`, `UNKNOWN`).
2. **Map dependencies:** order foundations first (schema/contracts → core
   logic/API → callers/UI) and note which slices are sequential vs safe to
   parallelize.
3. **Slice vertically:** group work into small vertical slices (S/M: 1–5 files
   each) that each leave the repo working and testable. Split any slice that
   touches >5 files, spans independent subsystems, or joins two tasks with
   "and". Put the riskiest slice early.
4. **Trace spec coverage:** map every `SHALL` requirement and `WHEN`/`THEN`
   scenario (`ADDED`, `MODIFIED`, `REMOVED`) from the supplied candidate spec
   to concrete slices, target symbols/files, dependencies, and verification
   checks. Keep missing facts or unresolved product forks under `OPEN`.
5. **Save draft:** write `.agents/work/<task>/draft-breakdown.md` for both
   architects.

## Draft template

```markdown
# Draft Breakdown: <task>

Spec: <candidate from the prepare brief or .agents/work/<task>/candidate-spec.md>
Status: DRAFT — awaiting Astra xhigh + Neon xhigh agreement

## Dependency Order
1. <foundation slice> -> 2. <dependent slice> ...

## Vertical Slices
### Slice 1: <observable outcome> [S|M]
- Spec coverage: <Requirement / Scenario>
- Files / symbols: `<path>` — `<symbol>`
- Dependencies: None | Slice N
- Verify: <command or observable check>

## Risks and Edge Cases
- <failure case: input/state -> risk -> proposed guard>

## Parallelization
- Sequential: <shared state / migrations / contracts>
- Parallelizable: <independent slices / tests>

## OPEN
- <missing facts or PRODUCT forks, or "none">
```

## See Also

Standing quality bar for finished increments:
[definition-of-done.md](references/shared/definition-of-done.md).
