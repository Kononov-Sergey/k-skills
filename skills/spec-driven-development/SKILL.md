---
name: spec-driven-development
description: >-
  Draft a candidate capability spec inside Full `full-prepare` or write a
  living capability spec in `docs/spec/` when the user explicitly invokes
  `spec-driven-development` alone.
---

# Spec-Driven Development

Agree on capability behavior before code.
Living specs remain in `docs/spec/` after the task. Keep temporary plan and
TODO files in `.agents/work/<task>/` until `clean-environment` verifies the
terminal state and ownership of the recorded folder.

## When to use

- Inside Full `full-prepare` (draft the candidate before breakdown and
  write the living spec only at closure after architect agreement).
- When the user explicitly invokes `spec-driven-development`.

**Skip** for simple reversible changes that do not hit `full-prepare` Full
criteria (even if visible text changes), unless the user explicitly invoked
this skill.

## Path and scope

- Living path: `docs/spec/<capability>.md` (always `docs/spec/`, never `docs/specs/`).
- One file per capability. `<capability>` is lowercase hyphenated ASCII
  (e.g. `webhook-ingestion`, `billing-invoices`).
- **Brownfield:** on the first behavior change in an existing repo, write
  only the touched capability files. Generating a full spec from existing code
  is out of scope.
- **Multi-capability request:** if one request clearly spans multiple
  independently testable capabilities, confirm a short capability map
  (kebab-case ids, responsibilities, one-way dependencies) before drafting
  separate specs. Apply the process and gates to every mapped capability.
  Keep the complete list of paths together through handoff. Otherwise draft
  just the touched capability.

## Format

Use OpenSpec-style normative tokens (`SHALL`, `WHEN`/`THEN`,
`ADDED`/`MODIFIED`/`REMOVED`). Keep the spec focused strictly on behavior,
contracts, and boundaries.

Do **not** include `Commands`, `Code Style`, `Tech Stack`, or
`Project Structure` sections — those live in the repository and environment.

```markdown
# Spec: <capability>

## Purpose
<1-2 sentences: capability responsibility and boundary.>

## Out of scope
- <explicit non-goals>

## Requirements
<!-- Living baseline for this capability; omit on a brand-new capability until merged or keep synced. -->

### Requirement: <short name>
The system SHALL <normative behavior>.

#### Scenario: <concrete case>
- WHEN <input or prior state>
- THEN <observable outcome>

## ADDED
### Requirement: <new requirement>
The system SHALL <normative behavior>.

#### Scenario: <concrete case>
- WHEN <input or prior state>
- THEN <observable outcome>

## MODIFIED
### Requirement: <changed requirement>
The system SHALL <updated behavior>.

#### Scenario: <concrete case>
- WHEN <input or prior state>
- THEN <observable outcome>

## REMOVED
### Requirement: <retired requirement>
Removed because <reason / migration impact>.
```

- Omit empty `ADDED`, `MODIFIED`, or `REMOVED` sections.
- When updating an existing `docs/spec/<capability>.md` for a new task, fold
  already-shipped deltas into `## Requirements` first so the file stays a
  clean living spec, then record the current task's delta under `ADDED` /
  `MODIFIED` / `REMOVED`.
- Every requirement needs at least one concrete `WHEN` / `THEN` scenario
  (use `- AND ...` when multiple preconditions or outcomes apply).
- Reframe vague goals ("make it faster") into measurable `SHALL` + `WHEN`/`THEN`
  outcomes.

## Process

1. Inspect the touched capability code and any existing `docs/spec/<capability>.md`.
2. Surface assumptions explicitly before writing. If a required product choice
   is missing, stop and run `interview-me` (`NEED_USER`) rather than inventing
   a behavior rule.
3. **Lone invoke:** write or update `docs/spec/<capability>.md`.
   **Inside Full `full-prepare`:** keep the candidate spec in the prepare
   brief / `.agents/work/<task>/candidate-spec.md`. Write
   `docs/spec/<capability>.md` only at prepare closure after Astra and Neon
   agree.

## Gates and commit rules

- **Lone `spec-driven-development` (outside `full-prepare`):**
  1. Save `docs/spec/<capability>.md`. Do **not** commit.
  2. Summarize `ADDED` / `MODIFIED` / `REMOVED` and list any `OPEN` questions.
  3. Ask the user for an explicit **yes** on the spec and **STOP YOUR TURN
     IMMEDIATELY**. Do not start planning, invoke `full-prepare`, invoke
     `planning-and-task-breakdown`, or write code in this turn.
  4. Spec **yes** confirms the spec only. It does not authorize
     `full-prepare`. After that yes, offer `full-prepare` and wait for an
     explicit prepare command or an accepted full-cycle proposal. Planning
     never uses standalone `planning-and-task-breakdown`.
- **Inside `full-prepare` (Full):**
  - Keep the candidate spec off `docs/spec/` until closure.
  - At closure, write every agreed `docs/spec/<capability>.md` and hand
    over all paths without committing. Lone `full-prepare` stops here.
  - A paired or later explicit `full-send` or `full-stop` verifies the task
    branch before committing all and only the agreed spec changes.
    With parallel execution the master remains the sole writer of every
    spec. Workers read the agreed scenarios and report gaps. Verify the
    final implementation against them and deliver code and living specs
    together in the same PR.
  - Temporary plan/TODO files in `.agents/work/<task>/` never go to git.

## Changing an agreed spec

- To change an agreed spec, scope, or plan decision after agreement, get
  approval from latest Astra (`reasoningEffort: "xhigh"`) and Neon
  (`thought_level: "xhigh"`).
- If they do not approve, escalate `NEED_USER` via `interview-me`.
- Local implementation details that do not change agreed behavior or plan
  decisions may proceed without re-approval.
