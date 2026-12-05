# Implementation plan for the plugin (2026-12-05)

This plan follows [DIRECTION.md](DIRECTION.md). It was written together with
the first real run, on carbitrage, so each step below is either built and
used in that run or named as not built. The run's results are in section 7.

## 1. The pieces

```mermaid
flowchart LR
  subgraph plugin["The plugin (this repo)"]
    S["scripts/: scan, validate, assemble (no model)"]
    A["agents/: lesson writer, claim checker"]
    K["skills/: tutorial-build, later learn and tutorial-update"]
    V["viewer/: one HTML file, already built"]
  end
  subgraph target["The target repo's tutorial folder"]
    D["config, map, terms, outline"]
    L["lessons/, weeks/"]
    C["checks/"]
    W["site/index.html + data.js"]
  end
  K --> S
  K --> A
  S --> D
  A --> L
  A --> C
  S --> W
  V --> W
```

| Piece | What it is | State |
|---|---|---|
| `skills/tutorial-build/references/format.md` | The course format: every file an agent writes, every rule | Built, version 1 |
| `scripts/validate.py` | Checks a tutorial folder against the format without a model. Looks every evidence quote up in its file | Built |
| `scripts/scan.py` | Counts, languages, docs, git activity; with a map and a graphify graph, measures each part and compares the map's links with the code's | Built |
| `scripts/assemble.py` | Validates, merges lessons, weeks and verdicts, writes the site, `REPORT.md` and `OPEN_QUESTIONS.md` | Built |
| `agents/lesson-writer.md` | The writer's rules | Built, used by 7 writers |
| `agents/claim-checker.md` | The checker's rules | Built, used by 7 checkers and 3 second checkers |
| `viewer/index.html` | The reader's side, from the approved mockup, reading `data.js` | Built in the run |
| `tests/viewer_check.cjs`, `tests/fixtures/sample/` | Opens every screen of a course at six window sizes and two depths, walks a reader's tasks, fails on overflow, small targets, broken marks | Built in the run |
| `skills/tutorial-build/SKILL.md` | The steps the main agent follows | Written from the run; not yet run as a skill |
| `.claude-plugin/` | Manifest and marketplace file | Not built |
| `skills/learn/` | One lesson on request, at a depth | Not built |
| `skills/tutorial-update/` | The weekly lesson and re-checking | Not built |

Python scripts use the standard library only, so nothing is installed on the
user's computer. The viewer is one file with no build step.

## 2. The build, step by step

| # | Step | Who | Writes |
|---|---|---|---|
| 1 | **Scan** | `scan.py` | `scan.json`, a five-line summary |
| 2 | **Map** | the main agent, from the scan, the docs and the graph | `map.json`, `terms.json` |
| 3 | **Scan again with the map** | `scan.py` | Code outside the map; links the code shows and the map lacks |
| 4 | **Wizard** | the main agent asks four questions, each with a recommended answer | `config.json` |
| 5 | **Outline** | the main agent | `outline.json`: steps, lessons, a writer group and a reading list for each |
| 6 | **Write** | one lesson writer per group, in parallel, fresh context | `lessons/*.json`, `weeks/*.json`; each validates its own files |
| 7 | **Check** | claim checkers that did not write the lessons | `checks/*.json` |
| 8 | **Fix** | the writer of each lesson gets its verdicts back | lessons corrected, verdicts marked `resolved` |
| 9 | **Check again** | fresh checkers, only what was rewritten | `second` verdicts in `checks/*.json` |
| 10 | **Assemble** | `assemble.py` | `site/`, `REPORT.md`, `OPEN_QUESTIONS.md` |

Steps 8 and 9 repeat, at most three times. The first run did them once.
What is still not supported after the last round stays in the course with a
visible mark and the checker's note.

## 3. Decisions taken while building, and why

1. **Evidence is a quote, and a script looks it up.** The proposal said "a
   path and at most a name". A path alone lets a writer cite a file that does
   not say what the lesson says. A quote copied from the file is checked
   word for word by `validate.py`, with no model. It also solves staleness
   for free: when a file changes, the quotes that no longer stand in it name
   exactly the sections to look at again.
2. **Claims are written down per section.** Each section lists the one to
   four statements it makes. That is the fact bank of the verdict, kept
   inside the lessons: the checker judges claims, the report counts them,
   and later a reader exam can be written from them.
3. **Depth, not roles.** Level 1 and 2 carry no name from the code; the
   validator enforces it.
4. **JSON, not TOML or Markdown.** One parser in the standard library, one
   in the browser, and a writer cannot drift into free text.
5. **The first verdict is kept.** A fixed claim keeps its first verdict and
   gets `resolved`, so the report says how good the first draft was and does
   not claim a rewritten sentence was checked twice.
6. **Assemble refuses** when the validator finds an error or a claim called
   wrong is unresolved.
7. **The map's links are not the graph's links.** The code graph sees calls
   and imports. It cannot see one part reading what another wrote to a
   database, or asking it over HTTP. On carbitrage 16 of the map's links are
   of that kind. The map keeps "uses when it runs"; the graph is used to find
   code the map forgot and links it missed. Test files are left out: they
   link to everything.
8. **The output folder is a setting.** The default is `tutorial/`. Carbitrage
   keeps generated output under `docs/`, so there it is `docs/tutorial/`,
   kept out of git through `.git/info/exclude`: no tracked file was changed.
9. **Rules of one repo are data.** `config.json` holds `never_read` and
   `never_write` (patterns the validator rejects). Carbitrage's is the
   number-plate pattern.
10. **A rewritten statement is checked again** (added during the run). The
    first plan said a fixed claim is simply marked resolved. The run showed
    18 of 101 rewritten statements were still only partly true, so a
    rewritten statement counts as checked only after a second verdict.
11. **A section says what holds for it today.** `supported`, `rewritten`
    (changed, not checked again), `partly`, `not_found`, `wrong`. The viewer
    marks everything but `supported` and shows the checker's note.
12. **The viewer shuffles answer options** (added during the run). Writers
    put the right answer first in 76 of 84 one-answer questions. Position is
    the viewer's job, not the writer's.

## 4. Milestones

Each has a test that says it is done.

| # | Milestone | Done when | State |
|---|---|---|---|
| M0 | Format and validator | A good sample passes, a broken one fails on each broken rule | Used on 20 real files and 20 check files. No test of its own yet (M7) |
| M1 | First run by hand on carbitrage | A course of the whole repo opens from a folder, every quote verified, every claim checked once | Done (section 7) |
| M2 | Viewer from data | The headless check passes on the fixture and on the real course at six sizes | Done: 514 and 828 screens, 0 problems |
| M3 | **A plugin that installs** | `.claude-plugin/plugin.json` and `marketplace.json` written from the current docs; `claude plugin validate` passes; installed from this folder; `/tutorial-build` runs the ten steps on a second repo without help, asking the wizard through the question tool | Next |
| M4 | **`learn`: one lesson on request** | "teach me X, this deep" finds an existing lesson or writes one (writer, validator, checker, assemble) in one go; the offer after a piece of work is one question with "not now" | |
| M5 | **`tutorial-update`: the week and re-checking** | Run after new commits: broken quotes found by the validator, their sections rewritten and checked, one week file written, the site rebuilt. Tried by moving carbitrage's course from its commit to the newest (43 commits) | |
| M6 | Measurement | A reader exam written from the repo; reader agents take it with no course, with their depth's lessons and with the whole repo; the report shows precision (from the checks), coverage (parts and core facts with a lesson) and their harmonic mean, and the uplift of the course over no course | |
| M7 | Tests of the tool itself | Parcel Point as a small real repo with planted facts and traps; planted wrong claims that the checker must catch; unit tests of the three scripts; the viewer check in one command | |
| M8 | Profile | Google sign-in through Firebase as on the owner's other sites; lesson ids, scores and badges per person across projects; nothing of the code or the lessons leaves the repo | |
| M9 | Other agents, and publishing | The same skills as an Agent Skills folder for Copilot; a licence; the repo public if the owner decides so | |

M3 to M5 make the tool usable by the owner every week, which is the point of
[DIRECTION.md](DIRECTION.md). M6 and M7 say whether it can be trusted.

## 5. What is known to be weak

- **The checker is the same model family as the writer.** It has a fresh
  context and the files, but it may share blind spots. No statement of 703
  was called wrong; whether that is the writers' quality or the checker's
  limit is not known. Planted errors (M7) measure it.
- **One round is not enough, and three may not be either.** After one fix
  round 18 of 101 rewritten statements were still only partly true. The run
  stopped there on purpose and marks them.
- **Statements with "every", "never", "only".** Nearly all `partly` verdicts
  are a rule said without its exception. The writer's rules should say: name
  the exception or do not say "every".
- **Quiz questions.** 45 of 119 had a remark in the first check, 38 of them
  "can be guessed". The writer's rules need the checker's test: same length
  and kind of option, nothing general knowledge answers, no part name that
  gives it away.
- **Coverage is counted by parts, not by what matters.** A part with one
  thin lesson counts as covered.
- **No real reader has taken the course.** Everything measured so far is
  about truth and form, not about learning.
- **The term ladder is not enforced.** Writers worked in parallel; seven
  terms were defined in several lessons and were moved to the shared list
  by hand.
- **The validator reads the working tree**, not the checked-out commit. On
  carbitrage 4 quotes came from a file with uncommitted changes; all 4 also
  stand in the commit (checked by hand). It should read the commit.
- **The validator does not check** a week's minutes or its `updates`, nor
  the placeholder forms writers wanted (`<x>` is rejected as HTML).
- **Three quotes a section** is tight for four claims; writers dropped true
  detail to stay inside it. A claim that something is absent can carry no
  quote at all.
- **Not checked:** Safari, a real phone, a screen reader.

## 6. Open decisions for the owner

1. The name, and the licence (the proposal suggests MIT).
2. Which model writes and which checks. The first run used Opus for both.
3. Whether a course is committed to its repo or stays ignored.
4. Whether the weekly lesson is made by a schedule or only when asked.
5. Carbitrage's checkout was 43 commits behind when the course was built.
   Pull and run the update (M5), or build again.
6. Whether to run a second fix round on the 20 marked sections.
7. The weekly lesson holds 8 changes, the format's most. Its writer would
   swap in release 1.0.0 (what a breaking change now bumps) and the security
   round, for the Car Guide and the price model's age curve.

## 7. The first run: carbitrage, 2026-12-05

At commit 6715b484 (2026-12-02), in `docs/tutorial/`, kept out of git.
Wizard answers, chosen by the main agent: for everyone with a depth picker,
the whole repo, built up in layers, standard size, quizzes on, no lessons
about dependencies, one weekly lesson for the seven days before the commit.

**What was made**

| | |
|---|---|
| Parts on the map | 19 in 4 groups, each with a lesson |
| Lessons | 19 (1 overview, 11 about parts, 3 journeys, 3 rules and decisions, 1 working here) and 1 weekly lesson of 8 changes |
| Sections | 190 in lessons (84 text, 80 rule, 21 example, 5 "the repo does not say"), 17,801 words |
| Pictures | 13 flows, 5 tables, 1 map |
| Statements with evidence | 703 |
| Quiz questions | 119 (84 one answer, 15 tap the part, 15 put in order, 5 in the week) |
| Open questions for the owner | 20 |
| Site | one HTML file (72 KB) and `data.js` (557 KB) |

**What the checks found**

| Check | Result |
|---|---|
| Validator (no model) | Every quote found word for word in its file. 0 errors, 0 warnings |
| First check, 703 statements | 622 supported (88%), 81 partly, 0 wrong, 0 not found |
| First check, 119 questions | 74 without a remark; 38 can be guessed, 3 two right answers, 2 unclear, 1 wrong key, 1 not in the lesson |
| First check, section texts | 22 flagged: a fact in the text that no claim carries |
| Fix round | 101 statements and 47 questions rewritten by their writers. No writer disagreed with a verdict after checking the repo |
| Second check, the rewritten only | 83 of 101 statements supported, 18 partly; 41 of 47 questions without a remark |
| As the course stands | 178 of 198 sections supported, 20 marked "only partly confirmed" with the checker's note. 685 of 703 statements supported |
| Viewer check | 828 screens (6 window sizes, 2 depths) and a walk through every task: 0 problems |
| Forbidden text | No plate-like text, key, e-mail or address in any written file |

**What it cost** (subagent tokens as the harness reports them per run; a
resumed agent's figure may include its earlier context)

| Step | Agents | Tokens | Time each |
|---|---|---|---|
| Write | 7 | 1.54 M | 18 to 26 min |
| Check | 7 | 2.05 M | 10 to 14 min |
| Fix | 7 (the writers, resumed) | 1.93 M | 6 to 11 min |
| Check again | 3 | 0.86 M | 10 min |
| Viewer (once, for the plugin) | 1 | 0.52 M | 80 min |
| **Course alone** | | **6.4 M** | 62 min, each step run in parallel and started when the one before ended |

That is about 320,000 tokens a lesson. Checking and fixing cost three times
the writing.

**What the run found that was not asked for.** The writers and checkers
reported 54 places where carbitrage's documents, comments and code disagree,
and 8 rules that nothing enforces. They are in the target repo's
`docs/tutorial/FINDINGS.md`. A course builder reads everything with the
question "is this true"; that list may be worth as much as the course.

**What the run changed in the plugin**
- Answer options are shuffled by the viewer.
- Long words break in every text the viewer shows.
- A second verdict, a `rewritten` state and the checker's note on a marked
  section (format, validator, assembler, viewer).
- A lesson may name 8 parts (was 7).
- The report counts questions by their first verdict.
- A file quoted more than once in a section is numbered.
