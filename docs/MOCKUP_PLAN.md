# The mockup: implementation plan

2026-12-05. Stage 1 of the test in [VERDICT.md](VERDICT.md) section 5.

## 1. What it is for

A hand-written HTML page of the reader's side, about an invented project. No
agent writes anything, no real repo is read. Five people try it on their phone.

It has to answer three questions before any agent work is done:

1. **The weekly lesson.** Do people finish a five-minute "what changed" lesson
   with three questions, and do they want the next one?
2. **Test first or read first.** What does a newcomer choose, and which one do
   they finish?
3. **The lesson's shape.** One sentence, one picture, short sections with their
   evidence, a quiz. Is that clear to someone who does not code, on a phone?

It does not answer whether an agent can write such content, what a build costs,
or whether the checks work. Those come after.

## 2. The invented project

**Parcel Point**: a small system for a shop where customers pick up parcels
with a code. Small enough to learn in ten minutes, and with a front, a back, a
nightly job and rules, like a real project.

| Group | Parts |
|---|---|
| What people see | Shop page (the customer enters a code), Counter app (the shop assistant hands over the parcel) |
| The middle | API, Code maker (makes and checks pick-up codes), Notifier (tells the customer the parcel is there) |
| Behind | Database, Night job (removes parcels nobody picked up) |

Three written rules, each with a reason:

1. A code stops working after 7 days.
2. A code is never written to a log.
3. Only the Night job deletes anything.

Two weeks of changes, for the weekly lesson:

- **Week 1.** The Notifier now tries three times, through a new part, the
  Queue. Codes grew from 6 to 8 characters.
- **Week 2.** The Counter app can hand over several parcels at once. Rule 1
  changed: 7 days became 10.

The same invented project is later written as a real small repo: the made-up
repo with planted facts that the tool's own tests need ([PLAN.md](PLAN.md)
section 3). Its one-page truth sheet is written once and used twice.

## 3. What is in it

**Seven screens.**

| # | Screen | Holds |
|---|---|---|
| 1 | Home | The reader's role. A card "This week: 2 changes, 5 minutes". A card "New here?" with two buttons: "Test what I know" and "Start at the beginning". A line of progress |
| 2 | What changed | One lesson: each change as before and after, why it matters, what to do differently. Then three questions and "You are up to date" |
| 3 | Test first | Six questions across the project. The result names what the reader knows and links the two or three lessons for what they missed |
| 4 | Ladder | Three steps. Four lessons are real (the project in ten minutes, two areas, one journey). The others are listed and greyed |
| 5 | Lesson | The fixed shape. A switch between "everyone" and "technical" depth. Terms can be tapped. Each section has evidence chips that open the path and a short excerpt |
| 6 | Quiz | Three kinds of question: pick one, put steps in order, tap the part on a small map. A wrong answer shows why and links the section |
| 7 | Map | The seven parts in their three groups. A tap opens a panel: what it is, what it depends on, its lessons, its files |

**Three small sheets**, opened from a lesson or the menu:

- **Ask.** Shows the one line to paste into the reader's own agent.
- **Feedback.** Thumbs up or down and a text.
- **Settings.** Role, games on or off, light or dark, start again.

**Left out on purpose:** word cards, badges beyond one progress ring and one
streak number, search, accounts, a second language. Cards come in a second
pass if the first one is liked.

**What is fake:**

| Looks real | In the mockup |
|---|---|
| The content | Written by hand |
| Evidence | Paths and excerpts of files that do not exist yet |
| Ask | Shows the command; nothing answers |
| Feedback | Stays in the browser |
| "This week" | Two fixed weeks; a switch in Settings moves from week 1 to week 2 |

## 4. How it is built

- **One file**, `mockup/index.html`, with its style, script and content inside.
  It can be sent to a tester as one attachment and opened from a phone's
  files. No library, no build step, no server.
- **A classic script**, not a module: a browser refuses module scripts opened
  from a folder.
- **The content is one object** at the top of the script. Its shape is the
  first draft of the course format (below), so the mockup also tests the format.
- **Screens are addresses after the `#`** (`#/lesson/night-job`), so Back works
  and a section can be linked.
- **Progress is in the browser's storage**, under one key, with "start again".
- **Pictures are drawn from data** with plain boxes: the map is a grid of
  grouped buttons, a flow is numbered chips with arrows, a change is two
  columns. No diagram library.
- **A phone first.** One left edge of 16 px, tap targets of 44 px, text of
  16 px, a bar at the foot with Home, Ladder, Map and Menu. Light and dark from
  the device, with a switch.

The owner's Dutch exam site (Taal Klim) is built the same way: plain files, a
ladder, cards, progress in the browser. Its patterns can be borrowed where they
fit; that is the owner's call, since the code is theirs.

### The content's shape (course format, draft 0)

```
course    title, date, the commit it was checked at, roles
parts     id, name, group, one line, depends on, files
facts     id, statement, part, weight, evidence (path, excerpt), question
steps     id, name
lessons   id, step, roles, promise (one sentence), picture,
          sections (id, depth, text, facts), quiz, next
changes   week, items (fact added / changed / retired, before, after, why), quiz
```

A lesson's sections point at facts, and a quiz question belongs to a fact. That
is the fact bank of [VERDICT.md](VERDICT.md) section 3 in its smallest form.

## 5. Steps

| Step | What | Done when |
|---|---|---|
| M1 | **The truth sheet** of Parcel Point: the parts, about 15 facts, the three rules, the two weeks of changes. `mockup/TRUTH.md` | It fits one page and the owner finds nothing unclear |
| M2 | **The content object**: four lessons, two weekly lessons, six test-first questions, about 14 quiz questions | A check of 30 lines finds every id it points at |
| M3 | **The frame**: Home, the foot bar, addresses, storage, light and dark | Every screen opens from Home and Back returns |
| M4 | **Lesson and quiz**, the three kinds of question | A lesson can be read and its quiz finished with one thumb |
| M5 | **What changed**, its quiz, its end screen | Week 1 can be taken from Home in one go |
| M6 | **Test first** and its result | The result links the right lessons for the wrong answers |
| M7 | **Map**, the part's panel, the evidence panel | Every part and every chip opens and closes |
| M8 | **The sheets**: ask, feedback, settings with the games switch | Games off removes the ring and the streak everywhere |
| M9 | **The look, checked**: 360 x 780, 390 x 664, 768 x 1024, 1280 x 800, both themes, from a folder and on a real phone | No sideways scroll, every target 44 px, nothing cut off |
| M10 | **Five testers** and the results. `mockup/RESULTS.md` | Section 6's table is filled in |

M1 to M9 are one working session for an agent with the owner looking at M4 and
M9. M10 needs the five people and a week.

## 6. The test with five people

**Who.** Two developers, two people who do not code, one of the owner's choice.

**How.** Fifteen minutes each, on their own phone, with no explanation. The
owner watches and says nothing.

| # | The task | What is written down |
|---|---|---|
| 1 | "You joined this project today. Do what you would do." | The first tap: this week, test first, or the beginning |
| 2 | After eight minutes: "In three sentences, what is Parcel Point and what changed this week?" | Right, partly, wrong |
| 3 | "Customers say their codes do not arrive. Where do you look?" | Did they name the Notifier or the Queue |
| 4 | "What was unclear? What would you skip? Would you open one of these each week for your own project, and how long may it take?" | Their words |

Also noted for each person: did they finish the weekly lesson and its quiz,
how many minutes, how many answers were right, did they tap the map or an
evidence chip, did they touch the games switch.

**One week later** each gets week 2 as a link, with no reminder after it. The
next day the owner asks who opened it.

**What each result leads to:**

| Result | Then |
|---|---|
| Three or more of five finish the weekly lesson unasked, and can say what changed | Go on to stage 2: four weeks by hand on carbitrage |
| Fewer than three finish it, or nobody can say what changed | Stop, or change the weekly lesson and test once more |
| Three or more open week 2 without a reminder | The weekly rhythm is worth building first |
| Most choose "test first" and finish it | Onboarding starts with the test; lessons are the remedy |
| Most choose "the beginning" | Onboarding starts with the ladder; the test is offered per step |
| The two non-coders cannot answer task 2 | The "everyone" depth is too technical; rewrite before anything else |
| Nobody taps the map or the evidence | They stay in, but smaller and lower |
| Most turn the games off, or nobody notices them | Games off by default |

## 7. After the mockup

Stage 2 of [VERDICT.md](VERDICT.md): four weeks of a weekly lesson about
carbitrage, written and checked by one agent session each week, shown in this
same page with the content object replaced. Still no product.

## As built (2026-12-05)

`mockup/index.html`, one file, and `mockup/TRUTH.md`. It follows
[DIRECTION.md](DIRECTION.md), so it differs from the plan above:

- **Depth, not roles.** Every lesson has Quick, Normal and Deep. Deep adds file
  and function names.
- **Ask for a lesson** on the project's page, with a depth and "with a quiz".
  The mockup has ready lessons for three questions and says so for any other.
- **The agent's offer** after work is its own screen (`#/agent`): lesson and
  quiz, lesson only, not now.
- **Two projects** (Parcel Point, and Shop Billing of another team) and a **Me**
  screen: sign-in (a name only, no Google yet), progress per project, nine
  badges, a streak, and switches for quizzes, badges, look and the week.
- **No word cards and no spaced repetition yet.**
- Three kinds of question: pick one, tap the part on the map, put steps in order.
- Statements show the file they come from; a tap shows an excerpt. One section
  is marked "Not documented".

Checked with a headless browser at 320, 375, 390, 402, 768 and 1280 px, at
depth Quick and Deep, in week 1 and 2: 23 addresses each, no script error, no
sideways scroll, every tap target 44 px or more on the phone sizes; and one
task walked through on a phone (test, ask, lesson, quiz, week, map, sign-in,
dark, switches off). Not checked: Safari, a real phone, a screen reader.
Steps M9 and M10 (the five testers) are not done.
