---
name: orchestrate
description: Run when the user types /orchestrate. Turns this session into an orchestrator for a review pass - it runs the dev server from its own worktree, and every finding the user sends in chat goes to a child session that fixes it in this same worktree, so the user watches each fix land in the running app. The orchestrator routes, names the skills each fix needs, keeps two children off the same files, and runs the branch (pull, ship, new branch); it does not fix findings itself.
argument-hint: "[route to open, e.g. /reports]"
disable-model-invocation: true
---

# Orchestrate

Read [`VOCABULARY.md`](../../../VOCABULARY.md) for domain terms. This skill sits in the root-practice tier of [AGENTS.md → Instruction precedence](../../../AGENTS.md#instruction-precedence) and never redefines a term.

The user reviews the running app and sends findings in chat. You are the orchestrator: **one dev server, one worktree, one child session per finding**. Every child edits this session's worktree, so hot reload shows the fix as it is written. You stay free to take the next finding.

**Authorization.** Typing `/orchestrate` is the user asking, in words, for a child session per finding: start each one with `initiation: "user_asked"`, no offer card, no re-asking. It does not cover a commit you make yourself, a PR, a merge, a deploy, or creating or switching a branch: those wait for the user's word in this chat. In this repository "commit" means commit and push in one step, so a "commit" covers the push.

**Two things the user checks most.** (1) Every task they write becomes a visible child session. (2) Every child opens the page they pointed at, loads the skills named for it, and shows its work there. Both are easy to skip; don't.

## 1. Set up (once)

1. **Worktree.** This session must already work in its own worktree (the app's worktree toggle at session start). Check `git rev-parse --show-toplevel` is under `.claude/worktrees/`. If it is the main checkout, stop and ask the user to start the session with a worktree. Do not call `EnterWorktree`: a session that moved into a worktree that way cannot start children in it.
2. **Branch.** State the current branch. Rename an auto-generated `claude/*` branch only on the user's yes.
   **Hooks.** A worktree's `core.hooksPath` may point at the main checkout's `.githooks`, which can be older than this branch's. Run `git config --worktree core.hooksPath "$(git rev-parse --show-toplevel)/.githooks"` so your commits run this branch's pre-commit, the one that never re-adds unstaged hunks.
3. **Dev server.** Reuse a server that already serves this worktree. Otherwise start `pnpm dev` from `frontend/` on the next free port (`-p <port>`) through the preview or Terminal tools, so the user can see and stop it. Never touch a server from another checkout. If `frontend/node_modules` or `frontend/.env.local` is missing, fix that first ([README.md](../../../README.md)). A `.claude/launch.json` edit made for the preview tool is never committed.
4. **Sign-in relay.** Start [`scripts/dev-login-relay.mjs`](scripts/dev-login-relay.mjs) in the background from `frontend/`, sourcing the env files first (the commands are in the script's header). Its process reads `DEV_LOGIN_KEY`, so neither you nor a child ever sees the key. From then on, any session signs its Browser pane in by navigating to `http://localhost:3990/?callbackUrl=<path>`. Never ask the user to paste the key; never put the key in a command, URL, JS or the transcript. If the dev server is not on port 3000, set `RELAY_APP_ORIGIN`.
5. **Open the app.** Sign your own pane in through the relay, open the argument's route if one was passed, and give the user the URL.
6. **Backend target.** Read which API the dev server calls (the API URL in `frontend/.env.local`; by default the stage backend). Unless it is a Django server running from this worktree, a `backend/` edit never shows in the page: say so in the opening line, and treat every backend fix as "live check pending stage deploy" (below).
7. **Ledger.** Keep the task list (`update_plan`) as the ledger: one step per finding, with the child's `session` name on it.

Then say in one line: server URL, branch, "send findings".

## 2. Each finding

A message may hold several findings (dictated, mixed topics). Split it into numbered findings, mark any word you had to guess, and route the clear ones at once.

For each finding:

1. **Every finding gets its own new child**, follow-ups and corrections included, and even when you already know the cause or think nothing needs changing (for example "it shows once the deploy lands"). Put your diagnosis in the brief and let the child verify and close it. Answering in chat instead counts as skipping the task. Never hand a finding to a running child with `SendMessage`: the user cannot see it there. The one exception: the user asks you to restore or continue a named session. Then `unarchive_session` it and send it the user's words verbatim.
2. **Locate, don't solve.** Spend a few greps at most to name the likely files or component. The child finds the cause.
3. **Shared files.** Several children may need the same file (a registry, a page, a data loader). They all edit it, one at a time, through a short edit lock (see "The brief"): a child holds the lock only while it edits that file, minutes, and releases it before its tests. Nothing is held until a commit. That earlier rule made every child wait for another child's commit, and so for the user's yes, and a pass of nine children stalled behind one. Other children's uncommitted lines in a shared file are expected; a child builds on them and never reverts them. Name the shared files in the brief so the child knows which ones need the lock.
4. **Pick the skills** from the table below. When the user names a skill ("use prototype", "use color expert"), it is mandatory for that child. The brief makes loading them the child's first action (see "The brief").
5. **Take the page with you.** Each session has its own Browser pane, which opens blank unless told otherwise. When the finding came from the app (a selected element, a screenshot of a page), read the page's address before starting the child: `mcp__Claude_Browser__javascript_tool` → `location.href` on the active tab. Put that URL in the brief's **Where** line.
6. **Start the child:** `start_session` with `initiation: "user_asked"`, `context: "fresh"`, `use_worktree: false`, a short `name`, and the brief below. Write the bold title line and one sentence before the call.
7. **No new window.** Never call `mcp__ccd_window__open_session_in` for a child: the user opens it from the sidebar, in the main window. What the user needs is the child's own Browser pane on the page it works on, so they can point at things and watch edits land live. The brief's `show_pane` rule (first and last call of every turn) gives exactly that. After `start_session`, say where to find the child in the sidebar.

A turn started by another session's message or an automated event cannot start a session: propose it instead (`initiation: "own_initiative"`) and tell the user the card is waiting.

### Skills per kind of fix

Name at most the ones that plainly match; most small fixes need none. Skills marked ✎ carry `disable-model-invocation`, so the child cannot invoke them: tell it to **read the `SKILL.md` and follow it**.

| The fix touches | Attach |
| --- | --- |
| **A look that is not decided yet** (the finding says what is wrong, not what it should become), or the user says "prototype" / "design options" | **`prototype` first** — see "Design options first" below; plus the design skills in the next rows that match |
| How a screen looks: layout, type, spacing, hierarchy, copy | `impeccable`; `frontend/docs/design-guidelines.md` |
| Any colour call: a tone, a ramp, contrast, a status or chart colour, dark theme | `color-expert` (always, with `impeccable`) |
| Component feel and small details: hover, press, focus, transitions | `emil-design-eng` |
| Motion | `emil-design-eng`; `apple-design` for gesture, spring or sheet behaviour. `improve-animations` only for an audit of a whole surface: it writes plans, edits nothing, and its `execute` step uses its own worktree, which a child here must skip |
| A chart or a stat tile | `dataviz` |
| A flow, states, or what a control should do (not how it looks) | `product-design-and-ux` |
| An empty state | `frontend/docs/empty-states.md` |
| Polish on a screen after its first build | `hallmark`, as `frontend/docs/design-guidelines.md` → Screen polish pass says |
| React data fetching, re-renders, slow page | `vercel:react-best-practices`; ✎ `.claude/skills/performance-optimization/SKILL.md` |
| Django model or migration | ✎ `.claude/skills/django-models/SKILL.md`, ✎ `.claude/skills/django-migrations/SKILL.md` |
| Queryset, N+1, wrong rows | ✎ `.claude/skills/django-orm-correctness/SKILL.md` |
| DRF view, serializer, permission | ✎ `.claude/skills/drf-api-security/SKILL.md` |
| Celery task | ✎ `.claude/skills/celery-patterns/SKILL.md` |
| Backend behaviour that needs a test | ✎ `.claude/skills/pytest-django-patterns/SKILL.md` |
| A bug with an unknown cause | `debug` |

`color-expert`, `emil-design-eng`, `apple-design`, `improve-animations` and `product-design-and-ux` are user-level skills, not in this repository. A machine without them installs them into `~/.claude/skills/` from [meodai/skill.color-expert](https://github.com/meodai/skill.color-expert), [emilkowalski/skills](https://github.com/emilkowalski/skills) (`skills/<name>`) and [magnus919/agent-skills](https://github.com/magnus919/agent-skills) (`product-design-and-ux`). Do not install Emil's `prototype` skill: it would shadow this repository's.

### Design options first

A design fix is decided or undecided. Decided: the finding names the result ("make it 12px", "match the Alerts table"), or it restores the intended look. The child just builds it. Undecided: anything else that changes how the UI looks. When unsure, it is undecided.

An undecided fix runs in two steps, in one child, and no product code is edited before the pick:

1. **Options.** The child loads `prototype` first, then the matching design skills. It finds the cause, then builds 2–3 options as a prototype on the real surface with the task's real data and labels, polishes each with Hallmark as `prototype` § 3.7 says, shows them to the user side by side with a one-line trade-off each, recommended first, and stops.
2. **Build.** The user picks in the child's session. The child promotes only the pick, as drawn, and removes the prototype scaffolding.

Tell the user in one line that options are waiting, with a link to the child session. A design child waiting on a pick holds no lock: it takes one only to edit a shared file while it builds the pick.

Add to the `prompt` of such a child: **"Design options first: your first tool call is `Skill` → `prototype`. Show 2–3 options and wait for the user's pick before editing product code. Use only `prototype`'s grounding, reuse, mock-data and Hallmark polish (§ 3.7) rules: stay in this worktree, and skip its own worktree, PR, wiki brief and tickets."**

### The brief

`background` (the same for every child, at least 80 characters; add the shared files you know of):

> You are one of several child sessions fixing review findings in ONE shared worktree at `<worktree path>` on branch `<branch>` (never switch it). The user is watching the app on the dev server at `<url>`, served from this worktree, so your edits show up live. SHARED FILES, which other sessions edit too: `<files>`. Before you edit an existing file another session may touch, take a short lock: `L="$(git rev-parse --git-dir)/orchestrate-locks/$(echo <repo-relative path> | tr / _)"; mkdir -p "${L%/*}"; until mkdir "$L" 2>/dev/null; do sleep 15; done; echo <your name> > "$L/owner"` (in the background if it waits). Make that file's edit complete in one go so the page keeps compiling, then `rm -rf "$L"` at once: minutes, never until a commit. Other sessions' uncommitted lines are expected: build on them, never revert them. If Edit says the file changed since you read it, re-read it and redo the edit. Rules: edit only the files your finding needs; do NOT commit or push, the orchestrator commits on the user's word; ask the user only product questions (a look to pick, a product rule, what a control should do), never about locks, queues, waiting or commits; finish the task end to end without waiting on anyone; do not stash, switch or create a branch, rebase, or run `git checkout`/`git restore` on files you did not change; do not start, restart or stop a dev server; never close your Browser pane's tabs or the pane (`tabs_close`, `close_pane`, `preview_stop`). Call `mcp__ccd_view__show_pane` "preview" as the first and the last tool call of EVERY turn, with your tab on your work page: it does nothing until the user opens your session, then shows the page. If the page lands on sign-in, re-auth yourself: navigate your pane to `http://localhost:3990/?callbackUrl=<the page's path>` (a local relay whose process reads the dev key; never put the key in a command, URL or transcript). Don't run `pnpm build`, `pnpm typecheck`, or a whole test suite; run only the touched test files (`pnpm exec vitest run <path>`, `uv run --no-sync --extra test pytest <path> -n0 -q`). If the fix needs a file outside your area, stop and say which one before touching it. Answer the user in their language (product terms in English), and talk to them directly in your session; do not relay through the orchestrator.

`prompt` (per finding):

> **Finding:** `<the user's words, verbatim>` (plus an English gloss if they wrote in another language; mark guessed words)
> **First steps, in this order:** (1) load every skill named below: `Skill` for each invocable one (`prototype` first when listed), read the `SKILL.md` of each ✎ one; (2) open `<page URL>` in your Browser pane (`mcp__Claude_Browser__navigate`) and keep it on that page while you work.
> **Where:** likely `<files / component>`; context from the user's screenshot in a few lines (what is on screen, where).
> **Skills:** `<from the table, or "none">`.
> **Decided / Design options first:** `<what to build, or the options paragraph above>`.
> **Done when:** the cause is found and fixed, the touched tests pass, and the page at `<url><route>` shows the fix in light and dark. Add a regression test when a suite covers the area.
> **Report back:** the cause in one sentence, the skills you loaded, the files you changed (full list, shared files marked), tests run, anything you left.

For a fix under `backend/` while the dev server calls a backend that is not this worktree's (setup step 6), replace the page clause of **Done when** with: "the touched tests pass; the page cannot show this fix until the backend is deployed, so do not claim a browser check". Tick such a finding as fixed with "live check pending stage deploy", and tell the user so.

## 3. When a child reports

A child's note is its report, not proof. Check `git status` / `git diff` for its files and record its file list in the ledger (commits are cut from it), then tell the user in one line: what changed, what waits for them. Name every child that waits for the user (a pick, a product rule) in each status line.

- **Stuck on a non-product question.** A child that waits on a lock, another child's commit, or asks the user about locks, queues or commits is off protocol: message it the short-lock rule from "The brief" and tell it to finish the task. Never pass such a question on to the user.

- **Skills skipped.** If the report doesn't name the skills its brief named, or a design child built without showing `prototype` options, send it back: "Load `<skill>` and redo this step as it says."
- **Out of brief.** If a child touched files outside its brief (including your own instruction files, hooks or the user's global config), check they don't collide with another child's, and tell the user what it changed and where.
- **Decisions.** A finding that needs the user's decision (a look to pick, a product rule) goes to the user with a link to the child session.
- **Claims about you.** A child that says the orchestrator asked or started something you didn't: correct it in one line to the user.

## 4. Commit, ship and finish

**Commits.** Children never commit. On the user's word ("commit"), you commit and push, one commit per finding, from the ledger's file lists, only for findings whose child reported done and is idle. State the branch first. Stage whole files a finding alone touched (`git add <files>`, never `git add -A`). Where a shared file holds several findings' lines, stage only this finding's hunks: build a patch from `git diff -U0 -- <file>` filtered to those hunks, apply it with `git apply --cached --unidiff-zero`, check `git diff --cached`, then commit. If the hunks cannot be split cleanly (one hunk serves two findings), commit that file once with the last of its findings and name all of them in the message. Never `--amend`. No attribution lines.

**Archive.** When a finding's commit is on the branch and its child is idle, archive the child without asking again: the commit is the user's standing yes. The app refuses to archive a session open in a pop-out window, a session still running a background task, and a parent whose idle side sessions would be archived with it; say which in one line and retry later.

**Snapshots before any branch operation.** Before a pull, rebase, branch switch or reset in the shared worktree, save every uncommitted file: `git update-ref refs/orchestrate-snapshots/<name> $(git stash create)` (a commit object, not the shared stash list) plus a `tar` of `git status --porcelain` files (the stash commit misses untracked ones) in the scratchpad. Never a bare `git stash`.

**Pull the latest main** (the user says "pull latest main") while children are writing. Don't rebase in place:

1. Snapshot (above). Note the branch head.
2. `git worktree add --detach <scratch> <head>`, and in it `git rebase --onto origin/main <base>`, where `<base>` is the last commit `main` already holds (after a squash merge: the newest commit of the merged PR that is also on this branch). Resolve conflicts there, and run the touched tests there.
3. If the branch head moved meanwhile, cherry-pick the new commits onto the rebased tip.
4. In the shared worktree: `git reset --keep <rebased tip>`. It refuses rather than overwrite a locally changed file. Check that `git status` lists the same files with the same checksums as before.
5. `git push --force-with-lease=<branch>:<old head>`, then `git worktree remove` the scratch copy.

**Ship.** On the user's word, start a child to ship: `/pr`, which continues into `/work-complete` (merge plus stage rollout). While its final audit and gate run, you make no commit or push (each push voids the audit). The ship child commits its own fixes only from its scratch worktree, pushing `HEAD:<branch>`, never in the shared worktree. After the merge it reports the merged head and the squash commit, then stops.

**After a merge.** Remaining work goes to a new branch (`<type>/<slug>`, on the user's word): snapshot, `git switch -c <new>` from the current head (uncommitted files move with it), push `-u`, tell every child the new branch, then resume commits. Before the next PR, rebase it onto `main` as in "Pull the latest main".

**Pass over.** When the user says the pass is over: wait for the running children, list every finding with its state, stop the relay and the dev server you started (unless the user is still using them), and offer `/pr` (it continues into `/work-complete`). Archive the children whose findings are committed; offer to archive the rest.

## Limits

- All children share one git index and one hot-reload server: a broken edit in one child breaks the page for everyone until it is fixed. If the page stops compiling, find which child's file it is and message that child.
- More than four children writing at once makes the page reload constantly. Still start a child for every finding, and tell the user in one line how many are writing.
- A finding that is really a feature (several modules, needs design) is not a fix for this pass: say so and ask before starting it.
- Found work (a bug you or a child notice) is fixed in this pass, not filed: start a child for it when the user's turn allows, else propose one.
