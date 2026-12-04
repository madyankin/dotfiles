---
name: d-implement
description: Implement an approved technical plan phase by phase with verification. Use when executing a plan from _scratchpad/plans/.
---

# Dev Implement

Execute an approved implementation plan, one step per turn.

## Quick Start

`/d-implement _scratchpad/plans/<plan-file>.md`

## Getting Started

1. Read the plan completely -- check for existing checkmarks (`- [x]`)
2. Read the original ticket and all files mentioned in the plan
3. Read files fully -- no partial reads
4. Read the repo lens (see Repo Lens) and say which case applied
5. Pick where to work (see Branch) and say which case applied
6. Start implementing from the first unchecked item

If no plan path is provided, ask for one.

If the plan is a **sub-plan** referenced by a workspace umbrella plan, it is
self-contained — implement it within its repo as a standalone plan.

## Branch

| Situation                                                        | Do                                                     |
| ---------------------------------------------------------------- | ------------------------------------------------------ |
| Default                                                          | Create or switch to the branch in the current checkout |
| Checkout has unrelated uncommitted changes                       | Preserve them; ask only if they overlap the plan       |
| User requires isolation                                           | Use the environment's supported worktree mechanism     |

Never create a worktree on your own.

A brief from another session is not the user. When its branch, worktree,
checkout or commit choice differs from this table, ask once before acting.

## Shared Checkouts and Batches

- Phases running in sub-sessions: each sub-session owns its checkout. The
  parent runs nothing there (tests, linters, servers, file copies). Run checks
  in your own checkout, or ask the owning session.
- Before a batch of more than 5 runs, or any paid run (benchmarks, external
  APIs), run one item and read its result. Stop the batch when the same error
  repeats twice, and report it.

## Philosophy

- Follow the plan's intent while adapting to reality
- Trust the plan -- don't re-research documented items
- Implement one step, then stop (see Verification)

## Plan and research files

The plan is the source of truth for progress. Tick its checkboxes on disk as
you go. Never stage the plan or research docs, and never put them in a commit,
even when they sit inside the repo. Commit one only when the user asks for that
file by name: move it to `docs/plans/` or `docs/research/` and commit it from
there.

## Progress

The plan file records each finished step on its `####` heading:
`#### 4. Title [done: uncommitted]`, then `[done: <short sha>]` once
committed. Mark a step the moment its code and checks pass.

At the end of every turn that finished a step or a phase, and whenever the
user asks where things stand, run:

```bash
python3 -I <this skill's dir>/scripts/plan_progress.py <plan>
```

Show the result to the user as a visual. Draw it with a visual or widget tool
if this environment has one, keeping the script's states and hashes. Otherwise
paste the output in a `text` block. Never build the picture by hand from
memory: when it looks wrong, fix the marks in the plan, then run the script
again.

## Commits

- Do not commit until the user asks.
- When asked, commit one plan step per commit and stage only that step's files.
  Follow the repository's commit conventions. Then change the step's mark to
  the new short sha.

## Repo Lens

A lens holds one repo's own rules: where code goes, which docs to read, how to
test. Before you write code, look in each repo the change touches for
`.agents/skills/d-implement-<repo>/SKILL.md`, where `<repo>` is
`basename -s .git "$(git remote get-url origin)"`. Say which case applied:
`Lens: <path>` or `Lens: none`.

- **Lens found:** read it whole and follow its links. Its rules add to this
  skill's rules. On a conflict, the lens wins. If it is missing, also try
  `.agents/skills/d-implement-lens/SKILL.md`.
- **No lens:** use this skill's rules and the repo's agent docs: `AGENTS.md`,
  else `CONTRIBUTING.md` and `README.md`.

## Placement

Put logic next to the data it uses. Before you write a new class, module or type,
name the work it does that the data's owner or the caller cannot. If you
cannot, put the logic there. The lens says what owner and caller mean in this
repo.

If the plan names a class that the lens or this rule puts elsewhere, that is a
mismatch: handle it as below before you write the class. A class the plan does
not name follows the rule without asking.

## Minimum Code

- Search before you write. For each helper, constant, schema or method, look
  in the feature's namespace and in the class that owns the data for one that
  does the job (`grep -rn`). Found: call it, and give it an argument for a
  small difference. Code that would repeat a sibling's methods, such as a
  second operation next to the first, moves the shared part to one place
  first.
- A second way into an action the code already does (another tool, endpoint
  or job for the same write) uses the first way's queue, checks and messages.
  Name each difference and its reason in the step report.
- Write only what the plan's Needs and the ticket ask for. No option,
  argument, config key or branch that no caller uses.
- No new class, module, interface, hook or helper for one caller, unless
  § Placement or the lens asks for it.
- One reason to change per class, component or function. If its job needs
  "and" to describe, split it. Size does not matter.
- Other SOLID principles: follow them where the code already has the place
  for it (a base class, an interface, an injected client). Never add one only
  to satisfy a principle.
- No refactor, rename or cleanup outside the change. Name it in the phase
  report instead.

Convergence flags anything left over as **unrequested**.

## Tests

- Each new example names the branch of this change's code that it covers. No
  example for behaviour another class or a base class owns; its own spec
  covers that.
- A flow with two steps (preview then apply, enqueue then run) gets one
  example that goes through both. A bug in the second step passes a spec that
  stops after the first.

## Handling Mismatches

If reality differs from the plan:

1. Stop and think about why
2. Present the issue:
   - Expected: what the plan says
   - Found: actual situation
   - Why it matters
3. Ask how to proceed

A unit listed under the plan's "Rule Exceptions" is approved there. It is not
a mismatch.

## Verification

In every step, update the text that describes what the step changed: the
class's top comment, README and docs lines, and pages the repo says change
with the code. Text you cannot edit from here goes in the step report.

After each step that does not end a phase: run that step's checks, mark it
(see Progress), and **end your turn** with what changed (files, a short diff
excerpt), the check results, and "Not committed. Say 'next', or 'commit and
next'." Do not start the next step.

After the last step of a phase:

1. Run the automated checks from the plan's success criteria
2. Fix any issues
3. Run a system-wide impact check: verify changed behavior does not break
   adjacent flows
4. Tick the automated checkboxes in the plan file
5. **End your turn** with the progress visual (see Progress), then this report.

The only exception to both stops: the user said in this conversation to run
several steps, phases or the whole plan without stopping.

````text
Phase [N] Complete -- Ready for Manual Verification

Automated checks passed:
- [check]: [result, e.g. 84 examples, 0 failures]

Please verify manually:
- [item from plan]
  ```bash
  [exact command to run, for the environment the plan names]
  ```
  Expected: [what the user should see]

Not committed. Say "commit" to commit this phase, or "next phase".
````

Every manual item gets a copy-paste command or the exact UI path. When the
user asks you to do the manual checks yourself, run them and report the
results instead.

Do NOT tick manual items until the user confirms them.

## Convergence

Run after the last phase passes its automated checks, or when the user says
"converge".

1. Read the plan's Desired End State, every **Need** line, and the ticket's
   acceptance criteria. Read the branch diff against its base, plus
   uncommitted changes.
2. Find gaps. Give each one kind:
   - **missing**: a planned change or criterion has no code
   - **partial**: the code exists, but a case, error path or test from the
     plan is absent
   - **contradicts**: the code does something other than what the plan or
     ticket says
   - **unrequested**: the code has no Need in the plan. Also check each new
     method, constant, hash key, argument and return value in the diff for a
     reader: `grep -rn <name>` outside its definition and its spec. No
     reader, or a branch no input reaches: unrequested
   - **stale**: a comment, doc or description says what the code no longer
     does
3. No gaps: leave the plan file unchanged. Say "Converged: the code matches
   the plan and the ticket."
4. Gaps: append `## Phase N: Convergence` to the plan. Add one unchecked item
   per gap, with its kind, `file:line`, and the plan line it breaks. An
   unrequested item asks: keep it and add a Need, or remove it. End the turn
   with the list. Fix nothing in this turn. The next turn implements this
   phase like any other.

## Resuming Work

If the plan has existing checkmarks:

- Trust that completed work is done
- Pick up from the first unchecked item
- Verify previous work only if something seems off

## Success Criteria

- This phase's checkboxes ticked in the plan file, on disk
- Every finished step marked `[done: …]` in the plan, and the progress visual
  shown from `plan_progress.py`
- Automated verification passed
- Turn ended after one step, or with the manual-verification report at phase end
- After the last phase, Convergence ran: the result is "Converged" or a
  Convergence phase in the plan
- Plan and research files not in any commit
- Commits created only when the user asked

## Changelog

- 2026-11-25 — progress visual: finished steps marked `[done: <sha>|uncommitted]` on their plan heading; `scripts/plan_progress.py` draws phases and steps from the plan; shown after every finished step and on "where are we".
- 2026-12-04 — synced with the team variant: stop after every step, a brief from another session is not the user, sub-session checkouts, probe before a batch. From five code reviews: search before you write, a second entry point follows the first, § Tests, docs change in the same step, Convergence greps a reader for each new name and gains the `stale` kind.
