---
name: atlas
description: Map a codebase as nested boxes you open in place (the app, then frontend/backend/database, then meaningful groups, then files), with arrows and labelled gateways between them, published as a private interactive page. Use when the user types /atlas, lands in an unfamiliar repo and wants to "see" it, asks for an architecture map or diagram of a codebase, or wants the existing atlas refreshed after changes.
argument-hint: "[repo path] [refresh]"
---

# Atlas

The person wants to *see* a codebase, not read about it. The page is a canvas of boxes. Double-click opens a
box in place, arrows attach to the deepest open box, and arrows leaving an open box merge at a gateway dot on
its border. Hovering shows one line. Your job is the **meaning**. The builder works out the **facts**.

Files in this skill's folder (the base directory shown when this skill loads):
- `build.mjs`: scans the repo (JS/TS, Java/Kotlin/Groovy, Python, C/C++, Go, Rust, and Apex classes/triggers and Lightning Web
  Components for Salesforce DX), places every file in your groups, derives arrows
  from real imports, detects outside services, and writes `atlas.html` + `index.json` beside the model.
- `viewer.html`: the page. **Don't restyle or edit it** for a single repo.
- `examples/shelf.json`: a complete model of a made-up Next.js app (website, admin, server, database,
  outside services). Read it before writing your first model.

## Steps

1. **Find the repo** (argument, or the current directory). If `<repo>/.atlas/model.json` exists, this is a
   refresh: skip to step 4, then fix whatever the build reports (new files unplaced, groups now empty).
2. **Survey, quickly.** List the folders with file counts, read the dependency manifest (package.json,
   build.gradle, pom.xml, pyproject/requirements), find entry points, routes and scheduled jobs, and grep for
   outside hosts (`https?://`), env var names (names only, never values), and DB clients. Read file headers
   where names don't explain themselves. For a large repo, sample: you need the shape, not every line.
3. **Write `<repo>/.atlas/model.json`** (schema below). This is the work. Get it right:
   - **Group by meaning, not by folder.** "Loan rules: who can borrow what" beats "lib/". A group can
     take files from several folders. Folders are only the source of the paths.
   - **Levels:** the system → containers a person would name (Frontend, Admin, Server, Database) → 3–8
     groups each → files. Nest a group only when it has 15+ files *and* clear parts.
   - **Words:** names are 1–3 words. Summaries are 10 words or fewer, say what the box *does*, and carry
     no filler or jargon. Nothing else is written on the page.
   - **People and outside services:** actors (who uses it) and an `outside` group of external services
     with `detect` rules, so arrows to them come from real code.
   - **Links:** add the arrows code can't show: people → the box they use, schedulers → job endpoints,
     webhooks coming back in. Give each a short protocol label (HTTPS, cron, webhook, SQL).
   - **Labels:** path rules that name the protocol on arrows between containers (SQL, renders, actions, calls).
   - **Quiet:** mark a utility hub that everything imports (`shared`, `utils`) `"quiet": true` so it doesn't
     tangle the map.
   - **Tables:** mark the datastore `"tables": true`. The builder reads Drizzle, JPA `@Entity`, SQL
     `CREATE TABLE` and Prisma, puts each table inside it (with columns, PK/FK and foreign-key arrows), and
     links the code that uses each table. If the datastore also owns files, they move into a "Schema code" box.
   - **Notes:** a ≤10-word line for each file that has no opening comment (the build lists them).
     The build takes a file's summary from an `@description` / `@file` / `@fileoverview` tag first, else its opening
     comment, skipping legal banners (copyright, confidential, licence text) and tool directives (`eslint-disable`…).
     If a project-specific header still shows up as summaries, set `"summaryIgnore"` to a regex that matches it.
     Write all of them for repos under ~150 files. For bigger repos, cover the containers people will open first.
4. **Build and check:**
   ```
   node <skill dir>/build.mjs <repo>/.atlas/model.json --summary
   ```
   Repeat until **0 unplaced** and no warnings you can't explain. Read the `connections` list. It should
   tell the story you meant: frontend → server → database, jobs → outside services. If a group connects to
   everything, split it or make it quiet. If it connects to nothing, merge it.
5. **Publish**, unless the model says `"publish": false` or the person asked for a local-only map (`/atlas local`,
   "don't publish", "keep it local"). In that case set `"publish": false` in the model so later runs remember it,
   skip this step, and give the file path to `<repo>/.atlas/atlas.html` instead. To publish, build the shared copy,
   which leaves out the repo's local path:
   ```
   node <skill dir>/build.mjs <repo>/.atlas/model.json --share --out <repo>/.atlas/share/atlas.html
   ```
   Then publish `<repo>/.atlas/share/atlas.html` (as index.html, plus `diffs.json` and `source.json` from the same
   folder if written) as a private artifact titled "<Name> atlas", if an artifact publishing tool is available
   (republish to the same artifact on refresh). Otherwise give the person the path to the local `atlas.html`. A published
   page carries the code for Ask, the diffs and the Claude-row prompts: say so the first time you publish for a repo.
6. **Reply in three lines or fewer:** the link, the top level in one sentence, and anything you couldn't place
   or weren't sure of. No walkthrough. The page is the explanation.

**History:** the build also reads the last 100 commits (first parent) unless `--no-history`; change the range
with `--commits N` or `--since YYYY-MM-DD`. The page gets a timeline: pick a commit or drag across a range to
light up what changed, see arrows that appeared or went away, and open just the changed boxes. Diffs go to
`diffs.json` beside the page (capped by `--diff-cap`, off with `--no-diffs`) and load only when someone opens one.
Publish `diffs.json` together with the page. **Code for Ask:** the build also writes `source.json` (each file's code, secret-looking values masked) so
*Ask Claude* can read the code under the box it's asked about, not just the map. Limits: about 60 KB of code per question
(full files for the most connected, outlines of the rest); files over 100 KB go as outlines only; the whole file stops at
3 MB (`--source-kb N`). Anyone who can open the page can read this code: for a map you'll share without the code, build
with `--no-source` or set `"source": false` in the model. Files the model excludes (tests, styles) count as "off the map".

**Claude turns:** the plugin's hook (`hooks/hooks.json` → `turn-hook.mjs`) records what each Claude turn changes in
repos that have `.atlas/model.json` and where a build has run in this clone (it leaves `.git/atlas/enabled`; a
cloned repo that ships its own model stays untouched until then): a snapshot of the working tree when the person sends a prompt and when Claude
stops, kept as git trees under `refs/atlas/turns/`, with the prompt in `.git/atlas/turns.jsonl` (inside `.git`, so
never committed or pushed). The build shows them as a second, purple row above the commits, and the hook rebuilds the
page after any turn that changed files or moved HEAD. Turns that changed nothing are skipped. Publishing still only
happens when `/atlas` runs. `"turns": false` in the model, or `git config atlas.turns false` in a clone, turns
recording off: the hook keeps no snapshot or prompt, and the page shows no turns. If the person asks to stop
recording turns or prompts, set `"turns": false` in the model. Never drop it when you rewrite the model later. In Pi, the package's extension (`extensions/atlas.ts`) runs the same hook, and the skill
is `/skill:atlas`. In OpenCode, the plugin (`extensions/opencode.ts`, linked into `~/.config/opencode/plugins/`)
runs the same hook, and this skill is loaded by name from `~/.config/opencode/skills/`.

**Asking Claude:** right-clicking a box offers Explain / How does it connect / What's risky / Ask a question.
The page sends Claude the map around that box (names, summaries, file paths, connections, columns), not the
source. For that to work the published artifact must declare the `sample` capability. Declare it before the
first publish of code that uses it, and keep it on every republish. Without it, the menu offers only
"Copy for Claude Code" (a prompt to paste here, where the real code can be read).

Hand-placed positions live in the viewer's browser storage. Rebuilding never moves the person's boxes.

## model.json

```jsonc
{
  "name": "Shelf",
  "framework": "next",                 // optional: Next.js route summaries and client /api calls
  "exclude": ["test/**", "scripts/**"], // globs; node_modules, build, dist, target… are always skipped
  "includeRoots": ["include", "src"],  // optional, C/C++: where <angle> includes are looked up
  "open": ["world"],                   // keep as is: the page starts at the top level
  "theme": "auto",                     // optional default: auto | light | dark | pastel | blueprint | neon (readers can switch)
  "summaryIgnore": "^Generated by",     // optional regex (case-insensitive): comments never to use as file summaries
  "publish": true,                     // optional: false keeps the page local (/atlas gives the file path, never publishes)
  "turns": false,                      // optional: false stops recording Claude turns and hides them from the page; keep it
  "editorUrl": "vscode://file/{path}:{line}", // optional: the diff card's editor link ({path} = absolute file path,
                                       // {line} = first changed line); "" hides the button and keeps the local path out of the page
  "root": { "id": "world", "kind": "world", "name": "Shelf", "children": [
    { "id": "members", "kind": "actor", "name": "Members", "summary": "People borrowing and lending books" },
    { "id": "shelf", "kind": "system", "name": "Shelf", "summary": "Neighbours lend each other books", "children": [
      { "id": "web", "kind": "container", "name": "Website", "summary": "What members see", "children": [
        { "id": "web-browse", "name": "Browse", "summary": "Search, book pages, nearby shelves",
          "paths": ["app/page.tsx", "app/books/**"] }           // a group that owns files: first match wins, in tree order
      ]},
      { "id": "shared", "quiet": true, "name": "Shared helpers", "summary": "…", "paths": ["lib/*.ts"] },
      { "id": "db", "kind": "datastore", "tables": true, "name": "Database", "summary": "…", "paths": ["db/**"] }
    ]},
    { "id": "outside", "kind": "outside", "name": "Outside services", "summary": "…", "children": [
      { "id": "ext-llm", "kind": "external", "name": "AI models", "summary": "…",
        "detect": { "packages": ["@ai-sdk/*"], "hosts": "api\\.openai\\.com", "text": "regex", "label": "API" } }
    ]}
  ]},
  "links":  [{ "from": "members", "to": "web", "label": "HTTPS" },            // ids or repo paths ("to" may be a glob)
             { "from": "ext-stripe", "to": "app/api/stripe/route.ts", "label": "webhook" }],
  "labels": [{ "from": "app/**", "to": "db/**", "label": "SQL" },              // first matching rule names the arrow
             { "from": "app/**", "to": "lib/**", "contains": "use server", "label": "actions" }],
  "notes":  { "Services/UserService.java": "Google sign-in, new users, streaks." } // keys match the end of a path
}
```

**Editor link:** the diff card's "Open in editor" button follows `"editorUrl"` (default VS Code; e.g.
`"idea://open?file={path}&line={line}"` for JetBrains). The default puts the repo's absolute local path in the
page. For a page that will be published or shared, set `"editorUrl": ""`: the button goes away and so does the path.

Kinds: `world` (the canvas), `actor`, `system`, `container`, `group` (default below containers), `datastore`,
`outside`, `external`. Files are added automatically. Java/Kotlin package globs use dots:
`"packages": ["software.amazon.awssdk.*"]`. Go
package globs are full module paths: `"packages": ["github.com/aws/aws-sdk-go-v2/**"]`. A datastore with no files of its own can use `detect` (for example
`"text": "JpaRepository<"`).

**C/C++:** arrows come from `#include`. A quoted include looks next to the including file first, then at the
include roots; an angle include only looks at the roots, as the compiler does. The roots default to the repo
root, `include` and `src`, which covers the usual layout (`<project/thing.h>` in `include/project/thing.h`);
set `"includeRoots": ["libs", "include"]` in the model for anything else. An include that matches no file in
the repo is external, named by its first segment, so `<linux/videodev2.h>` reaches an outside service declared
with `"packages": ["linux"]`. Headers are boxes of their own: mark a utility header every file pulls in
(`log.h`, `utils.h`) `"quiet": true`, or the map is a hairball.

**Go:** `go.mod` (one or several) turns import paths into repo folders. A file links to the files of an
imported package that declare the names it uses, and to files of its own package whose top-level names it uses.
`vendor/` and `testdata/` are always skipped; add `"**/*_test.go"` to `exclude` to leave tests off the map.

**Rust:** each `Cargo.toml` with a `[package]` is one crate, and `src/a/b.rs` or `src/a/b/mod.rs` is the module
`a::b`. `use` trees and `crate::` / `super::` / `self::` paths become arrows to the deepest module file on the path,
across workspace crates too (`pub use x::*` is followed). `mod` lines make no arrow. Outside crates are named as the
code writes them, with underscores: `"packages": ["aws_sdk_*", "reqwest"]`. With `"tables": true`, a SeaORM entity
links to its `table_name`, and SQL in a string (`FROM orders`) links to that table. Not read: `#[path]`, modules made
by macros, and a `[lib]` or `[[bin]]` with its own name or path. Good `exclude` entries: `"**/benches/**"`.

**Salesforce DX:** each package directory in `sfdx-project.json` (`force-app`, `2gp-packages/<name>`, …) is one
Apex namespace. A class links to the classes in its own namespace whose names it uses. LWC `c/…` and
`@salesforce/apex/…` imports become arrows to the component or Apex class. Good `exclude` entries:
`"**/staticresources/**"`, `"**/__tests__/**"`, `"**/*Test.cls"`. Named Credentials are outside services:
`"detect": { "text": "callout:MyCredential" }`.

**Secrets:** never put a secret value in the model or notes. Name env vars by key only, if at all.
