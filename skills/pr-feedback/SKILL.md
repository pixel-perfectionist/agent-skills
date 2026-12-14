---
name: pr-feedback
description: Review someone else's GitHub pull request with the pragmatic-engineering skill, verify the findings, screenshot every UI change before and after into one HTML gallery the user can open, draft short, friendly review comments in the user's own voice, show every comment for approval, and only then post them as inline comments on diff lines from the user's GitHub account one at a time with random 3-7 minute delays. Never posts a summary, recap or overall PR comment. Use when the user asks to review one or more pull requests and leave or post comments, for example "review #42 and comment" or "review my teammate's PRs and post feedback". Never posts without explicit approval of the exact text.
---

# PR feedback

Review a pull request properly, turn the findings into a few comments that
sound like the user wrote them, show them, and post them only after the user
says so. When the PR changes what people see, show that too: every changed
state before and after, on one page.

Always in this order:

1. Review with `pragmatic-engineering` and verify the findings.
2. Screenshot every UI change before and after, and build the gallery.
3. Draft comments in the user's voice.
4. Show every comment and the gallery, and get explicit approval.
5. Post with random delays, then verify.

Steps 1 and 2 can run side by side. A problem a screenshot shows is a finding
like any other.

Requirements: `gh` signed in as the account that should post, `git`, Python
3.9 or later (the helpers use only the standard library), the `draft-message`
skill installed beside this one (its voice file and `voice_lint.py`), and for
UI changes a real browser to render them: the Playwright or Puppeteer the
repository already has, or the host's own browser.

Keep everything this skill creates (worktrees, plan, log, screenshots) in one
scratch folder outside every repository: the host's session folder when it has
one, otherwise `$TMPDIR/pr-feedback/`. Below it is called `<scratch>`. This
skill's own folder is `<skill>`. The gallery is the one exception: it goes
where the user can open it (step 2).

## 1. Review

Read `pragmatic-engineering` before reading the diff. Load it with the host's
skill tool, or read `../pragmatic-engineering/SKILL.md` next to this skill
when the host lets only the user invoke it (Claude Code
`disable-model-invocation`, Codex explicit-only metadata). Invoking this skill
is the explicit request for it. Use it as the review lens together with the
repository's own instructions (`AGENTS.md`, `CLAUDE.md`,
`.github/copilot-instructions.md`, `.github/instructions/*.md`,
`CONTRIBUTING.md`). The repository wins when they disagree.

Gather context with `gh`:

- `gh pr view <n> --json title,body,author,headRefName,headRefOid,baseRefName,commits,files,statusCheckRollup,reviewDecision`
- Failing checks: `gh pr checks <n>`, then
  `gh run view <run> --job <job> --log-failed` for the failing job.
- Existing feedback: `repos/<owner>/<repo>/pulls/<n>/reviews`,
  `.../pulls/<n>/comments` and `.../issues/<n>/comments`. Do not repeat what
  someone already said. If an earlier ask was not addressed, raise it again
  inline on its line, or tell the user when it has no line in the diff.
- Stacking: compare the PR's commits with other open PRs. When a PR carries
  another PR's commits, review only its own commits
  (`git diff <parent head> <pr head>`) and tell the user about the stacking.

Verify before claiming anything:

- Fetch heads into throwaway refs that belong to this review alone, so two
  reviews in one clone never touch each other's:
  `git fetch origin pull/<n>/head:refs/review/<id>/pr<n>`, where `<id>` is
  short and unique to this review: the host's session id when it has one,
  otherwise a random one.
- Work in a temporary worktree under `<scratch>` and install dependencies the
  way the repository documents. Never switch the branch of the user's
  checkout.
- Run the smallest test, lint and typecheck commands that cover the change.
  Reproduce failing CI locally. Try a fix before suggesting it, then revert it.
- Stacked PRs often get no CI. Run the repository's typecheck, lint and tests
  at each head yourself. Before calling a failure a regression, rerun the
  failing test files alone at the head and at the base: a timeout that passes
  alone is load, not the PR.
- Check conflicts between related PRs with `git merge-tree --write-tree <a> <b>`.
  It needs no commit. Never create commits with another identity or with
  `--no-verify`, not even throwaway ones.
- For UI changes, look at the UI and measure instead of guessing; step 2 says
  how.
- Clean up at the end: the worktrees, the refs under `refs/review/<id>/` and
  nothing else in `refs/review/`, since another review may still use it, any
  servers and scratch files. Keep the gallery folder.

For several PRs, when the host can run helpers in parallel, give each PR its
own helper and worktree, and one shared brief: these rules, the lens, the
anchor rule and the format of the answer. Have each helper append every
verified finding to `<scratch>/findings-pr<n>.md` as soon as it has it, so a
session that stops halfway loses nothing.

Write the findings first as a private list for the user. Terse is fine here.
Separate correctness problems from preferences. Drop anything you could not
verify, or turn it into a question.

## 2. Screenshots of UI changes

When a PR changes anything people see (a page, component, style, dialog, menu
or user-facing string), show it before and after, in one page the user can
open. Skip this only when the user says so. When they ask only for
screenshots, do this step, show the gallery and stop.

What to capture:

- Every state the change draws or changes, not only the default one: loading,
  empty, error, disabled, focus, hover, open menus and dialogs, and long text
  that wraps. Read the changed components to list the states, and take the
  strings and data from the code or its tests.
- Before at the PR's base and after at its head, with the same data, size and
  theme, so the only difference is the PR's code. For a stacked PR, the base
  is the parent PR's head. When the UI is new, the before is the same surface
  without it; say so in the caption.
- Light, and dark for each important state when the product has a dark theme.
- The surface in context at its real size (the window, panel or page), and a
  tight crop when a detail matters.

How:

- One clean worktree per commit you shoot, under `<scratch>`, set up as in
  step 1. Never shoot from the user's checkout.
- Render the UI the way the repository already does: its dev server or dev
  pages, Storybook, or the fixtures its UI tests use, loaded in a real browser
  at a 2x device scale. Apply the theme the product applies. Fake only what
  the page talks to, never the code under review.
- Measure instead of guessing: sizes, colours, contrast, overflow. Put the
  numbers in the caption when they matter.
- Open every image and check that it shows what its caption says. Shoot again
  when it is blank, unstyled or an error page.
- A problem in an after shot is a finding: verify it, find the line that
  causes it, and anchor the comment there. Say what is wrong in the shot set's
  `problem`.
- For many states, split the shots by surface, one helper each when the host
  can run them in parallel. Each writes its own manifest.

Write each shot set as one line of a `manifest*.jsonl` file in
`<scratch>/screens/` as soon as it is taken, so a session that stops halfway
keeps it. Image paths are relative to that folder:

```json
{"pr": 42, "slug": "save-error", "title": "Save dialog: title too short", "before": "pr42/save-error-before.png", "after": "pr42/save-error-after.png", "after_dark": "pr42/save-error-after-dark.png", "caption": "The hint now shows under the field.", "how": "The dialog's test fixture, 1280x800 at 2x.", "problem": "At 320 px the hint wraps onto three lines."}
```

A shot set needs `before` or `after`; leave out the other for UI the PR adds
or removes. `before_dark`, `after_dark`, `how` and `problem` are optional. The
gallery puts PRs in number order, and each PR's shot sets in manifest order,
files by name, so name them in the order to read them, the whole-window shots
first: `manifest-1-window.jsonl`, `manifest-2-panel.jsonl`.

Then build the gallery in a folder the user can open, outside `<scratch>`:

```bash
python3 <skill>/scripts/build_gallery.py --screens <scratch>/screens --repo <owner>/<repo> --out ~/Downloads/pr-review-<repo>-<PR numbers>
```

It writes `gallery.html`, one file with every image in it, and copies the
images into `pr<n>/` folders beside it. Each PR's heading has its title and
link from `gh`, and a contents list marks the shot sets with a problem. It
stops on a malformed line or a missing image, before writing anything. Open
the gallery for the user (the host's browser panel, or `open` on macOS) and
give them its path.

## 3. Draft comments in the user's voice

Before writing, read the user's base voice in
`../draft-message/references/voice.md` next to this skill (shared with
`draft-message`, so it lives there once), then
[references/voice.md](references/voice.md) for the review patterns. In short:

- Plain, short sentences. One point per comment, with the reason in one
  sentence and a concrete ask.
- Say the specific thing: the case, the line, the number. The reason is a
  concrete consequence (what breaks, for whom, when), not "readability" or
  "consistency" alone.
- None of the shapes in the base voice's "Shapes that read as generated":
  contrasts with a view nobody holds, "-ing" tails, "serves as", importance
  claims, hedges, "best practice".
- Ask with "Could we ...?". Start questions with "Question:" or "What do you
  think about ...?". Mark optional items "Small thing:" or "Nit:". Not every
  comment needs the same shape; a one-line ask or a plain statement of the bug
  is fine.
- Start with the point. No greeting ("Thanks, <first name>!", "Hi Sam,"), no
  thank-yous, no praise and no "it works" or "CI is green" note.
- Say what you verified when it backs an ask ("I tried it locally", "With this
  the tests pass for me"). Never mention AI, agents or tools.
- No em dashes, emoji, headings, bold, severity labels or filler ("I noticed",
  "It seems", "Great job", "Let me know", "ensure", "robust").
- Backticks only for code names and paths. A code block only for a short fix
  you have tested.
- Write in the PR's language, usually English, even when the user talks to you
  in another language.

Comments are about the change, not the branch. Leave out merge conflicts of
any kind, with the base branch or with another PR, and how to resolve them.
The same goes for asks to rebase or update from the base branch, merge order
and stacking ("Could we update this from main? It conflicts in 8 files now.").
The author handles those, and GitHub shows conflicts already. Note them for
the user in the private findings instead.

If another review skill loads automatically (for example `caveman-review`),
use its format only for the private findings list, never for comments that
get posted.

Placement:

- Inline comments only, on right-side lines inside the PR diff, at the
  reviewed head commit. Anchor each one on the line the reader needs to look
  at. Nothing else gets posted: no PR (conversation) comment, no review body,
  no summary, recap or verdict. GitHub already shows the checks and the review
  state, so "I checked it, it works, CI is green" adds nothing. The helper
  refuses PR comments.
- A finding with no line in the diff (a failing test outside the diff, a
  missing docs page): anchor it on the changed line that causes it. If no line
  fits, keep it in the private findings and list it for the user as not
  posted. They decide whether to raise it themselves.
- A PR with nothing worth a comment gets no comment. Tell the user.
- Order: PRs in the order the user gave. Within a PR, from most to least
  important.

## 4. Show and get approval

Never post anything before the user approves the exact text.

Write the plan to `<scratch>/plan.json` (format below), never into a
repository, then run:

```bash
python3 <skill>/scripts/post_review_comments.py validate --plan <scratch>/plan.json
```

It refuses PR (conversation) comments, checks that each inline line is in the
diff at the current head, that the user has no pending review on the PR, that
no comment is already on GitHub, and it lints the voice. The base checks come
from `../draft-message/scripts/voice_lint.py`: em dashes, AI attribution,
filler, buzzwords and the shapes that read as generated. On top it flags
thank-yous, headings, bold, verdicts like "LGTM", and branch talk such as
conflicts or rebasing. Fix every error. Fix warnings unless the wording is
deliberate.

Then show the user, in chat:

- One line per PR with the suggested outcome (for example "request changes:
  CI is red"), plus what was left out of the comments: branch notes like
  conflicts or merge order when they matter, and findings with no line in the
  diff.
- The gallery's path, opened for the user, and the before-and-after pairs the
  comments are about, attached in chat when the host can show images.
- Every comment in posting order: number, PR, location (`path:line`), and the
  exact body in a ````md fence so it can be copied.
- The account that will post (from `validate`), the order, the random 3-7
  minute delay, and the rough total time. When `gh` has several accounts,
  confirm the active one is the right one.

Ask with the host's question tool when it has one, with the choices "Post all
as shown", "Edit first" and "Don't post"; otherwise ask in chat and wait.
After any edit, update the plan, validate again, show it again and ask again.
Approval covers only the text that was shown.

## 5. Post and verify

Start the poster detached from the session (a detached background shell, or
`nohup ... &`), so a closed session does not stop it halfway:

```bash
python3 -u <skill>/scripts/post_review_comments.py post --plan <scratch>/plan.json >> <scratch>/post.log 2>&1
```

- It runs the same checks as `validate` first and posts nothing if any fail.
- The first comment goes out at once. Before each next one it waits a random
  3-7 minutes (`--min-delay 180 --max-delay 420`).
- Before each inline comment it checks the PR head. If the author pushed, it
  stops, so you can re-check the anchors and ask the user again.
- It records progress in `posted.json` next to the plan, so a rerun skips what
  is already posted.
- It posts inline comments only. Each one goes out as a standalone review
  comment, which GitHub shows without any review text. Never approve, request
  changes, resolve threads or edit other people's comments unless the user
  asks. When the user asks for a review state, submit it with an empty body,
  never a summary:
  `gh api --method POST repos/<owner>/<repo>/pulls/<n>/reviews -f event=REQUEST_CHANGES -f body=`.
  GitHub's docs call the body required for `REQUEST_CHANGES`, but an empty one
  has been accepted. If GitHub rejects it, ask the user instead of writing one.
- Separate comments with delays are deliberate for reviewing other people's
  pull requests. The `pragmatic-engineering` rule to submit replies together
  as one review covers answering feedback on your own pull request.

Check the log every few minutes (`sleep 540; tail <scratch>/post.log`) until
it says `done` or `STOP`. After `STOP` (the author pushed), re-check the
remaining anchors against the new head, show the changes and ask again before
rerunning. Then run `status --plan <scratch>/plan.json` to confirm every
comment exists on GitHub, give the user the links, and delete `<scratch>`.
The gallery folder stays.

`post --dry-run --min-delay 1 --max-delay 2` runs the whole flow without
posting, which is useful after changing the script.

## Plan format

```json
{
  "repo": "owner/name",
  "comments": [
    {
      "key": "42-hint-gap",
      "pr": 42,
      "path": "src/components/SaveDialog.css",
      "line": 48,
      "commit_id": "<full head sha that was reviewed>",
      "body": "Small design question, not a blocker. ..."
    }
  ]
}
```

Every comment is an inline diff comment. A comment may add `start_line` for a
range. `"kind": "pr"` (a conversation comment) is refused. Each `key` must be
unique; reruns use it to skip comments that are already posted.
