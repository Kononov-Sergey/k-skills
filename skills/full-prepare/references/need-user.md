# Full Prepare — NEED_USER / Deadlock (via `interview-me`)

Use this reference when §2–§4 surfaces a required `PRODUCT` fork, an
evidenced `BLOCKER` Lead did not close, a required role failure, an unapproved
change to an agreed spec/scope/plan decision, or any decision the user must
own. Leave the living spec and official plan/TODO untouched and do not commit
until the decision is confirmed and the resulting spec and plan pass closure.

## Steps

1. `task_cancel` every open prepare `taskId`. Confirm they stopped. Do not
   poll.
2. Check if this is an infra/seat failure or a non-interactive run:
   - Any required role failure, missing required model family, or
     non-interactive context (CI, scheduled run, `/loop`, unattended): report
     the unresolved technical blocker / unavailable seat and stop. Do **not**
     start `interview-me`.
3. For any user-owned fork or unresolved architect disagreement:
   - Do **not** launch a deadlock clerk.
   - Read and follow [interview-me](../../interview-me/SKILL.md) directly as
     the parent, in the language of the task.
   - Do **not** dump a multi-option A/B/C matrix or batch multiple questions.
     Walk the user to the decision one question at a time.
4. **First turn (start the interview):**
   - Start with `VERDICT: NEED_USER`.
   - Give a tight cold-start context (3–5 lines, plain words, no seat jargon):
     what we're building, what is already agreed, and the exact fork that
     blocked progress.
   - Immediately run `interview-me` Step 1 + Step 2:
     - `HYPOTHESIS:` one-sentence read of what the user actually wants on this
       fork.
     - `CONFIDENCE:` honest % + one-line reason if below ~70%.
     - `Q:` one focused question to resolve the core tension.
     - `GUESS:` your best guess (grounded in the dossier / Lead's stance
       unless Lead is blocked) and why.
   - End with `Models: ...` and `No official files written. No code changes.`
   - Stop the turn. Do not call `delegate_task` in this turn.
5. **Continue `interview-me` across turns** (Steps 2–5):
   - One question at a time with `GUESS` attached, watching for "want vs.
     should want".
   - When confidence hits ~95% (you can predict the user's reaction to the
     next three questions), restate the resolved decision (including
     `Out of scope`) and get an explicit **yes**.
6. **After explicit confirmation:**
   - Resume Full prepare at the blocked phase. Fold the confirmed decision
     into the candidate spec, draft breakdown, and any open `PRODUCT` /
     `BLOCKER` cases.
   - If Astra and Neon have not yet agreed on the resulting spec and plan,
     continue from the architect round in `SKILL.md` §3. Do **not** skip that
     agreement because the user answered the fork.
   - Only after Astra (`xhigh`) and Neon (`xhigh`) agree on the resulting
     spec and plan, run the §5 pre-write check. If it passes, write every
     agreed `docs/spec/<capability>.md`, `.agents/work/<task>/plan.md`, and
     `.agents/work/<task>/todo.md`. Apply the §5 commit rule and post the
     short chat report from `SKILL.md` §6.

## First-turn chat shape

    VERDICT: NEED_USER
    Full prepare needs your call — switching to interview-me.

    Context:
    - Building: <one sentence>
    - Agreed: <short summary of what is already settled>
    - Stuck on: <the fork in plain words — behavior and risk, not seat names>

    HYPOTHESIS: <one-sentence read of what you actually want here>
    CONFIDENCE: ~<N>% — <what is still unresolved>

    Q: <one focused question>
    GUESS: <your best guess and why>

    Models: <only models actually used and resolved ids>.
    No official files written. No code changes.

Decision text talks about behavior and risk, not "agree with architect A".
Seat names may appear under `Models` only.
