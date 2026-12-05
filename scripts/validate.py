#!/usr/bin/env python3
"""Check a tutorial folder against the course format (no model, standard library only).

    python3 validate.py <repo root> [--dir tutorial] [--only <id> ...]

Every rule of skills/tutorial-build/references/format.md that a script can check:
shapes, lengths, levels, that every term and part exists, and that every evidence
quote stands in the file it names. Exit code 1 when any error is found.
"""

from __future__ import annotations

import argparse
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
VERDICTS = {"supported", "partly", "wrong", "not_found"}
QUIZ_VERDICTS = {"ok", "wrong_key", "two_right", "not_in_lesson", "guessable", "unclear"}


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
        self.config = self.read("config.json", {}) or {}
        self.map = self.read("map.json", {"groups": [], "parts": []}) or {"groups": [], "parts": []}
        self.shared_terms = self.read("terms.json", {}) or {}
        self.outline = self.read("outline.json", {"steps": [], "lessons": []}) or {"steps": [], "lessons": []}
        self.parts = {p.get("id"): p for p in self.map.get("parts", [])}
        self.steps = {s.get("id") for s in self.outline.get("steps", [])}
        self.never = [re.compile(p) for p in self.config.get("never_write", [])]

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
            path, quote = (item or {}).get("path"), (item or {}).get("quote")
            if not isinstance(path, str) or not isinstance(quote, str) or not quote.strip():
                self.err(spot, "needs a path and a quote")
                continue
            if set(item) - {"path", "quote"}:
                self.err(spot, f"has unknown fields {sorted(set(item) - {'path', 'quote'})}")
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
        groups = {g.get("id") for g in self.map.get("groups", [])}
        if not self.parts:
            self.err("map.json", "has no parts")
        for part in self.map.get("parts", []):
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
        if not isinstance(parts, list) or not 1 <= len(parts) <= 8 or any(p not in self.parts for p in parts):
            self.err(f"{name}.parts", "needs 1 to 8 part ids of map.json")
        terms = lesson.get("terms") or {}
        for key, definition in terms.items():
            self.text(f"{name}.terms[{key}]", definition, limit_chars=200, level=1, marks=False)
            if key in self.shared_terms:
                self.warn(f"{name}.terms[{key}]", "is already in terms.json; the lesson's own definition wins on its page")
        self.picture(f"{name}.picture", lesson.get("picture"))

        sections = lesson.get("sections")
        if not isinstance(sections, list) or not 6 <= len(sections) <= 10:
            self.err(f"{name}.sections", "needs 6 to 10 sections")
            sections = sections if isinstance(sections, list) else []
        levels = [s.get("level") for s in sections]
        if levels != sorted(levels, key=lambda v: v if isinstance(v, int) else 9):
            self.err(f"{name}.sections", "must be ordered by level: 1, then 2, then 3")
        if levels.count(1) < 3 or levels.count(2) < 1 or levels.count(3) < 1:
            self.err(f"{name}.sections", "needs at least 3 of level 1, 1 of level 2 and 1 of level 3")
        if not any(s.get("kind") == "example" for s in sections):
            self.err(f"{name}.sections", "needs at least one section of kind 'example'")
        ids = set()
        total = {1: 0, 2: 0, 3: 0}
        for index, section in enumerate(sections):
            where = f"{name}.{section.get('id', index)}"
            if section.get("id") != f"s{index + 1}":
                self.err(where, f"id must be s{index + 1}")
            ids.add(section.get("id"))
            level = section.get("level") if section.get("level") in (1, 2, 3) else 3
            kind = section.get("kind")
            if kind not in ("text", "example", "rule", "unknown"):
                self.err(where, "kind must be text, example, rule or unknown")
            self.text(f"{where}.heading", section.get("heading"), limit_chars=60, level=level, marks=False)
            self.text(f"{where}.text", section.get("text"), limit_words=110, level=level, lesson_terms=terms)
            for depth in (1, 2, 3):
                if level <= depth:
                    total[depth] += words(section.get("text") or "")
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
        for depth in (1, 2, 3):
            stated = minutes.get(str(depth))
            if not isinstance(stated, int) or stated < 1:
                self.err(f"{name}.minutes", f'needs a whole number for "{depth}"')
            elif abs(stated - max(1, round(total[depth] / 200))) > 1:
                self.warn(f"{name}.minutes", f'"{depth}" says {stated}, the text is about {max(1, round(total[depth] / 200))}')

        quiz = lesson.get("quiz")
        if not isinstance(quiz, list) or not 4 <= len(quiz) <= 6:
            self.err(f"{name}.quiz", "needs 4 to 6 questions")
            quiz = quiz if isinstance(quiz, list) else []
        if sum(1 for q in quiz if q.get("level") == 1) < 2:
            self.err(f"{name}.quiz", "needs at least 2 questions of level 1")
        tests = [q for q in quiz if q.get("test")]
        if len(tests) != 1 or tests[0].get("level") != 1:
            self.err(f"{name}.quiz", 'exactly one question has "test": true, and it is of level 1')
        section_level = {s.get("id"): s.get("level") for s in sections}
        for index, q in enumerate(quiz):
            self.question(f"{name}.quiz[{index}]", q, ids, terms)
            source_level = section_level.get(q.get("from"))
            if isinstance(source_level, int) and isinstance(q.get("level"), int) and q["level"] < source_level:
                self.err(f"{name}.quiz[{index}]", f"is of level {q['level']} but tests a section of level {source_level}")
        for index, open_question in enumerate(lesson.get("open_questions") or []):
            if not isinstance(open_question, dict) or not open_question.get("question"):
                self.err(f"{name}.open_questions[{index}]", "needs a question")
        unknown = sum(1 for s in sections if s.get("kind") == "unknown")
        if unknown and not lesson.get("open_questions"):
            self.err(f"{name}.open_questions", "a section of kind 'unknown' needs its question here")
        extra = set(lesson) - {"id", "step", "title", "minutes", "parts", "promise", "picture", "sections",
                               "terms", "quiz", "open_questions", "updated"}
        if extra:
            self.err(name, f"has unknown fields {sorted(extra)}")

    def picture(self, where: str, picture) -> None:
        if not isinstance(picture, dict):
            self.err(where, "is missing")
            return
        self.text(f"{where}.caption", picture.get("caption"), limit_chars=90, level=1, marks=False)
        kind = picture.get("kind")
        if kind == "map":
            parts = picture.get("parts")
            if not isinstance(parts, list) or not parts or any(p not in self.parts for p in parts):
                self.err(where, "kind 'map' needs part ids of map.json")
        elif kind == "flow":
            steps = picture.get("steps")
            if not isinstance(steps, list) or not 3 <= len(steps) <= 8:
                self.err(where, "kind 'flow' needs 3 to 8 steps")
                return
            for index, step in enumerate(steps):
                if step.get("part") not in self.parts:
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
        subject = known.get(path.stem)
        if subject is None:
            self.err(name, "names no lesson or week")
            return
        blocks = {b.get("id"): b for b in subject.get("sections") or subject.get("items") or []}
        seen = set()
        for section in check.get("sections", []):
            block = blocks.get(section.get("section"))
            if block is None:
                self.err(name, f"section '{section.get('section')}' is not in the lesson")
                continue
            seen.add(section.get("section"))
            numbers = sorted(c.get("claim") for c in section.get("claims", []))
            if numbers != list(range(len(block.get("claims") or []))):
                self.err(f"{name}.{section.get('section')}", "needs one verdict for each claim")
            for claim in section.get("claims", []):
                if claim.get("verdict") not in VERDICTS:
                    self.err(f"{name}.{section.get('section')}", f"verdict '{claim.get('verdict')}' is not one of {sorted(VERDICTS)}")
                second = claim.get("second")
                if second is not None and (not isinstance(second, dict) or second.get("verdict") not in VERDICTS):
                    self.err(f"{name}.{section.get('section')}", f"a second verdict must be one of {sorted(VERDICTS)}")
        missing = [k for k, b in blocks.items() if b.get("kind") != "unknown" and k not in seen]
        if missing:
            self.err(name, f"has no verdicts for {missing}")
        if len(check.get("quiz", [])) != len(subject.get("quiz", [])):
            self.err(name, "needs one verdict for each question")
        for q in check.get("quiz", []):
            if q.get("verdict") not in QUIZ_VERDICTS:
                self.err(name, f"question verdict '{q.get('verdict')}' is not one of {sorted(QUIZ_VERDICTS)}")
            second = q.get("second")
            if second is not None and (not isinstance(second, dict) or second.get("verdict") not in QUIZ_VERDICTS):
                self.err(name, f"a question's second verdict must be one of {sorted(QUIZ_VERDICTS)}")

    def run(self, only: list[str]) -> None:
        self.check_map()
        known: dict[str, dict] = {}
        for folder, check in (("lessons", self.check_lesson), ("weeks", self.check_week)):
            for path in sorted((self.folder / folder).glob("*.json")):
                if only and path.stem not in only:
                    continue
                check(path)
                try:
                    known[path.stem] = json.loads(path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    pass
        for path in sorted((self.folder / "checks").glob("*.json")):
            if only and path.stem not in only:
                continue
            self.check_check(path, known)
        planned = {lesson.get("id") for lesson in self.outline.get("lessons", [])}
        if not only:
            for missing in sorted(planned - set(known)):
                self.warn("outline.json", f"lesson '{missing}' is planned and not written")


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
