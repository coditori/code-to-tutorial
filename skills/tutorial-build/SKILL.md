---
name: tutorial-build
description: Build a course about the current repository (lessons at three depths, quizzes, a map of its parts, a weekly "what changed" lesson) from the repository only. Use when the user asks for a tutorial, a course, onboarding lessons or lessons about how this project works.
---

# Build a course about this repository

The course teaches how **this project** works at a high level. Its content
comes from the repository only. You orchestrate; scripts check; subagents
write and check. `<repo>` is the repository, `<dir>` the tutorial folder
inside it (default `tutorial/`).

`<plugin>` is this plugin's folder. In Claude Code it is `${CLAUDE_PLUGIN_ROOT}`.
Where that still reads as a name in braces, or is empty (other agent tools
do not fill it in), it is two folders above this file: run
`cd -P "<this file's folder>/../.." && pwd` once and use the path it
prints. The `-P` makes it right when the skill's folder is a link.

Read `references/format.md` before anything else. It is the contract.

## Steps

1. **Scan.** `python3 "<plugin>/scripts/scan.py" <repo> --dir <dir>`. Show the
   user the summary it prints. Ask nothing yet.
2. **Map.** Write `<dir>/map.json`: 10 to 20 parts in 3 to 5 groups, each a
   thing a product owner would recognise ("the tracking page", "the API"),
   each tied to folders, with what it needs when it runs (each need is drawn
   as an arrow on the map, so name only real ones). Use the scan, the
   README, the agent instructions, the decision records and the folders. Write
   `<dir>/terms.json`: the 10 to 20 words everyone here uses.
3. **Scan again.** The scan now measures each part. Look at "code outside
   the map" and at the links the code shows and the map lacks, and repair
   the map. A link the map names and the code does not show is usually data
   passed through a database or over HTTP: keep it if that is so.
4. **Wizard.** One question call, four questions, a recommended answer first
   in each (with no question tool, one message with the four, numbered): who it is for (default: everyone, the reader picks a depth), what
   it covers (the whole repo), how it is built up (layers, unless the scan
   says otherwise), how big (standard). Add a question only for a case the
   scan found (many packages, other repos, no docs). Write `<dir>/config.json`,
   with `never_read` and `never_write` for what this repo keeps secret.
5. **Outline.** Write `<dir>/outline.json`: step 0 one overview lesson, step 1
   one lesson per part or pair of parts, step 2 two to four journeys, step 3
   rules and decisions, step 4 working here; and one week (the seven days
   before the checked-out commit). Give each lesson a writer group (three
   lessons a writer, grouped by area) and a `start_reading` list. Show the
   outline and the number of agents it will start. Wait for a yes.
6. **Write.** One subagent per group, in parallel: agent
   `code-to-tutorial:lesson-writer`; when that agent type is not offered, a
   general agent given the file `<plugin>/agents/lesson-writer.md`
   as its rules. Each gets an assignment that names the repo, the folder, the
   plugin's folder (`<plugin>`, as a full path), its lessons with two or
   three lines on what each must teach, what the other groups cover, and
   this repo's own rules. Each validates its own files.
7. **Validate.** `python3 "<plugin>/scripts/validate.py" <repo> --dir <dir>`
   must print `0 errors`.
8. **Check.** Fresh subagents, agent `code-to-tutorial:claim-checker`; when
   that agent type is not offered, general agents given the file
   `<plugin>/agents/claim-checker.md` as their rules. About five
   lessons each, never a lesson's own writer; the assignment names the repo,
   the folder, the plugin's folder, the lessons and `never_read`. They write
   `<dir>/checks/`.
9. **Fix.** Send each writer the verdicts on its lessons that are not
   `supported` or not `ok`, and the sections with `text_ok` false. It checks
   each note in the repo, corrects the lesson in place (same number and
   order of sections, claims and questions) and marks each verdict
   `resolved` in the check file.
10. **Check again.** Fresh checkers look only at what was rewritten and add
    a `second` verdict. Repeat 9 and 10 at most three times. After the last
    round each writer takes out every statement still `wrong`, with the
    sentence that says it (`"resolved": "removed"`): a wrong statement is
    never published, and `assemble.py` refuses one. What is `partly` or
    `not_found` stays, marked.
11. **Assemble.** `python3 "<plugin>/scripts/assemble.py" <repo> --dir <dir>`.
    Tell the user where the course is, what `REPORT.md` says in three lines,
    how many sections are marked, and how many open questions wait for them
    in `OPEN_QUESTIONS.md`. Pass on what the writers and checkers reported
    about documents and code that disagree.

## Rules

- Nothing from the web. Nothing git ignores is read.
- Change no tracked file of the repository. Everything goes in `<dir>`.
- A subagent's report is a claim, not a result: run the validator yourself.
- Every assignment to a subagent names the plugin's folder as a full
  path: the agents' rules call it `<plugin>` and cannot know it
  themselves.
- Report the first check's numbers as they are.
- A rewritten statement is not a checked statement.
