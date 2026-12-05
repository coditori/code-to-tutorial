# Direction: built for the owner's own use (2026-12-05)

The owner read [VERDICT.md](VERDICT.md) and decided: build it anyway, for
himself first. This page records that decision and what he added to the idea.

## Why it is built

Coding agents write and merge faster than a person can follow. After a while a
developer no longer understands their own project. And a person who works on
one part of a company's product wants to know the other products without
reading their code or questioning an agent from zero.

So the goal is not a finished course. It is **learning as you go**: small,
checked lessons at the moment they are useful, kept, and counted.

## What the owner added

| Wish | What it becomes |
|---|---|
| "It can ask me to make a tutorial and quizzes or not" | After a piece of work, or once a week, the agent offers: lesson and quiz, lesson only, not now. Nothing is made unasked |
| "How deep it goes depends on the request" | A lesson is asked for like a question to the agent, with a depth: quick, normal or deep. The same lesson can be opened deeper later |
| "Google login, it goes to your profile, you get badges" | One profile across projects: what you learned where, badges, a streak |
| "People want to know other products" | A profile holds several projects. A lesson someone asked for stays in that project's library for the next person |

## The product in one picture

```mermaid
flowchart TD
  W["Work happens: you and your agents change the repo"] --> O["The agent offers a lesson"]
  Q["You ask: teach me X, this deep"] --> L
  O -->|"lesson and quiz, or lesson only"| L["A lesson: written from the repo, every statement checked"]
  O -->|not now| K["Kept for the weekly lesson"]
  K --> L
  L --> B["The project's library: lessons stay and are re-checked when their files change"]
  B --> P["Your profile: projects, progress, badges"]
  B --> T["A colleague from another team opens the same lessons"]
```

This is the fact bank of the verdict with a different way in. The library is
not planned up front. It grows from what people ask and from what changed.
That fits the evidence better than a course: people ask rather than read, and
in Anthropic's experiment the people who asked questions kept their
understanding.

## What this changes

- **No full course is generated up front.** A project starts with one overview
  lesson and the map. The rest comes from requests and from changes.
- **A quiz is always a choice**, per lesson and as a setting.
- **Depth replaces roles.** Quick and normal use no code names; deep does. A
  product owner and a developer open the same lesson at different depths.
- **A profile needs a place to live.** Google sign-in through Firebase, as the
  owner's Dutch exam site and carbitrage already do. It stores lesson ids,
  scores and badges only. No code and no lesson text leaves the repo.
- **The offer after work** is the one place where the tool speaks first. It is
  one question, it can be turned off, and "not now" is always there.

## What stays from the verdict

The stop points stay, now read as the owner's own test: if he does not open
the lessons himself in week four, or finds more than one wrong statement in
twenty, the tool is not doing its job and is changed before more is built.

## Order of work

1. The mockup ([MOCKUP_PLAN.md](MOCKUP_PLAN.md), built in `mockup/`): the
   reader's side with these wishes in it, on an invented project.
2. One skill, `learn`, in carbitrage: "teach me X, this deep" writes one
   checked lesson into the mockup's format. The offer after work comes with it.
3. The weekly lesson from the repo's changes.
4. Re-checking a lesson when its files change.
5. Sign-in and the profile across projects.
