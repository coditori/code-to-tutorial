# The course format (version 1)

Everything a build writes is data: JSON files in the target repo's tutorial
folder. Agents never write HTML. `scripts/validate.py` checks every rule on this
page that a script can check; `scripts/assemble.py` turns the folder into a site.

```
<tutorial folder>/          default tutorial/, set in config.json
  config.json               the wizard's answers                 (build)
  map.json                  groups and parts                     (mapper)
  terms.json                the project's shared words           (mapper)
  outline.json              steps and planned lessons            (build; learn.py add, raise, drop)
  lessons/<id>.json         one lesson, built or on request      (lesson writer)
  weeks/<id>.json           one "what changed" lesson            (lesson writer)
  checks/<id>.json          the claim checker's verdicts         (claim checker)
  context/                  notes the author brings; count as evidence
  OPEN_QUESTIONS.md         what the repo does not say           (assemble)
  REPORT.md                 how the course was checked           (assemble)
  site/index.html, data.js  the course to open                   (assemble)
```

## Text

Plain sentences. Three marks only:

- `[[word]]` a term the reader can tap. It must be a key of the lesson's own
  `terms` or of `terms.json` (case as written there). `[[shown|key]]` shows
  other words than the key.
- `` `name` `` a name from the code (file, function, table, setting). Only in
  a section of level 3.
- An empty line starts a new paragraph.

No Markdown, no HTML, no lists, no links.

## Depth

Every section and every quiz question has a `level`:

| Level | Name | For | Rule |
|---|---|---|---|
| 1 | Quick | Anyone, including a product owner | What it does and why. No names from the code. A needed word is a term |
| 2 | Normal | Someone who works with the project | How it works and what follows from it. Still no names from the code |
| 3 | Deep | Someone who changes the code | Where it is: files, functions, tables, settings, and what to watch when changing it |

A reader at level 2 sees levels 1 and 2. A lesson must read well at each level.

## map.json

```json
{
  "groups": [{"id": "see", "name": "What customers see"}, {"id": "serve", "name": "Serving the answers"}],
  "parts": [
    {"id": "api", "name": "API", "group": "serve",
     "line": "One sentence a product owner understands.",
     "paths": ["src/api/app.py", "src/api/routes/"],
     "needs": ["database"]}
  ]
}
```

`id` is lower case with dashes. `paths` are files or folders (a folder ends in
`/`), from the repo's root. `needs` lists the parts this part uses. A lesson
names a part by its `name`, spelled exactly so.

**The map is drawn as a graph** (owner, 2026-12-05). Every entry of `needs`
is one arrow, from the part to the part it needs, and a part stands above
the parts it needs. How much depends on a part is read from its arrows,
never from a count in words or figures. So `needs` holds only what the part
really uses when it runs: one entry too many is an arrow that is not true.
The viewer opens on the main parts, the half of the map with the most
arrows, and shows every part on request; in the main view an arrow to a
part that is left out is a short dashed one, so no arrow of a shown part is
missing. Nothing in `map.json` says which parts are main: the arrows do.

## terms.json

```json
{"scan": "One reading of a parcel's label at a depot, with its time and place."}
```

## A lesson: lessons/<id>.json

```json
{
  "id": "delivery-estimate",
  "step": 1,
  "title": "The delivery estimate",
  "minutes": {"1": 2, "2": 4, "3": 7},
  "parts": ["estimate", "api"],
  "promise": "You can say how a delivery day is worked out and when a parcel gets none.",
  "picture": {"kind": "flow", "caption": "From scans to one day.",
              "steps": [{"part": "estimate", "text": "Each scan moves the parcel one depot closer"}]},
  "sections": [
    {"id": "s1", "level": 1, "kind": "text",
     "heading": "A day, never an hour",
     "text": "Two short paragraphs at most.",
     "claims": ["The estimate names a day, not an hour."],
     "evidence": [{"path": "docs/DECISIONS.md", "quote": "copied exactly from the file"}]}
  ],
  "terms": {"depot": "A building where parcels are sorted on their way to the door."},
  "quiz": [
    {"type": "one", "level": 1, "from": "s1", "test": true,
     "question": "…", "options": ["…", "…", "…", "…"], "answer": 0, "why": "…"},
    {"type": "part", "level": 1, "from": "s2", "question": "…", "answer": "estimate", "why": "…"},
    {"type": "order", "level": 2, "from": "s3", "question": "…",
     "items": ["first", "second", "third", "fourth"], "why": "…"}
  ],
  "open_questions": [{"question": "Why is every estimate made again each hour?", "where": "src/jobs/refresh.py"}]
}
```

| Field | Rule |
|---|---|
| `id` | The file's name. Lower case with dashes |
| `step` | A step of `outline.json` |
| `title` | At most 60 characters. Says what the lesson is about, in the project's own words |
| `minutes` | Reading time at each level, quiz not counted. About 200 words a minute |
| `parts` | 1 to 8 part ids the lesson is about |
| `promise` | One sentence that starts with "You can" or "You know": what the reader can do after it. At most 160 characters |
| `picture` | One of the three kinds below |
| `sections` | 6 to 10. At least 3 of level 1, at least 1 of level 2, at least 1 of level 3. At least one of kind `example` |
| `terms` | Words this lesson introduces. A definition is one sentence, at most 200 characters |
| `quiz` | 4 to 6 questions. At least 2 of level 1. At least one not of type `one` where the subject allows it. Exactly one has `"test": true` |
| `open_questions` | What a reader would ask and the repo does not answer. May be empty |

### A section

| Field | Rule |
|---|---|
| `id` | `s1`, `s2`, … in reading order. Level 1 sections come first, then 2, then 3 |
| `level` | 1, 2 or 3 |
| `kind` | `text`, `example` (one concrete case from this project, followed through), `rule` (a rule of the project and its reason), `unknown` (the repo does not say) |
| `heading` | At most 60 characters. Says the point, not the topic: "Only the depot cancels a parcel", not "Cancelling" |
| `text` | At most 110 words |
| `claims` | 1 to 4. Each is one statement the text makes about this project that can be true or false, in one full sentence that stands alone. Every fact in the text is in a claim |
| `evidence` | 1 to 3, each `{"path", "quote"}`. A section of kind `unknown` has none and no claims |
| `week` | Optional: the id of the week that added or changed this section |

**Evidence.** `path` is a file in the repo (tracked by git) or under the
tutorial folder's `context/`. `quote` is 1 to 8 lines **copied exactly** from
that file: the lines that show the claim is true. The validator looks the
quote up in the file (spaces and line ends aside), so a quote from memory
fails. One quote is one unbroken piece of the file; for two places use two
evidence entries. Never a line number: lines move.

**Never read.** `config.json`'s `never_read` lists paths no agent reads, and
the validator refuses evidence from them. They are read as in `.gitignore`:
a pattern with a `/` before its end starts at the repo's root
(`docs/*.md`, `/build/`), one without matches a name in any folder (`.env`,
`*.lock`, and `data/`, which is every folder called `data`); a pattern
ending in `/` is a folder and what is under it; `*` stays within one name.
`["/data/"]` names only the folder at the root.

**A reason.** State a reason only where the repo states it (a decision record,
a comment, a document). Where it does not, write a section of kind `unknown`:
what is not said, in one or two sentences, and put the question in
`open_questions`. Never guess a reason.

### The picture

```json
{"kind": "map",   "caption": "…", "parts": ["api", "database"]}
{"kind": "flow",  "caption": "…", "steps": [{"part": "api", "text": "…"}]}
{"kind": "table", "caption": "…", "rows": [["", "A", "B"], ["Who", "…", "…"]]}
```

`map` lights up the named parts on the project's map. `flow` has 3 to 8
steps, each done by one part, each text at most 70 characters. `table` has 2
to 6 rows of 2 or 3 cells, the first row is the head, a cell at most 60
characters. A picture uses no name from the code.

### A question

| Type | Fields | Rule |
|---|---|---|
| `one` | `options` (4), `answer` (index from 0) | One right option. The wrong ones are things a person could believe about this project |
| `part` | `answer` (a part id) | "Which part …?" The reader taps the part on the map |
| `order` | `items` (4 to 6, in the right order) | The viewer mixes them |

Every question has `level`, `from` (the section it tests), `question` and
`why` (one or two sentences shown after the answer, right or wrong). A
question asks about **this project**: someone who knows the technology but
has not read the lesson should not be able to answer it. No "all of the
above", no trick wording, no question about a name from the code below level 3.
The question with `"test": true` is a level 1 question that shows whether the
reader already knows the lesson's main point.

## A lesson on request

A reader asks for one lesson with `/learn` (a question, parts, a depth, a
quiz or not). When no lesson answers it, one is written: a lesson file like
any other, with one more field, which its `outline.json` entry carries too,
the same object:

```json
"asked": {"question": "What happens to the estimate after a missed delivery?", "parts": ["estimate"], "depth": 2, "quiz": true, "on": "2026-12-05"}
```

`question` is the reader's words, empty when only parts were asked. `parts`
are part ids (they may be empty when a question was asked). `depth` is 1, 2
or 3. `quiz` is true or false. `on` is the date it was asked. One field is
optional: `"after": "<lesson id>"`, when the reader asked while reading that
lesson (`/learn "question" --lesson <id>`); it names another lesson of the
course. `learn.py add` writes the outline entry and prints the object; the
writer copies it into the lesson.

The outline has one step for these lessons, made by `learn.py add` the first
time: `{"id": <the next free number>, "name": "Asked for", "asked": true}`.
A lesson on request stands on that step, and no other step has `"asked"`.

Its rules differ from a built lesson's only here:

| Field | Rule for a lesson on request |
|---|---|
| `sections` | 3 to 10. At least 2 of level 1. At least one of every level from 1 up to `depth`; deeper levels are allowed, not required, and leave no gap: every level from 1 up to the deepest it has. At least one of kind `example` |
| `minutes` | A whole number for each level the lesson has, and none for a level it lacks |
| `quiz` | With `"quiz": true`: 3 to 6 questions, at least one of level 1, none of a level the lesson has no section of, exactly one with `"test": true` (of level 1). With `false`: may be empty; when it is not, the same rules hold |
| `parts` | The asked parts first, in the order asked |

Every other rule is a built lesson's: text marks, the level rules, claims,
evidence quotes found word for word, terms, the picture, the section order.

**Extending instead of writing.** When the lesson that covers a request
lacks a level up to the asked depth, or the quiz, it is extended, not
written again, and every file stays valid at every step. `learn.py extend`
only plans: it prints the levels to add, the quiz to add and the next
section id, and writes nothing. The writer adds sections of the missing
levels at the end (ids go on counting; the level order still holds, because
only the deepest levels can be missing), adds their `minutes`, and adds the
quiz or questions at its end. It changes no section, claim, question, term
or `asked` that exists: a lesson may hold more than its `asked` says. The
checker checks only what is new and adds its verdicts to the lesson's check
file (see "A check"). Then `learn.py raise` sets `asked.depth` and
`asked.quiz` in the lesson and its outline entry alike; it refuses while the
lesson lacks what is asked. When the writer fails, there is nothing to undo.

**A lesson never written.** `learn.py add` writes the outline entry before
the writer writes the file. When the writer never finishes, the entry stays
without a lesson: `learn.py find` lists it as `unfinished`, `add` with the
same id and the same request reuses it, and `learn.py drop` removes it (and
the "Asked for" step when nothing stands on it any more). `drop` refuses
when the lesson file exists.

## A week: weeks/<id>.json

```json
{
  "id": "2026-w49",
  "title": "Estimates skip the depots closed on Sunday",
  "from": "2026-11-26", "to": "2026-12-02",
  "minutes": 6,
  "items": [
    {"id": "c1", "part": "estimate", "heading": "…",
     "before": "…", "after": "…", "why": "…", "for_you": "…",
     "claims": ["…"],
     "evidence": [{"path": "…", "quote": "…"}],
     "changes": ["#180"]}
  ],
  "quiz": [ … 3 to 5 questions, "from" names an item id … ],
  "updates": {"delivery-estimate": ["s4"]}
}
```

4 to 8 items: the changes that alter how the project works or what a reader
of the course believes, not every commit. `before`, `after`, `why`, `for_you`
are each at most 60 words, written at level 1 or 2. `why` only where the repo
says why (a decision record, the commit, the change log); else "Not written
down." `for_you` says what someone who works on the project should now do or
expect. `changes` names commits or pull requests. Evidence quotes come from
the files as they are now. `updates` names lessons and sections the week's
changes touch.

## A check: checks/<id>.json

```json
{
  "id": "delivery-estimate",
  "commit": "3f9c2a71",
  "sections": [
    {"section": "s1", "claims": [
      {"claim": 0, "verdict": "supported", "note": ""},
      {"claim": 1, "verdict": "wrong", "note": "The file says two missed deliveries, not three.",
       "fix": "After two missed deliveries the parcel goes back to its depot."}
    ], "text_ok": true, "level_ok": true, "note": ""}
  ],
  "quiz": [{"question": 0, "verdict": "ok", "note": ""}],
  "summary": "One sentence."
}
```

A claim's verdict: `supported` (the repo shows it), `partly` (true in part,
or stronger than the repo shows), `wrong` (the repo shows otherwise),
`not_found` (nothing in the repo shows it either way). `text_ok` is false
when the text states a fact that is in no claim. `level_ok` is false when the
section breaks its level's rule. A question's verdict: `ok`, `wrong_key`,
`two_right`, `not_in_lesson`, `guessable` (answerable without the lesson),
`unclear`.

**After a fix.** When a lesson is corrected because of a verdict, the claim
(or the question) in the check file gets `"resolved": "rewritten"` or
`"resolved": "removed"`. The first verdict stays, so the report can say how
good the first draft was.

**A statement taken out.** A wrong statement is never published: after the
last fix round the writer takes out every claim still `wrong`, with the
sentence of the text that says it, and marks its verdict `"resolved":
"removed"`. The check file keeps that verdict and its number; the lesson's
`claims` are then the verdicts that are not removed, in the order of their
numbers. Claims 0 to 2, claim 1 taken out:

```json
{"section": "s3", "claims": [
  {"claim": 0, "verdict": "supported", "note": ""},
  {"claim": 1, "verdict": "wrong", "note": "…", "resolved": "removed"},
  {"claim": 2, "verdict": "partly", "note": "…"}]}
```

The lesson's `s3` then has two claims: the first is claim 0, the second is
claim 2. When the section's only claim goes, the section becomes kind
`unknown` (no claims, no evidence) with its question in `open_questions`.
`assemble.py` refuses a course with a claim that is still `wrong` and not
taken out; the report counts what was taken out.

**A second check.** A checker that looks at the rewritten wording adds
`"second": {"verdict": "...", "note": "..."}` to the claim or the question
(the same verdict words), and `"second_text_ok": true | false` (with
`"second_note"`) to a section whose text was flagged. What holds for a claim
today is its second verdict when it has one, `rewritten` when it was changed
and not checked again, else its first verdict. A section is marked with the
worst of its claims: `supported`, `rewritten`, `partly`, `not_found`, `wrong`.

**A lesson extended later.** The checker of a lesson on request that was
extended adds an entry to `sections` for each new section and one to `quiz`
for each new question (`question` is its index in the lesson's quiz), each
with `"commit"`: the commit it checked them at. Nothing that is there
changes; the file's own `commit` stays the first check's. A section whose
entry names another commit than its lesson carries it in `data.js`, and the
site's source sheet names it.

**Not checked.** A section or a question of a lesson on request without a
verdict (no check file yet, a check that stopped, or added since) is a
validator warning that says "not checked", and the site marks such a
section `unchecked`. `/learn` goes back to a checker until there is none. A
built lesson's check file still needs a verdict for every claim and
question: there a missing one is an error.

## The assembled course: site/data.js

One classic script, so the course opens from a folder without a server:

```js
window.COURSE = {
  "format": 1,
  "built": "2026-12-05",
  "projects": [{
    "id": "parcel-point", "name": "…", "owner": "", "line": "…",
    "checked": {"commit": "3f9c2a71", "date": "2026-12-02", "note": ""},   // the commit most check files
                                                 // name (HEAD when no check file names one)
    "groups": [...], "parts": [...],            // map.json; each part also has "lessons": [ids]
    "terms": {...},                              // terms.json and every lesson's terms
    "steps": [{"id": 0, "name": "…"}],           // outline.json; the step for lessons on request has "asked": true
    "lessons": [...],                            // the lesson files, in outline order; a section may carry
                                                 // "check": "supported" | "rewritten" | "partly" | "wrong" |
                                                 // "not_found" | "unchecked" (what holds for it today);
                                                 // and "check_notes": [the checker's notes behind that mark];
                                                 // a lesson may carry "updated": <week id>; a lesson on
                                                 // request keeps its "asked"; a lesson whose check file
                                                 // names another commit than "checked" carries "commit",
                                                 // and so does a section checked at another commit than
                                                 // its lesson (added when the lesson was extended)
    "weeks": [...],                              // the week files, newest first
    "test": [...],                               // the questions marked "test", each with "lesson": id
    "report": {"lessons": 12, "lessons_asked": 0, "parts": 10, "parts_with_a_lesson": 10,
               "claims": 300, "supported": 290, "partly": 6, "wrong": 0, "not_found": 4,   // first check
               "removed": 0,                                                                 // taken out after it
               "unchecked": 0, "resolved": 8, "second": 8, "second_supported": 7,          // fixed afterwards, checked again
               "questions": 80, "questions_checked": 80, "questions_ok": 78, "questions_resolved": 2,
               "questions_second": 2, "questions_second_ok": 2,
               "open_questions": [{"lesson": "…", "question": "…", "where": "…"}]}
  }]
};
```
