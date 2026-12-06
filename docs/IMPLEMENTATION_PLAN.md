# Implementation plan for the plugin (2026-12-05)

This plan follows [DIRECTION.md](DIRECTION.md). It was written together with
the first real run, on carbitrage, so each step below is either built and
used in that run or named as not built. The run's results are in section 7.

## 1. The pieces

```mermaid
flowchart LR
  subgraph plugin["The plugin (this repo)"]
    S["scripts/: scan, validate, assemble, learn (no model)"]
    A["agents/: lesson writer, claim checker"]
    K["skills/: tutorial-build, learn; later tutorial-update"]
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
| `.claude-plugin/` | `plugin.json` (name, version 0.1.0, description, author) and `marketplace.json` (this folder as a local marketplace, one entry with source `./`) | Built; `claude plugin validate` and `--strict` pass. Not installed yet |
| `skills/learn/` | One lesson on request, at a depth (decision 15) | Written; not yet run as a skill |
| `scripts/learn.py` | `find` (the course folder, the lessons that cover a request, word matches for a question, unfinished entries, a verdict), `add` (a lesson on request in the outline; the question from standard input), `extend` (plans an extension, writes nothing), `raise` (records the depth or quiz once the lesson has it), `drop` (removes an entry whose lesson was never written) | Built, with unit tests |
| `tests/test_learn.py`, `tests/test_validate_asked.py`, `tests/test_request_rules.py`, `tests/course_kit.py` | Unit tests of `learn.py`, of the validator's rules for lessons on request, of the rules a review asked for (decision 15) and of `assemble.py`, on a small git repository made in a temporary folder | Built: 81 tests |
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
13. **The map is a graph, and its arrows carry the count** (owner,
    2026-12-05: "the map should be a graph ... with most important ones and
    number of dependencies should be obvious not by text or number but in
    edges"). The map page draws the parts in rows, a part above what it
    needs, one arrow per `needs` entry. It opens on the main parts (the half
    of the map with the most arrows) with every part one tap away. In the
    main view an arrow to a part that is left out is a short dashed arrow,
    so a part keeps all its arrows. A tapped part lights its own arrows and
    dims the rest. The viewer lays the graph out itself (rows by what needs
    what, an arrow that passes a row gets its own place in it, a circle of
    needs is drawn with one arrow upward); no library, so the course still
    opens from a folder. The list of parts by group, with each part's line,
    stays under the graph. The check holds it: one arrow for every need in
    both views, no part outside the graph or on another, and a tapped part
    lights exactly its arrows.
14. **A star on a part: "Want to learn"** (owner, 2026-12-05: a plus sign or
    a favourite button on the map that adds the topic to a list in local
    storage, which goes to the "What do you want to know" section). A part's
    sheet has a star toggle with the words "Want to learn"; a star with
    words, not a plus, because it shows on and off and can mark the part on
    the graph. The list is kept in this browser per project (`want` in the
    project's state, part ids in the order picked) and is not part of the
    course's files. The map page lists the starred parts with a button to
    Ask for a lesson. There they stand above the question field, each with
    a × to take it off; "Find or make" offers the lessons that cover those
    parts first, and the command carries them as `--parts <id>,<id>`, with
    or without a typed question. `learn` (M4) has to read `--parts`.
15. **A lesson on request** (M4). `/learn ["question"] [--lesson id]
    [--parts id,id] [--depth quick|normal|deep] [--quiz]`, or the same in
    free words; `--lesson` is the lesson the reader was reading (its parts
    count as asked when none are named; a lesson written from it records
    `"after": "<id>"` in `asked`);
    depth normal and no quiz by default. `learn.py find` decides what a
    script can: the course folder, the lessons that name each asked part
    (those that name it first first), what each lacks for the request (a
    level up to the depth, the quiz), and plain word matches for a
    question: the asked lesson's sections first, then by the word score,
    half again as high (at least 4 more) for a lesson on an asked part, and
    the best two matching sections of each asked part's own lesson (the
    lessons that name it first, else the one that names it earliest) are
    always among the hits, however low their score. Its verdict is `covered`, `extend`, `write` or, for a
    question with matches, `decide`: the model reads the matching sections
    and counts the question as answered only when their claims state the
    answer. A new lesson is a lesson file with an `asked` object (question,
    parts, depth, quiz, date), carried by its outline entry too, on one
    outline step "Asked for" with `"asked": true`. It needs 3 to 10
    sections, at least 2 of level 1 and one of every level up to the asked
    depth; minutes for the levels it has; a quiz of 3 to 6 questions only
    when asked; the asked parts first. Every other rule is a built
    lesson's, and a built lesson's rules did not change. A lesson that
    lacks a level or the quiz is extended, not written again: new sections
    at the end, nothing existing touched, only the new parts checked, their
    verdicts added to the check file with their commit. One writer and one
    fresh checker per request, at most two fix rounds. `learn.py` reuses
    `assemble.py`'s rule for what holds for a section today. The course is
    checked at the commit most check files name; a lesson checked at
    another commit carries it in `data.js`, and so does a section checked
    at another commit than its lesson (the viewer's source sheet names it).

    After an independent review (2026-12-05), ten rules were added:
    (1) every file is valid at every step: `extend` only plans, the writer
    adds, the checker checks, and `raise` records the depth or quiz in the
    lesson and its outline entry only when the lesson has it; a writer that
    fails leaves nothing to undo. (2) A lesson on request has every level
    from 1 up to its deepest, no gap, so a level added later goes at the end.
    (3) `add` checks the question with the validator's own function and
    writes nothing when it could not be stored. (4) A statement still wrong
    after the last round is taken out with its sentence (`"resolved":
    "removed"`; the check file keeps its number, the lesson's claims are the
    rest in order; a section left without a claim becomes kind `unknown`):
    a wrong statement is never published, and the course still builds.
    (5) An outline entry whose lesson was never written is listed by
    `find`, reused by `add` for the same request and removed by `drop`.
    (6) A section or question of a lesson on request without a verdict is a
    warning that says "not checked"; the skill validates after the checker
    and after each round and goes back to a checker until there is none, and
    tells the reader how many statements stay unchecked. (7) Evidence from a
    path `never_read` names is an error; the patterns read as in
    `.gitignore` (`data/` is every folder called `data`, `/data/` the one
    at the root). (8) A question of stop words only reads the asked lesson,
    or the asked parts' own lessons (`decide`), and with neither it is
    `nothing_asked`; words are Unicode letters and digits, in `learn.py`
    and the viewer's search alike. (9) The question reaches the scripts on
    standard input (`--question -`, a quoted heredoc), never in a command
    line. (10) The validator answers every odd shape with an error line,
    never a traceback.

## 4. Milestones

Each has a test that says it is done.

| # | Milestone | Done when | State |
|---|---|---|---|
| M0 | Format and validator | A good sample passes, a broken one fails on each broken rule | Used on 20 real files and 20 check files. No test of its own yet (M7) |
| M1 | First run by hand on carbitrage | A course of the whole repo opens from a folder, every quote verified, every claim checked once | Done (section 7) |
| M2 | Viewer from data | The headless check passes on the fixture and on the real course at six sizes | Done: 528 and 840 screens with the graph map (514 and 828 before it), 0 problems |
| M3 | **A plugin that installs** | `.claude-plugin/plugin.json` and `marketplace.json` written from the current docs; `claude plugin validate` passes; installed from this folder; `/tutorial-build` runs the ten steps on a second repo without help, asking the wizard through the question tool | Partly done (2026-12-05): both manifests written from the current documentation; `claude plugin validate` and `--strict` pass (it lists the two skills and the two agents; its directory check, which does not change the verdict, wants a licence, open decision 1). The skills and agents name the plugin's folder as `${CLAUDE_PLUGIN_ROOT}` and the agents as `code-to-tutorial:lesson-writer` and `code-to-tutorial:claim-checker`. **Not done:** installed from this folder (the owner's step, README "Install"), and `/tutorial-build` run on a second repository without help |
| M4 | **`learn`: one lesson on request** | "teach me X, this deep", or `--parts` with the parts a reader starred on the map (decision 14), finds an existing lesson or writes one (writer, validator, checker, assemble) in one go; the offer after a piece of work is one question with "not now" | Done but for the offer (2026-12-05): `scripts/learn.py` (`find`, `add`, `extend`, `raise`, `drop`), `skills/learn/SKILL.md`, the format's and the validator's rules for a lesson on request and for extending one, `assemble.py`'s commit per lesson, the writer's and the checker's parts for it, 81 unit tests, and the viewer's side (the ask card gives a command only when running it makes something, the question line, the step, the commit; its check passes on the fixture and the first course). An independent review found ten defects; all ten are fixed, each with a test. Run on the first course: `/learn --parts magazine --depth normal --quiz` through `claude --plugin-dir` answered with the existing lesson and started no agent; a question about the Car Guide's fault parts went `decide`, then `write`: one writer, the validator, one fresh checker (34 statements: 33 supported, 1 partly, 0 wrong; 3 of 6 questions guessable), one fix round, a fresh second check (all 5 rewrites pass), assemble (20 lessons, 737 statements, 0 unchecked); about 600,000 subagent tokens for that one lesson. The session's model followed the skill by hand for the write path, with the agents' files as rules. **Not done:** the write path started by the slash command itself with the plugin's own agent types, `extend` on a real course, and the offer after a piece of work tried in a session |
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
- **The graph with every part is dense on a small phone** (19 parts and 39
  arrows in 254 px): readable only with a part tapped. The main view is the
  phone's view. A lesson's map picture and the tap-the-part question still
  draw the parts as a grid, without arrows.
- **The find step's word match is plain words.** Stop words out, a light
  stem, a heading word counts 3, a claim word 2, a text word 1. It knows no
  synonyms. The asked parts lift their lessons' sections by a fixed rule
  (half again, at least 4), so a section elsewhere with many more shared
  words can still rank above them. A common word ("depot", "part") matches
  many sections, so a question on a large course nearly always gets
  `decide`, and the model reads up to 8 sections, more when the asked parts'
  lessons add theirs, before it can say "write".
- **"Answered or not" is the model's judgement.** The rule is that the
  sections' claims must state the answer, but no script checks the
  judgement. A wrong "answered" sends the reader to sections that only
  touch the subject.
- **A lesson on request is checked once, by one checker.** The build's
  checks ran in parallel over many lessons; here one fresh checker and at
  most two fix rounds decide what is marked.
- **A part's lessons are found by the lesson's `parts` list.** A lesson that
  teaches a part without naming it there is not offered.
- **A changed file count is per part's paths.** It counts committed changes
  between the course's commit and HEAD, not changes in the working tree.
- **A lesson on request read deeper than its levels** shows the reading
  time of its deepest level (the whole lesson) and says it goes no deeper:
  its `minutes` hold only its own levels, and the viewer falls back to the
  deepest one it has.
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
