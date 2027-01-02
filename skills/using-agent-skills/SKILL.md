---
name: using-agent-skills
description: Discovers and invokes agent skills. Use when starting a session, or when you need to decide which skill or workflow applies to the piece of work at hand. This is the meta-skill that governs how all other skills are discovered and invoked.
---

If a step requires `preferred-models` and it is missing, report that dependency and pause that step. Do not substitute models.

# Using Agent Skills

Complete routing map of the skills `ks-kit` installs (44 bundled + 3 optional
external). Check what is installed in the current session before invoking a
skill. Report missing prerequisites and never install skills automatically.

## Pipeline Command Rules

These rules govern the factory spine and optional spec entry (`full-prepare`,
`spec-driven-development`, `sol-loop`, `file-pr`, `babysit-pr`, `full-send`,
`full-stop`, `clean-environment`):

1. **Explicit trigger or accepted proposal only.** `full-prepare` starts only
   on explicit user command (`full prepare`, `FullPrepare`, `full-prepare`,
   `фулл препэр`) or after the user accepts the agent's proposal to run the
   full cycle.
2. **Propose the full cycle on Full criteria.** When the user asks for a
   change and you see any Full criterion — shared contract, persistent data,
   permissions, security, concurrency, cross-service behavior, deployment,
   irreversible step, unresolved product choice, uncertainty, or an explicit
   request for both architects or deep review — propose the full cycle,
   name the specific criterion, and explain why. Wait for the user to accept
   or refuse.
3. **Proposal acceptance scope.** Accepting the proposal authorizes **only**
   `full-prepare`. Stop after prepare unless the user also named `full-send`
   or `full-stop`.
4. **Refusal or no pipeline command.** Run only the requested task. Outside
   rule 3, rule 5 and the DROP exception below, run only explicitly named
   pipeline skills and their internal steps.
   If skipping the cycle would force you to invent a behavior rule, stop and
   ask. An explicit `catch-up` request independently authorizes its DROP
   cleanup under `clean-environment`.
5. **Explicit finish.** Run `full-prepare` first when paired with `full-send`
   or `full-stop`. Lone `full-prepare` stops without committing. A later
   explicit `full-send` or `full-stop` after lone prepare resumes at the task
   branch. Both paired and later finish commands authorize the remaining
   steps without separate requests, subject to each workflow's gates.

   Verify task branch → commit agreed specs (Full only) → code → `sol-loop` →
   `file-pr` → `babysit-pr` → named finish → `clean-environment`.

   Both finishes deliver one PR per task. Default to sequential commits.
   When parallel work pays off, Full prepare plans ownership before
   closure. Only the finish workflow can launch authorized top-level T3
   implementation threads. The master integrates locally and owns the
   single review and PR workflow. Workers stop at local handoff.
6. **Spec requirement.** A living spec in `docs/spec/<capability>.md` is
   written at Full `full-prepare` closure and when the user explicitly invokes
   `spec-driven-development`. A simple change that does not hit Full criteria
   proceeds without a spec, even if visible text changes. Lone
   `spec-driven-development` stops after the spec for explicit user yes.
   Spec yes confirms the spec only and does not authorize `full-prepare`.
   After that yes, offer `full-prepare` and wait for an explicit prepare
   command or an accepted full-cycle proposal (never standalone
   `planning-and-task-breakdown`).
7. **Helpers are not the main flow.** Helper skills for the requested work
   (`test-driven-development`, `diagnosing-bugs`, stack skills, etc.) may be
   used as needed without triggering the factory spine.
8. **Model roster and architects.** Follow
   [preferred-models](../preferred-models/SKILL.md) for role selection and
   unavailable models. Architects stay latest Astra (`reasoningEffort: "xhigh"`)
   and Neon (`thought_level: "xhigh"`), not `max`.

## Factory Spine (Main Pipeline)

An optional entry is a lone `spec-driven-development` run. Start it only on
explicit user invocation, stop for the user's yes on the spec, then offer
`full-prepare`. Spec yes alone does not start prepare. Full prepare handles
its own spec step internally.

Run spine stages in order only when authorized by the Pipeline Command Rules:

```
interview-me (when underspecified or NEED_USER)
  │
  ▼
full-prepare
  ├── Lite: .agents/work/<task>/plan.md + todo.md (no spec, no breakdown, no architects)
  └── Full: candidate spec in the prepare brief
            → planning-and-task-breakdown (internal step only: .agents/work/<task>/draft-breakdown.md)
            → Astra xhigh + Neon xhigh decide
            → each agreed docs/spec/<capability>.md + official .agents/work/<task>/plan.md + todo.md
  │
  ▼  (lone full-prepare stops here, spec uncommitted;
      paired or later full-send/full-stop verifies the task branch,
      then commits all agreed specs (Full only) and continues)
Code implementation (sequential or verified local foundation → workers → integration)
  │
  ▼
sol-loop (combined change vs specs, plan and other open PRs, no cleanup on fail)
  │
  ▼
file-pr → babysit-pr (fixes CI and confirmed review findings)
  │
  ├── full-send (merge after gate + consent on One-way/Unknown) ─┐
  └── full-stop (stop at PR ready for user merge; never merge)  ─┤
                                                                 ▼
                                                         clean-environment
                                                         (deletes only .agents/work/<task>/;
                                                          also called on catch-up DROP)
```

| Skill | Role in Spine |
| --- | --- |
| `using-agent-skills` | Meta-router and pipeline command rules (this skill) |
| `interview-me` | Clarify underspecified intent or resolve `NEED_USER` / `PRODUCT` forks one question at a time |
| `spec-driven-development` | Draft the candidate in Full prepare or write the living spec in `docs/spec/<capability>.md` on a lone invocation |
| [full-prepare](../full-prepare/SKILL.md) | Choose Lite or Full. Full runs candidate spec → draft breakdown → Astra/Neon `xhigh` agreement → living spec and official `.agents/work/<task>/` plan/TODO |
| `planning-and-task-breakdown` | **Internal Full `full-prepare` step only** (not a side route): writes temporary `.agents/work/<task>/draft-breakdown.md` for architects |
| `sol-loop` | Independent review loop checking code vs spec, code vs plan, and spec vs plan (reviews only; no cleanup on failure) |
| `file-pr` | Open concise PR with `Merge Danger` classification and walkthrough when triggered |
| `babysit-pr` | Watch PR (`watch_pull_request` / `pr-wait`), fix CI failures and real review findings |
| [full-send](../full-send/SKILL.md) | Execute through merge with mandatory One-way/Unknown consent and end cleanup |
| [full-stop](../full-stop/SKILL.md) | Same workflow as `full-send`, stopping at PR ready for user merge, then end cleanup |
| `clean-environment` | Delete only the recorded `.agents/work/<task>/` after `full-send` merge or `full-stop` readiness with review approved, CI green and babysit idle, or independently on confirmed `catch-up` DROP |
| `catch-up` | Reconcile a stale thread/PR against live repo and GitHub (`CONTINUE` or `DROP` + `clean-environment`) |

## Helpers by Phase

Use helpers as needed for the requested task. Skills marked *(user-invoked)*
carry `disable-model-invocation: true` and run only when the user names them.

### Models & Scope Discipline

| Skill | When to Use |
| --- | --- |
| [preferred-models](../preferred-models/SKILL.md) | Model families, effort levels, and no-substitution rules across Codex, Cursor, and Antigravity |
| `ponytail` | Lazy senior dev mode: smallest change that solves the task (`lite`, `full`, `ultra`, `off`) |
| `ponytail-review` | Diff + connected-code review rubric (used inside `sol-loop` or standalone reviews) |
| `ponytail-audit` | One-shot ranked whole-repo bloat and quality audit (read-only) |
| `ponytail-debt` | List `shortcut:` / `ponytail:` comments as a debt ledger |
| `ponytail-gain` | Show Ponytail benchmark savings |
| `ponytail-help` | Quick reference for Ponytail levels, skills, and commands |

### Architecture & Design

| Skill | When to Use |
| --- | --- |
| `architecture-patterns` | Problem cards + `references/graph.json` → pattern pages and primary sources for invariants (also embedded by Full `full-prepare`) |
| `backend-arch-brief` | *(user-invoked)* Gather backend facts without picking architecture; output a brief for a frontier model |
| `codebase-design` | Deep-module vocabulary for module interfaces, seams, and testability |
| `domain-modeling` | Sharpen domain terminology, `GLOSSARY.md`, and ADRs |
| `improve-codebase-architecture` | *(user-invoked)* Scan codebase for deepening opportunities with an HTML report |
| `prototype` | Build a throwaway prototype to answer a design or UI question |

### Implementation & Verification

| Skill | When to Use |
| --- | --- |
| `incremental-implementation` | Deliver multi-file work in thin, verifiable vertical slices |
| `test-driven-development` | Red-green-refactor loop for logic, bug fixes, and regression tests |
| `diagnosing-bugs` | Reproduce, localize, fix, and guard hard bugs and performance regressions |
| `vitest` | Vitest unit tests, mocking, coverage, filtering, and fixtures |

### Review, Security & GitHub

| Skill | When to Use |
| --- | --- |
| `code-review-and-quality` | Multi-axis review checklist (correctness, readability, architecture, security, performance) |
| `security-and-hardening` | OWASP hardening, input validation, auth/sessions, dependency and PII/GDPR audits |
| `leaving-pr-comments` | Format and rules for posting GitHub comments on the user's behalf |

### Stack Helpers

| Skill | When to Use |
| --- | --- |
| `frontend-design` | Polished, distinctive web UIs, landing pages, dashboards, and components |
| `prisma-cli` | Prisma ORM 7 CLI (`init`, `generate`, `migrate`, `db`, `dev`, `studio`, `mcp`) |
| `prisma-client-api` | Prisma Client queries, filters, relations, and `$transaction` |
| `supabase-postgres-best-practices` | Postgres/Supabase schema, migrations, indexing, RLS, query and lock tuning |
| `tanstack-form` | Headless type-safe form state management |
| `tanstack-query` | TanStack Query v5 queries, mutations, invalidation, and SSR hydration |
| `tanstack-router` | TanStack Router file-based routes, loaders, search params, and navigation |
| `telegram-bot-builder` | Telegram Bot API architecture, UX, and scaling |

### Session, Learning & Meta

| Skill | When to Use |
| --- | --- |
| `writing-for-agents` | Write and prune skills, `AGENTS.md`, and `CLAUDE.md` |
| `retro` | *(user-invoked)* Run a retrospective on a coding session |
| `teach` | *(user-invoked)* Teach a skill or concept interactively inside the workspace |
| `ww` | *(user-invoked)* Re-explain the last answer in plain language with missing context |

### Optional External Helpers (installed only with user consent)

| Skill | When to Use |
| --- | --- |
| `obsidian-cli` | Read, write, search, and automate an Obsidian vault via CLI |
| `openrouter-models` | Query OpenRouter model catalog, pricing, capabilities, and provider throughput |
| `openrouter-typescript-sdk` | Integrate OpenRouter in TypeScript via `@openrouter/sdk` |

## Core Operating Behaviors

These apply across every task and skill:

1. **Surface assumptions.** Before non-trivial work, list key assumptions on
   requirements, architecture, and scope so the user can correct them early.
2. **Stop on confusion or unstated behavior.** When requirements conflict or
   continuing requires inventing a behavior rule, stop, name the conflict, and
   ask.
3. **Push back with concrete tradeoffs.** Call out real defects directly with
   impact and an alternative; accept informed user overrides.
4. **Enforce simplicity and scope.** Build the smallest change that solves the
   task; do not refactor adjacent code, remove comments you do not understand,
   or add unrequested features.
5. **Verify via proof rules.** Reuse verified evidence across skills per the
   [proof rules](../full-send/SKILL.md#proof) without invoking a shipping
   workflow. Let applicable CI cover routine checks and prove uncovered
   outcomes directly.
