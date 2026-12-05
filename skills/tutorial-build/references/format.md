# The course format (version 1)

Everything a build writes is data: JSON files in the target repo's tutorial
folder. Agents never write HTML. `scripts/validate.py` checks every rule on this
page that a script can check; `scripts/assemble.py` turns the folder into a site.

```
<tutorial folder>/          default tutorial/, set in config.json
  config.json               the wizard's answers                 (build)
  map.json                  groups and parts                     (mapper)
  terms.json                the project's shared words           (mapper)
  outline.json              steps and planned lessons            (build)
  lessons/<id>.json         one lesson                           (lesson writer)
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
  "groups": [{"id": "see", "name": "What readers see"}],
  "parts": [
    {"id": "api", "name": "API", "group": "serve",
     "line": "One sentence a product owner understands.",
     "paths": ["src/ario/serve/app.py", "src/ario/serve/tools/"],
     "needs": ["database"]}
  ]
}
```

`id` is lower case with dashes. `paths` are files or folders (a folder ends in
`/`), from the repo's root. `needs` lists the parts this part uses. A lesson
names a part by its `name`, spelled exactly so.

## terms.json

```json
{"model-year": "One model of one build year and fuel, for example a 2021 petrol Toyota Yaris."}
```

## A lesson: lessons/<id>.json

```json
{
  "id": "scoring",
  "step": 1,
  "title": "The score",
  "minutes": {"1": 2, "2": 4, "3": 7},
  "parts": ["scoring", "register"],
  "promise": "You can say what the score measures and when a car gets none.",
  "picture": {"kind": "flow", "caption": "From facts to one number.",
              "steps": [{"part": "scoring", "text": "Each part is ranked among cars of similar price"}]},
  "sections": [
    {"id": "s1", "level": 1, "kind": "text",
     "heading": "What it measures",
     "text": "Two short paragraphs at most.",
     "claims": ["The score looks 5 years ahead."],
     "evidence": [{"path": "docs/SCORE_RULES.md", "quote": "copied exactly from the file"}]}
  ],
  "terms": {"APK": "The yearly roadworthiness test in the Netherlands."},
  "quiz": [
    {"type": "one", "level": 1, "from": "s1", "test": true,
     "question": "…", "options": ["…", "…", "…", "…"], "answer": 0, "why": "…"},
    {"type": "part", "level": 1, "from": "s2", "question": "…", "answer": "scoring", "why": "…"},
    {"type": "order", "level": 2, "from": "s3", "question": "…",
     "items": ["first", "second", "third", "fourth"], "why": "…"}
  ],
  "open_questions": [{"question": "Why does the nightly run start at 04:30?", "where": "src/ario/tools/daily.py"}]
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
| `heading` | At most 60 characters. Says the point, not the topic: "Only the load deletes", not "Deletion" |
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

## A week: weeks/<id>.json

```json
{
  "id": "2026-w49",
  "title": "The score counts faults per inspection",
  "from": "2026-11-26", "to": "2026-12-02",
  "minutes": 6,
  "items": [
    {"id": "c1", "part": "scoring", "heading": "…",
     "before": "…", "after": "…", "why": "…", "for_you": "…",
     "claims": ["…"],
     "evidence": [{"path": "…", "quote": "…"}],
     "changes": ["#180"]}
  ],
  "quiz": [ … 3 to 5 questions, "from" names an item id … ],
  "updates": {"scoring": ["s4"]}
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
  "id": "scoring",
  "commit": "6715b484",
  "sections": [
    {"section": "s1", "claims": [
      {"claim": 0, "verdict": "supported", "note": ""},
      {"claim": 1, "verdict": "wrong", "note": "The file says 75,000 km, not 50,000.",
       "fix": "The score looks 5 years and 75,000 km ahead."}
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

**A second check.** A checker that looks at the rewritten wording adds
`"second": {"verdict": "...", "note": "..."}` to the claim or the question
(the same verdict words), and `"second_text_ok": true | false` (with
`"second_note"`) to a section whose text was flagged. What holds for a claim
today is its second verdict when it has one, `rewritten` when it was changed
and not checked again, else its first verdict. A section is marked with the
worst of its claims: `supported`, `rewritten`, `partly`, `not_found`, `wrong`.

## The assembled course: site/data.js

One classic script, so the course opens from a folder without a server:

```js
window.COURSE = {
  "format": 1,
  "built": "2026-12-05",
  "projects": [{
    "id": "carbitrage", "name": "…", "owner": "", "line": "…",
    "checked": {"commit": "6715b484", "date": "2026-12-02", "note": ""},
    "groups": [...], "parts": [...],            // map.json; each part also has "lessons": [ids]
    "terms": {...},                              // terms.json and every lesson's terms
    "steps": [{"id": 0, "name": "…"}],           // outline.json
    "lessons": [...],                            // the lesson files, in outline order; a section may carry
                                                 // "check": "supported" | "rewritten" | "partly" | "wrong" |
                                                 // "not_found" | "unchecked" (what holds for it today);
                                                 // and "check_notes": [the checker's notes behind that mark];
                                                 // a lesson may carry "updated": <week id>
    "weeks": [...],                              // the week files, newest first
    "test": [...],                               // the questions marked "test", each with "lesson": id
    "report": {"lessons": 19, "parts": 19, "parts_with_a_lesson": 19,
               "claims": 300, "supported": 290, "partly": 6, "wrong": 0, "not_found": 4,   // first check
               "unchecked": 0, "resolved": 8, "second": 8, "second_supported": 7,          // fixed afterwards, checked again
               "questions": 80, "questions_checked": 80, "questions_ok": 78, "questions_resolved": 2,
               "questions_second": 2, "questions_second_ok": 2,
               "open_questions": [{"lesson": "…", "question": "…", "where": "…"}]}
  }]
};
```
