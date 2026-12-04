# code-to-tutorial: product proposal

2026-12-05. Sources and how each fact was checked: [RESEARCH.md](RESEARCH.md).
Build steps and open decisions: [PLAN.md](PLAN.md).

> **Read [VERDICT.md](VERDICT.md) first.** A second research round found that
> about 75% of this proposal's parts exist somewhere, that the full course is
> the crowded part, and that the open part is the check and the weekly lesson.
> This document stays as the picture of the whole product; the order in which
> it would be built has changed.

## 1. In short

**What it is.** A set of agent skills. A person runs one command in a repo. The
agent reads the repo, asks four questions, shows an outline, and writes a
course about that repo: short lessons in a ladder, a quiz after each, word
cards, a map of the parts you can click. The course is a folder of static
files. It opens from disk or from GitHub Pages.

**What is new in it.** Three things no checked tool does:

1. **The course is measured.** Every statement is checked against the code.
   Reader agents take the course and sit an exam they could not pass without it.
   The scores decide what is fixed.
2. **It stays current.** Each lesson knows which files it rests on. When they
   change, only those lessons are checked again, and a dated "what's new" lesson
   says what changed.
3. **It is a course, not a wiki.** A ladder, roles, quizzes, cards and progress,
   so a person can finish it.

**What it is not.** Not a tutorial about Python or Spring Boot. Not a line by
line walk through files. Not an adviser that says what to refactor. Not a
hosted service.

**Who answers for it.** A course nobody who knows the project has looked at
teaches worse (83% against 57% on quizzes in the one study found). So the tool
does not promise a finished course with no person. It promises a course that
takes the owner 15 minutes to review instead of days to write.

## 2. The problem

Code now changes faster than people can follow. Agents open and merge pull
requests, and a team's shared picture of its own system fades. A new joiner
gets a README, a wiki that is partly wrong, and a colleague's time.

The tools that exist make wikis. A wiki is reference: you look something up.
Nobody finishes a wiki and nobody is tested on it. Their users' complaints are
the same everywhere: invented architecture, pages that go stale, text that is
generic, and no "why".

Two jobs follow. The product does both with the same parts.

| Job | Who | How often |
|---|---|---|
| **Get into the project.** "I am new. What is this, how does it hang together, where do I start?" | A new developer, product owner, analyst, operations engineer | Once per person |
| **Keep up with the project.** "What changed in the last week that I should know?" | Everyone already on the team | Every week |

The second job is the reason people come back. It is in the first version in
its smallest form.

## 3. Who uses it

Two kinds of user. The product has to be simple for both.

**The author** runs the tool. A maintainer or tech lead. Wants: one command,
few questions, a cost shown before it is spent, a result they can trust and
correct.

**The reader** takes the course. Four kinds:

| Reader | Wants to be able to | Sees |
|---|---|---|
| Developer | Change the code without breaking a rule of the project | Every level, code names, where to change what |
| Operations or data engineer | Run, deploy and repair it | Overview, the jobs and data stores, how it is run and released |
| Product owner or analyst | Say what the system does and why, and what a change touches | Overview, journeys, decisions and rules. No code |
| Team member catching up | Know what changed | "What's new" and the lessons marked as updated |

A product owner will not understand how Spring Boot wires its beans, and should
not have to. They should finish knowing that there is a part that takes orders,
a part that bills, which one talks to the bank, and which rule decides a refund.

## 4. Where it stands beside what exists

Full table in [RESEARCH.md](RESEARCH.md) section 1.

- **Closest in what it makes:** codebase-to-course (5.9k stars). One HTML course
  with quizzes. No roles, no cards, no updates, no checks, no licence, no commit
  since March 2026.
- **Closest in how it is shipped, and far bigger:** Understand-Anything (95.5k
  stars). A graph dashboard with tours, a chat, updates, 18 agents. No quizzes,
  no ladder, no check of its own output.
- **Closest in checking:** CodeWiki with its benchmark. It scores wikis against
  a rubric. No reader is tested.

**The risk in this picture:** Understand-Anything could add a quiz mode in one
release. Two answers:

1. Do not compete on reading the code. Take a graph from an existing engine
   (graphify first, others through an adapter). Put the work where nobody is:
   the course format, the measurement, the updates.
2. Make the measurement usable on its own. `tutorial-check` can score any
   course or wiki of a repo, also one another tool made. If a bigger tool makes
   the content one day, the checker still has a place.

## 5. How a course is built

```mermaid
flowchart TD
  A["Scan: no model, about a minute"] --> B["Map: 10 to 20 named parts"]
  B --> C["Wizard: four questions"]
  C --> D["Outline with cost estimate"]
  D -->|the author approves or edits| E["Write lessons, one writer per area"]
  E --> F["Check: rules, claims, coverage, quiz, reader exam"]
  F -->|failures, at most 3 rounds| E
  F --> G["Assemble the site"]
  G --> H["Report: scores, review list, open questions"]
```

**1. Scan.** A script, no model. Languages and size, workspaces and packages,
dependencies, how the project is started (Dockerfile, compose, CI, package
scripts), the docs it has (README, decision records, agent instructions), and
the git history (which folders change most, how fast). It also runs the graph
engine if one is installed. Files in `.gitignore`, vendored code, lock files,
generated code and anything that looks like a secret are never read.

**2. Map.** The central object of the whole product. An agent turns the scan and
the graph into a list of 10 to 20 named parts in two layers (areas, and parts
inside them), each tied to folders. On carbitrage the raw graph has 405
communities, and its hubs mix real parts with test files, document titles and
library names. A person needs "the nightly chain", "the scoring", "the API",
"the site". The map is that list.

Each part gets an importance from four signals: how much depends on it, how
often it changes, whether the project starts through it, and whether the docs
name it. No research proves these signals match what an expert would pick. So
the author sees the list in the wizard and unticks or adds. After that it is
the confirmed core list, and coverage is measured against it.

The map is used four times: as the course's skeleton, as the picture a reader
clicks, as the answer sheet for coverage, and to route a changed file to the
lessons it touches.

**3. Wizard.** Section 6.

**4. Outline.** Lesson titles per level, the roles each is for, and an estimate
of tokens and time. This is the cheap moment to change direction. Nothing
expensive has run yet.

**5. Write.** One writer agent per area, in parallel, each with a fresh context
and only its area's files plus the map. Writers follow fixed rules:

- Every statement about the project needs evidence: a file or folder in the
  repo, or a note the author supplied. Evidence is a path and at most a name in
  it, never a line number.
- Where the code does not say why, write "not documented" and add a question
  for the author. Never guess a reason.
- Background knowledge is allowed only as a one line gloss of a term
  ("Postgres: a database"). Nothing is taken from the web.
- A lesson only uses project terms that its own step or a lower step
  introduced. New terms are marked and can be tapped. (The rule of the owner's
  Dutch exam site, Taal Klim, where a lesson only uses words of its own step or
  lower.)
- Writers produce text and data, never HTML.

**6. Check.** Section 8.

**7. Assemble.** A script copies the viewer, which ships already built, and
writes the course data beside it. No build tool runs on the user's computer.

**8. Report.** The scores, the cost, a review list (the ten statements the
checker was least sure of), and the open questions for the author.

### What a lesson is

Five to eight minutes. Always the same shape, so every page of every course
reads the same way:

1. One sentence: what you will know at the end.
2. One picture, at most 12 boxes.
3. Three to five short sections. Each has its evidence links and a depth:
   *everyone*, *technical* or *deep*.
4. One example from this project.
5. A quiz of three to five questions.
6. Three to six cards for the new terms.
7. Where to go next.

A fixed set of building blocks, and no others: text, picture (a map of parts, a
flow of steps, a sequence of who calls whom, a table, a timeline), example,
term, rule or decision, "not documented", and the question kinds (pick one,
pick several, put steps in order, match pairs, "which part would you change").
The best picture for the subject is chosen per lesson; the look is always the
same because the viewer draws every picture from data.

### The ladder

| Step | Name | Holds | For |
|---|---|---|---|
| 0 | The project in ten minutes | What it does, for whom, the big parts, one journey from start to end | Everyone |
| 1 | The areas | One lesson per area | By role |
| 2 | Journeys | One request, one nightly run, one release, followed across the areas | Everyone, deeper for developers |
| 3 | Decisions and rules | Why it is as it is: decision records, written rules, business rules | Product first, then developers |
| 4 | Working here | Run it, test it, release it, where to change what | Developers, operations |
| | What's new | Dated lessons from the repo's changes, each with a two question quiz | The team |

**Front end and back end apart, or together?** Both, and the reader does not
have to choose. Steps 0 and 2 are shared: they are where a reader sees how the
areas connect, which separate tutorials would lose. Step 1 is split by area, and
a role decides which areas a reader gets.

## 6. The author's journey

```
install            /plugin marketplace add <owner>/code-to-tutorial
                   /plugin install code-to-tutorial
                   (or: npx skills add <owner>/code-to-tutorial)
run                /tutorial-build        in the repo
```

**First the scan's summary, with no question asked:**

```
carbitrage: 5,995 files in git, 5,013 of them photos.
Code: 328 Python, 134 TypeScript and 68 Astro files.
Areas found: data sources, pipeline, serving API, site, magazine, content flow, operations.
Docs found: README, CLAUDE.md, 17 decision records, 100 Markdown files in all.
Dependencies: 27 direct (Python and the site, dev tools apart). No other repos linked.
A standard course here: <lessons> lessons, about <tokens> tokens.
```

(The counts are measured on carbitrage on 2026-12-05. The area names are taken
from its own docs as an example of what the map step should find. The last
line's figures are what the scan has to produce; none is known yet.)

**Then four questions on one screen**, each with a recommended answer already
chosen from the scan. Four is also what one call of the agent's question tool
holds (4 questions, 4 options each).

| Question | Options (the recommended one first) |
|---|---|
| Who is it for? (several) | Everyone / Developers / Operations and data / Product and business |
| What should it cover? | The whole repo / Let me pick areas / Only what changed lately |
| How should it be built up? | The recommended structure for this repo, then the other three (below) |
| How big? | Standard (about 2 hours to take) / Quick (30 minutes) / Deep |

One key accepts all four. Everything else has a default in
`tutorial/config.toml`, which the wizard writes and the author can edit: the
course's language, games on or off for the team, where feedback goes.

**Four structures to pick from:**

| Structure | Order | Recommended when |
|---|---|---|
| Layers | Overview, each area, journeys, decisions, working here | Most applications |
| Journeys first | Overview, three to five journeys, then the areas | Many services, or mostly product readers |
| Core out | The parts most depends on first, then what hangs on them | Experienced developers joining |
| Decisions first | The rules and decisions, then the parts they shaped | The scan found many decision records |

**A further question appears only when the scan finds its case.** This is how
the wizard covers edge cases without being long.

| The scan finds | The question | Default |
|---|---|---|
| A monorepo with many packages | Which packages? | The five that change most, plus an overview of all |
| Other repos it talks to | Add them as neighbours? | No. A neighbour gets one lesson on the contract between the two, from our side |
| Many dependencies | Lessons on dependencies? | "How this project uses X" for the five most used, from our own code only |
| No decision records, little documentation | Answer three questions now, point to notes, or go on from code alone? | Go on, and collect the open questions |
| A technology that is a field of its own (Databricks, Neo4j, Kafka) | How much of it? | Only how this project uses it |
| A very large repo | Which areas first? | The areas that change most |
| No code (a link list, docs only) | none: the tool says it does not do this yet and stops | |

**Context the author brings.** Any file dropped in `tutorial/context/` (a
decision, a plan, meeting notes, a pasted answer) counts as evidence like the
repo's own files.

**Dependencies, said plainly.** A course about a dependency's own source is
offered per dependency, each ticked by hand, with a warning that shows how many
direct and indirect packages there are and what three of them would cost. The
tool never offers the whole tree.

**A technology's full course, said plainly.** "How this project uses
Databricks" is built from the repo and can be checked. A general Databricks
course would come from the model's memory, cannot be checked against the repo
and breaks the rule that content comes from the repo. The first version does
not make one; the lesson links to the technology's own documentation instead.
Later it can be an add-on that is clearly marked as general and kept out of the
scores.

**After the build** the author gets the report, opens the course, and works
through the review list. A wrong statement is corrected with a note in
`tutorial/context/`, and the next update uses it.

## 7. The reader's journey

1. **Open the link.** One question: "What is your role?" It can be changed at
   any time. A second switch, "explain stack terms", turns the one line glosses
   on for someone new to the technology.
2. **The ladder.** The steps, with the next lesson marked. Nothing is locked: a
   senior can take a step's quiz first and skip the step when they pass.
3. **A lesson, then its quiz.** A wrong answer shows why and links to the
   section that covers it.
4. **The map.** Every part can be tapped: what it is, what it depends on, which
   lessons cover it, which files hold it. Any picture in a lesson opens the same
   panel.
5. **Cards.** The project's own terms, repeated at growing intervals.
6. **Ask.** Section 9.
7. **Feedback.** Thumbs up or down and a comment on any section.
8. **Coming back.** "Since your last visit": lessons that changed, the newest
   "what's new", and the cards that are due.

**Games.** On by default and off with one switch, per reader; the author sets
the team's default. A ring per area that fills, a streak for card reviews, a
badge per finished step. No leaderboard: quiz scores are a person's own. The
research gives small positive effects for such elements and nothing more, so
they stay light.

**Screens.** A phone first, then wider. Light and dark. Every lesson has its own
address, so a colleague can be sent a link to one section.

### Where progress is kept

| Stage | Where | For whom |
|---|---|---|
| First version | In the reader's browser, with export to a file and import | One person per browser. No account, no server |
| Later | A sync the team connects itself (one backend to start with) | A team that wants progress across devices and a team view |

A team view shows who finished which step and never a quiz score. Progress is
tied to a lesson's id and a mark of its content, so an updated lesson asks for
a short review and an unchanged one stays done.

### Where feedback goes

A static page has no server to post to. In the first version a comment opens a
filled-in issue in the repo's own tracker (lesson, section, the reader's text,
a label). It works for private repos and needs nothing new. The update skill
reads those issues. A reader with no GitHub account gets the text to copy.

## 8. How a course is measured

Ordinary tests fit the scripts and nothing else. The course is measured in five
layers, the cheap ones first.

```mermaid
flowchart LR
  R["Rules, no model"] --> P["Precision: is it true"]
  P --> C["Coverage: is the core in it"]
  C --> Q["Quiz: do the questions hold"]
  Q --> X["Reader exam: does it teach"]
  X --> H["People: is the measure right"]
```

**Layer 1: rules, no model. All must pass.**
Every evidence path exists. Every named file and part exists. Links resolve.
Every box in a picture is a part on the map. Every question has its answer and
its reason. Terms appear in ladder order. Lessons are within their length.

**Layer 2: precision. Is what it says true?**
A checker agent, in a fresh context and where possible a different model from
the writer, splits each lesson into single statements and reads the cited files
for each: supported, contradicted, or not found.

> Example. A lesson says "the nightly chain ends by publishing the bundle to
> the server". The checker opens the nightly tool and finds the publish step
> last: supported. A lesson says "the API reads the pipeline's SQLite files".
> The checker finds the API reads Postgres: contradicted.

Precision = supported statements / all statements. A contradicted statement
stops the build. A statement that is not found is removed or becomes an open
question.

**Layer 3: coverage. Is what matters in it?**
The answer sheet is the confirmed core list: the parts, the journeys, the
decisions, each with its weight. An item counts as covered when a lesson
section explains it with evidence and a quiz question asks about it.

> Example. The list has 14 items. 12 have a section and a question.
> Coverage = 12 / 14 = 0.86.

**Course F1** is the harmonic mean of precision and coverage. It answers the
owner's wish for one F1-like number. Its honest name: true statements, and
cover of the confirmed list. It does not say whether anyone learns.

**Layer 4: the quiz itself.**
Each question is tried by a solver with no course and no repo. A question the
solver gets right is general knowledge or guessable, and is rewritten. Two
solvers that disagree with the answer key mark a question as unclear.

**Layer 5: the reader exam. Does it teach?**

1. **An exam writer** that never sees the course writes questions from the repo:
   what, where, why and how, plus tasks ("a new data source is added: which
   parts change?"). Each has a reference answer with evidence.
2. **A filter.** Any question a model answers with no course and no repo is
   dropped. What stays are facts only this repo holds. This is the answer to
   the problem that a model already knows Spring Boot and cannot pretend it
   does not.
3. **Reader agents** in a fresh context read only their role's track, with no
   access to the repo, then sit the exam. While reading they keep a confusion
   log: a term used before it was explained, a step that does not follow,
   something they had to guess.
4. **Two more arms.** The same exam with no course (the floor) and with the
   whole repo open (the ceiling).

| Number | Meaning |
|---|---|
| Exam score with the course | What a reader of this track can answer afterwards |
| Uplift | That score minus the score with no course |
| Share of the ceiling | That score against an agent with the whole repo |
| Confusion per lesson | Where the text loses a reader |

Four reader agents in the first version: a product reader, a developer new to
the stack (glosses on, a small model), an experienced developer new to the
project (a large model), an operations reader. Three runs each; the report
gives the mean and its spread.

**What a reader agent is, and is not.** It is a reading test with a role: which
lessons, which exam. It is not a junior's mind. Two 2026 papers find that a
prompt does not make a strong model behave like a weak learner. A smaller model
is one stand-in among others, never a calibrated junior.

**Layer 6: people.** Thumbs, comments, the questions readers ask, and, where a
team shares them, real quiz results. Before any claim that the exam score
predicts what people learn, three to five real people take the first course and
the same exam, and the two rankings of lessons by difficulty are compared.

### The fix loop

```mermaid
flowchart TD
  S["Scores and failures"] --> T{Anything failed?}
  T -->|no| D["Done"]
  T -->|yes, round 3 or less| F["Fix only the items tied to a failure"]
  F --> E["Check again"]
  E --> U{Score went up?}
  U -->|yes| S
  U -->|no| K["Keep the earlier version and stop"]
```

- A fix is always tied to one failure: a contradicted statement, a core item
  not covered, a failed exam question, a confusion entry, a thumbs down.
- The exam is split in two. The writers see failures of one half only. The
  other half is only scored, so the loop cannot learn the exam by heart.
- At most three rounds. A round that lowers the score is thrown away.

**No target numbers yet.** The first build on carbitrage gives the first
measurements; targets are set from those.

### A second, slower loop: the tool itself

The skills' own prompts are tested like code, in three ways ([PLAN.md](PLAN.md)
section 3): a made-up repo with planted facts and planted traps, a set of real
repos pinned to a commit, and a course with errors put in on purpose that the
checker must catch.

## 9. Asking a question

The owner's wish: a small chat in each step that uses the model the user
already runs, with as few tokens as possible.

**What decides the design.** A static page cannot reach a model. Something has
to sit between: the reader's own agent, a small local server, or a server with
someone's key. Anthropic's docs say third parties may not offer a claude.ai
login or its rate limits in their products, and do not say whether a script
that drives a person's own login on their own machine is covered.

| Way | How | When |
|---|---|---|
| **A. In the reader's own agent** | "Ask about this" on a section gives one line to paste in Claude Code or Copilot: `/tutorial-ask <lesson> <question>` | First version. No server, no key, no question about terms, every agent |
| **B. A small local server** | The reader starts it; the page talks to it; it calls their agent with their own login | Later, after the terms are checked. Bound to the local machine with a token |
| **C. In the page for everyone** | Needs a key on a server | Only a hosted product. Not planned |

**Few tokens.** The build writes a context pack per lesson: its summary, its
parts with their one line facts, its files, its terms, the decisions it rests
on. The target is one to three thousand tokens a pack. The ask skill reads the pack first, may open
a few of the named files, answers in a short paragraph at the reader's role,
and points to the section that covers it.

**The questions are data.** Each is logged. A question many readers ask is a
gap in the lesson, and the next update sees it.

## 10. Staying current

Each lesson records the files and folders it rests on and the commit it was
last checked at.

```mermaid
flowchart TD
  A["The repo changes"] --> B["status: a script, no model, marks stale lessons"]
  B --> C["update, on request or on a schedule"]
  C --> D["Check the stale lessons' statements against the changed files"]
  D --> E["Rewrite only the sections that no longer hold"]
  E --> F["Write a dated what's new lesson with a two question quiz"]
  F --> G["Run the checks for the touched lessons, assemble"]
```

- **A commit hook** may run only the free script that marks lessons stale. No
  model runs in a hook, and a hook does nothing while a rebase or merge is open.
- **How often.** For a fast repo the recommended rhythm is a weekly update, not
  one per merge: it costs less and one digest reads better than forty notes.
- **Where it runs.** By hand (`/tutorial-update`), in CI through Claude Code's
  GitHub Action, or as a scheduled task. A recipe for each comes after the
  first version. (carbitrage runs no GitHub Actions; it would use the first or
  the last.)
- **What the reader sees.** Updated lessons carry a mark. Their quiz results
  ask for a short review. A part that was removed retires its lesson with a
  line in "what's new".
- **Honesty about the date.** Every course shows the commit and day it was
  checked at.

## 11. How it is packaged

**A plugin or a workflow?** A plugin that holds skills. The long build can also
ship as a workflow script for Claude Code, which runs the same steps in a fixed
order with parallel agents. The Markdown skills stay the source of truth, so
other agents can follow them step by step.

**Is Markdown enough?** For the workflow: yes, with a few scripts. For the
course a reader sees: no. Markdown cannot hide an answer, keep progress or open
a part on a tap. So the content is Markdown and JSON, kept in git where a pull
request can review it, and a fixed viewer draws it.

```
code-to-tutorial/                     this repo
  .claude-plugin/plugin.json          Claude Code plugin
  .claude-plugin/marketplace.json     the repo is its own marketplace
  skills/
    tutorial-build/SKILL.md           scan, map, wizard, outline, write, check, report
    tutorial-update/SKILL.md          stale lessons, what's new
    tutorial-check/SKILL.md           the measurement alone, on any course
    tutorial-ask/SKILL.md             a reader's question from a lesson's context pack
    */references/*.md                 the rules each step reads when it needs them
  agents/                             mapper, lesson writer, claim checker, exam writer, reader, quiz solver
  scripts/                            scan, graph adapter, status, validate, assemble, score (Python, standard library only)
  viewer/                             the course viewer, already built
  workflows/                          the build as a Claude Code workflow (later)
  tests/                              the made-up repo, the pinned repos, the planted errors
```

In the target repo the tool writes one folder and touches nothing else:

```
tutorial/
  config.toml          the wizard's answers
  map.json             the confirmed parts
  lessons/             one folder per lesson: text and data
  context/             the author's own notes and documents
  site/                the viewer and the course data: open index.html
  OPEN_QUESTIONS.md    what the code could not answer
  REPORT.md            the scores of the last build
  .work/               scan, graph, drafts, exam, results (not in git)
```

**Skills are started by the user, never by a hook.** Nothing of the tool runs
in an ordinary coding session.

**State of a long build** is in files under `.work/`. A build that stops can go
on, and another agent can pick it up.

**The graph engine sits behind an adapter**: any engine that gives parts, links
and groups in one plain shape. graphify first. With no engine installed the
tool falls back to folders, manifests and imports per file, and says the map is
rougher.

**Which model does what.** Writing and checking are different models where the
agent offers two. The research gives the reason: a model prefers its own text.
Cheaper models do the bulk reading; the judging gets the strongest one.

**The viewer.** Built once in this repo and shipped as plain files. Pictures
are drawn from data by a small layout library, so no model writes diagram
syntax and every picture can be tapped. Card scheduling by ts-fsrs. Each
library is read on its own documentation, in a pinned version, before it is
used.

**Privacy.** Nothing leaves the user's machine except the calls their own agent
already makes. No telemetry. Feedback goes to the repo's own issue tracker.

## 12. Edge cases

| Case | What happens |
|---|---|
| No code in the repo | The tool says so and stops |
| A very large repo | The author picks areas; the rest gets one overview lesson |
| No docs at all | The course is built from code; step 3 is short; the open questions are many |
| A doc that contradicts the code | The code wins, the lesson says so, a question goes to the author |
| Generated or vendored code | Left out by rule, and the scan says how much |
| Secrets, `.env`, private data | Never read; a lesson that quotes a value that looks like a secret fails the rules |
| A famous repo the model knows by heart | The exam's filter drops what the model already answers; the report says how many questions were dropped |
| Docs or comments in another language | The course is written in the language the author picked; project terms keep their own spelling |
| A part is renamed | Its lesson keeps its id, so progress stays |
| A part is removed | Its lesson is retired and "what's new" says so |
| Two authors build at once | One folder per lesson keeps merge conflicts small |
| A reader is in a lesson that changes | They see the mark on the next visit; nothing moves under them |
| The course is opened from a folder | It works: the data is a script file, not a fetch |
| A reader has no GitHub account | Feedback is text to copy |
| A rebase or merge is open | Hooks do nothing |
| The agent has no question tool or no subagents | The skill asks in plain chat and works through the steps one after another |
| The build is stopped half way | It goes on from the files in `.work/` |

## 13. The first version, and what waits

**In the first version (v0.1), on carbitrage, in Claude Code:**

- The scan, the graph adapter for graphify with the fallback, the map with the
  author's confirmation.
- The wizard of four questions, the conditional questions for a monorepo and
  for missing docs, the outline with its estimate.
- Steps 0 to 4 of the ladder, quizzes, cards, the map, three role tracks.
- The viewer: a phone first, progress in the browser, games with their switch,
  feedback as a filled-in issue.
- The measurement: rules, precision, coverage, the quiz filter, the reader exam
  with four reader agents; the fix loop; the review list; the open questions.
- `tutorial-ask` in the agent.
- The status script, a manual update, "what's new".

**Not in it, said plainly:**

| Not in v0.1 | Why | When |
|---|---|---|
| A chat inside the page | Needs a local server and a check of the terms | v0.3 |
| Team sync of progress, a team view | Needs a backend; the course has to prove itself first | v0.3 |
| Updates in CI | A recipe, after updates by hand work | v0.3 |
| Courses on a dependency's source | Cost; needs the choice screen and estimates | v0.4 |
| General technology primers | Cannot be checked against the repo | v0.4, marked as general |
| Repos without code | Another kind of product | later |
| Agents other than Claude Code, tested | One agent has to work first; the files follow the open standard from day one | v0.2 (Copilot) |
| Several languages of one course at once | One first | later |
| Advice on what to improve in the code | The owner's own line: for now it is a tutorial | a possible later direction |

**The first version has worked when**, on carbitrage:

1. The build runs to the end after the outline is approved, and reports its cost.
2. No statement is contradicted and every evidence path exists.
3. The owner reads every lesson and finds at most one wrong statement in ten lessons.
4. Three to five real readers, at least one of them not a developer, finish
   steps 0 and 1 and can answer questions they could not answer before.
5. The reader agents' ranking of lessons by difficulty is compared with those
   people's, and the result is written down, whatever it is.
6. After a week of new commits, an update touches only the stale lessons and
   costs a small part of the full build.

## 14. Risks

| Risk | What is done about it |
|---|---|
| A big tool adds a course mode | Build on an existing graph; the measurement stands on its own |
| The course teaches something wrong with confidence | Every statement checked, evidence links, "not documented" in place of a guess, the owner's review list |
| The reader agents' score says little about people | Uplift on facts only the repo holds; calibration with real people; no claim before that |
| A build costs too much on a large repo | The estimate comes before the spend; areas can be picked; updates touch stale lessons only. No cost is known until the first build measures it |
| The course goes stale | The status script is free; every course shows its date |
| Driving a subscription login from a script breaks the terms | The first version does not do it; checked before the local server is built |
| The first test repo shapes the tool | A made-up repo and two other real repos before any public release |
| codebase-to-course has no licence | Ideas only; none of its code is used |
