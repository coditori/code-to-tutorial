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
work, at a chosen depth, kept per project, with a profile and badges.

The first course was built the same day, on a real repository: 19 lessons and
one weekly lesson, 703 statements each with a quote from the repo, checked by
a second agent ([docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md),
section 7). The build was run by hand from the steps in
`skills/tutorial-build/SKILL.md`; it is not yet a plugin that installs.

```bash
python3 scripts/scan.py <repo> --dir <folder>        # what the repo holds; with a map, what each part is
python3 scripts/validate.py <repo> --dir <folder>    # the format's rules; every quote looked up in its file
python3 scripts/assemble.py <repo> --dir <folder>    # site/index.html + data.js, REPORT.md, OPEN_QUESTIONS.md
node tests/viewer_check.cjs [<folder>/site]          # every screen at six sizes (needs Playwright; PLAYWRIGHT=<path>)
```

Open `tests/fixtures/sample/` with `viewer/index.html` beside its `data.js`
to see the viewer on a small invented course, or `mockup/index.html` for the
first hand-written mockup.

| File | What it holds |
|---|---|
| [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) | The plugin's pieces, the build step by step, decisions, milestones, weak points, and the first run's results |
| [skills/tutorial-build/](skills/tutorial-build/) | The build's steps (`SKILL.md`) and the course format (`references/format.md`) |
| [agents/](agents/) | The lesson writer's and the claim checker's rules |
| [scripts/](scripts/) | `scan.py`, `validate.py`, `assemble.py`: standard library only, no model |
| [viewer/](viewer/) | The reader's side: one HTML file that reads a course's `data.js` |
| [tests/](tests/) | The viewer's check and its small test course |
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
