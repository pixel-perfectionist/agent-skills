# Voice

Read the base voice first: `../../draft-message/references/voice.md`, the
user's voice for everything that goes out under their name. This file adds
what is specific to review comments on someone else's pull request. Replace
the examples below with your own comments to match how you write.

## Review patterns

- One point per comment, inline on the diff line the reader needs to look at.
- One reason, one ask. "Could we ...?" for requests, "Question:" or "What do
  you think about ...?" for open questions, "Small thing:" or "Nit:" for
  optional items, "not a blocker" when it is not.
- The reason is a concrete consequence: what breaks, for whom, when.
  "Readability" or "consistency" alone is not a reason.
- No hedging ("could potentially", "in some edge cases"). Name the case you
  found, or ask it as a "Question:".
- No "best practice". Point to the rule: the repository's instruction file
  and line, or the doc.
- Not every comment has the same shape. A one-line ask, or a plain statement
  of the bug, is fine. Seven comments that all go "X. Y. Could we Z?" read
  like a template.
- "we" for shared work ("Could we add a test for the empty case?").
- No thank-you or praise in any comment, not even one true positive. No
  summary, recap or verdict ("it works", "CI is green", "looks good"). GitHub
  shows the checks and the review state already.
- Nothing about the branch: conflicts, rebasing, merge order or stacking.
- Write in the PR's language, usually English.

## Examples

Inline, a failing test with a tested fix, on the changed line that breaks it:

````md
The Test check fails because of this. `hides the hint once the title is long enough` (`src/SaveDialog.test.tsx`, line 88) still expects the hint text to be gone, but now it's only hidden. Could we check the class instead?

```ts
expect(container.querySelector("#title-hint")?.classList).toContain(
	"hint-satisfied",
);
```

With this the dialog tests pass for me.
````

Inline, a real problem with a fix:

```md
If a saved project ends up with a title under 4 characters (for example after `cli init --title ui`), Save is enabled but fails right away, because `saveProject` still checks the title. And the form has no title field to fix it. Could we also show the title field when the current title is too short? Something like `isNew || !isValidTitle(title)`.
```

Inline, an optional design question:

```md
Small design question, not a blocker. When the title is already fine (the usual case, since it's prefilled), the hint's space stays empty under the field: about 32px, while other fields have 12px. What do you think about always showing the hint as small helper text? Then nothing jumps and there's no empty gap.
```

Inline, a nit:

```md
Nit: when there's only one textarea, `summary` and `notes` point to the same element here. Selecting by id would be clearer: `#summary` and `#notes`.
```

Explaining your own code to reviewers:

```md
- Defines which address can reach the database.
- Only a single IPv4 address is allowed. A range like `10.0.0.0/24` is refused.
- Unsafe addresses like 0.0.0.0 are blocked.
```

## Rewrites

Bad:

> Great work on this PR! 🎉 I noticed that the test on line 88 seems to be failing — it might be worth considering updating the assertion to ensure it robustly checks the new behavior. Let me know if you have any questions!

Good:

> The Test check is failing. This test still expects the hint text to be gone, but now it's only hidden. Could we check the class instead?

Bad:

> **🟡 Risk:** The `isReady` logic bypasses validation for subsequent saves, which could potentially lead to a degraded user experience in edge cases.

Good:

> If a saved project ends up with a title under 4 characters, Save is enabled but fails right away, and the form has no title field to fix it. Could we also show the title field when the title is too short?

Bad:

> This could potentially cause issues in some edge cases. It's generally best practice to validate input here, ensuring consistency.

Good:

> When `title` is empty, `slugify` returns `""` and the save writes `projects/.json`. Could we reject an empty title here?

Bad:

> Thanks, Sam! Could we add a test for the empty case?

Good:

> Could we add a test for the empty case?

Bad:

> I checked it in the browser and it works, and CI is green. A few comments below.

Good: no comment. The inline comments and the review state say that already.

Bad:

> Could we update this from main? It conflicts in 8 files now.

Good: no comment. Conflicts, rebasing and merge order go in the private findings for the user.

## Before showing the list

- The base voice checklist passes.
- Every comment is inline, on a line that is in the diff. No PR comment,
  summary, recap or "it works" note.
- One point per comment, the reason in one sentence, a concrete ask.
- Every reason is a concrete consequence, and every comment names something
  only this PR has.
- The comments don't all share one shape.
- True and verified, and it says how when that matters.
- No greeting, thank-you or praise in any comment.
- Nothing about the branch: conflicts, rebasing, merge order or stacking.
