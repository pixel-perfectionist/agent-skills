# Agent Skills

A collection of skills for Claude Code and Codex: debate decisions, review plans with two models, maintain a shared domain language, apply pragmatic TypeScript/JavaScript practices, draft messages and give pull request feedback in your own voice, prepare business-readable release notes, simplify code without changing its behavior, optimize and audit performance from measurements, and enforce a project's quality bar.

## Skills in this collection

| Skill | Purpose |
| --- | --- |
| [Crossfire](skills/crossfire/SKILL.md) | Debate a decision through contrasting perspectives and synthesize a recommendation. |
| [AI ping pong](skills/ai-ping-pong/SKILL.md) | Run the separately requested Claude–Codex plan review loop. |
| [Domain Language](skills/domain-language/SKILL.md) | Keep business discussions, the domain glossary, and implementation aligned. |
| [Pragmatic Engineering](skills/pragmatic-engineering/SKILL.md) | Apply practical TypeScript/JavaScript engineering with clear contracts, observable failures, and project-first conventions. |
| [PR Feedback](skills/pr-feedback/SKILL.md) | Review a pull request, screenshot its UI changes before and after in one HTML gallery, approve every comment, then post them in your own voice with random delays. |
| [Draft Message](skills/draft-message/SKILL.md) | Draft chat messages, emails and pull request descriptions in your own voice, checked by a voice lint. It never sends anything. |
| [Release Notes](skills/release-notes/SKILL.md) | Build a business-readable HTML digest from merged PRs, with screenshots and a full appendix. Currently configured for Decipher. |
| [User Flows](skills/user-flows/SKILL.md) | Map a product's user journeys as diagrams and find the critical ones tests must protect before release. |
| [Code Simplify](skills/code-simplify/SKILL.md) | Simplify changed code and show the evidence that its behavior did not change. |
| [Performance Optimization](skills/performance-optimization/SKILL.md) | Measure, change one thing, re-measure against noise, and keep only what beats the baseline. |
| [Web Performance Audit](skills/webperf/SKILL.md) | Audit a web app with a read-only subagent: a Core Web Vitals scorecard from real measurements and ranked findings. |
| [Constraints](skills/constraints/SKILL.md) | Write the project's quality bar into CONSTRAINTS.md and enforce it with hooks, a permission rule, and a floor guard. |
| [Tech Debt](skills/tech-debt/SKILL.md) | Unattended routine: fix one small, safe, non-UI tech-debt item per run as a PR, file UI and decision findings as issues, keep a rolling log PR. Never merges. Currently configured for Decipher. |
| [Orchestrate](skills/orchestrate/SKILL.md) | Run a review pass as an orchestrator: one dev server in one worktree, one child session per finding the user sends, short edit locks on shared files, and commits only on the user's word. It routes findings and never fixes them itself. Currently configured for Decipher. |
| [Color Expert](skills/color-expert/SKILL.md) | Color knowledge base: color spaces, palettes, gradients, accessibility, pigment mixing, CSS color. Third-party, copied unchanged. |

Domain Language, Pragmatic Engineering, Draft Message, User Flows, Release Notes, Code Simplify, Performance Optimization, and Constraints are independently usable. PR Feedback builds on Pragmatic Engineering and Draft Message, and Web Performance Audit builds on Performance Optimization. The two-stage flow below describes Crossfire and AI ping pong. The last four skills are adapted from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills); see [Adapted skills](#adapted-skills).

## Crossfire and AI ping pong

Different minds. Strong arguments. Common ground.

**Crossfire** brings contrasting perspectives to a decision and tests the arguments behind it. **AI ping pong** is a separate stage: you request it when you want Claude and Codex to review the resulting plan until both approve the same version. Each stage starts with an explicit request.

| Stage | What happens | Where it ends |
| --- | --- | --- |
| **1. Crossfire** | A Strategist frames the decision. An Advocate and Critic assess it separately, cross-examine once, and an Observer audits their reasoning. The host synthesizes a recommendation. | A recommendation, surviving disagreements, and the evidence or next step needed. |
| **2. AI ping pong** | The host sends a complete plan and evidence packet to the other model through its CLI, evaluates objections, and revises the plan. | Both selected models explicitly approve the same packet, or the run remains pending, interrupted, or stopped. |

Crossfire can suggest the second stage. It does **not** start it automatically. AI ping pong can also review a plan created without Crossfire.

```mermaid
flowchart TD
    A[Request Crossfire] --> B[Frame the decision]
    B --> C[Independent Advocate and Critic]
    C --> D[One cross-examination]
    D --> E[Observer and synthesis]
    E --> F[Stage 1 complete]
    F -. User requests AI ping pong .-> G[Freeze plan and evidence packet]
    G --> H[Other model reviews through CLI]
    H --> I{Review outcome}
    I -->|Revise| J[Host resolves objections]
    J --> G
    I -->|Needs evidence| K[Pending until evidence is available]
    K --> G
    I -->|Approve| L[Selected host-side model reviews same packet]
    L -->|Requires changes| J
    L -->|Approve| M[Validate both approval records]
    M --> N[Stage 2 complete]
```

The diagram shows Crossfire's Full mode. Quick mode handles simple decisions; Blocked mode identifies missing evidence without staging a debate.

## Install

Crossfire, Domain Language, Pragmatic Engineering, and PR Feedback require a Claude Code or Codex host that supports skills. For Crossfire, real isolated subagents are preferred; when they are unavailable, the skill requires disclosure that its perspectives are simulated in one context. Domain Language and Pragmatic Engineering have no helper runtime or second-provider CLI requirement.

AI ping pong additionally requires:

- Python 3.9 or later; the helper uses only the standard library.
- Both `claude` and `codex` on `PATH`, authenticated through their normal CLI login flows.
- Access to the selected models. The default Claude model requires Claude Code 2.1.280 or later.
- A POSIX environment. Live CLI checks have been run on macOS; native Windows support has not been validated.

Release Notes is the existing Decipher-specific workflow. It requires an authorized Decipher checkout and GitHub access through `gh`, Python 3.9+, and, for screenshots, Node.js, `@playwright/test`, Chrome, and the developer's running frontend with its normal local environment configuration. Cropping uses macOS `sips` or Pillow. Its repository, stage URL, domain terminology, and dev-login flow need adaptation before use with another project.

PR Feedback requires Pragmatic Engineering and Draft Message installed beside it, `gh` signed in as the account that should post the comments, and Python 3.9 or later; its helpers use only the standard library.

Draft Message uses Python 3.9 or later for its voice lint, which uses only the standard library.

User Flows requires Node.js 18 or later. To walk the UI and render diagrams, its helpers use the Playwright or Puppeteer the mapped project already has, or one you point them at; Playwright falls back to an installed Chrome. Mermaid comes from the project or, failing that, from jsDelivr. The skill installs nothing itself.

Code Simplify and Performance Optimization have no helper runtime. Performance Optimization runs whatever measurement tools fit the surface (`hyperfine`, `autocannon`, Lighthouse through `npx`, the project's database client) and asks you for a running URL rather than starting servers. Web Performance Audit needs Performance Optimization installed beside it and, in Claude Code, its `web-performance-auditor` subagent registered (see below); Deep mode needs Chrome for Lighthouse or a Chrome DevTools MCP server. On Vercel projects, the Vercel CLI (signed in, project linked) adds CDN and Speed Insights data, and Vercel's plugin skills (`react-best-practices` and others) add rule-level detail; both are optional. Constraints needs Node.js 18 or later and git for its floor guard; the tools for each quality dimension are installed in the target project only when you pick that dimension.

Clone this repository and register its skill directories:

```sh
(
set -eu
git clone https://github.com/pixel-perfectionist/agent-skills.git
cd agent-skills

mkdir -p "$HOME/.agents/skills" "$HOME/.claude/skills"
for skill_name in crossfire ai-ping-pong domain-language pragmatic-engineering pr-feedback draft-message release-notes user-flows code-simplify performance-optimization webperf constraints; do
  for skills_directory in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    skill_target="$skills_directory/$skill_name"
    if [ -e "$skill_target" ] || [ -L "$skill_target" ]; then
      printf 'Keeping existing skill: %s\n' "$skill_target"
    else
      ln -s "$PWD/skills/$skill_name" "$skill_target"
    fi
  done
done

# Claude Code subagent used by Web Performance Audit
mkdir -p "$HOME/.claude/agents"
agent_target="$HOME/.claude/agents/web-performance-auditor.md"
if [ -e "$agent_target" ] || [ -L "$agent_target" ]; then
  printf 'Keeping existing agent: %s\n' "$agent_target"
else
  ln -s "$PWD/skills/webperf/agents/web-performance-auditor.md" "$agent_target"
fi
)
```

Keep the clone at that location while using these links. The commands skip existing skills and agents with the same names; inspect and back up those before replacing them. In particular, earlier copies of `code-simplification`, `constraint-driven-development`, or `/code-simplify`, `/webperf`, and `/constraints` command files from the original pack overlap with the adapted skills; remove them so each command has one definition. Start a new host session if the skills are not discovered immediately.

For CLI setup, see the [Codex CLI documentation](https://developers.openai.com/codex/cli/) and [Claude Code setup documentation](https://code.claude.com/docs/en/setup).

## Use

Ask Crossfire to review a concrete decision, idea, or plan:

```text
# In Claude Code
/crossfire Should we migrate project metadata from object storage to PostgreSQL?

# In Codex
$crossfire Should we migrate project metadata from object storage to PostgreSQL?
```

Review the synthesis. When you want the second stage, send a new message:

```text
AI ping pong
```

You can also use `/ai-ping-pong` in Claude Code or `$ai-ping-pong` in Codex. The host uses the agreed plan from the conversation, or asks which plan you mean if the target is ambiguous.

The natural-language trigger is handled by the host's skill selection and instructions. This package does not install a shell command or register an event hook.

**This reviews and revises plan text. Approval does not execute the plan or authorize deployment.**

## Domain Language

Keep business conversations and code speaking the same language. The skill can establish a glossary, apply accepted definitions during a feature change, or audit terminology drift. It reuses existing domain sources, distinguishes meanings within their contexts, and retains explicit mappings for public or persisted names that need compatibility.

```text
# In Claude Code
/domain-language Establish a shared glossary from our accepted product requirements.

# In Codex
$domain-language Audit this feature against our domain glossary.
```

When establishing the workflow, it adds concise glossary links to the project's existing agent instructions. Audit requests produce findings without edits. Unresolved business rules remain open questions, and creating a glossary does not imply a repository-wide rename. See the [skill](skills/domain-language/SKILL.md) and [glossary guide with DDD references](skills/domain-language/references/glossary-and-adoption.md).

## Pragmatic Engineering

Apply a practical engineering style to TypeScript and JavaScript changes: clear contracts, validated input, explicit failure behavior, and the smallest design that fully solves the problem. The current project's conventions and runtime constraints take precedence. No particular library, runner, architecture, or JavaScript-to-TypeScript migration is required.

```text
# In Claude Code
/pragmatic-engineering Implement this change using the project's existing conventions.

# In Codex
$pragmatic-engineering Review this change for correctness and unnecessary complexity.
```

Invoke the skill explicitly; ordinary coding and review requests do not activate it. Claude Code frontmatter and Codex discovery metadata both disable automatic invocation. The [core guidance](skills/pragmatic-engineering/SKILL.md) covers everyday work, while the [architecture reference](skills/pragmatic-engineering/references/architecture.md) describes optional patterns and their limits. Invoking the style does not by itself authorize commits, deployment, or publication.

## PR Feedback

Review a teammate's pull request and leave feedback that reads like you wrote it. The skill reviews with Pragmatic Engineering, checks each finding before raising it (tests, failing CI, the running UI), and drafts short, plain comments: one point each, with a reason and a concrete ask.

```text
# In Claude Code
/pr-feedback Review #42 and #45 and draft comments.

# In Codex
$pr-feedback Review #42 and #45 and draft comments.
```

**Nothing is posted until you approve the exact text.** The skill shows every comment with its location, the account that will post it, and the timing. After approval, the helper posts plain comments one at a time with random 3–7 minute gaps, stops if the author pushes new commits, and confirms each comment on GitHub. It never approves, requests changes, or resolves threads unless you ask.

When a pull request changes what people see, the skill renders every changed state at the base and at the head, light and dark, with the same data, and builds one HTML gallery: before and after side by side, a contents list that marks the shots showing a problem, and every image embedded, so the file opens anywhere. It lands in `~/Downloads/pr-review-<repo>-<numbers>/` with the images beside it. Say "no screenshots" to skip it, or "screenshots only" to get just the gallery.

Invoking PR Feedback counts as asking for Pragmatic Engineering, so it reads that skill directly even though Pragmatic Engineering is otherwise explicit-only. Comments follow the shared voice in [Draft Message](skills/draft-message/references/voice.md) plus the review patterns in [its own voice guide](skills/pr-feedback/references/voice.md); replace the examples with your own comments to match how you write.

## Draft Message

Draft a message you will send yourself: a Teams or Slack reply, an email, a note to your manager, or a pull request title and description. It writes in Russian or English, short and plain, with the point first.

```text
# In Claude Code
/draft-message Reply to Sam that I'll look at the export bug tomorrow.

# In Codex
$draft-message Write my manager a note that the release moves to Wednesday.
```

It shows one draft in a copyable block and never sends it. The [voice guide](skills/draft-message/references/voice.md) holds the rules, including the sentence shapes that make text read as generated, collected from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing). Before showing a draft, the skill runs `scripts/voice_lint.py` on it. PR Feedback uses the same voice and the same lint for review comments.

## Release Notes

Prepare a short release digest for the business and product team, ordered by user impact. The imported skill collects merged PRs for a date range (the last seven days by default), verifies consequential claims, captures stage-data screenshots through the developer's existing local frontend, and bundles a single HTML file with embedded images and a collapsed PR appendix.

```text
# In Claude Code, from a Decipher checkout
/release-notes last week

# In Codex, from a Decipher checkout
$release-notes last week
```

The [procedure](skills/release-notes/SKILL.md), [content guide](skills/release-notes/references/content-guide.md), [research handoff](skills/release-notes/references/agent-prompt.md), template, and scripts retain the existing workflow. The import adds Codex metadata and normalizes description placeholders for skill validation. This is a project-specific profile, not a generic release-notes generator. It includes a paste-ready Teams message.

The source workflow names Claude tools such as Explore agents, Read, and SendUserFile. In Codex, use available isolated subagents, image inspection, and a local file link or attachment for those operations. Codex metadata keeps invocation explicit-only. Runtime adaptation to another project remains separate from this import.

## User Flows

Map what people actually do in a product: where they start, what they press, what opens, and what they end up with. The skill reads the project's own specification, routes, API and tests, walks the running UI with a headless browser, and writes a `USER-FLOWS.md` with an actor map, a site map, and one Mermaid diagram per journey. A coverage table then sets each journey against the tests that protect it today and marks the critical user journeys (P0) a pre-release regression suite has to walk.

```text
# In Claude Code
/user-flows Map the user flows of this app and what our tests must cover before we ship.

# In Codex
$user-flows Map the user flows of this app and what our tests must cover before we ship.
```

It asks which surfaces to cover and where the document goes before writing anything. Journeys are named the way a user would say them and start from every entry point. Inconsistencies found on the way are recorded as open questions, not fixed, and the skill does not write the tests. A site behind single sign-on is not scraped; the report says what was walked and what was only read from code. See the [procedure](skills/user-flows/SKILL.md), the [document template](skills/user-flows/references/document-template.md), and the [helper scripts](skills/user-flows/references/scripts.md).

## Adapted skills

Code Simplify, Performance Optimization, Web Performance Audit, and Constraints are adapted from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (MIT, © 2025 Addy Osmani). Each folder carries the MIT license with the original copyright notice. The originals are written to work with any coding agent; these versions are rewritten for Claude Code, on the principle that a skill should add what the model does not already do rather than restate what it does:

- **Cut:** textbook examples and checklists the model already applies, and points repeated across "rationalizations", "red flags", and "verification" sections. Each rule is now stated once, with its reason.
- **Fixed:** instructions that conflicted with Claude Code's defaults (committing after each step, splitting refactors into separate pull requests), references to skills and commands from the original pack that do not exist here, and outdated tools (Time to Interactive, `bundlesize`).
- **Added:** measurements the agent runs itself instead of asking a person to click through a profiler; a read-only subagent for audits; Claude Code hooks and a permission rule that enforce the quality bar during the session; and the floor guard as a tested script with a hook mode that matches Claude Code's exit-code contract.

Parts that rely on Claude Code features are marked in each skill. In Codex, the written guidance and scripts still apply; hooks, permission rules, and subagent forking do not.

### Code Simplify

```text
# In Claude Code
/code-simplify src/billing

# In Codex
$code-simplify Simplify the code changed on this branch without changing behavior.
```

A behavior-preserving pass over the current changes or a given scope. Before removing code it checks callers and the history of those lines; a test that would need to change counts as a behavior change and stops the edit; uncovered code gets a characterization test or only tool-verified transformations. It complements Claude Code's built-in `/simplify` and is explicit-only, so ordinary refactoring requests do not activate it. See the [skill](skills/code-simplify/SKILL.md).

### Performance Optimization

Activates on performance work: a budget, a reported slowdown, slow queries, cache or pool trouble. The [skill](skills/performance-optimization/SKILL.md) holds the measure, change one thing, re-measure, keep-or-revert loop and the non-obvious rules (query plans before indexes, cache keys that include the viewer, pool exhaustion signatures). Worked fixes are in [optimization patterns](skills/performance-optimization/references/optimization-patterns.md) and the per-area audit list in the [checklist](skills/performance-optimization/references/performance-checklist.md).

For Next.js, React, and Vercel projects it also loads a [stack profile](skills/performance-optimization/references/nextjs-vercel.md), checked against Next.js 16.4 and React 19. The profile adds that stack's measurements: Turbopack bundle snapshots with `next analyze export`, `x-vercel-cache` results, `vercel metrics`, and Speed Insights field data. It also covers the culprits that matter at audit level, such as nonce-based CSP forcing every page dynamic, a broad `proxy.ts` matcher, `'use client'` high in the tree, and `priority` deprecated on `next/image`. For code-level rules it defers to Vercel's `react-best-practices` and `next-bundle-optimizer` skills by rule ID rather than copying them.

### Web Performance Audit

```text
# In Claude Code
/webperf http://localhost:3000 report.json

# In Codex
$webperf Audit this app's performance.
```

In Claude Code the skill forks into the [`web-performance-auditor`](skills/webperf/agents/web-performance-auditor.md) subagent, which cannot edit files and preloads Performance Optimization. It fills the scorecard only from measured data, labeled lab or field, and otherwise marks it `not measured` and tags findings as potential impact. It does not start your app: give it a URL that answers or Lighthouse, PageSpeed Insights, CrUX, or trace files. See the [skill](skills/webperf/SKILL.md).

### Constraints

```text
# In Claude Code
/constraints
/constraints check
/constraints guard
/constraints ratchet

# In Codex
$constraints Set up a quality bar for this repository.
```

Setup detects the stack, asks at most four questions with defaults, writes `CONSTRAINTS.md`, installs the de facto tool for each chosen dimension, and wires Claude Code: `@CONSTRAINTS.md` imported from CLAUDE.md, fast checks after each edit, the floor guard when Claude finishes a turn, and an `ask` rule so Claude cannot change the bar without your approval. See the [skill](skills/constraints/SKILL.md) and the [floor guard reference](skills/constraints/references/floor-guard.md).

## Third-party skills

Color Expert is an unmodified copy of [meodai/skill.color-expert](https://github.com/meodai/skill.color-expert) by meodai, kept here so one clone carries it to a new machine. Its original materials are licensed under CC BY 4.0; see the folder's [LICENSE](skills/color-expert/LICENSE). The files under `references/` are based on third-party sources that keep their own authors' rights and are not relicensed; see [THIRD_PARTY_NOTICES.md](skills/color-expert/THIRD_PARTY_NOTICES.md). For the current version, install from the author's repository.

## AI ping pong models and reasoning

| Side | Default model ID | How the review runs |
| --- | --- | --- |
| Claude Opus 5.5 | `claude-opus-5-5` | Claude Code host or `claude -p` |
| GPT-6 Astra | `gpt-6-astra` | Codex host or `codex exec` |

The skill uses your **active reasoning selection** and records its source. It does not infer that selection from a saved global default. If the host cannot read it, it asks once before making model calls.

The bridge passes `low`, `medium`, `high`, `xhigh`, and `max` unchanged. Codex `ultra` maps to Claude `max`, with that mapping disclosed. These names do not imply equivalent computation across providers. Rejected model or effort settings leave the review unapproved; there is no silent fallback.

You can explicitly choose different exact model IDs. A host can approve its own side only when its actual model matches that selection. Otherwise, the host requests that model's review through its CLI too.

## What AI ping pong approval means

Each review receives the full Brief, plan, evidence, unresolved objections, and responses. The helper hashes the entire packet and assigns a fresh request ID. A change to any of those fields invalidates earlier approvals.

A review returns one of three verdicts:

- **`approve`** — no required changes or missing evidence remain in that review.
- **`revise`** — actionable objections need a response.
- **`needs_evidence`** — the reviewer identifies information needed to assess the plan.

The host owns revisions and orchestration; the Python helper performs one CLI review per invocation and validates the final pair of records. CLI workers do not start nested debates. The loop has **no preset round limit**, but a user stop, missing evidence, or an operational failure leaves it unapproved. The default timeout of 900 seconds applies to one CLI call.

The final check requires two explicit approvals for the same packet, distinct request IDs, the selected models and reasoning setting, and at least one CLI review. Artifacts retain the requests, raw responses, invocation metadata, and validated verdicts.

Model identity is reported according to the available evidence: Claude responses must confirm the model through usage metadata; Codex records `requested_only` if runtime model telemetry is absent. A host approval is an agent-authored attestation, not a provider-signed certificate. See the [CLI bridge reference](skills/ai-ping-pong/references/cli-bridge.md) for the full contract.

## Related research

Crossfire and AI ping pong are practical workflows informed by related research, **not reproductions of the cited algorithms**. The studies evaluate different models and tasks. This project has not measured planning-quality improvements for its selected model pair. Domain Language's DDD sources are listed in its [glossary guide](skills/domain-language/references/glossary-and-adoption.md#ddd-foundations).

| Research | Connection to this project | Important distinction |
| --- | --- | --- |
| [Multiagent Debate — Du et al., ICML 2024](https://proceedings.mlr.press/v235/du24e.html) | Independent initial responses followed by peer critique. | Its reasoning and factuality experiments do not establish software-plan correctness. |
| [ReConcile — Chen et al., ACL 2024](https://aclanthology.org/2024.acl-long.381/) | Review across different model providers. | ReConcile also uses confidence-weighted voting; Crossfire does not vote. |
| [Divergent Thinking through Multi-Agent Debate — Liang et al., EMNLP 2024](https://aclanthology.org/2024.emnlp-main.992/) | Opposing perspectives and an assessment of their arguments. | Forced disagreement and additional participants are not consistently beneficial. |
| [Self-Refine — Madaan et al., NeurIPS 2023](https://papers.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html) | Actionable feedback followed by revision. | It studies one model refining its output, with bounded iterations. |
| [Reflexion — Shinn et al., NeurIPS 2023](https://papers.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html) | Carrying feedback forward into later attempts. | Many evaluated tasks provide correctness signals that open-ended plans lack. |
| [CRITIC — Gou et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/fef126561bbf9d4467dbb8d27334b8fe-Abstract-Conference.html) | Treating evidence as essential to useful correction. | CRITIC verifies with external tools; our constrained reviewers assess supplied evidence. |
| [LLMs Cannot Self-Correct Reasoning Yet — Huang et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/8b4add8b0aa8749d80a34ca5d941c355-Abstract-Conference.html) | A reason to preserve a missing-evidence outcome. | Its negative findings concern tested settings, not every model or feedback method. |
| [Should we be going MAD? — Smit et al., ICML 2024](https://proceedings.mlr.press/v235/smit24a.html) | A reason to evaluate against simpler review methods. | Debate performance depends on the task, prompts, and configuration. |
| [CONSENSAGENT — Pitre et al., Findings of ACL 2025](https://aclanthology.org/2025.findings-acl.1141/) | A reason to preserve substantive objections and avoid pressure to agree. | Consensus can reflect copying or sycophancy rather than correction. |

The [research notes](docs/research.md) provide full titles, publication links, findings, and the limits of each connection.

## Limits and data flow

Two models approving the same packet means the review condition passed. **It does not establish that the plan is correct.** Separate contexts do not make model errors statistically independent. Models can share a mistaken assumption, overlook a requirement, or persuade each other to accept a flawed plan.

The uncapped loop is a workflow choice, not a result validated by these papers. It can consume substantial time and tokens, and convergence is not guaranteed. Evidence gaps require evidence; repeating a review cannot substitute for it.

AI ping pong sends the packet to the selected providers through your authenticated CLIs. Include only the material needed for the review. Keep private run artifacts outside tracked project files. Reviewer calls use isolated working directories and constrained capabilities; these controls are not a universal security sandbox or a guarantee about all managed platform tools.

## Validation and development

The helper has 33 automated tests covering packet integrity, stale approvals, model and effort records, malformed results, CLI failures, recursion prevention, argument handling, and timeout cleanup.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s skills/ai-ping-pong/scripts -p 'test_cross_review.py'
```

Live checks on macOS used Claude Code 2.1.283 and Codex CLI 0.157.1. Both CLI paths returned approvals for the same small test packet, and the combined validation passed. Those checks verify transport and the approval protocol, not the quality of real-world planning. Compatibility with other CLI versions has not been established; unsupported flags fail visibly.

The PR Feedback helpers have 25 offline tests. Twenty-one cover the poster: plan validation, diff anchors, the voice checks, and the posting loop's order, delays, resume, duplicate, dry-run, and stop-on-push behavior. Four cover the gallery builder: embedded images, escaped text, copied files, order, and refusing a missing image or a malformed line before writing anything. They make no GitHub requests.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s skills/pr-feedback/scripts -p 'test_*.py'
```

The Draft Message voice lint has 5 offline tests: each sentence shape it warns about, the Russian checks, the errors (dashes, emoji, AI attribution), plain wording that must pass, and the exit code.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s skills/draft-message/scripts -p 'test_*.py'
```

The User Flows helpers have 8 offline tests covering label matching, step validation, Mermaid extraction, and argument parsing. Both scripts were also run against a live local app through Puppeteer and through Playwright with Chrome.

```sh
node --test skills/user-flows/scripts/flows.test.mjs
```

The Constraints floor guard has 11 offline tests that build throwaway git repositories and cover each detection, the exemption for prose files and the guard's own source, threshold loosening and tightening, and both exit-code modes, including the `stop_hook_active` retry path.

```sh
node --test skills/constraints/scripts/floor-guard.test.mjs
```

```text
skills/
  crossfire/
    SKILL.md                 Council procedure and reviewer handoffs
    agents/openai.yaml       Codex discovery metadata
  ai-ping-pong/
    SKILL.md                 Explicitly requested second-stage loop
    agents/openai.yaml       Codex discovery metadata
    references/cli-bridge.md CLI protocol and model-selection rules
    scripts/cross_review.py One-call bridge and approval checker
    scripts/test_cross_review.py
  domain-language/
    SKILL.md                 Establish, apply, or audit shared domain language
    agents/openai.yaml       Codex discovery metadata
    references/glossary-and-adoption.md
  pragmatic-engineering/
    SKILL.md                 Explicitly requested TypeScript/JavaScript style
    agents/openai.yaml       Explicit-only Codex discovery metadata
    references/architecture.md
  pr-feedback/
    SKILL.md                 Review, approve, then post pull request comments
    agents/openai.yaml       Codex discovery metadata
    references/voice.md      Comment style with examples
    scripts/post_review_comments.py  Validate, post with delays, and check comments
    scripts/test_post_review_comments.py
    scripts/build_gallery.py  Before-and-after screenshot gallery in one HTML file
    scripts/test_build_gallery.py
  draft-message/
    SKILL.md                 Draft messages in your voice, never send them
    agents/openai.yaml       Codex discovery metadata
    references/voice.md      The shared voice, also used by PR Feedback
    scripts/voice_lint.py    Flag dashes, filler and generated-sounding shapes
    scripts/test_voice_lint.py
  release-notes/
    SKILL.md                 Existing Decipher release-notes workflow
    agents/openai.yaml       Explicit-only Codex discovery metadata
    assets/template.html    Business-facing HTML page template
    references/agent-prompt.md
    references/content-guide.md
    scripts/build.py         Appendix, image crop, and HTML bundle helpers
    scripts/run.mjs          Playwright screenshot job runner
  user-flows/
    SKILL.md                 Map user journeys and the tests that protect them
    agents/openai.yaml       Codex discovery metadata
    references/document-template.md
    references/research-prompts.md
    references/scripts.md    Helper usage
    scripts/walk_ui.mjs      Walk a running app and list what can be acted on
    scripts/check_mermaid.mjs  Render every Mermaid block and fail on errors
    scripts/lib/             Browser adapter and pure helpers
    scripts/flows.test.mjs
  code-simplify/
    SKILL.md                 Explicitly requested behavior-preserving simplification
    LICENSE                  MIT, original and adaptation notices
    agents/openai.yaml       Explicit-only Codex discovery metadata
  performance-optimization/
    SKILL.md                 Measure, change one thing, keep or revert
    LICENSE
    agents/openai.yaml       Codex discovery metadata
    references/optimization-patterns.md
    references/performance-checklist.md
    references/nextjs-vercel.md  Stack profile for Next.js, React, and Vercel
  webperf/
    SKILL.md                 Forks the audit into the auditor subagent
    LICENSE
    agents/openai.yaml       Codex discovery metadata
    agents/web-performance-auditor.md  Claude Code subagent (link into ~/.claude/agents)
  constraints/
    SKILL.md                 Set up, check, guard, and ratchet the quality bar
    LICENSE
    agents/openai.yaml       Codex discovery metadata
    references/setup.md      CONSTRAINTS.md template, defaults, and tools by dimension
    references/floor-guard.md  Guard contract, exit codes, and adaptation
    scripts/floor-guard.mjs  Diff-scoped floor guard with a Claude Code hook mode
    scripts/floor-guard.test.mjs
docs/
  research.md                Annotated research references
```
