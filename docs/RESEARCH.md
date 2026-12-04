# Research record (2026-12-05)

What exists, what the research says, and how each fact was checked.

**Marks.** `[page]` a research agent read the page itself in this session.
`[snippet]` only a search result's summary was read. `[local]` measured on this
computer. `[gemini]` stated in the owner's Gemini report and not checked here.
Star counts are as shown on 2026-12-05.

Five research agents ran in parallel (existing tools, skills repositories,
analysis and rendering tools, evaluation research, Claude Code and Copilot
documentation). The owner's Gemini report was read in the browser up to and
including its quiz filter; its last part (new-joiner agents, first version,
roadmap) was cut off by the reading tool and is not covered here.

## 1. Does this exist already?

Short answer: the parts exist, the whole does not. Two projects are close and
one of them is very large.

| Project | What it makes | Stars, licence | Quiz | Cards | Progress | Roles | Chat | Update | Checks its own output |
|---|---|---|---|---|---|---|---|---|---|
| [Understand-Anything](https://github.com/Lum1104/Understand-Anything) `[page]` | A knowledge graph, a web dashboard, guided tours, `/understand-onboard`, `/understand-diff`. Tree-sitter plus model summaries. Runs in Claude Code and 17 other agents | 95.5k, MIT, pushed 2026-11-25 | no | no | not stated | detail level by reader (junior, PM, power user) | yes | yes (changed files, optional commit hook) | not stated |
| [codebase-to-course](https://github.com/zarazhangrui/codebase-to-course) `[page]` | One offline HTML course: scroll modules, code beside plain English, animated diagrams, glossary | 5.9k, **no licence**, last push 2026-03-30 | yes | no | a scroll bar only | no | no | no | no |
| [codebase-to-course v2](https://agentictaskx.github.io/projects/codebase_to_course_v2/) (a fork) `[page]` | The model writes JSON per module, a build script makes the HTML. 15 element types. Its page says it has no quality testing | n/a | yes | no | no | no | no | per module | no |
| [PocketFlow Tutorial-Codebase-Knowledge](https://github.com/The-Pocket/PocketFlow-Tutorial-Codebase-Knowledge) `[page]` | Markdown chapters about roughly 10 core ideas of a repo. Needs a model API key | 12.8k, MIT, pushed 2026-05-31 | no | no | no | no | no | no | no |
| [CodeWiki](https://github.com/FSoft-AI4Code/CodeWiki) `[page]` | Markdown docs per module from a dependency graph, `--update` | 1.9k, MIT | no | no | no | no | no | yes | yes: CodeWikiBench, a rubric scored by a judge model |
| [DeepWiki](https://docs.devin.ai/work-with-devin/deepwiki) (Cognition) `[page]` | A hosted wiki with diagrams and questions. Free for public repos, paid for private. 30 pages at most (80 for enterprise) | commercial | no | no | no | no | yes | not described | no |
| [Google Code Wiki](https://developers.googleblog.com/en/introducing-code-wiki-accelerating-your-code-understanding/) `[snippet]` | A hosted wiki for open-source repos with a Gemini chat, made again after changes | commercial preview | no | no | no | no | yes | yes | no |
| [deepwiki-open](https://github.com/AsyncFuncAI/deepwiki-open), [OpenDeepWiki](https://github.com/AIDotNet/OpenDeepWiki) `[page]` | Self-hosted wikis. Need model keys and a server | 18.5k and 3.7k, MIT | no | no | no | no | partly | partly | no |
| [CodeQuiz](https://github.com/nessielabs/codequiz) `[page]` | A Claude Code skill that quizzes one person on a repo: mastery file, streaks, repeat of wrong topics | 14, MIT | yes | no | one person | no | no | no | no |
| [microsoft/codetour](https://github.com/microsoft/codetour) `[page]` | Tours recorded by a person, played in VS Code | 4.6k, MIT | no | no | no | no | no | no | no |
| mattpocock [`teach`](https://github.com/mattpocock/skills) skill `[page]` | Teaches a **topic** over several sessions: HTML lessons, quiz widgets, learning records in files. Not built from a repo | part of 339k | yes | no | files on disk | no | the session | n/a | no |

Also seen and not close: Swimm (commercial, docs tied to code) `[snippet]`,
Windsurf Codemaps `[snippet]`, `ce-explain` in EveryInc's plugin `[page]`,
`bmad-walkthrough` `[page]`.

Not checked (searches gave nothing usable): Greptile, Onboard AI, Driver AI,
DeepDocs, Davia, GitDiagram, RepoAgent, Mintlify, Copilot Spaces.

**What nobody ships, within what was checked:**

1. A course that is tested on reader agents and scored, with the score driving fixes.
2. Role tracks with their own ladders.
3. Word cards from a codebase.
4. Progress that survives an update of the course.
5. A dated "what's new" lesson made from the repo's changes.
6. A feedback loop from readers back into the next build.

**What users complain about in the existing tools** (this is the list to beat):

- Invented architecture. DeepWiki described a build system a project never used `[snippet]` ([blopker](https://blopker.pages.dev/writing/12-deepwiki)); "at best dry reference, at worst a dumpster fire of hallucinations" `[page]` ([passo.uno](https://passo.uno/ai-wikis-docs-teather-as-a-service/)).
- Stale pages that cannot be fixed or removed `[snippet]` ([OpenWrt forum](https://forum.openwrt.org/t/important-consideration-deepwiki-ai-generated-docs-may-contain-inaccuracies/249471)).
- Vague then too detailed, wordy, an obsolete repo not flagged `[page]` ([The Register on Code Wiki](https://www.theregister.com/2025/11/17/google_previews_code_wiki/)).
- "AI cannot know the why", wrong diagrams mislead `[page]` ([HN on Codemaps](https://news.ycombinator.com/item?id=45813767)).
- A quiz with a wrong "right answer" teaches the wrong thing with confidence `[snippet]` ([Mergify](https://mergify.com/blog/new-hire-on-a-codebase-i-didnt-write)).

**One study that matters most.** LACY (Bilkent University with Beko, FSE 2026
industry track, [arXiv 2603.25391](https://arxiv.org/abs/2603.25391)) `[snippet,
read in two search results]`: on a legacy system of 30K+ lines, learners with
tours that an expert had guided scored 83% on quizzes, learners with AI-only
tours 57%. A course no person who knows the project has looked at teaches worse.
The product has to make that look cheap, not skip it.

**Why now.** Margaret-Anne Storey names the problem "cognitive debt": a team's
shared understanding of its system erodes faster than it is rebuilt, more so
with AI agents writing code `[snippet]` ([her post](https://margaretstorey.com/blog/2026/02/09/cognitive-debt/),
[Fowler's notes](https://martinfowler.com/fragments/2026-04-02.html)).
The Gemini report adds Octoverse 2026 figures on agent-made pull requests
`[gemini]`; they were not checked here and the proposal does not rest on them.

## 2. The skills repositories

| Repo | Stars, last commit `[page]` | What to learn from it |
|---|---|---|
| [mattpocock/skills](https://github.com/mattpocock/skills) | 339k, 2026-12-04 | One repo that is a Claude Code plugin, its own marketplace, a Codex and Copilot marketplace and an `npx skills add` source at once. Short skills (the interview skill is about 25 lines). Reference text in sibling files. Its interview asks in rounds, each question with a recommended answer worded so "yes" accepts it; facts are looked up, never asked. A one-time setup skill reads the repo first and writes the choices to a file. Every skill that starts a subagent says "fresh context" in plain words |
| [obra/superpowers](https://github.com/obra/superpowers) | 333k, 2026-11-03 (v7.0.2) | Manifests for many agents in one repo, with a reference file per agent that maps tool names. Skills are tested like code: run a pressure scenario without the skill, write the skill, close the loopholes. Plans and ledgers are files on disk. A size check on skills |
| [anthropics/skills](https://github.com/anthropics/skills) | 204k, 2026-12-04 | `skill-creator` measures a skill: runs with and without it, a grader agent, pass rate, time and tokens as mean and spread, a viewer for the results |
| [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) | 239k, 2026-04-20 | One skill of about 60 lines of principles (state assumptions, keep it simple, change only what is needed, verify each step). No workflow in it. Useful as rules for the lesson writers: say what is not known instead of guessing |
| [github/spec-kit](https://github.com/github/spec-kit), [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | 154k, 56k | Both need a real installer and a CLI. A warning more than a model: the install is heavier |

**The Agent Skills standard** ([spec](https://github.com/agentskills/agentskills)) `[page]`:
a folder with `SKILL.md` and optional `scripts/`, `references/`, `assets/`.
Required front matter: `name` (lower case and hyphens, equal to the folder name)
and `description`. Its client list names Claude Code, Copilot, VS Code, Codex,
Cursor, Gemini CLI, opencode and others.

**Can one repo serve every agent?** Yes, two large repos do `[page]`. It needs
`skills/<name>/SKILL.md`, `.claude-plugin/plugin.json` and
`.claude-plugin/marketplace.json`; `npx skills add` finds `skills/` with nothing
more. Things that do not carry over: Claude-only front matter, hooks and
subagent settings. A user must install either the plugin or the plain skills,
not both (every skill would show twice).

**Is Markdown enough for the workflow?** Yes, with a few scripts. None of the
Markdown-first repos needs a server or its own CLI. Scripts appear where a
fixed check pays off (validators, score tables).

## 3. Claude Code and Copilot facts that shape the design

All from the official docs as read 2026-12-05 `[page]`.

- **Plugin layout**: `.claude-plugin/plugin.json` (only `name` required), then at
  the root `skills/`, `agents/`, `commands/`, `hooks/hooks.json`, `bin/`,
  `workflows/`. Install: `/plugin marketplace add <owner>/<repo>`, then
  `/plugin install <name>@<marketplace>`. A project can list the plugin in its
  committed `.claude/settings.json`; each teammate still installs it once.
  ([plugins reference](https://code.claude.com/docs/en/plugins-reference.md),
  [install](https://code.claude.com/docs/en/plugins/install.md))
- **Skills**: keep `SKILL.md` under 500 lines; `${CLAUDE_SKILL_DIR}` and
  `${CLAUDE_PLUGIN_ROOT}` point at the skill's own files.
  ([skills](https://code.claude.com/docs/en/skills.md))
- **Questions to the user**: the question tool takes 1 to 4 questions a call,
  2 to 4 options each, single or multi choice, plus free text `[local: the tool
  as defined in the Claude Code on this computer]`. A wizard has to fit that.
- **Subagents**: a model per subagent (a cheaper one for some work), 20 at once
  by default. ([sub-agents](https://code.claude.com/docs/en/sub-agents.md))
- **Workflows**: a script that runs many agents in a fixed order; a plugin can
  ship one in `workflows/`. Claude Code only.
  ([workflows](https://code.claude.com/docs/en/workflows.md))
- **No hook fires on a git commit or merge.** Freshness needs git's own hooks or
  CI. ([hooks](https://code.claude.com/docs/en/hooks.md))
- **CI**: `anthropics/claude-code-action@v1` runs a prompt on any GitHub event
  and can install plugins. It needs an API key or an OAuth token tied to one
  person's subscription. ([github-actions](https://code.claude.com/docs/en/github-actions.md))
- **Headless**: `claude -p` with `--output-format stream-json`, `--json-schema`,
  `--allowedTools`, `--resume`. `--bare` never reads the subscription login.
  ([headless](https://code.claude.com/docs/en/headless.md))
- **Terms**: "Unless previously approved, Anthropic does not allow third party
  developers to offer claude.ai login or rate limits for their products,
  including agents built on the Claude Agent SDK."
  ([agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview.md))
  The docs do not say whether a script that drives a person's own login on
  their own machine is covered. This decides how the chat can work (proposal
  section 9).
- **Plugin evals**: `claude plugin eval` runs cases with and without the plugin,
  three times each, with graders. Needs Claude Code v2.1.269+.
  ([plugin-evals](https://code.claude.com/docs/en/plugin-evals.md))
- **Copilot**: reads skills from `.github/skills`, `.claude/skills`,
  `.agents/skills`; has plugin marketplaces (`copilot plugin marketplace add`),
  custom agents and a non-interactive mode (`copilot -p`).
  ([about agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills),
  [CLI plugins](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-cli-plugins))
  Not checked: whether Copilot reads a Claude plugin manifest.

## 4. Finding the parts of a repo

| Tool | Needs a model? | Languages | Licence | Stars `[page]` | Fit |
|---|---|---|---|---|---|
| [graphify](https://github.com/safishamsi/graphify) (now Graphify-Labs) | Code: no (tree-sitter). Docs and media: an optional model pass | about 40 | Apache-2.0 and MIT as the page shows | 157k | First engine. Gives `graph.json`, communities, most-connected nodes, a commit hook, an update of changed files only |
| [codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp) | no | 164 grammars, also Dockerfile, K8s, Terraform | MIT | 49.6k | Second engine to try |
| [tree-sitter-language-pack](https://github.com/Goldziher/tree-sitter-language-pack) | no | 300+ | MIT | 490 | The base if we ever parse ourselves |
| aider's repo map | no | many | Apache-2.0 | 50.4k | A method to copy (tags plus PageRank), not a library |
| [SCIP](https://github.com/sourcegraph/scip) | no | per-language indexers | Apache-2.0 | 913 | Exact, but needs a working build per language. Not for "any repo" |
| [Serena](https://github.com/oraios/serena) | a model drives it | 40+ | GPL-3.0 app | 32k | For looking around at run time, not for a course. Licence is a concern |
| [GitNexus](https://github.com/abhigyanpatwari/GitNexus) | no | 18 | non-commercial | 49.1k | Avoid: licence |
| GitHub stack-graphs | no | n/a | n/a | 876 | Archived 2025-09-09. Do not use |
| code-maat | no | any (reads git log) | not checked | n/a `[snippet]` | Churn and files that change together |

No tool was found that ranks parts by both how much depends on them and how
often they change. We combine the two ourselves.

**Measured on carbitrage** `[local]` (graphify's existing output there, built at
commit `6715b484`):

- Git holds 5,995 files; 5,013 are photos. Code: 328 Python, 134 TypeScript,
  68 Astro files. 17 decision records, 100 Markdown files in all. 27 direct
  dependencies for Python and the site, dev tools apart.
- graphify read 780 files, about 2.2 million words: 9,955 nodes, 24,107 edges,
  405 communities.
- 94% of edges are read from code, 6% inferred.
- The list of community hubs holds test files, document titles and the names of
  libraries (`re`, `json`, `os`, `pandas`, `sqlite3`) beside the real parts
  (`CarView.astro`, `export_data.py`, `run_pipeline.py`, `bundle.py`).
- The latest graph cost no model tokens. Two earlier graphify runs that used a
  model cost about 1.0 million input tokens for 395 files
  (`graphify-out/cost.json`).

So a raw graph is not a course outline. A step is needed that turns 405
communities into 10 to 20 named parts a person would recognise (proposal
section 5).

**Language share.** Octoverse 2026 keeps TypeScript first, Python second and
JavaScript third by contributors `[snippet]`. No share of public repos could be
read from a page, so the proposal quotes none.

**From the Gemini report, not checked** `[gemini]`: vendor benchmarks put
graphify at 93 to 98% recall on module imports and about 35% on single calls;
it slows down above about 20,000 files; commit hooks that rebuild a graph can
pile up under fast commits and once broke a rebase. Worth testing ourselves
before relying on either the good or the bad figures.

## 5. Drawing the course

Every docs generator checked (Docusaurus, VitePress, Starlight, Fumadocs, MkDocs,
mdBook) is built around a served site and most need Node to build `[page]`.
Search in Starlight (Pagefind) is blocked when a page is opened from disk
`[snippet]`. MkDocs Material is in maintenance mode `[snippet]`.

A browser also blocks `fetch` of a local JSON file on `file://`, so a course
that must open from a folder has to carry its data as a script file.

Building blocks read on their pages: [ts-fsrs](https://github.com/open-spaced-repetition/ts-fsrs)
(spaced repetition, MIT, 904), [Cytoscape.js](https://github.com/cytoscape/cytoscape.js)
(graphs you can click, MIT, 11.3k), [Mermaid](https://github.com/mermaid-js/mermaid)
(diagrams from text, MIT, 91.3k), [giscus](https://github.com/giscus/giscus)
(comments kept in GitHub Discussions, MIT, 12.3k; the reader signs in with GitHub).

Not researched: D2, ELK, dagre, xyflow, Shiki, H5P, QTI, Anki export, xAPI,
PocketBase, Supabase. Each is read on its own page before it is used.

## 6. Testing a course with reader agents

**Reader agents.**

- A strong model told to be a weak learner does not become one. "Towards Valid
  Student Simulation" (2026) calls it the competence paradox `[page]`
  ([arXiv 2601.05473](https://arxiv.org/abs/2601.05473)). "Can LLMs Estimate
  Student Struggles?" (ACL 2026, 20+ models): models cannot reliably mimic
  proficiency levels, and scale does not fix it `[page]`
  ([arXiv 2512.18880](https://arxiv.org/abs/2512.18880)).
- Simulated classes can still rank questions by difficulty: r = 0.72 against 100
  real students `[page]` ([Generative Students](https://arxiv.org/abs/2405.11591));
  r = 0.75 to 0.82 against national test data, and a weaker model predicted
  better than stronger ones `[page]` ([arXiv 2601.09953](https://arxiv.org/abs/2601.09953)).
- No paper was found that tests a generated course about one repo this way. The
  design in the proposal (score with the course minus score without it, on
  facts only this repo holds) is ours, not published work.

**Is the course true, does it cover enough.**

- [FActScore](https://arxiv.org/abs/2305.14251) `[page]`: split a text into
  single facts and count the share a trusted source supports. That is precision.
- DocAgent (Meta, ACL 2025) `[page for the names]` ([arXiv 2504.08725](https://arxiv.org/abs/2504.08725)):
  completeness, helpfulness, truthfulness; truthfulness checks that the code
  names in a doc exist in the repo.
- [CodeWikiBench](https://arxiv.org/abs/2510.24428) `[page]`: a rubric of what
  the docs should hold, scored by judge agents; CodeWiki 68.79% against
  DeepWiki 64.06%.
- SWE-QA `[snippet]` ([arXiv 2509.14635](https://arxiv.org/abs/2509.14635)):
  repo questions sorted into what, why, where, how.
- No paper was found that proves "most depended on" or "changes most" matches
  what experts say a newcomer must know. Treat that list as a proposal the
  owner confirms, not as truth.

**Judges.**

- A judge model agrees with experts mostly on questions it can answer itself; a
  reference answer closes most of the gap `[page]` ([No Free Labels](https://arxiv.org/abs/2503.05061)).
- Models recognise and prefer their own text `[page]` ([arXiv 2404.13076](https://arxiv.org/abs/2404.13076)).
  A panel of different smaller judges beat one large judge at a seventh of the
  cost `[page]` ([arXiv 2404.18796](https://arxiv.org/abs/2404.18796)).
- Report the standard error with every score `[snippet]` ([arXiv 2411.00640](https://arxiv.org/abs/2411.00640)).
  No study says how many runs are enough; we measure the spread ourselves.

**Loops.** Anthropic's evaluator-optimizer pattern fits when the criteria are
clear and feedback measurably helps `[page]` ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)).
GEPA and MIPRO improve prompts against a metric `[page]`
([2507.19457](https://arxiv.org/abs/2507.19457), [2406.11695](https://arxiv.org/abs/2406.11695));
they are for the tool's own prompts later, not for one course.

**Learning.**

- Being tested beats reading again on a later test `[snippet]` (Roediger and
  Karpicke 2006).
- What helps a beginner slows down someone who already knows the field (the
  expertise reversal effect) `[snippet]` ([Kalyuga 2007](https://link.springer.com/article/10.1007/s10648-007-9054-3)).
  Seniors must be able to skip.
- FSRS schedules reviews better than the older SM-2 in 99.6% of 9,999 Anki
  collections, by the project's own benchmark `[snippet]`.
- Gamification: small positive effects (g = 0.49 on learning, 0.36 on
  motivation) `[snippet]` ([Sailer and Homner 2020](https://link.springer.com/article/10.1007/s10648-019-09498-w)).
  Duolingo's streak numbers are its own tests, not independent.

Not sourced in this round: worked examples, pre-testing, what leaderboards do
to people, classical item analysis for quiz questions.

## 7. The Gemini report beside this research

Agreed, and taken into the proposal:

- No tool does the whole job.
- The agent writes data, a fixed viewer draws it. The agent never writes HTML.
- Its own repo, shipped as skills by the open standard, started by the user and
  never by a hook.
- A quiz question that can be answered without the course is thrown out.
- Where the code does not say why, the lesson says "not documented" and asks
  the owner. It never guesses.
- Commit hooks only refresh free local data. Model work runs on request or on a
  schedule.
- A fixed, small number of fix rounds.

Different here, with the reason:

| The Gemini report | This proposal | Why |
|---|---|---|
| Its table of rivals lists small experiments of 0 to 28 stars | Understand-Anything (95.5k) and codebase-to-course (5.9k) are the two closest | Both read on their pages today. They change the positioning |
| Build the viewer on the user's computer with Vite | Ship the viewer already built | No Node, nothing to install, the course opens from a folder |
| Every lesson rewritten per persona | A role picks lessons and depth; one text | A third of the cost, one text to keep true. Rewrite only where the test shows a role fails |
| Six analysers in step 1 (SQL lineage, PySpark, a diff engine, SCIP) | One graph engine and a plain scan first | Add an analyser when a test repo needs it, with a measurement |
| Fixed gates (faithfulness 0.92, lift 0.50, guess rate 35%) | Targets are set after the first measurements | The numbers have no source |
| Reader agents as "cognitive prototypes" of a junior | Reader agents are a reading test. Real people calibrate it | Two 2026 papers: a prompt does not make a strong model weak |
| A local bridge to `claude -p` and a team database in the design from the start | Both later | The terms sentence above needs a check; a first version has to prove the course first |
| Many cost figures, some "modeled" | No cost figure until we measure one | The owner's rule: every figure traces to a source |

---

# Round 2 (2026-12-05, deeper)

Four more research agents: a capability matrix of the 12 closest tools read
from their real files, a wider net for tools round 1 did not check, evidence
for and against the value, and a search for what does not exist. The
conclusions are in [VERDICT.md](VERDICT.md).

## 8. Corrections and additions to round 1

- **Understand-Anything** has moved to [Egonex-AI/Understand-Anything](https://github.com/Egonex-AI/Understand-Anything)
  (v2.9.8) `[page]`. It ships more than round 1 said: `/understand-onboard`
  writes an onboarding guide (overview, layers, tour, file map, hotspots), an
  agent `code-lesson-writer` writes a lesson per file, `/understand-domain`
  extracts business domains and flows, `/understand-diff` shows what a change
  touches. A request for a quiz (issue #605) was closed. Multi-repo is an open
  request (issue #219).
- **codebase-to-course** is written for readers "with zero technical
  background" `[page]`. So a course for people who do not code exists. It keeps
  no progress (only a scroll bar) and its skill says not to show the outline
  for approval.
- **`ce-explain`** (Every) `[page]` explains a work window or a diff with
  citations to files, commits and pull requests, tells documented reasons from
  inference, and lists what stays unanswered. It is the nearest thing to a
  "what changed" lesson, as an explanation on request, with no quiz and no team.

**Tools round 1 missed:**

| Tool | What it does | Traction | Mark |
|---|---|---|---|
| [repo-tutor](https://skillsdirectory.com/skills/mathews-tom-repo-tutor) (Mathews-Tom/armory) | A repo to one offline HTML guide of six lesson pages, progress, glossary; statements labelled Observed / Inferred / Unknown | 344 stars, MIT | `[page, a directory listing]` |
| [learn-codebase](https://github.com/ktaletsk/learn-codebase) | A tutor that asks questions about a repo, with a review queue and a learning journal | 122 stars, MIT | `[page]` |
| [coding-tutor](https://skills.every.to/skills/coding-tutor) (Every) | Tutorials from your own code that build on each other, one-question quizzes, a 1 to 10 understanding score, repeats from 2 to 144 days | not stated | `[page]` |
| [pr-quiz](https://github.com/dkamm/pr-quiz) | A GitHub Action that quizzes the author on their pull request before merge | 211 stars | `[page]` |
| Commit Comprehension Gate, sphinx-ci, PR Guard, GrillMyCode | The same idea, four more times | small | `[snippet]` |
| [Crew Check](https://mcpmarket.com/tools/skills/crew-check) | A 10-question onboarding exam from git history and pull request habits, for people or agents | not stated | `[page]` |
| [RepoIQ](https://www.producthunt.com/posts/repoiq) | A public repo to an "interactive learning path" | 15 upvotes | `[page]` |
| Code Guro, CodeBook, Khodkar | A repo explained for product managers or support | small | `[snippet]` |
| [Greptile knowledge base](https://www.greptile.com/docs/how-greptile-works/knowledge-bases) | Generated docs per repo that new engineers can read, kept current. Part of a code review product | commercial | `[page]` |
| Driver, CoreStory, Unblocked, Mintlify Autopilot, Dosu, DeepDocs, Davia | Generated or synced docs and question answering | commercial or open | `[snippet]` |
| [Copilot Spaces](https://github.blog/changelog/2026-06-02-copilot-spaces-is-now-generally-available/) | A shared space of code and docs to ask questions in; onboarding named as a use | general release 2026-06-02 | `[snippet]` |
| [Claude Code output styles](https://code.claude.com/docs/en/output-styles) | "Explanatory" and "Learning" styles teach while you build | built in | `[snippet]` |
| [Educative Enterprise Onboarding](https://www.educative.io/educative-enterprise-onboarding) | Learning plans from its course library and a company's docs, with a progress dashboard. Not from code | sold by a sales team | `[page]` |
| [LangChain WikiBench](https://langchain.com/blog/evaluating-openwiki-with-wikibench) | A reader agent answers questions from a wiki alone, the source alone, and both; judges score it. The wiki alone did much worse than the source. Internal to their OpenWiki | internal | `[page]` |
| [Cognitive Tours](https://arxiv.org/abs/2611.08456) (Storey) | People write tours that link needs, decisions, code and tests; AI skills check them for staleness | a research demo, under review | `[page]` |

**No product was found that sells a course made from a company's own code.**
Companies buy generated docs and question answering per seat, or a general
onboarding platform.

**Gone or absorbed:** CodeSee was bought by GitKraken on 2024-05-14 and later
ended commercial operations `[page for the purchase, snippet for the end]`.
Mutable.ai (Auto Wiki) is listed as acquired `[page, YC]`; a directory says by
Google in December 2024 `[snippet, weak]`. No founder's account of the reasons
was found.

**Searched and nothing found:** an onboarding course feature in Greptile,
Augment, Qodo, Bito, Cursor or JetBrains; repo upload in ChatGPT Study Mode or
Gemini Guided Learning; a GitHub source in NotebookLM; reader agents that test
a course; dated lessons from a repo's changes; role tracks for operations or
product readers from one repo.

## 9. The capability matrix

Read from each tool's real files (README, skill files, schemas, docs, issue
search). Y = has it, P = partly, N = read and absent, ? = could not be read.
Swimm (2022 pages only) and NotebookLM (no primary page for code) are weak.

Columns: UA Understand-Anything, C1 codebase-to-course, C2 its v2 fork,
PF PocketFlow tutorial, MT mattpocock teach, CQ CodeQuiz, CW CodeWiki,
DW DeepWiki, GW Google Code Wiki, NL NotebookLM, CE ce-explain, SW Swimm.

| # | Capability | UA | C1 | C2 | PF | MT | CQ | CW | DW | GW | NL | CE | SW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Input is a code repo | Y | Y | Y | Y | N | Y | Y | Y | Y | P | P | P |
| 2 | An ordered course | P | Y | Y | Y | P | N | N | N | N | N | N | P |
| 3 | A ladder with prerequisites | P | P | ? | P | P | P | N | N | N | N | N | N |
| 4 | Quizzes | N | Y | Y | N | Y | Y | N | N | N | Y | P | N |
| 5 | Cards or spaced repeats | N | N | N | N | P | Y | N | N | N | Y | N | N |
| 6 | Progress that is kept | N | N | N | N | Y | Y | N | N | N | ? | N | P |
| 7 | Tracks by role | P | N | N | N | N | N | N | N | N | N | P | N |
| 8 | A map you can click | Y | P | P | P | N | P | P | P | P | ? | N | ? |
| 9 | Readers who do not code | P | Y | Y | P | N | N | N | N | P | N | N | N |
| 10 | Statements link to evidence | Y | P | ? | ? | P | Y | ? | Y | Y | Y | Y | ? |
| 11 | Automatic fact check | N | N | N | N | N | N | P | N | N | N | P | N |
| 12 | Coverage of the core parts | N | N | N | N | N | P | P | N | N | N | N | P |
| 13 | Reader agents take a test | N | N | N | N | N | N | N | N | N | N | N | N |
| 14 | Fix loop from scores | N | N | N | N | N | N | N | N | N | N | N | N |
| 15 | Update when the repo changes | Y | N | P | N | N | N | Y | ? | Y | N | N | Y |
| 16 | What's new for the team | P | N | N | N | N | N | N | N | N | N | Y | N |
| 17 | Chat about the content | Y | N | N | N | P | P | N | Y | Y | ? | P | ? |
| 18 | Feedback into the next build | N | N | N | N | N | N | N | N | N | N | N | N |
| 19 | A wizard for the author | N | N | N | P | Y | P | P | P | N | N | N | N |
| 20 | Runs in the user's own agent | Y | Y | Y | N | Y | Y | Y | N | N | N | Y | N |
| 21 | A team view | N | N | N | N | N | N | N | N | N | N | N | P |
| 22 | Several repos or dependencies | N | N | N | N | N | N | N | ? | N | N | N | P |
| 23 | Games | N | N | N | N | N | Y | N | N | N | N | N | N |
| 24 | Lists what the code cannot answer | N | N | N | N | N | N | N | N | N | N | Y | N |
| | **Overlap (Y = 1, P = 0.5, of 24)** | 35% | 27% | 25% | 17% | 27% | 40% | 21% | 17% | 21% | 15% | 27% | 17% |

- Best single tool: CodeQuiz, 9.5 of 24 = 40%.
- Best two together: Understand-Anything and CodeQuiz, 13.5 of 24 = 56%.
- All twelve together: 18 of 24 = 75% (15 capabilities fully somewhere, 6 partly, 3 nowhere).
- Counting LangChain's internal WikiBench as "partly" for row 13: 77%.

**What these tools have that the 24 rows do not hold** (worth taking):

- A learner record that decides what to teach next (`teach`: a term enters the
  glossary only once understood; CodeQuiz: a skipped topic gets a spot check).
- A self-check with no script: questions first, answers below, each answer
  naming the mistake a plausible wrong answer shows (`ce-explain`).
- The "why" cited from commits and pull requests, with documented reasons kept
  apart from inference (`ce-explain`).
- A viewer that needs no model (`npx` viewer in Understand-Anything); the graph
  committed to the repo.
- Cost stated as a feature (CodeWiki: one update $0.34 against $21.48 for a
  full build, its own figure).

## 10. Evidence for and against the value

**For.**

- Anthropic's experiment, 2026-01-29, 52 mostly junior engineers learning a new
  library: the AI group scored 50% on a comprehension quiz, the hand-coding
  group 67% (p = 0.01); no significant gain in speed. Asking the AI questions
  kept scores at 65% or more; delegating gave under 40% `[page]`
  ([Anthropic](https://www.anthropic.com/research/AI-assistance-coding-skills)).
  Small, one library, a learning task.
- Octoverse 2026: agents started more than 40% of pull requests in September
  2026, from 17% in March; 1.3 billion merged in 12 months against 538 million
  the year before. GitHub calls the agent figures a floor and makes no claim on
  review burden `[page]` ([GitHub](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)).
- "Cognitive debt" ([Storey](https://margaretstorey.com/blog/2026/02/09/cognitive-debt/))
  and "comprehension debt" ([Osmani](https://addyosmani.com/blog/comprehension-debt/))
  `[page]`. Both name the problem; neither is data. Storey lists "how do we
  measure it?" as open.
- Onboarding takes long: about 6 months to full ramp across 2,642 engineers
  `[snippet, a vendor's figure: Pluralsight Flow]`.
- Quizzing works: effect sizes of 0.50 to 0.74 in meta-analyses of retrieval
  practice `[snippet]`. Mostly students, not working adults.

**Against.**

- Open online courses are finished by 4 to 7% of those who enrol `[snippet]`
  ([Penn GSE](https://www.gse.upenn.edu/news/new-study-shows-few-moocs-students-follow-through)).
  Employees are not the same group; no data on internal material was found.
- 64% of developers use AI to learn, 58% pair it with docs, more than a third
  of early and mid-career developers turn to AI first (about 900 respondents)
  `[page]` ([Stack Overflow](https://stackoverflow.blog/2026/03/16/domain-expertise-still-wanted-the-latest-trends-in-ai/)).
- Generated explanations are often wrong and stay wrong (round 1, section 1).
- Understand-Anything: a demo analysis took about 30 minutes and roughly
  200,000 tokens `[snippet]`. No sign of use by teams was found.
- Free features inside the agents (Copilot Spaces, Claude Code's styles,
  DeepWiki for public repos).
- Skills are crowded: listings on one directory rose from 2,179 to 40,285 in 20
  days `[snippet]`. The two largest repos were started by authors with an
  audience.
- Games: small effects, and no meta-analysis for working adults was found.
- METR's 2026 follow-up could not measure the effect of AI on developers
  because they refused to work without it `[page]`
  ([METR](https://metr.org/blog/2026-02-24-uplift-update/)). Productivity
  studies do not show a comprehension problem either way.

**Not found:** DORA 2026, JetBrains 2026, GitClear 2026, the original Hacker
News and Reddit threads, any data on whether people return to a generated
course, any sign that someone pays for this.

## 11. Seven angles, searched one by one

| Angle | Verdict | Nearest |
|---|---|---|
| Questions from decision records and written rules, for people and agents | Not found for people. Research exists on whether agents follow rule files ([2605.10039](https://arxiv.org/abs/2605.10039), [2602.11988](https://arxiv.org/abs/2602.11988)) `[snippet]` | Quizzes from git history, tests, docs |
| A map of who on the team understands what, from quizzes | Not found as a product. Maps from authorship exist | CodeScene, JetBrains Bus Factor Explorer `[snippet]` |
| A weekly lesson with a quiz from merges | Half: digests are common, the lesson and quiz are not | Devin's weekly changelog, `/understand-diff`, `ce-explain` |
| A test of whether any generated doc teaches | Partly, inside one vendor | LangChain WikiBench `[page]`, CodeWikiBench |
| A course for people who do not code | Small experiments | codebase-to-course, Code Guro |
| An exam first, lessons only for what was missed | Small experiments; the "only what was missed" part is thin | Crew Check, Tessl's onboarding check |
| A quiz on a pull request before merge | Taken: five tools | pr-quiz |

Also noticed: nobody re-tests what a person forgot, refreshed from merges; and
nobody publishes how often a generated quiz's answer key is wrong. One company
takes its answers from test assertions for that reason
([Mergify](https://mergify.com/blog/new-hire-on-a-codebase-i-didnt-write)) `[snippet]`.

**Limits of round 2.** Several arXiv numbers were seen only in search results
and were not opened. Hacker News and Product Hunt were reached through a
general search engine only. Star counts of most small tools were not read.
