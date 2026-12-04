# Plan

2026-12-05. The product: [PROPOSAL.md](PROPOSAL.md). The sources: [RESEARCH.md](RESEARCH.md).

> **Changed by the second research round.** The steps in section 2 are no
> longer the start. First comes the test in [VERDICT.md](VERDICT.md) section 5:
> the mockup ([MOCKUP_PLAN.md](MOCKUP_PLAN.md)), then four weeks of a weekly
> lesson written by hand. If that passes, the build order is: the fact bank and
> its check, the weekly lesson, the reader test for any text, and the course
> (steps 2 to 10 below) last. Sections 1, 3, 4 and 5 still hold.

## 1. The owner's decisions before building

| # | Decision | Recommendation |
|---|---|---|
| 1 | The name. "code-to-tutorial" is close to the existing "codebase-to-course" | Keep it as the working name; pick the public name before the first release |
| 2 | Licence | MIT, as nearly every project in this field |
| 3 | Public from the start, or private until v0.1 works | Private until step 10, then public with scores in the README |
| 4 | The first graph engine | graphify: already installed here, no tokens for code, about 40 languages |
| 5 | Build beside Understand-Anything or on it | Beside it, with an adapter that could read its graph later |
| 6 | Who are the three to five real readers for step 8 | The owner names them; at least one who is not a developer |
| 7 | Which models write and which check | A cheaper model writes, the strongest checks and judges, as in carbitrage's content flow |

Nothing below waits for 1, 3 or 5. Step 1 needs 2 and 4. Step 8 needs 6.

## 2. Steps to the first version

Each step ends with something that can be looked at or measured. The reader's
side is settled before the expensive agent work starts.

| Step | What | Done when |
|---|---|---|
| 1 | **The repo as a plugin.** Manifest, marketplace file, one skill that only says hello. The plugin docs of the installed Claude Code version are read first | The skill runs in carbitrage, installed from this folder |
| 2 | **The course format and the viewer, by hand.** Three lessons about carbitrage written by hand in the format: one of step 0, one area, one journey. The viewer draws them: ladder, lesson, quiz, cards, map, role switch, progress, games switch | The owner takes the three lessons on a phone and on a laptop, opened from a folder and from a local server. The format is frozen as version 1 |
| 3 | **Scan and map.** The scan script, the graphify adapter, the fallback without an engine, the mapper agent | On carbitrage the map has 10 to 20 parts and the owner changes fewer than a third of them. Time and tokens are written down |
| 4 | **Wizard and outline.** The four questions, the conditional ones, `config.toml`, the outline with its estimate | The owner gets from the command to an approved outline in a few minutes without reading a manual |
| 5 | **Writers and rules.** The lesson writer, the validate script (layer 1), assemble | A full course of carbitrage opens; every rule passes |
| 6 | **The measurement.** Claim checker, coverage, quiz solver, exam writer with its filter, four reader agents, the score script, the report | The first Course F1, exam scores with their spread, and cost. Targets are set from these |
| 7 | **The fix loop, the review list, the open questions** | A second build scores higher than the first on the hidden half of the exam, or the report says why not |
| 8 | **Real readers.** Three to five people take steps 0 and 1 and the exam. The owner reviews every lesson | Success points 3, 4 and 5 of the proposal are written down with their results |
| 9 | **Update.** The status script, `tutorial-update`, "what's new", `tutorial-ask` | After a week of carbitrage commits, an update touches only stale lessons; its cost is compared with the full build |
| 10 | **Two more repos**, then the release. One Spring Boot application and one repo in Go or TypeScript, each pinned to a commit | What was carbitrage-specific is found and removed. v0.1 is tagged |

Framework and library code is written from the documentation of the version in
use, as in carbitrage: the plugin and skill docs, the viewer's libraries, the
card scheduler.

## 3. How the tool itself is tested

Ordinary tests cover the scripts. The agents' work needs three more kinds. All
four run before a release, and a change to a prompt must not lower them.

| Test | What it is | What it catches |
|---|---|---|
| **Script tests** | Ordinary unit tests of scan, status, validate, assemble, score | Bugs in fixed code |
| **The made-up repo** | A small invented project (about 30 files, three areas, two decision records) with an answer sheet: its core list and its facts. It holds traps: a doc that contradicts the code, a file with a fake secret, a dead module, a "why" nobody wrote down | Whether the build covers the core, refuses the false fact, leaves the secret alone and says "not documented". No model has seen this repo, so nothing is known by heart. (The same idea as carbitrage's synthetic data with planted truth.) |
| **Planted errors** | A good course with errors put in on purpose: five false statements, one core lesson removed, two quiz questions anyone can guess, one term used before it is explained | Whether the checker finds them. This is the checker's own recall: without it the scores mean nothing |
| **Pinned real repos** | Six to eight public repos of different shapes, each at one commit; the scores are kept per release | Whether the tool works beyond its first repo, and whether a change made it worse |

Skills that hold a hard rule ("never guess a reason", "never read a secret")
also get a pressure test in the manner of superpowers: a scenario that tempts
the agent to break the rule, run with and without the skill.

Where Claude Code's own `claude plugin eval` fits (cases run with and without
the plugin, three times each), it is used instead of a harness of our own.

## 4. The scale program

| Version | Theme | Holds |
|---|---|---|
| **v0.1** | One repo, one agent | Section 2 above |
| **v0.2** | More repos | The pinned set to eight: a Spring Boot app, a Go service, a TypeScript web app, a Python library, a monorepo with workspaces, a data pipeline repo, one famous repo (to measure how much the model already knows), one little-known repo. Copilot CLI tested. Install with `npx skills add`. Scores in the README |
| **v0.3** | Teams | Updates in CI and on a schedule. Feedback issues read by the update. Team sync of progress with one backend and a team view. The local chat server, after the terms check. A course of courses for a large monorepo. Neighbour repos |
| **v0.4** | Wider | Courses on chosen dependencies with the cost screen. General technology primers, marked. A second graph engine. Notebooks, infrastructure-only repos, docs-only repos. More languages of one course |
| **Later** | A hosted product, or the "code fellow" direction | Only if the course has proved itself: a chat in the page for everyone, an organisation's dashboard, advice on the code |

**What decides the order in v0.2.** The repos people have: by contributors,
TypeScript, Python and JavaScript lead GitHub (a search result's summary of
Octoverse 2026, not read on its page); Java and Go are added because
large company systems are written in them. The graph engine already covers
about 40 languages, so what a new language costs is mostly in the scan: how its
projects are started and where its packages are declared.

## 5. What is not known yet

| Unknown | Found out in |
|---|---|
| What a build costs in tokens and time | Steps 3, 5 and 6 |
| Whether 405 graph communities reduce to a map the owner accepts | Step 3 |
| How much the scores move between runs | Step 6 |
| Whether the reader agents' results match real readers' | Step 8 |
| Whether a script may drive a person's own subscription login | Before v0.3: read Anthropic's terms, ask if they do not say |
| Whether Copilot reads a Claude plugin manifest or needs its own | v0.2 |
| How good graphify's graph is on Java and Go | Step 10 |
