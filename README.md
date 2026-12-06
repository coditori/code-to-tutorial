# code-to-tutorial (working name)

An agent skill that turns a code repository into a course about that repository:
short lessons in a ladder, quizzes, word cards, a map of the parts drawn as a
graph (one arrow for each thing a part needs, the main parts first). A reader
stars the parts they want to learn about and asks for a lesson on them.
It checks the course against the code, tests it on reader agents, and keeps it
current as the code changes.

It runs inside the coding agent the user already has (Claude Code first, GitHub
Copilot second). It needs no extra API key and no server.

## Use it

You need Claude Code and `python3` (standard library only).

1. Add the plugin, once, from a shell:

   ```bash
   claude plugin marketplace add coditori/code-to-tutorial
   claude plugin install code-to-tutorial@code-to-tutorial
   ```

   The repository is private for now, so this needs git access to it. From
   a clone, give the clone's path instead of `coditori/code-to-tutorial`.

2. Start Claude Code in the repository you want a course about and type
   `/tutorial-build`. It scans the repository, asks four questions, shows
   the outline and the number of agents it will start, and waits for a yes.
   A full build starts many agents and takes a while. Everything it writes
   goes in `tutorial/` inside that repository; it changes no tracked file.

3. Open `tutorial/site/index.html` in a browser: that is the course.
   `tutorial/REPORT.md` says what was checked, and
   `tutorial/OPEN_QUESTIONS.md` lists what the build could not settle.

4. After that, `/learn` asks for one lesson (below). The long names
   `/code-to-tutorial:tutorial-build` and `/code-to-tutorial:learn` work
   too.

To look before installing: copy `viewer/index.html` next to
`tests/fixtures/sample/data.js` and open it in a browser. That is the viewer
on a small invented course.

## In other agent tools, with other models

There is no plugin per model. The tool is two skills in the open Agent
Skills format (`skills/*/SKILL.md`), four Python scripts and two rule files.
Whatever model the agent tool runs (GPT, Gemini, a local one) follows the
same files. What differs from tool to tool is only how it finds the skills.

The agent tool must be able to run `python3` and to start subagents: the
writers and the checkers each work in a fresh context.

**opencode.** Clone the repository and name its `skills` folder in
`~/.config/opencode/opencode.json`, or in one project's `opencode.json`:

```bash
git clone https://github.com/coditori/code-to-tutorial
```

```json
{ "skills": ["/full/path/to/code-to-tutorial/skills"] }
```

Pick the model with `/models`, then ask in words: "build a course about
this repository" loads `tutorial-build`, "teach me how X works" loads
`learn`. Keep the whole clone: the skills run the scripts beside them.

**Other tools that read Agent Skills** (Codex, Copilot CLI, Gemini CLI,
Cursor): clone it, then link `skills/tutorial-build` and `skills/learn`
into the tool's skills folder. Not tested yet. An installer that copies
only the two skill folders (`npx skills add`) does not work yet, because
the scripts live outside them.

What was tested, on 2026-12-06: opencode 2.4.4 with `gpt-5.3-codex` found
both skills, worked out the plugin's folder and ran the scan on a small
repository. A whole course has only been built with Claude in Claude Code;
how good a course another model writes is not known yet.

## Status

The owner decided on 2026-12-05 to build it for his own use first
([docs/DIRECTION.md](docs/DIRECTION.md)): lessons asked for or offered after
work, at a chosen depth, kept per project, with a profile and badges.

The first course was built the same day, on a real repository: 19 lessons and
one weekly lesson, 703 statements each with a quote from the repo, checked by
a second agent ([docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md),
section 7). The build was run by hand from the steps in
`skills/tutorial-build/SKILL.md`. The folder is now a plugin with a
manifest that `claude plugin validate` passes; it has not yet been installed
and run on a second repository.

## The scripts, for work on the tool itself

The skills run these; a reader of a course never has to.

```bash
python3 scripts/scan.py <repo> --dir <folder>        # what the repo holds; with a map, what each part is
python3 scripts/validate.py <repo> --dir <folder>    # the format's rules; every quote looked up in its file
python3 scripts/assemble.py <repo> --dir <folder>    # site/index.html + data.js, REPORT.md, OPEN_QUESTIONS.md
echo "question" | python3 scripts/learn.py find <repo> --question - --parts a,b --lesson <id> --depth normal   # which lesson answers a request
python3 scripts/learn.py extend|raise|drop <repo> --id <id>   # plan an extension, record it once written, drop an unfinished entry
node tests/viewer_check.cjs [<folder>/site]          # every screen at six sizes (needs Playwright; PLAYWRIGHT=<path>)
python3 -m unittest discover -s tests -p 'test_*.py' # the unit tests of learn.py, validate.py and assemble.py
```

## One lesson on request: `/learn`

```
/learn ["question"] [--lesson id] [--parts id,id] [--depth quick|normal|deep] [--quiz]
/learn teach me how a delivery day is worked out, deep, with a quiz
```

The course's "Ask for a lesson" screen prints the first form, with the
parts the reader starred on the map; a lesson's own "ask" line adds
`--lesson <id>`, so the question is about that lesson and its parts count
as asked. Free words work too. Sections of the asked parts' lessons rank
higher than other sections with the same words, and the asked lesson's own
come first. The depth is
normal and there is no quiz unless asked. `learn` finds the course, then
one of four things happens:

- a lesson already covers it: the agent names the lesson, its address in
  the viewer, its reading time and what in it is marked;
- sections match a question: the agent reads them and answers from them
  when their statements hold the answer;
- a lesson on request lacks the asked depth or the quiz: one writer extends
  it, a checker checks only what is new, and only then is the request
  recorded in the lesson (`learn.py raise`), so the files are valid at every
  step and a writer that fails leaves nothing to undo;
- nothing covers it: one writer writes a lesson on request, the validator
  and a fresh checker check it (at most two fix rounds, and again until
  nothing is "not checked"), a statement still wrong is taken out, and the
  site is assembled again.

The skill hands the reader's question to the scripts on standard input,
never in a command line, so nothing in it runs.

After a piece of work that changed how a part works, the agent may offer a
lesson on it once, with "not now" as an answer.

`mockup/index.html` is the first hand-written mockup.

| File | What it holds |
|---|---|
| [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) | The plugin's pieces, the build step by step, decisions, milestones, weak points, and the first run's results |
| [.claude-plugin/](.claude-plugin/) | The plugin's manifest and the marketplace file that lists it |
| [skills/tutorial-build/](skills/tutorial-build/) | The build's steps (`SKILL.md`) and the course format (`references/format.md`) |
| [skills/learn/](skills/learn/) | One lesson on request: find it, extend it or write it |
| [agents/](agents/) | The lesson writer's and the claim checker's rules |
| [scripts/](scripts/) | `scan.py`, `validate.py`, `assemble.py`, `learn.py`: standard library only, no model |
| [viewer/](viewer/) | The reader's side: one HTML file that reads a course's `data.js` |
| [tests/](tests/) | The viewer's check and its small test course; unit tests of the scripts on a small repository made in a temporary folder |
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
