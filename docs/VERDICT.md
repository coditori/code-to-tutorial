# Verdict after the second research round (2026-12-05)

Three questions from the owner: how much of the idea exists already, what does
not exist, and is it worth working on. Sources and the full tables:
[RESEARCH.md](RESEARCH.md) sections 8 to 11.

## 1. How much of the idea exists already

**The method.** The idea was written as 24 capabilities (a repo as input, an
ordered course, quizzes, cards, progress, role tracks, a fact check, a reader
test, updates, and so on). A research agent read the real files of the 12
closest tools and answered each capability with yes, partly or no, with a quote
for every yes. Yes counts 1, partly counts half.

Two numbers come out, and they say different things.

| Number | Value | What it means |
|---|---|---|
| The most similar single tool | **40%** (CodeQuiz), then **35%** (Understand-Anything) | No tool is even half of the idea |
| The idea's parts that exist somewhere | **75%** (18 of 24) | Three quarters of the idea can be put together from things that exist |

So the honest sentence is: **the idea is about 75% a new combination of known
parts and about 25% new.** No single tool does more than 40% of it, and the
best two together (Understand-Anything and CodeQuiz) do 56%.

| Tool | Overlap | Stars | What it has of ours |
|---|---|---|---|
| CodeQuiz | 40% | 14 | Quiz from a repo, spaced repeats, saved progress, file path on every question, streaks and badges |
| Understand-Anything | 35% | 95.5k | Graph you can click, tours, lessons per file, views by reader, chat, updates, runs in 18 agents |
| codebase-to-course | 27% | 5.9k | An HTML course with quizzes for people with no technical background |
| mattpocock `teach` | 27% | part of 339k | Lessons with quizzes, a learner record, an interview first. For a topic, not a repo |
| `ce-explain` (Every) | 27% | part of 26k | Explains a change window with citations, says what is unknown |
| codebase-to-course v2 | 25% | n/a | The same course from JSON and a build script |
| CodeWiki | 21% | 1.9k | Updates per module, a benchmark |
| Google Code Wiki | 21% | hosted | Wiki with links to code, made again after changes, chat |
| DeepWiki, Swimm, PocketFlow, NotebookLM | 15 to 17% | | Wiki, synced docs, chapters, quizzes from documents |

**The limits of this number.** Every capability counts the same, so "badges"
weighs as much as "checked against the code". The 12 tools are the closest ones
found, not every tool. A second pass found more small tools (a "repo-tutor"
skill with 344 stars, Every's "coding-tutor", "learn-codebase", "Crew Check");
none was read in the same depth and none looked closer than the top three.

**Three capabilities that no tool has:**

1. Reader agents take a test on the content and the score is reported.
2. The scores drive an automatic round of fixes.
3. Readers' feedback goes into the next build.

**Six that exist only in part:** a ladder with prerequisites, role tracks, an
automatic fact check, a coverage measure, a team view, more than one repo.

## 2. What exists now that the first round missed

- **Quizzes on a pull request are taken.** At least five tools quiz a developer
  on their own change before merge (pr-quiz with 211 stars and a Show HN,
  Commit Comprehension Gate, sphinx-ci, PR Guard, GrillMyCode). Commenters say
  people will let the AI answer the quiz.
- **Onboarding exams exist as small experiments.** Crew Check makes a
  10-question exam from git history for people or agents.
- **Courses for non-developers exist as small experiments.** codebase-to-course
  itself is written for people "with zero technical background".
- **Weekly digests of merged work are common** (Devin, Runsteady, Cursor and
  Zapier templates). All are changelogs. None is a lesson and none has a quiz.
- **One vendor already tests wikis with reader agents.** LangChain's WikiBench
  lets an agent answer questions from a wiki alone, from the source alone, and
  from both. It is internal to their product. Its result matters: the wiki
  alone did much worse than the source.
- **Free features arrive inside the agents.** Copilot Spaces (general release
  2026-06-02) names onboarding as a use. Claude Code has Explanatory and
  Learning output styles. Neither makes a course.
- **Two research groups work on the same worry.** LACY (expert-guided tours,
  83% against 57%) and Storey's Cognitive Tours (people write the tour, AI
  checks it for staleness).

## 3. What does not exist

Within two rounds of search, these were not found as a tool anyone can use:

| Open ground | Nearest thing | Why it is still open |
|---|---|---|
| **A check of every taught statement against the code, with a score** | A prompt line "check each claim" in `ce-explain`; labels Observed / Inferred / Unknown in repo-tutor | Nobody runs it as a separate step or reports a number. Wrong content is the top complaint about every wiki tool |
| **A reader test anyone can point at any wiki or course** | LangChain's WikiBench (internal), CodeWikiBench (a rubric, 7 fixed repos) | No public tool gives "a reader with only this text answers 61% of the questions about this repo" |
| **A weekly lesson of what changed, with a short quiz, for people on the team** | Changelog digests; `/understand-diff` (an impact view) | The digest half exists. The lesson and quiz half is empty, and so is the focus on changes to structure and rules |
| **Questions made from decision records and written rules** | Quizzes from git history, tests, docs | No tool was found that turns "why is it this way" and "what must never be done here" into questions |
| **Answer keys tied to something that can be verified** | One company's blog (answers taken from test assertions) | The pull request quiz tools publish no accuracy |

### The definition that follows

All five are one thing seen from different sides. So the product that does not
exist is not "a course from a repo". It is this:

> **A checked fact bank for a repo.** A list of the statements a person must
> know about the project. Each has its evidence in the repo, its weight, and a
> question that tests it. Each is checked against the code, and checked again
> when its evidence changes.

Everything else is made from the bank:

| From the bank | How |
|---|---|
| **This week's lesson** | The facts that are new, changed or retired since last week. Five minutes and three questions |
| **Onboarding** | Test first. Lessons only for the facts a person missed |
| **A score for any text** | Give a reader agent only that text (a wiki, a course, a README, the agent's own instruction file) and ask the bank's questions |
| **The course** | The lessons are the remedy for missed facts, in ladder order |

Why this is a better core than the course:

- **Staying current becomes small.** A fact has evidence paths. When they
  change, one fact is checked again. The changed facts are the weekly lesson.
  Nothing has to compare two versions of prose.
- **It is the part the big tools lack.** They generate text. None keeps a list
  of what is true and tested.
- **It answers the worst complaint** (wrong content) at the root: a statement
  that fails its check never reaches a reader.
- **It works beside the big tools.** The bank can score a course that
  Understand-Anything or DeepWiki made.

**How sure is "does not exist"?** Fairly, not fully. Two rounds, nine research
agents, about 280 searches and page reads. Not covered: products in private beta, paid
enterprise tools behind a login, sources not in English. A dozen small tools
appeared in round two that round one missed, so a third round would find more
small ones. Nothing found keeps a checked, versioned list of facts.

## 4. Is it worth working on?

**The short answer.** The full product in the proposal: no, not now. The
narrow one above: worth a small, time-boxed test, and no more than that until
the test says yes.

### What speaks for it

- **The problem is measured.** In Anthropic's own experiment (January 2026, 52
  engineers) the group that used AI scored 50% on a comprehension quiz and the
  group that coded by hand 67%. People who asked the AI questions kept their
  understanding; people who delegated lost it.
- **The volume is real.** GitHub reports agents started more than 40% of pull
  requests in September 2026, up from 17% in March.
- **People want to understand their repos.** 95.5k stars for Understand-Anything
  and 5.9k for codebase-to-course. Google and Cognition both built a wiki product.
- **Being tested works.** Quizzing has solid evidence in learning research.
- **The open part is the part that hurts.** Every wiki tool is criticised for
  wrong and stale content. Nobody ships the check.
- **The owner is a user.** One person, many agent sessions, releases every day
  on carbitrage. The first test costs almost nothing.

### What speaks against it

- **People do not finish courses.** Open online courses are finished by 4 to 7%
  of those who enrol. No data was found that anyone returns to a generated
  course after the first day.
- **Asking the agent is the habit.** 64% of developers use AI to learn (a Stack
  Overflow survey of about 900, early 2026). When a question comes up, they ask. A course has to beat that.
- **The full course is the crowded part.** One neighbour has 95k stars, a dozen
  small tools do pieces, and the vendors add explain and onboarding features
  for free.
- **A wiki alone taught a reader agent far worse than the source** in the one
  measurement that exists. A generated course may have the same weakness.
- **Reach decides in open source.** The two biggest skills repos were started by
  people who already had an audience. Skill listings grew from 2,179 to 40,285
  in 20 days; most are copies.
- **Nobody is known to pay for this.** No product sells a course from a
  company's own code. The companies in this field sell docs and question
  answering. CodeSee was bought and shut; Mutable.ai's wiki was absorbed.
- **The harm is argued more than shown.** "Cognitive debt" rests on one study
  of learning a new library, plus opinion. Nobody has shown that a team that
  takes quizzes on its own repo ships better.

### What the evidence cannot tell

- Whether a person opens a weekly lesson in week three.
- Whether a quiz on your own repo changes how you review.
- Whether the check can be made good enough that almost no wrong statement
  gets through.
- Whether anyone would pay.

### The honest position

As a product with many users, I would not bet on it. The crowded half is
crowded, the open half is unproven, and in this field the tools that grew were
started by people who already had an audience.

As a small test, I would spend the time. The open part is real, it is the part
users complain about, and one person can find out in four weeks whether the
weekly lesson is something they want.

There is a third kind of value that does not depend on either: the tool would
be useful on carbitrage itself, and building it teaches how plugins, skills and
agent evaluation work.

## 5. The test, with points where it stops

| Stage | What | It stops when |
|---|---|---|
| **1. Mockup** ([MOCKUP_PLAN.md](MOCKUP_PLAN.md)) | A hand-written HTML of the reader's side, about an invented project. Five people try it | Fewer than three of five finish the weekly lesson and its quiz unasked, or nobody can say afterwards what changed |
| **2. Four weeks by hand** | Each week one agent session writes "what changed in carbitrage" with three questions, and checks every statement against the diff. No product, one prompt. The owner reads it, and two to four others do the same on their own repos | In week four fewer than half open it without a reminder. Or the owner finds more than one wrong statement in twenty |
| **3. Build the narrow tool** | The fact bank, the check, the weekly lesson. Then the reader test for any text | Only after stage 2 passed |
| **4. The course** | The ladder, roles, cards: the proposal as written | Only if readers ask for more than the weekly lesson |

The two stop numbers in stage 2 are a proposal, not research. They are set
before the test so the result cannot be argued afterwards.

**What changes in the earlier documents.** The proposal stays as the picture of
the whole. Its build order changes: the fact bank and the weekly lesson come
first, the course last. [PLAN.md](PLAN.md) has the new order at its top.
