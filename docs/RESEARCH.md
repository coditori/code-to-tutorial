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
