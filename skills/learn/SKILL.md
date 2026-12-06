---
name: learn
description: "Teach the reader one thing about this repository from its course: find the lesson that answers it, or write, check and add one at the asked depth, with a quiz when asked. Use when the reader asks to be taught or to learn something about this repository, pastes a /learn command from the course, or asks for a lesson or a quiz on a part of it. Also when a piece of work in a repository that has a course is finished and changed how a part works, to offer a lesson on it once."
argument-hint: '["question"] [--lesson id] [--parts id,id] [--depth quick|normal|deep] [--quiz]'
---

# One lesson on request

The reader asked: $ARGUMENTS

(Where that line ends in a name with a dollar sign and not in a request,
the request is what the reader wrote in the conversation.)

`<plugin>` is this plugin's folder. In Claude Code it is `${CLAUDE_PLUGIN_ROOT}`.
Where that still reads as a name in braces, or is empty (other agent tools
do not fill it in), it is two folders above this file: run
`cd -P "<this file's folder>/../.." && pwd` once and use the path it
prints. The `-P` makes it right when the skill's folder is a link.

`<repo>` is the repository (the current one unless the reader names
another), `<dir>` its course folder as
`learn.py find` reports it. You orchestrate; scripts find, count and check;
subagents write and check. Every assignment you give a subagent names the
plugin's folder as a full path: the agents' rules call it `<plugin>` and
cannot know it themselves. Before writing or extending a lesson, read the
part "A lesson on request" of
`<plugin>/skills/tutorial-build/references/format.md`.

## Steps

1. **Read the request.** From the arguments: the question (the words in
   quotes, or the free words that are not a setting), the parts (`--parts
   a,b`, or parts named in the words, by id or by name), the lesson the
   reader was reading (`--lesson <id>`: the question is about that lesson;
   its parts count as asked when none are named), the depth
   (`--depth`, or "quick", "normal", "deep", "in depth", "briefly" in the
   words; default normal) and the quiz (`--quiz`, or "with a quiz", "quiz
   me"; default none). Words that only set the depth or the quiz are not part
   of the question. With no question, no part and no lesson, ask the reader
   what they want to learn and stop.
2. **Find.** The question never goes in the command line: a shell would run
   a backtick or `$(...)` in it, and a question that starts with `--` would
   read as an option. `--question -` reads it from a quoted heredoc, which no
   shell touches:

   ```
   python3 "<plugin>/scripts/learn.py" find <repo> --question - --lesson <id> --parts <ids> --depth <depth> [--quiz] <<'QUESTION'
   <the question, as the reader wrote it>
   QUESTION
   ```

   Leave out what was not asked; with no question, leave out `--question -`
   and the heredoc. (Should the question hold a line that is only
   `QUESTION`, pick another end word.) It prints JSON with a `verdict`. Hits
   of a lesson on an asked part carry `asked_part: true` and rank higher;
   the asked lesson's own hits carry `asked_lesson: true` and come first. A
   question with no word to match ("explain this") gets the asked lesson's
   sections, or the asked parts' own lessons', as hits (`hits_by` says so).
   - `no_course`: say there is no course in this repository and that
     `/tutorial-build` builds one. Stop.
   - `unknown_parts`: say which names are not parts, and list
     `valid_parts` with their names from `<dir>/map.json`. Stop.
   - `unknown_lesson`: say the course has no lesson of that id, and list
     `valid_lessons`. Stop.
   - `nothing_asked`: ask the reader what they want to learn. Stop.
   - When `commit.changed_files` is more than 0, files of these parts
     changed since the course was checked (`commit.course`, now
     `commit.head`): say in one line that the lesson may be behind.
   - `unfinished` lists lessons on request that were planned and never
     written (a writer that stopped). See step 6.
3. **`covered`.** Tell the reader which lesson answers it (its title), its
   address (`<dir>/` followed by `address`), how long it is at their depth
   (`minutes`), how many questions it has at that depth (`questions`), and
   which sections are marked (`marked`: heading and mark). Start no agent.
4. **`decide`.** Read the sections named in `hits` in their lesson files,
   best first. The question is answered only when the claims of those
   sections state the answer, not when they merely touch the subject.
   - Answered: point to those sections (their addresses, after `<dir>/`) and
     give the answer in two or three lines, from their claims only. Stop.
   - Not answered: go to step 6. The parts are the asked ones, else the
     parts the question is about (by their `paths` in `<dir>/map.json`).
5. **`extend`.** `target` names a lesson and what it lacks for each asked
   part. Extend the first one only (one lesson per request) and tell the
   reader the others by title. The files stay valid at every moment, so the
   request is recorded last:
   1. Plan:
      `python3 "<plugin>/scripts/learn.py" extend <repo> --dir <dir> --id <lesson> --depth <depth> [--quiz]`.
      It writes nothing and may be run again. It prints what to add
      (`add_levels`, `add_quiz`, `next_section`) and `then_raise`.
   2. Do 6.1 to 6.5 for that lesson, with a writer's assignment that says:
      extend; add sections of these levels at the end from `next_section`
      on; add the quiz when `add_quiz` is true; touch nothing that exists.
      The checker's assignment names only the new sections and questions.
   3. When the lesson validates with the new parts (0 errors, 0 warnings):
      `python3 "<plugin>/scripts/learn.py" raise <repo> --dir <dir> --id <lesson> --depth <depth> [--quiz]`
      records the request in the lesson and its outline entry. It refuses
      while the lesson lacks a level or the quiz: then the writer has not
      added it yet.
   4. When the writer fails or stops: nothing to undo. The lesson keeps
      what it had, its `asked` was never raised, and a level the writer
      added is allowed. Tell the reader the lesson was not extended.
   Then do 6.6 and 6.7.
6. **`write`.** First look at `unfinished`: an entry for this request (the
   same question, parts, depth and quiz) is reused by `add` with its id; one
   for another request that nobody is writing goes with
   `python3 "<plugin>/scripts/learn.py" drop <repo> --dir <dir> --id <id>`.
   Pick an id (lower case with dashes) and a title (at most 60 characters,
   in the project's own words, without a single quote). Run

   ```
   python3 "<plugin>/scripts/learn.py" add <repo> --dir <dir> --id <id> --title '<title>' --parts <ids> --depth <depth> [--quiz] [--after <lesson>] --question - <<'QUESTION'
   <the question, as the reader wrote it>
   QUESTION
   ```

   (`--after` with the `--lesson` of the request; with no question, leave
   out `--question -` and the heredoc). When it refuses the id as taken,
   pick another. When it refuses the question (too long, or something the
   course's `never_write` forbids), it wrote nothing: tell the reader why
   and ask them to put it otherwise. Then:
   1. Start **one** lesson-writer subagent: agent `code-to-tutorial:lesson-writer`;
      when that agent type is not offered, a general agent given the file
      `<plugin>/agents/lesson-writer.md` as its rules. Its
      assignment names the repo, `<dir>` and the plugin's folder; the lesson id, its file, its
      step and its `asked` object (all from `add`); the question in the
      reader's words; the parts and where to start reading (their `paths`);
      the depth and whether a quiz is wanted; what the lessons on those
      parts already teach (`lessons_on_these_parts`: titles and promises),
      which the new lesson must not repeat and may name ("the lesson X
      covers this"); and the repo's `never_read` and `never_write`.
   2. Validate it yourself:
      `python3 "<plugin>/scripts/validate.py" <repo> --dir <dir> --only <id>`
      must print `0 errors`. A subagent's report is a claim, not a result.
      Send errors back to the writer and validate again. When the writer
      fails for good, `drop` the entry (a lesson file it left is the
      writer's to finish or remove first).
   3. Start one **fresh** claim-checker subagent (agent
      `code-to-tutorial:claim-checker`; when that agent type is not offered,
      a general agent given `<plugin>/agents/claim-checker.md`
      as its rules). It did not write the lesson. Its assignment names the
      repo, `<dir>`, the plugin's folder, the lesson (for an extension, its
      new sections and questions) and the repo's `never_read`. It writes
      `<dir>/checks/<id>.json`.
   4. Validate again (as in 6.2). A warning "not checked" means the checker
      left a section or a question without a verdict: send it back to a
      checker, for those only, until the lesson has **0 errors and 0
      warnings**.
   5. Send the writer the verdicts that are not `supported` or `ok`, and the
      sections with `text_ok` false. It checks each note in the repo,
      corrects the lesson and marks the verdicts `resolved`. Then a fresh
      claim checker checks only what was rewritten (`second` verdicts), and
      you validate again as in 6.4. At most two such rounds. After the last
      one, the writer takes out every statement that is still `wrong`, with
      the sentence that says it (`"resolved": "removed"`): a wrong statement
      is never published. What is `partly` or `not_found` stays, marked.
   6. `python3 "<plugin>/scripts/assemble.py" <repo> --dir <dir>`.
   7. Tell the reader the address
      (`<dir>/site/index.html#/p/<project>/lesson/<id>`), the reading time
      at their depth, the number of questions, what stays marked, with the
      checker's note, how many statements were taken out, and, if any
      remain, how many statements are not checked. Give the first check's
      numbers as they are.
7. **The offer after a piece of work.** When you have finished a piece of
   work in a repository that has a course, and the work changed how a part
   works, you may ask once, with the question tool (AskUserQuestion in
   Claude Code; in plain words where there is none), one question with
   three options: "A lesson on what
   changed", "A lesson and a quiz", "Not now". Never before the work is
   done, never more than once in a session, and not again in the session
   after "Not now". On a lesson: step 6, with a question that says what
   changed, the parts whose `paths` hold the files the work changed, depth
   normal, and the quiz when it was chosen.

## Rules

- Nothing from the web. Nothing git ignores is read, nor what the course's
  `config.json` lists under `never_read` (the validator refuses it as
  evidence).
- Change no tracked file of the repository. Everything goes in `<dir>`.
- The reader's question goes to a script only through standard input, never
  in a command line.
- One lesson per request, one writer for it. A subagent's report is a claim:
  run the validator yourself.
- A rewritten statement is not a checked statement, and a wrong one is not
  published. Report the first check's numbers as they are.
- The id and the title are yours, and so is the judgement whether a section
  answers the question; the scripts only check and count. The hits are plain
  word matches.
