# code-to-tutorial (working name)

An agent skill that turns a code repository into a course about that repository:
short lessons in a ladder, quizzes, word cards, a clickable map of the parts.
It checks the course against the code, tests it on reader agents, and keeps it
current as the code changes.

It runs inside the coding agent the user already has (Claude Code first, GitHub
Copilot second). It needs no extra API key and no server.

## Status

The owner decided on 2026-12-05 to build it for his own use first
([docs/DIRECTION.md](docs/DIRECTION.md)): lessons asked for or offered after
work, at a chosen depth, kept per project, with a profile and badges. A mockup
of the reader's side exists; no lesson is generated yet.

Open `mockup/index.html` in a browser (no server, no install).

| File | What it holds |
|---|---|
| [docs/DIRECTION.md](docs/DIRECTION.md) | **Read first.** The decision to build it, what the owner added, the order of work |
| [mockup/](mockup/) | The mockup (`index.html`) and the invented project it teaches (`TRUTH.md`) |
| [docs/VERDICT.md](docs/VERDICT.md) | How much of the idea exists (in percent), what does not exist, whether it is worth working on, and the test with its stop points |
| [docs/MOCKUP_PLAN.md](docs/MOCKUP_PLAN.md) | The first step: a hand-written HTML mockup about an invented project, and the test with five people |
| [docs/PROPOSAL.md](docs/PROPOSAL.md) | The product: who it is for, how it is used, how a course is built, checked and updated, what the first version holds |
| [docs/RESEARCH.md](docs/RESEARCH.md) | What exists already, what the research says, every source with a mark for how it was checked |
| [docs/PLAN.md](docs/PLAN.md) | The build steps for the first version, how the tool itself is tested, the scale program, the owner's open decisions |

## The first test repo

`carbitrage` (a used-car site with a front end, an API, a data pipeline, nightly
jobs and many decision records). It is only the first repo the tool is tried on.
Nothing in the tool may depend on it.
