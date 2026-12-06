#!/usr/bin/env python3
"""Check a tutorial folder against the course format (no model, standard library only).

    python3 validate.py <repo root> [--dir tutorial] [--only <id> ...]

Every rule of skills/tutorial-build/references/format.md that a script can check:
shapes, lengths, levels, that every term and part exists, and that every evidence
quote stands in the file it names. Exit code 1 when any error is found.

A lesson on request (it has "asked") has its own rules for the number of sections,
the levels, the minutes and the quiz; every other rule is a built lesson's. A section
or a question of it without a verdict (no check yet, or added since the check) is a
warning that says "not checked", not an error.

A claim taken out after a check keeps its verdict, marked "resolved": "removed"; the
lesson's claims are then the verdicts that are not removed, in their order. Evidence
from a path that config.json's never_read names is an error. Every odd shape is an
error line, never a traceback.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TERM = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
CODE = re.compile(r"`[^`]+`")
SECRET = re.compile(
    r"(AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|sk-[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{30,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})"
)
MARKUP = re.compile(r"(<[a-zA-Z/][^>]*>|\*\*|^#{1,6} |^\s*[-*] |\]\()", re.M)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERDICTS = {"supported", "partly", "wrong", "not_found"}
QUIZ_VERDICTS = {"ok", "wrong_key", "two_right", "not_in_lesson", "guessable", "unclear"}
ASKED_KEYS = {"question", "parts", "depth", "quiz", "on"}
ASKED_OPTIONAL = {"after"}        # the lesson the reader was reading when they asked


def compile_never(patterns) -> tuple[list[re.Pattern], list[str]]:
    """config.json's never_write as regular expressions, and an error for each one that is not."""
    compiled, problems = [], []
    for pattern in patterns if isinstance(patterns, list) else []:
        try:
            compiled.append(re.compile(pattern))
        except (re.error, TypeError) as error:
            problems.append(f"never_write {pattern!r} is not a regular expression ({error})")
    if not isinstance(patterns, (list, type(None))):
        problems.append("never_write must be a list of regular expressions")
    return compiled, problems


def question_problems(question, never: list[re.Pattern]) -> list[str]:
    """What is wrong with a reader's question as a lesson on request stores it (asked.question).
    learn.py add uses the same function, so a question it accepts can always be stored."""
    if not isinstance(question, str):
        return ["must be a text (empty when only parts were asked)"]
    problems = []
    if len(question) > 300:
        problems.append(f"has {len(question)} characters, at most 300")
    if SECRET.search(question):
        problems.append("holds something that looks like a secret")
    for pattern in never:
        found = pattern.search(question)
        if found:
            problems.append(f"holds '{found.group(0)}', which config.json never_write forbids")
    return problems


def never_read_match(path: str, pattern: str) -> bool:
    """Whether a path from the repo's root falls under one never_read pattern, read as in .gitignore:
    a pattern with a "/" before its end is anchored at the root, else it matches a name in any folder;
    a pattern ending in "/" names a folder (what is under it, not the folder itself); "*" stays in
    one name."""
    if not isinstance(pattern, str) or not pattern.strip("/ "):
        return False
    folder = pattern.endswith("/")
    body = pattern.strip().rstrip("/")
    names = [n for n in path.split("/") if n not in ("", ".")]
    if "/" in body:
        wanted = [n for n in body.lstrip("/").split("/") if n]
        if len(names) < len(wanted) + (1 if folder else 0):
            return False
        return all(fnmatch.fnmatchcase(n, w) for n, w in zip(names, wanted))
    last = len(names) - (1 if folder else 0)
    return any(fnmatch.fnmatchcase(n, body) for n in names[:last])


def is_id(value) -> bool:
    return isinstance(value, str) and bool(ID.match(value))


def squash(text: str) -> str:
    return " ".join(text.split())


def words(text: str) -> int:
    return len(TERM.sub(lambda m: m.group(1), text).split())


class Checker:
    def __init__(self, root: Path, folder: Path):
        self.root = root
        self.folder = folder
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.files: dict[str, str | None] = {}
        tracked = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"], capture_output=True, text=True, check=False
        )
        self.tracked = set(tracked.stdout.split("\0")) if tracked.returncode == 0 else None
        self.config = self.object("config.json", {})
        self.map = self.object("map.json", {"groups": [], "parts": []})
        self.shared_terms = self.object("terms.json", {})
        self.outline = self.object("outline.json", {"steps": [], "lessons": []})
        self.parts = {p["id"]: p for p in self.listed(self.map, "parts") if is_id(p.get("id"))}
        steps = self.listed(self.outline, "steps")
        self.steps = {s.get("id") for s in steps if isinstance(s.get("id"), int)}
        self.asked_steps = [s.get("id") for s in steps if s.get("asked") is True]
        self.planned = {e["id"]: e for e in self.listed(self.outline, "lessons") if isinstance(e.get("id"), str)}
        self.never, problems = compile_never(self.config.get("never_write", []))
        for problem in problems:
            self.err("config.json", problem)
        never_read = self.config.get("never_read", [])
        self.never_read = [p for p in never_read if isinstance(p, str)] if isinstance(never_read, list) else []
        if not isinstance(never_read, list) or len(self.never_read) != len(never_read):
            self.err("config.json", "never_read must be a list of paths and patterns")

    # ---- helpers
    def read(self, name: str, default):
        path = self.folder / name
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            self.errors.append(f"{name}: not valid JSON ({error})")
            return default

    def object(self, name: str, default: dict) -> dict:
        """A course file that must hold one JSON object; an error and the default when it does not."""
        value = self.read(name, default)
        if not isinstance(value, dict):
            self.err(name, "must hold one JSON object")
            return dict(default)
        return value

    @staticmethod
    def listed(data: dict, key: str) -> list[dict]:
        value = data.get(key)
        return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []

    def err(self, where: str, message: str) -> None:
        self.errors.append(f"{where}: {message}")

    def warn(self, where: str, message: str) -> None:
        self.warnings.append(f"{where}: {message}")

    def source(self, path: str) -> str | None:
        if path not in self.files:
            full = (self.root / path).resolve()
            inside = full.is_relative_to(self.root.resolve())
            context = full.is_relative_to((self.folder / "context").resolve())
            allowed = inside and (context or self.tracked is None or path in self.tracked)
            if not allowed or not full.is_file():
                self.files[path] = None
            else:
                self.files[path] = squash(full.read_text(encoding="utf-8", errors="replace"))
        return self.files[path]

    def text(self, where: str, value, limit_words: int | None = None, limit_chars: int | None = None,
             level: int = 3, lesson_terms: dict | None = None, marks: bool = True) -> None:
        if not isinstance(value, str) or not value.strip():
            self.err(where, "is empty")
            return
        if limit_words and words(value) > limit_words:
            self.err(where, f"has {words(value)} words, at most {limit_words}")
        if limit_chars and len(value) > limit_chars:
            self.err(where, f"has {len(value)} characters, at most {limit_chars}")
        if MARKUP.search(value):
            self.err(where, "holds Markdown or HTML; only [[term]], `name` and empty lines are allowed")
        if "—" in value or " · " in value:
            self.err(where, "holds an em dash or a middle dot between facts; write two sentences")
        if SECRET.search(value):
            self.err(where, "holds something that looks like a secret")
        for pattern in self.never:
            found = pattern.search(value)
            if found:
                self.err(where, f"holds '{found.group(0)}', which config.json never_write forbids")
        if CODE.search(value) and level < 3:
            self.err(where, f"names code ({CODE.search(value).group(0)}) below level 3")
        if not marks and (TERM.search(value) or CODE.search(value)):
            self.err(where, "may not hold [[terms]] or `names`")
        for match in TERM.finditer(value):
            key = match.group(2) or match.group(1)
            if key not in (lesson_terms or {}) and key not in self.shared_terms:
                self.err(where, f"uses the term [[{key}]], which is in neither the lesson's terms nor terms.json")

    def evidence(self, where: str, items, minimum: int = 1) -> None:
        if not isinstance(items, list) or not (minimum <= len(items) <= 3):
            self.err(where, f"needs {minimum} to 3 evidence entries")
            return
        for index, item in enumerate(items):
            spot = f"{where}.evidence[{index}]"
            item = item if isinstance(item, dict) else {}
            path, quote = item.get("path"), item.get("quote")
            if not isinstance(path, str) or not isinstance(quote, str) or not quote.strip():
                self.err(spot, "needs a path and a quote")
                continue
            if set(item) - {"path", "quote"}:
                self.err(spot, f"has unknown fields {sorted(set(item) - {'path', 'quote'})}")
            full = (self.root / path).resolve()
            rel = full.relative_to(self.root.resolve()).as_posix() if full.is_relative_to(self.root.resolve()) else path
            hit = next((p for p in self.never_read if never_read_match(rel, p)), None)
            if hit is not None:
                self.err(spot, f"'{path}' is under never_read ('{hit}' in config.json): it may not be evidence")
                continue
            content = self.source(path)
            if content is None:
                self.err(spot, f"'{path}' is not a file git tracks in this repo (nor under context/)")
                continue
            if quote.count("\n") > 7:
                self.err(spot, "quote is longer than 8 lines")
            if len(squash(quote)) < 12:
                self.err(spot, "quote is too short to show anything")
            elif squash(quote) not in content:
                self.err(spot, f"the quote does not stand in {path}: {squash(quote)[:70]!r}")
            if SECRET.search(quote):
                self.err(spot, "quote looks like a secret")
            for pattern in self.never:
                if pattern.search(quote):
                    self.err(spot, "quote holds what config.json never_write forbids")

    def claims(self, where: str, items) -> None:
        if not isinstance(items, list) or not (1 <= len(items) <= 4):
            self.err(where, "needs 1 to 4 claims")
            return
        for index, claim in enumerate(items):
            self.text(f"{where}.claims[{index}]", claim, limit_words=45, marks=False)

    def question(self, where: str, q: dict, sources: set[str], lesson_terms: dict | None) -> None:
        kind = q.get("type")
        level = q.get("level")
        if level not in (1, 2, 3):
            self.err(where, "level must be 1, 2 or 3")
            level = 3
        if q.get("from") not in sources:
            self.err(where, f"'from' must name one of {sorted(sources)[:4]}…")
        self.text(f"{where}.question", q.get("question"), limit_words=45, level=level, lesson_terms=lesson_terms)
        self.text(f"{where}.why", q.get("why"), limit_words=50, level=level, lesson_terms=lesson_terms)
        if kind == "one":
            options = q.get("options")
            if not isinstance(options, list) or len(options) != 4 or len(set(options)) != 4:
                self.err(where, "type 'one' needs 4 different options")
            else:
                for index, option in enumerate(options):
                    self.text(f"{where}.options[{index}]", option, limit_words=22, level=level, marks=level == 3)
                    if re.search(r"\b(all|none) of the above\b", option, re.I):
                        self.err(where, "no 'all of the above'")
            if not isinstance(q.get("answer"), int) or isinstance(q.get("answer"), bool) or not 0 <= q["answer"] <= 3:
                self.err(where, "answer must be an index 0 to 3")
        elif kind == "part":
            if q.get("answer") not in self.parts:
                self.err(where, f"answer '{q.get('answer')}' is not a part id of map.json")
        elif kind == "order":
            items = q.get("items")
            if not isinstance(items, list) or not 4 <= len(items) <= 6 or len(set(items)) != len(items):
                self.err(where, "type 'order' needs 4 to 6 different items")
            else:
                for index, item in enumerate(items):
                    self.text(f"{where}.items[{index}]", item, limit_words=14, level=level, marks=False)
        else:
            self.err(where, "type must be one, part or order")

    # ---- files
    def check_map(self) -> None:
        groups = {g.get("id") for g in self.listed(self.map, "groups") if isinstance(g.get("id"), str)}
        if not self.parts:
            self.err("map.json", "has no parts")
        for part in self.objects("map.json:parts", self.map.get("parts", [])):
            where = f"map.json:{part.get('id')}"
            if not ID.match(str(part.get("id", ""))):
                self.err(where, "id must be lower case with dashes")
            if part.get("group") not in groups:
                self.err(where, "group is not in groups")
            self.text(f"{where}.line", part.get("line"), limit_chars=140, level=1, marks=False)
            for needed in part.get("needs", []):
                if needed not in self.parts:
                    self.err(where, f"needs '{needed}', which is not a part")
            for path in part.get("paths", []):
                if not (self.root / path).exists():
                    self.err(where, f"path '{path}' does not exist")
        for key, definition in self.shared_terms.items():
            self.text(f"terms.json:{key}", definition, limit_chars=200, level=1, marks=False)

    def check_lesson(self, path: Path) -> None:
        name = f"lessons/{path.name}"
        try:
            lesson = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            self.err(name, f"not valid JSON ({error})")
            return
        if not isinstance(lesson, dict):
            self.err(name, "must hold one JSON object")
            return
        if lesson.get("id") != path.stem or not ID.match(path.stem):
            self.err(name, "id must be the file's name, lower case with dashes")
        if self.steps and lesson.get("step") not in self.steps:
            self.err(name, f"step {lesson.get('step')} is not in outline.json")
        self.text(f"{name}.title", lesson.get("title"), limit_chars=60, level=1, marks=False)
        promise = lesson.get("promise")
        self.text(f"{name}.promise", promise, limit_chars=160, level=1, marks=False)
        if isinstance(promise, str) and not promise.startswith(("You can", "You know")):
            self.err(f"{name}.promise", "must start with 'You can' or 'You know'")
        parts = lesson.get("parts")
        if not isinstance(parts, list) or not 1 <= len(parts) <= 8 or any(not is_id(p) or p not in self.parts for p in parts):
            self.err(f"{name}.parts", "needs 1 to 8 part ids of map.json")
        terms = lesson.get("terms") or {}
        if not isinstance(terms, dict):
            self.err(f"{name}.terms", "must be an object of words and their definitions")
            terms = {}
        for key, definition in terms.items():
            self.text(f"{name}.terms[{key}]", definition, limit_chars=200, level=1, marks=False)
            if key in self.shared_terms:
                self.warn(f"{name}.terms[{key}]", "is already in terms.json; the lesson's own definition wins on its page")
        self.picture(f"{name}.picture", lesson.get("picture"))
        asked = lesson.get("asked")
        if asked is not None:
            asked_depth = self.check_asked(name, lesson, asked)
        else:
            asked_depth = None
            if "asked" in (self.planned.get(lesson.get("id")) or {}):
                self.err(name, "outline.json names it a lesson on request, and the lesson has no 'asked'")

        sections = self.objects(f"{name}.sections", lesson.get("sections"))
        if asked_depth is None and not 6 <= len(sections) <= 10:
            self.err(f"{name}.sections", "needs 6 to 10 sections")
        if asked_depth is not None and not 3 <= len(sections) <= 10:
            self.err(f"{name}.sections", "a lesson on request needs 3 to 10 sections")
        levels = [s.get("level") for s in sections]
        if levels != sorted(levels, key=lambda v: v if isinstance(v, int) and not isinstance(v, bool) else 9):
            self.err(f"{name}.sections", "must be ordered by level: 1, then 2, then 3")
        if asked_depth is None and (levels.count(1) < 3 or levels.count(2) < 1 or levels.count(3) < 1):
            self.err(f"{name}.sections", "needs at least 3 of level 1, 1 of level 2 and 1 of level 3")
        has = sorted({v for v in levels if v in (1, 2, 3) and not isinstance(v, bool)})
        if asked_depth is not None:
            if levels.count(1) < 2:
                self.err(f"{name}.sections", "a lesson on request needs at least 2 sections of level 1")
            for wanted in range(1, asked_depth + 1):
                if wanted not in levels:
                    self.err(f"{name}.sections", f"was asked at depth {asked_depth} and has no section of level {wanted}")
            # No gap: a level added later goes at the end, and the level order still holds.
            gap = next((d for d in range(1, max(has, default=0)) if d not in has), None)
            if gap is not None and gap > asked_depth:
                self.err(f"{name}.sections", f"has a section of level {max(has)} and none of level {gap}: "
                                             "a lesson on request has every level from 1 up to its deepest")
        if not any(s.get("kind") == "example" for s in sections):
            self.err(f"{name}.sections", "needs at least one section of kind 'example'")
        ids = set()
        total = {1: 0, 2: 0, 3: 0}
        for index, section in enumerate(sections):
            where = f"{name}.{section.get('id', index) if isinstance(section.get('id'), str) else index}"
            if section.get("id") != f"s{index + 1}":
                self.err(where, f"id must be s{index + 1}")
            if isinstance(section.get("id"), str):
                ids.add(section.get("id"))
            level = section.get("level") if section.get("level") in (1, 2, 3) else 3
            kind = section.get("kind")
            if kind not in ("text", "example", "rule", "unknown"):
                self.err(where, "kind must be text, example, rule or unknown")
            self.text(f"{where}.heading", section.get("heading"), limit_chars=60, level=level, marks=False)
            self.text(f"{where}.text", section.get("text"), limit_words=110, level=level, lesson_terms=terms)
            for depth in (1, 2, 3):
                if level <= depth and isinstance(section.get("text"), str):
                    total[depth] += words(section["text"])
            if kind == "unknown":
                if section.get("claims") or section.get("evidence"):
                    self.err(where, "a section of kind 'unknown' has no claims and no evidence")
            else:
                self.claims(where, section.get("claims"))
                self.evidence(where, section.get("evidence"))
            extra = set(section) - {"id", "level", "kind", "heading", "text", "claims", "evidence", "week"}
            if extra:
                self.err(where, f"has unknown fields {sorted(extra)}")
        minutes = lesson.get("minutes") or {}
        if not isinstance(minutes, dict):
            self.err(f"{name}.minutes", "must be an object of levels and minutes")
            minutes = {}
        for level in ((1, 2, 3) if asked_depth is None else has):
            stated = minutes.get(str(level))
            if not isinstance(stated, int) or isinstance(stated, bool) or stated < 1:
                self.err(f"{name}.minutes", f'needs a whole number for "{level}"')
            elif abs(stated - max(1, round(total[level] / 200))) > 1:
                self.warn(f"{name}.minutes", f'"{level}" says {stated}, the text is about {max(1, round(total[level] / 200))}')
        if asked_depth is not None:
            for key in sorted(set(map(str, minutes)) - {str(v) for v in has}):
                self.err(f"{name}.minutes", f'has "{key}", and the lesson has no section of that level')

        quiz = lesson.get("quiz")
        if asked_depth is None:
            if not isinstance(quiz, list) or not 4 <= len(quiz) <= 6:
                self.err(f"{name}.quiz", "needs 4 to 6 questions")
            quiz = self.objects(f"{name}.quiz", quiz, quiet=True)
            if sum(1 for q in quiz if q.get("level") == 1) < 2:
                self.err(f"{name}.quiz", "needs at least 2 questions of level 1")
        else:
            if quiz is not None and not isinstance(quiz, list):
                self.err(f"{name}.quiz", "must be a list")
            quiz = self.objects(f"{name}.quiz", quiz, quiet=True)
            wanted = isinstance(asked, dict) and asked.get("quiz") is True
            if wanted and not quiz:
                self.err(f"{name}.quiz", "was asked for and is missing")
            if quiz and not 3 <= len(quiz) <= 6:
                self.err(f"{name}.quiz", "a lesson on request with a quiz needs 3 to 6 questions")
            if quiz and not any(q.get("level") == 1 for q in quiz):
                self.err(f"{name}.quiz", "needs at least 1 question of level 1")
            for index, q in enumerate(quiz):
                if q.get("level") in (1, 2, 3) and q.get("level") not in has:
                    self.err(f"{name}.quiz[{index}]", f"is of level {q.get('level')}, and the lesson has no section of that level")
        tests = [q for q in quiz if q.get("test")]
        if (quiz or asked_depth is None) and (len(tests) != 1 or tests[0].get("level") != 1):
            self.err(f"{name}.quiz", 'exactly one question has "test": true, and it is of level 1')
        section_level = {s.get("id"): s.get("level") for s in sections if isinstance(s.get("id"), str)}
        for index, q in enumerate(quiz):
            self.question(f"{name}.quiz[{index}]", q, ids, terms)
            source_level = section_level.get(q.get("from")) if isinstance(q.get("from"), str) else None
            if isinstance(source_level, int) and isinstance(q.get("level"), int) and q["level"] < source_level:
                self.err(f"{name}.quiz[{index}]", f"is of level {q['level']} but tests a section of level {source_level}")
        open_questions = lesson.get("open_questions") or []
        for index, open_question in enumerate(open_questions if isinstance(open_questions, list) else [None]):
            if not isinstance(open_question, dict) or not open_question.get("question"):
                self.err(f"{name}.open_questions[{index}]", "needs a question")
        unknown = sum(1 for s in sections if s.get("kind") == "unknown")
        if unknown and not lesson.get("open_questions"):
            self.err(f"{name}.open_questions", "a section of kind 'unknown' needs its question here")
        extra = set(lesson) - {"id", "step", "title", "minutes", "parts", "promise", "picture", "sections",
                               "terms", "quiz", "open_questions", "updated", "asked"}
        if extra:
            self.err(name, f"has unknown fields {sorted(extra)}")

    def objects(self, where: str, value, quiet: bool = False) -> list[dict]:
        """A list of objects; an error for the list or for each entry that is not an object, which then
        counts as an empty object, so the rules of its place still name what it lacks."""
        if not isinstance(value, list):
            if not quiet:
                self.err(where, "must be a list")
            return []
        for index, item in enumerate(value):
            if not isinstance(item, dict):
                self.err(f"{where}[{index}]", f"must be an object, not {type(item).__name__}")
        return [item if isinstance(item, dict) else {} for item in value]

    def check_asked(self, name: str, lesson: dict, asked) -> int:
        """The 'asked' object of a lesson on request, its step and its outline entry.
        Returns the asked depth (3 when it cannot be read, so the strictest level rule applies)."""
        where = f"{name}.asked"
        if not isinstance(asked, dict):
            self.err(where, "must be an object with question, parts, depth, quiz and on")
            return 3
        if not ASKED_KEYS <= set(asked) <= ASKED_KEYS | ASKED_OPTIONAL:
            self.err(where, f"needs the fields {sorted(ASKED_KEYS)}, and may have {sorted(ASKED_OPTIONAL)}")
        if "after" in asked:
            after = asked.get("after")
            written = is_id(after) and (self.folder / "lessons" / f"{after}.json").is_file()
            if not (isinstance(after, str) and (after in self.planned or written)) or after == lesson.get("id"):
                self.err(where, f"'after' must name another lesson of this course, not {after!r}")
        depth = asked.get("depth")
        if isinstance(depth, bool) or depth not in (1, 2, 3):
            self.err(where, "depth must be 1, 2 or 3")
            depth = 3
        if not isinstance(asked.get("quiz"), bool):
            self.err(where, "quiz must be true or false")
        if not DATE.match(str(asked.get("on", ""))):
            self.err(where, "'on' must be a date YYYY-MM-DD")
        question = asked.get("question")
        for problem in question_problems(question, self.never):
            self.err(f"{where}.question", problem)
        question = question if isinstance(question, str) else ""
        parts = asked.get("parts")
        lesson_parts = lesson.get("parts") if isinstance(lesson.get("parts"), list) else []
        if not isinstance(parts, list) or any(not is_id(p) or p not in self.parts for p in parts):
            self.err(where, "parts must be part ids of map.json")
        elif not parts and not question.strip():
            self.err(where, "needs a question or parts")
        elif lesson_parts[:len(parts)] != parts:
            self.err(f"{name}.parts", "must start with the asked parts, in the order asked")
        if not self.asked_steps:
            self.err(name, "is a lesson on request, and outline.json has no step with \"asked\": true")
        elif lesson.get("step") not in self.asked_steps:
            self.err(name, f"is a lesson on request: its step must be {self.asked_steps[0]}, the step with \"asked\": true")
        entry = self.planned.get(lesson.get("id")) if isinstance(lesson.get("id"), str) else None
        if entry is None:
            self.err(name, "is a lesson on request and has no entry in outline.json")
        elif "asked" not in entry:
            self.err(name, "has 'asked', and its outline.json entry has none")
        elif entry.get("asked") != asked:
            self.err(name, "'asked' differs from the one in its outline.json entry")
        return depth

    def check_outline(self) -> None:
        """Every entry is an object with a lesson id; the lessons on request add one step for them,
        and their entries stand on it."""
        lessons = self.outline.get("lessons", [])
        for index, entry in enumerate(lessons if isinstance(lessons, list) else [None]):
            if not isinstance(entry, dict) or not is_id(entry.get("id")):
                self.err(f"outline.json:lessons[{index}]", "must be an object whose id is lower case with dashes")
        if len(self.asked_steps) > 1:
            self.err("outline.json", f"has {len(self.asked_steps)} steps with \"asked\": true, at most 1")
        for entry in self.planned.values():
            if "asked" in entry and entry.get("step") not in self.asked_steps:
                self.err(f"outline.json:{entry.get('id')}", "a lesson on request stands on the step with \"asked\": true")

    def picture(self, where: str, picture) -> None:
        if not isinstance(picture, dict):
            self.err(where, "is missing")
            return
        self.text(f"{where}.caption", picture.get("caption"), limit_chars=90, level=1, marks=False)
        kind = picture.get("kind")
        if kind == "map":
            parts = picture.get("parts")
            if not isinstance(parts, list) or not parts or any(not is_id(p) or p not in self.parts for p in parts):
                self.err(where, "kind 'map' needs part ids of map.json")
        elif kind == "flow":
            steps = picture.get("steps")
            if not isinstance(steps, list) or not 3 <= len(steps) <= 8:
                self.err(where, "kind 'flow' needs 3 to 8 steps")
                return
            for index, step in enumerate(steps):
                step = step if isinstance(step, dict) else {}
                if not is_id(step.get("part")) or step.get("part") not in self.parts:
                    self.err(f"{where}.steps[{index}]", f"part '{step.get('part')}' is not in map.json")
                self.text(f"{where}.steps[{index}].text", step.get("text"), limit_chars=70, level=1, marks=False)
        elif kind == "table":
            rows = picture.get("rows")
            if not isinstance(rows, list) or not 2 <= len(rows) <= 6:
                self.err(where, "kind 'table' needs 2 to 6 rows")
                return
            width = len(rows[0]) if rows and isinstance(rows[0], list) else 0
            if width not in (2, 3) or any(not isinstance(r, list) or len(r) != width for r in rows):
                self.err(where, "every row has the same 2 or 3 cells")
                return
            for r, row in enumerate(rows):
                for c, cell in enumerate(row):
                    if cell == "" and r == 0 and c == 0:
                        continue
                    self.text(f"{where}.rows[{r}][{c}]", cell, limit_chars=60, level=1, marks=False)
        else:
            self.err(where, "kind must be map, flow or table")

    def check_week(self, path: Path) -> None:
        name = f"weeks/{path.name}"
        try:
            week = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            self.err(name, f"not valid JSON ({error})")
            return
        if not isinstance(week, dict):
            self.err(name, "must hold one JSON object")
            return
        if week.get("id") != path.stem:
            self.err(name, "id must be the file's name")
        self.text(f"{name}.title", week.get("title"), limit_chars=70, level=1, marks=False)
        for key in ("from", "to"):
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(week.get(key, ""))):
                self.err(name, f"'{key}' must be a date YYYY-MM-DD")
        items = week.get("items")
        if not isinstance(items, list) or not 4 <= len(items) <= 8:
            self.err(f"{name}.items", "needs 4 to 8 items")
            items = items if isinstance(items, list) else []
        ids = set()
        for index, item in enumerate(items):
            where = f"{name}.{item.get('id', index)}"
            if item.get("id") != f"c{index + 1}":
                self.err(where, f"id must be c{index + 1}")
            ids.add(item.get("id"))
            if item.get("part") not in self.parts:
                self.err(where, f"part '{item.get('part')}' is not in map.json")
            self.text(f"{where}.heading", item.get("heading"), limit_chars=70, level=2, marks=False)
            for key in ("before", "after", "why", "for_you"):
                self.text(f"{where}.{key}", item.get(key), limit_words=60, level=2)
            self.claims(where, item.get("claims"))
            self.evidence(where, item.get("evidence"))
            if not item.get("changes"):
                self.err(where, "needs 'changes': the commits or pull requests")
        quiz = week.get("quiz")
        if not isinstance(quiz, list) or not 3 <= len(quiz) <= 5:
            self.err(f"{name}.quiz", "needs 3 to 5 questions")
            quiz = quiz if isinstance(quiz, list) else []
        for index, q in enumerate(quiz):
            self.question(f"{name}.quiz[{index}]", q, ids, {})

    def check_check(self, path: Path, known: dict[str, dict]) -> None:
        name = f"checks/{path.name}"
        try:
            check = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            self.err(name, f"not valid JSON ({error})")
            return
        if not isinstance(check, dict):
            self.err(name, "must hold one JSON object")
            return
        subject = known.get(path.stem)
        if subject is None:
            self.err(name, "names no lesson or week")
            return
        raw = subject.get("sections") if "sections" in subject else subject.get("items")
        blocks = {b.get("id"): b for b in (raw if isinstance(raw, list) else [])
                  if isinstance(b, dict) and isinstance(b.get("id"), str)}
        seen = set()
        for section in self.objects(f"{name}.sections", check.get("sections", [])):
            sid = section.get("section")
            block = blocks.get(sid) if isinstance(sid, str) else None
            if block is None:
                self.err(name, f"section {sid!r} is not in the lesson")
                continue
            seen.add(sid)
            verdicts = self.objects(f"{name}.{sid}.claims", section.get("claims", []))
            numbers = [c.get("claim") for c in verdicts]
            if any(not isinstance(n, int) or isinstance(n, bool) for n in numbers):
                self.err(f"{name}.{sid}", "a claim verdict names its claim by a whole number")
                continue
            # A claim taken out keeps its verdict ("resolved": "removed"); the lesson's claims are the rest, in order.
            kept = [c for c in verdicts if c.get("resolved") != "removed"]
            claims = block.get("claims") if isinstance(block.get("claims"), list) else []
            if sorted(numbers) != list(range(len(numbers))) or len(kept) != len(claims):
                self.err(f"{name}.{sid}", "needs one verdict for each claim (a claim taken out keeps its own, "
                                          "\"resolved\": \"removed\")")
            for claim in verdicts:
                if claim.get("verdict") not in VERDICTS:
                    self.err(f"{name}.{sid}", f"verdict {claim.get('verdict')!r} is not one of {sorted(VERDICTS)}")
                second = claim.get("second")
                if second is not None and (not isinstance(second, dict) or second.get("verdict") not in VERDICTS):
                    self.err(f"{name}.{sid}", f"a second verdict must be one of {sorted(VERDICTS)}")
                if claim.get("resolved") not in (None, "rewritten", "removed"):
                    self.err(f"{name}.{sid}", "resolved is \"rewritten\" or \"removed\"")
        missing = [k for k, b in blocks.items() if b.get("kind") != "unknown" and k not in seen]
        questions = len(subject.get("quiz") or []) if isinstance(subject.get("quiz"), list) else 0
        quiz = self.objects(f"{name}.quiz", check.get("quiz", []))
        if "asked" in subject:
            # A lesson on request may be checked in part (a check that stopped, or a lesson extended since).
            if missing:
                self.warn(name, f"sections {missing} are not checked: they have no verdict")
            numbers = [q.get("question") for q in quiz]
            if len(set(map(repr, numbers))) != len(numbers) or any(
                    not isinstance(n, int) or isinstance(n, bool) or not 0 <= n < questions for n in numbers):
                self.err(name, f"each question verdict names one question of the lesson, 0 to {questions - 1}, once")
            elif len(numbers) < questions:
                self.warn(name, f"questions {sorted(set(range(questions)) - set(numbers))} are not checked: "
                                "they have no verdict")
        else:
            if missing:
                self.err(name, f"has no verdicts for {missing}")
            if len(quiz) != questions:
                self.err(name, "needs one verdict for each question")
        for q in quiz:
            if q.get("verdict") not in QUIZ_VERDICTS:
                self.err(name, f"question verdict {q.get('verdict')!r} is not one of {sorted(QUIZ_VERDICTS)}")
            second = q.get("second")
            if second is not None and (not isinstance(second, dict) or second.get("verdict") not in QUIZ_VERDICTS):
                self.err(name, f"a question's second verdict must be one of {sorted(QUIZ_VERDICTS)}")

    def not_checked(self, name: str, lesson: dict) -> None:
        """A lesson on request without a check file: everything in it is not checked yet."""
        sections = [s.get("id") for s in lesson.get("sections") or [] if isinstance(s, dict)
                    and s.get("kind") != "unknown" and isinstance(s.get("id"), str)]
        questions = len(lesson.get("quiz")) if isinstance(lesson.get("quiz"), list) else 0
        if sections:
            self.warn(name, f"sections {sections} are not checked: there is no checks/{lesson.get('id')}.json")
        if questions:
            self.warn(name, f"questions {list(range(questions))} are not checked: there is no "
                            f"checks/{lesson.get('id')}.json")

    def run(self, only: list[str]) -> None:
        self.guarded("map.json", self.check_map)
        self.guarded("outline.json", self.check_outline)
        known: dict[str, dict] = {}
        for folder, check in (("lessons", self.check_lesson), ("weeks", self.check_week)):
            for path in sorted((self.folder / folder).glob("*.json")):
                if only and path.stem not in only:
                    continue
                self.guarded(f"{folder}/{path.name}", check, path)
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    continue
                if isinstance(data, dict):
                    known[path.stem] = data
        checked = set()
        for path in sorted((self.folder / "checks").glob("*.json")):
            if only and path.stem not in only:
                continue
            checked.add(path.stem)
            self.guarded(f"checks/{path.name}", self.check_check, path, known)
        for lid, lesson in known.items():
            if "asked" in lesson and lid not in checked and (self.folder / "lessons" / f"{lid}.json").is_file():
                self.not_checked(f"lessons/{lid}.json", lesson)
        planned = set(self.planned)
        if not only:
            for missing in sorted(planned - set(known)):
                self.warn("outline.json", f"lesson '{missing}' is planned and not written")

    def guarded(self, name: str, check, *args) -> None:
        """Run one file's check; a shape no rule foresaw is an error line, never a traceback."""
        try:
            check(*args)
        except (AttributeError, TypeError, KeyError, IndexError, ValueError) as error:
            self.err(name, f"has a shape the validator cannot read ({type(error).__name__}: {error})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--dir", default="tutorial")
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args()
    root = args.root.resolve()
    checker = Checker(root, root / args.dir)
    checker.run(args.only)
    for line in checker.warnings:
        print(f"warning  {line}")
    for line in checker.errors:
        print(f"ERROR    {line}")
    print(f"{len(checker.errors)} errors, {len(checker.warnings)} warnings")
    return 1 if checker.errors else 0


if __name__ == "__main__":
    sys.exit(main())
