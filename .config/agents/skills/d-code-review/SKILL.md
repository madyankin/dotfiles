---
name: d-code-review
description: Review local code changes or a pull request, prove findings, and walk PR feedback through drafting, pending comments, and submission under the user's control. Use for code review, PR review, review comments, SOLID/SRP checks, redundant tests, or requests such as "сделай ревью" and "давай по одному".
---

# D Code Review

For local changes, produce an evidence-backed review without posting anything.
For a PR, the user reviews; you do the legwork. They decide every comment. Your
job is to find real problems, prove them, and turn the ones they accept into
comments that read as theirs.

Five phases. Say which one you are in when it changes.

| Phase | Ends when |
|---|---|
| 1. Review | Findings list in four parts, each finding with proof and proposed change |
| 2. Walkthrough | Every finding is posted, skipped or merged |
| 3. Post | Each accepted comment sits in the user's pending review |
| 4. Submit | The user names the event; the review is sent |
| 5. Follow-ups | Fixes applied or reviewed, and extra passes the user asks for |

## 1. Review

Gather before judging:

- Determine the scope. With no PR input, review the base-to-HEAD diff plus
  uncommitted changes and read code from the working tree. With a PR, use its
  diff and a clean checkout of its head.
- The diff, every existing review and comment. Comments in the user's own pending review
  count as posted: `bash "$s" list <pr>` (see Posting). Never propose them again, list them
  as open, or ask the user to submit them.
- The repo's rules: `AGENTS.md`, `CONTRIBUTING.md`, any review lens under `.agents/skills/`.
- The PR head in a clean worktree. Run its lint and the changed specs there, and again merged
  with the current base branch when the PR is behind.
- Other open PRs that touch the same files or interface: `gh pr list --search "<path>" --state open`.
- A closed or earlier attempt at the same feature, when the user points at one. Name what to
  borrow and what not to, with the reason.
- Run the relevant lint, type checks, and changed tests documented by the repo.
  Report failures instead of silently skipping them.
- Run `d-docs` in review mode conceptually: compare changed public behavior,
  interfaces, comments, API specifications, stories, and repository docs. Merge
  documentation drift into the same findings list.

Rules for a finding:

- **Prove it.** A run (a throwaway spec at the PR head, deleted afterwards) or the exact code
  lines. Say "not proved" when you have neither.
- **Rate it by what breaks.** Name the input that makes it fail. No such input means a Nit
  about structure, however wrong the code looks.
- **"Differs from X" needs X.** Read X (another app, the old path, a sibling tool) on its
  default branch. Say whether X enforces the rule or only hints. Matching a hint is a
  Suggestion at most.
- **A contract, not a choice.** When two open PRs return different shapes from one method,
  flag the contract once, addressed to whichever merges second.

What to look for beyond bugs:

| Smell | Ask for |
|---|---|
| Code outside a class flips its state or reads its error text to learn what it knows | A method on that class; match error types or options, never message text |
| A check run a second time to get data the first run already had | Keep the data from the first run |
| The same hash shape built in several places, stored or compared | A typed value object. Kinds one class creates nest inside that class; only the shared base is global. No name that shadows a core constant |
| One class doing several jobs; the same pair of arguments passed down a chain of methods | An object that holds that pair, one job per class |
| An empty value standing in for "not loaded" (`items: []`) | Leave the key out |
| A base method whose keyword names are swapped for `**` to quiet a linter | Keep the names: they are the contract. Disable the cop inline |
| Two saves of the same record to compute two things | One transaction or savepoint, both computed inside |
| A fact about class X (its constants, its scopes) defined in another class, however small | Move it to X. SRP is about reasons to change, not size |
| A service compares input with another class's constants, or builds that class's record | A predicate and a method on that class; branch tests move to its spec |
| An option, branch, config or file no requirement or caller needs | Delete it; the ticket sets the scope |
| A class, interface, base class or hook with one caller, or added only for a principle | Inline it into the caller or the data's owner |
| Several classes share a name prefix (`InvoiceExport`, `InvoiceStatus`) | One namespace, before merge while it is only a rename |

Specs:

- Name the branch each new example covers. Two examples on one branch is a duplicate. One
  example that shows an error reaches the caller is not a duplicate of the class's own spec.
- A stub that raises an error the real code never raises tests nothing.
- Examples that differ only in input and expected value are one table.
- A side-effect check (`count` unchanged) once per code path, not on every example.

Run four passes, every time, and report under these four headings:

| Pass | Look for |
|---|---|
| Does what it must | Each ticket bullet and each claim in the PR text has code that does it. Bugs, with the failing input. A second path to an action that differs from the first |
| DRY | The same expression, method, schema or constant twice in the diff, or a copy of one the base code has. Name every copy |
| Minimal and necessary | A method nobody calls, a branch no input reaches, a key or return value nobody reads, a value computed and then dropped. Check each with `grep` |
| Tests to trim | A table: redundant example, what already covers it. An example that stops before the step with the bug is a finding too |

Output: one numbered list across the four headings, most severe first inside each; a pass
with no finding says "None". For each finding: a GitHub permalink at the head sha (the user's
checkout can be on another branch), the failing input or "structure", the proof, and the
proposed change as a `diff` block or "No change in this PR:" with the reason. Refer to items
by number and name, never by private codes (`R1`, `B2`) or bare PR numbers.

## 2. Walkthrough

One finding per turn, as `n/N`. Recount when findings merge or drop.

Each turn has the same layout, so the user sees where a step starts:

````markdown
---

## n/N — <finding in a few words>

### What's wrong
2–3 short lines: the claim, the failing input or "structure", the proof.

### Current
[path:a-b](path:a) @ <short sha>
```ruby
<code quoted from the PR head>
```

### Proposed
```ruby
<new code>
```

### Comment (lines a–b)
> <draft, quoted>

---

Post, skip, or change?
````

Write the headings in the user's language; the draft stays in the PR's language. Any list or
note for the whole review goes above the first rule, never inside a step.

Then stop and wait: post, skip, or change. Every draft comment, in a walkthrough or not, comes
after the current and proposed code. Explanations without a draft can be prose.

When the user asks "why do you think so", split what the code shows from what you inferred.
If you overstated, say so in one sentence and lower the severity.

When the user asks what a line does, trace it: where it is defined, every caller it reaches
(including ones outside the PR's purpose), and the edge cases. Then answer.

## 3. Drafting comments

Voice: read 10–20 of the user's recent review comments first.

```bash
gh api 'repos/<o>/<r>/pulls/comments?sort=created&direction=desc&per_page=100' \
  --jq '.[] | select(.user.login == "<login>") | .body'
```

Skip agent-signed ones. Then write:

- One to three plain sentences. "Let's …", "Can we …", "Nit: …". End with "like so:" and a
  code block.
- No headings, bullets or bold. No jargon ("collaborator", "invariant") and no internal
  mechanics: "No need to check the count here, we return before anything is created".
- Lead with what the code under review shows. No precedent links or fallback plans the user
  did not ask for. No deploy-order notes for changes that ship together.
- Never link the lines the comment sits on.
- Every claim about other code carries a permalink on the claim phrase, pointing at the exact
  lines that prove it: `https://github.com/<o>/<r>/blob/<sha>/<path>#L<a>-L<b>`. Not the file,
  not the component. Check the numbers at that sha before linking:
  `git show <sha>:<path> | sed -n '<a>,<b>p'`.
- Anchor on changed lines. A line outside the diff cannot take a comment; pick the closest
  changed line and link the real one.

## 4. Posting

"Post" means add to the user's **pending** review on GitHub, where they see it at once.
Never a standalone comment: REST `POST .../pulls/<n>/comments` publishes immediately. Never a
local queue the user cannot see.

```bash
s=~/.config/agents/skills/d-code-review/scripts/pending-review
bash "$s" add <pr> <path> <line|start-end> <body.md> [owner/repo]   # creates the pending review if missing
bash "$s" list <pr> [owner/repo]                                     # comment ids, path:line, first line
bash "$s" edit <comment id> <body.md>                                # REST cannot edit a pending comment
```

Before the first `add`, read the head again (`gh pr view <pr> --json headRefOid`). When it
moved, read the new commits, drop the findings they fix, anchor the rest again, and say which.

The script refuses lines outside the diff, retries GitHub's transient "Something went wrong",
and never submits. Add `--dry-run` to `add` to check an anchor without posting.

When a later decision changes the design, edit every earlier comment it touches so the review
reads as one design. List them first and show the changed code.

If comments already went out standalone by mistake: check for replies and reactions, ask, and
only then delete and re-add them to the pending review.

## 5. Submitting

Only when the user says so, with the event they name (`COMMENT`, `REQUEST_CHANGES`,
`APPROVE`). Before sending, check the PR is still open and the head sha is the one you
reviewed.

The body is one line per inline comment, most important first, plus one line for anything
that has no inline home (a cross-PR contract). No overview prose.

```bash
gh api repos/<o>/<r>/pulls/<pr>/reviews/<review id>/events -X POST \
  -f event=REQUEST_CHANGES -F body=@body.md
```

## Fixing what you reviewed

Only when the user asks you to apply the findings. Keep this order:

1. Comments first: every finding goes into the pending review; the user submits it.
2. One commit per finding, when the user asks to commit.
3. Push. A reply that names a commit GitHub does not have is a dead link:
   `git branch -r --contains <sha>` must list the PR branch.
4. Reply on each thread with its commit. A finding left as it is gets a reply with the reason.

When fixes land, from you or from the author: check per thread that the new commit does what
the comment asked and that the thread has a reply. Then run the four passes on the new commits
alone. Fixes add duplicates and leave comments stale too.

## Checking behaviour in a UI

When a finding is about what an app shows, check it in the browser:

- Screenshot each warning or error the moment it appears and send it.
- If the data looks like production, only read. Do not edit forms or save.
- Sign-in pages are the user's to complete.

## Never

- Post, edit or submit without the user's go for that step.
- Delete the user's published comments without checking replies and asking.
- Present an inference as proved, or a structural nit as a bug.
- Quote a line number you did not check at the linked sha.

## Changelog
- 2026-12-04 — four fixed passes (does what it must, DRY, minimal and necessary, tests to trim); every finding has a head-sha permalink and the proposed change; head check before posting; § Fixing what you reviewed with its order (comments, commits, push, replies) and a re-review of the fixes. From five reviews where the user asked for each of these after the first report.
