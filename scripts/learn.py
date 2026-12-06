#!/usr/bin/env python3
"""Find a lesson for a reader's request, or plan a new one (no model, standard library only).

    python3 learn.py find   <repo> --question - [--dir D] [--parts a,b] [--lesson L] [--depth quick|normal|deep] [--quiz]
    python3 learn.py add    <repo> --id <id> --title "..." --parts a,b --question - [--depth ...] [--quiz] [--after L] [--dir D]
    python3 learn.py extend <repo> --id <id> [--depth ...] [--quiz] [--dir D]
    python3 learn.py raise  <repo> --id <id> [--depth ...] [--quiz] [--dir D]
    python3 learn.py drop   <repo> --id <id> [--dir D]

The question: `--question -` reads it from standard input (give it with a quoted
heredoc, <<'QUESTION', so no shell reads it), `--question "..."` takes it as it
is; for use by hand, the words after <repo> are the question too. Every JSON
file stays valid at every step: nothing is written that the validator refuses.

find    Prints one JSON object: the course folder (found without --dir: tutorial/,
        docs/tutorial/, a config.json's "folder", then a search three folders deep),
        the commit the course was checked at and the repo's HEAD, how many files of
        the asked parts changed between the two, the lessons that cover each asked
        part and what each lacks for this request, the sections that match a
        question best, lessons on request planned and never written ("unfinished"),
        and a verdict. --lesson L: the reader was reading lesson L and asks about
        it; its parts are the asked parts when none are given.
        Hits: the asked lesson's matching sections first, then by rank (the word
        score, half again as high, at least PART_BOOST more, for a lesson that
        names an asked part; it also wins a tie); the best KEEP_PER_LESSON matching
        sections of each asked part's own lesson (the lessons that name it first,
        else the one that names it earliest) are always kept, even under MIN_SCORE.
        A question of stop words only ("explain this") reads the asked lesson, or
        the asked parts' own lessons, up to the asked depth. Verdicts:
          covered   every asked part has a lesson that lacks nothing
          extend    a part's lessons lack a level or the quiz ("target" names the lesson)
          write     a part has no lesson, or a question matches no section
          decide    a question matches sections: read them, then answer or write
        or no_course, unknown_parts, unknown_lesson, nothing_asked, broken_course
        (exit code 1 for all but nothing_asked). A part may be named by its id or
        its name.
add     Puts a lesson on request in outline.json, with the step "Asked for" when the
        outline has none, and prints what its writer needs. Refuses an id that is
        taken or not lower case with dashes, a part that is not on the map, and a
        question the lesson could not store (the validator's own rule). An entry
        of the same id that has no lesson file and the same request is reused.
        --after L records that the question was asked about lesson L.
extend  Plans an extension of a lesson on request and writes nothing: the levels
        and the quiz to add, the next section id. Safe to run again.
raise   After the writer added them: sets the lesson's asked depth and quiz, in the
        lesson and its outline entry alike, to the request. Refuses when the lesson
        does not have every level up to that depth, or the quiz. Never lowers.
drop    Removes the outline entry of a lesson on request that has no lesson file
        (a writer that never finished), and the "Asked for" step when nothing stands
        on it any more. Refuses when the lesson file exists.

The id and the title of a new lesson are the model's choice; this script only
checks them. Whether a matching section answers a question is the model's
judgement too: the hits are plain word matches, ranked.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from assemble import course_commit, git, same_commit, section_marks  # noqa: E402
from validate import ID, compile_never, question_problems  # noqa: E402

COURSE_FILES = ("config.json", "map.json", "outline.json")
SKIP_DIRS = {"node_modules", "__pycache__", "venv", "dist", "build", "target", "vendor", "site-packages"}
DEPTHS = {"quick": 1, "normal": 2, "deep": 3, "1": 1, "2": 2, "3": 3}
DEPTH_WORDS = {1: "quick", 2: "normal", 3: "deep"}
STOP = set("""a an the and or of to in on at for is are was were be been being do does did how why what when
where who whom which it its this that these those with from by as can could i we you my our your me us get gets
got not no so if about there they them then than has have had will would should shall may might into after before
more most any some all one also just only very here out up down over under again
teach explain tell show learn lesson lessons quiz please want know understand""".split())
WEIGHTS = (("heading", 3), ("claims", 2), ("text", 1))
MIN_SCORE = 2          # the least word score of a hit, unless the hit is kept
TOP = 8                # hits shown, besides those that are kept
PART_BOOST = 4         # a section of a lesson on an asked part ranks half again as high, at least this much more
KEEP_PER_LESSON = 2    # the best matching sections of an asked part's own lesson are always among the hits


# ---------------------------------------------------------------- small helpers

def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def emit(result: dict, code: int = 0) -> int:
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return code


def depth_of(value: str) -> int:
    if str(value).lower() not in DEPTHS:
        raise argparse.ArgumentTypeError("depth is quick, normal or deep (or 1, 2, 3)")
    return DEPTHS[str(value).lower()]


def split_ids(value: str | None) -> list[str]:
    return [p.strip() for p in (value or "").split(",") if p.strip()]


def address(project: str, lesson: str, section: str | None = None) -> str:
    """Where the viewer opens a lesson (or one of its sections), from the course folder."""
    quote = lambda s: urllib.parse.quote(str(s), safe="")  # noqa: E731
    return f"site/index.html#/p/{quote(project)}/lesson/{quote(lesson)}" + (f"/{quote(section)}" if section else "")


def stem(word: str) -> str:
    """The viewer's stemming, so a word counts the same in both places."""
    if len(word) > 5 and word.endswith("ing"):
        return word[:-3]
    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 4 and word.endswith("es"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def tokens(text: str) -> list[str]:
    """Words of a text as the viewer's search reads them: letters and digits of any script, lower case,
    stop words out, stemmed. A term [[shown|key]] counts with both."""
    text = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: f" {m.group(1)} {m.group(2) or ''} ", str(text or ""))
    return [stem(w) for w in re.findall(r"[^\W_]+", text.lower()) if len(w) > 1 and w not in STOP]


def parts_of(lesson: dict) -> list[str]:
    """A lesson's part ids, whatever odd shape its file has."""
    parts = lesson.get("parts")
    return [p for p in parts if isinstance(p, str)] if isinstance(parts, list) else []


def read_question(args) -> str:
    """The question: from standard input with --question -, else --question's text, else the free words."""
    if args.question_text == "-":
        text = sys.stdin.read()
    elif args.question_text is not None:
        text = args.question_text
    else:
        text = " ".join(getattr(args, "question", None) or [])
    return " ".join(text.split())


def matches(found: set[str], word: str) -> bool:
    if word in found:
        return True
    return len(word) >= 4 and any(len(t) >= 4 and (t.startswith(word) or word.startswith(t)) for t in found)


# ---------------------------------------------------------------- the course

def is_course(path: Path) -> bool:
    return all((path / name).is_file() for name in COURSE_FILES)


def shallow_dirs(root: Path, depth: int = 3):
    """Folders up to `depth` below the root, breadth first, by name; hidden and dependency folders skipped."""
    level = [root]
    for _ in range(depth):
        below = []
        for folder in level:
            try:
                children = sorted(p for p in folder.iterdir() if p.is_dir() and not p.is_symlink())
            except OSError:
                continue
            for child in children:
                if child.name.startswith(".") or child.name in SKIP_DIRS:
                    continue
                yield child
                below.append(child)
        level = below


def find_folder(root: Path, given: str | None) -> Path | None:
    if given:
        return root / given if is_course(root / given) else None
    for name in ("tutorial", "docs/tutorial"):
        if is_course(root / name):
            return root / name
    found = []
    for folder in shallow_dirs(root):
        if not ((folder / "config.json").is_file() and ((folder / "map.json").is_file() or (folder / "outline.json").is_file())):
            continue                       # only a course's own config.json is opened
        named = read_json(folder / "config.json", {}).get("folder")
        if isinstance(named, str) and named.strip():
            target = (root / named).resolve()
            if target.is_relative_to(root) and is_course(target):
                return target
        if is_course(folder):
            found.append(folder)
    return found[0] if found else None


def no_course(root: Path, given: str | None) -> int:
    where = f"{given}/" if given else "tutorial/, docs/tutorial/ or three folders deep"
    return emit({"repo": str(root), "verdict": "no_course",
                 "message": f"No course in {root} ({where}: a folder with config.json, map.json and outline.json). "
                            "Build one first with /tutorial-build."}, 1)


class Course:
    def __init__(self, root: Path, folder: Path):
        self.root = root
        self.folder = folder
        self.rel = folder.resolve().relative_to(root).as_posix()
        self.config = read_json(folder / "config.json", {})
        self.map = read_json(folder / "map.json", {"parts": []})
        self.outline_text = (folder / "outline.json").read_text(encoding="utf-8")
        self.outline = json.loads(self.outline_text)
        if not isinstance(self.outline, dict):
            raise ValueError("outline.json holds no JSON object")
        if not isinstance(self.outline.setdefault("steps", []), list) or \
                not isinstance(self.outline.setdefault("lessons", []), list):
            raise ValueError("outline.json's steps and lessons must be lists")
        self.config = self.config if isinstance(self.config, dict) else {}
        self.map = self.map if isinstance(self.map, dict) else {"parts": []}
        self.parts = {p.get("id"): p for p in self.map.get("parts") or [] if isinstance(p, dict) and isinstance(p.get("id"), str)}
        self.project = str(self.config.get("id") or root.name)
        written = {p.stem: read_json(p, None) for p in sorted((folder / "lessons").glob("*.json"))}
        self.broken = sorted(k for k, v in written.items() if not isinstance(v, dict))
        self.entries = [e for e in self.outline["lessons"] if isinstance(e, dict) and isinstance(e.get("id"), str)]
        order = [e["id"] for e in self.entries]
        ids = [i for i in order if isinstance(written.get(i), dict)]
        ids += [i for i in written if i not in ids and isinstance(written[i], dict)]
        self.lessons = [written[i] for i in ids]
        self.checks = {p.stem: read_json(p, {}) for p in sorted((folder / "checks").glob("*.json"))}

    def resolve_parts(self, asked: list[str]) -> tuple[list[str], list[str]]:
        """Part ids for what the reader named: an id, or a part's name in any case."""
        by_name = {str(p.get("name", "")).lower(): pid for pid, p in self.parts.items()}
        known, unknown = [], []
        for word in asked:
            pid = word if word in self.parts else by_name.get(word.lower())
            if pid is None:
                unknown.append(word)
            elif pid not in known:
                known.append(pid)
        return known, unknown

    def checked_commit(self) -> str:
        commit = course_commit(self.checks)
        if commit:
            return commit
        data = self.folder / "site" / "data.js"           # an assembled course without check files
        if data.is_file():
            text = data.read_text(encoding="utf-8").strip()
            try:
                course = json.loads(text[text.index("{"):text.rstrip(";").rindex("}") + 1])
                return str(course["projects"][0]["checked"]["commit"])
            except (ValueError, KeyError, IndexError, TypeError):
                return ""
        return ""

    def part_info(self, pid: str) -> dict:
        part = self.parts[pid]
        return {"id": pid, "name": part.get("name", pid), "paths": part.get("paths", [])}

    def lesson_info(self, lesson: dict, depth: int, quiz: bool, part: str | None = None) -> dict:
        sections = self.sections_of(lesson)
        levels = sorted({s.get("level") for s in sections if s.get("level") in (1, 2, 3)})
        questions = [q for q in lesson.get("quiz") or [] if isinstance(q, dict)] if isinstance(lesson.get("quiz"), list) else []
        marks = section_marks(lesson, self.checks.get(lesson.get("id")))
        marked = [{"section": s.get("id"), "level": s.get("level"), "heading": s.get("heading"), "check": marks[s.get("id")]}
                  for s in sections if marks.get(s.get("id"), "supported") != "supported"]
        lacks = [f"level {d}" for d in range(1, depth + 1) if d not in levels]
        if quiz and not questions:
            lacks.append("quiz")
        minutes = lesson.get("minutes") or {}
        at_depth = next((minutes[str(d)] for d in range(depth, 0, -1) if isinstance(minutes.get(str(d)), int)), None)
        info = {"id": lesson.get("id"), "title": lesson.get("title"), "promise": lesson.get("promise"),
                "step": lesson.get("step"), "levels": levels, "minutes": at_depth,
                "questions": sum(1 for q in questions if isinstance(q.get("level"), int) and q["level"] <= depth),
                "questions_all": len(questions), "not_supported": len(marked), "marked": marked,
                "lacks": lacks, "address": address(self.project, lesson.get("id"))}
        if part is not None and part in parts_of(lesson):
            info["names_part_at"] = parts_of(lesson).index(part)
        if lesson.get("asked"):
            info["asked"] = lesson["asked"]
        return info

    def covering(self, pid: str) -> list[dict]:
        """The lessons that name a part, those that name it first before the others, then in outline order."""
        found = [(parts_of(lesson).index(pid), n, lesson) for n, lesson in enumerate(self.lessons)
                 if pid in parts_of(lesson)]
        return [lesson for _, _, lesson in sorted(found, key=lambda t: (t[0], t[1]))]

    @staticmethod
    def sections_of(lesson: dict) -> list[dict]:
        sections = lesson.get("sections")
        return [s for s in sections if isinstance(s, dict)] if isinstance(sections, list) else []

    def entry(self, lid: str) -> dict | None:
        return next((e for e in self.entries if e["id"] == lid), None)

    def unfinished(self) -> list[dict]:
        """Outline entries of lessons on request that have no lesson file: a writer that never finished."""
        return [{"id": e["id"], "title": e.get("title"), "parts": e.get("parts"), "asked": e.get("asked")}
                for e in self.entries if "asked" in e and not (self.folder / "lessons" / f"{e['id']}.json").exists()]

    def reading(self, parts: list[str], lesson_id: str | None, depth: int) -> list[dict]:
        """For a question of stop words: the asked lesson's sections, else the asked parts' own lessons',
        up to the asked depth, in reading order. Score 0: nothing matched, the lesson is to be read."""
        if lesson_id:
            lessons = [lesson for lesson in self.lessons if lesson.get("id") == lesson_id]
        else:
            lessons = list({lesson.get("id"): lesson for pid in parts for lesson in self.own_lessons(pid)}.values())
        return [{"lesson": lesson.get("id"), "lesson_title": lesson.get("title"), "section": s.get("id"),
                 "level": s.get("level"), "heading": s.get("heading"), "score": 0, "rank": 0, "asked_part": True,
                 "asked_lesson": lesson.get("id") == lesson_id,
                 "address": address(self.project, lesson.get("id"), s.get("id"))}
                for lesson in lessons for s in self.sections_of(lesson)
                if not isinstance(s.get("level"), int) or s["level"] <= depth]

    def own_lessons(self, pid: str) -> list[dict]:
        """A part's own lessons: those that name it first; without one, the lesson that names it earliest."""
        covering = self.covering(pid)
        return [lesson for lesson in covering if parts_of(lesson)[0] == pid] or covering[:1]

    def hits(self, question: str, parts: list[str] | None = None, lesson_id: str | None = None) -> list[dict]:
        """Sections whose words match the question. The asked lesson's matching sections come first;
        the rest by rank: the word score, half again as high (at least PART_BOOST more) for a section
        of a lesson that names an asked part, which also wins a tie. The best KEEP_PER_LESSON matching
        sections of each asked part's own lessons (own_lessons) are always kept, even under MIN_SCORE,
        so they are read before "answered or not" is decided."""
        words = list(dict.fromkeys(tokens(question)))
        if not words:
            return []
        on_part = [lesson.get("id") for lesson in self.lessons
                   if lesson.get("id") == lesson_id or set(parts or []) & set(parts_of(lesson))]
        own = list(dict.fromkeys(lesson.get("id") for pid in parts or [] for lesson in self.own_lessons(pid)))
        found = []
        for n, lesson in enumerate(self.lessons):
            for m, section in enumerate(self.sections_of(lesson)):
                claims = section.get("claims") if isinstance(section.get("claims"), list) else []
                fields = {"heading": set(tokens(section.get("heading", ""))),
                          "claims": set(tokens(" ".join(c for c in claims if isinstance(c, str)))),
                          "text": set(tokens(section.get("text", "")))}
                score = sum(weight for word in words for key, weight in WEIGHTS if matches(fields[key], word))
                if score < 1:
                    continue
                lid = lesson.get("id")
                asked_part = lid in on_part
                found.append({
                    "lesson": lid, "lesson_title": lesson.get("title"), "section": section.get("id"),
                    "level": section.get("level"), "heading": section.get("heading"), "score": score,
                    "rank": score + (max(PART_BOOST, score // 2) if asked_part else 0), "asked_part": asked_part,
                    "asked_lesson": bool(lesson_id) and lid == lesson_id,
                    "address": address(self.project, lid, section.get("id")), "_at": (n, m)})
        order = lambda h: (not h["asked_lesson"], -h["rank"], not h["asked_part"], h["_at"])  # noqa: E731
        kept = [h for h in found if h["asked_lesson"]]
        for lid in own:
            best = sorted((h for h in found if h["lesson"] == lid), key=lambda h: (-h["score"], h["_at"]))
            kept += [h for h in best[:KEEP_PER_LESSON] if h not in kept]
        others = sorted((h for h in found if h not in kept and h["score"] >= MIN_SCORE), key=order)
        chosen = sorted(kept + others[:max(0, TOP - len(kept))], key=order)
        for hit in chosen:
            del hit["_at"]
        return chosen

    def changed(self, since: str, head: str, paths: list[str]) -> int | None:
        if not since or not head:
            return None
        if same_commit(since, head):
            return 0
        if not git(self.root, "rev-parse", "--verify", "--quiet", f"{since}^{{commit}}"):
            return None
        listed = git(self.root, "diff", "--name-only", since, head, "--", *paths) if paths else \
            git(self.root, "diff", "--name-only", since, head)
        return len([line for line in listed.splitlines() if line.strip()])

    def write_outline(self) -> None:
        write_like(self.folder / "outline.json", self.outline, self.outline_text)


def write_like(path: Path, data, original: str) -> None:
    """Write JSON in the style the file had: its indent (spaces or a tab), escaped or plain non-ASCII
    text, a final line end. Key order is kept because json keeps it."""
    found = re.search(r"\n([ \t]+)\S", original)
    indent = found.group(1) if found else (None if original.strip() and "\n" not in original.strip() else 2)
    plain = bool(re.search(r"[^\x00-\x7f]", original)) or "\\u" not in original
    text = json.dumps(data, indent=indent, ensure_ascii=not plain)
    path.write_text(text + ("\n" if original.endswith("\n") or not original else ""), encoding="utf-8")


def load(args) -> tuple[Path, Course | None]:
    root = Path(args.root).resolve()
    folder = find_folder(root, args.dir)
    if folder is None:
        return root, None
    try:
        return root, Course(root, folder)
    except (OSError, ValueError) as error:                 # json.JSONDecodeError is a ValueError
        sys.exit(emit({"repo": str(root), "verdict": "broken_course",
                       "message": f"{folder / 'outline.json'} cannot be read: {error}"}, 1))


# ---------------------------------------------------------------- find

def question_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--question", dest="question_text", metavar="TEXT",
                        help='the question; "-" reads it from standard input')


def cmd_find(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="learn.py find", description="Find the lesson for a request.")
    parser.add_argument("root")
    parser.add_argument("question", nargs="*")
    question_argument(parser)
    parser.add_argument("--dir")
    parser.add_argument("--parts", default="")
    parser.add_argument("--lesson", help="the lesson the reader was reading when they asked")
    parser.add_argument("--depth", type=depth_of, default=2)
    parser.add_argument("--quiz", action="store_true")
    args = parser.parse_intermixed_args(argv)
    if args.question_text is not None and args.question:
        parser.error("give the question once: with --question, or as words, not both")
    root, course = load(args)
    if course is None:
        return no_course(root, args.dir)
    question = read_question(args)
    read = None
    if args.lesson:
        read = next((lesson for lesson in course.lessons if lesson.get("id") == args.lesson), None)
        if read is None:
            return emit({"repo": str(root), "folder": course.rel, "verdict": "unknown_lesson",
                         "unknown_lesson": args.lesson,
                         "valid_lessons": [lesson.get("id") for lesson in course.lessons]}, 1)
    asked_parts = split_ids(args.parts) or ([p for p in parts_of(read) if p in course.parts] if read else [])
    parts, unknown = course.resolve_parts(asked_parts)
    since, head = course.checked_commit(), git(root, "rev-parse", "--short", "HEAD")
    paths = [path for pid in parts for path in course.parts[pid].get("paths", [])]
    result: dict = {
        "repo": str(root), "folder": course.rel, "project": course.project,
        "site": {"path": f"{course.rel}/site/index.html", "built": (course.folder / "site" / "index.html").is_file()},
        "commit": {"course": since, "head": head,
                   "changed_files": course.changed(since, head, paths) if (parts or not asked_parts) else None,
                   "changed_under": "the asked parts" if parts else "the whole repository"},
        "request": {"question": question, "parts": parts, "lesson": args.lesson or "", "depth": args.depth,
                    "depth_word": DEPTH_WORDS[args.depth], "quiz": args.quiz},
    }
    if course.broken:
        result["broken_lessons"] = course.broken
    if unknown:
        result["unknown_parts"] = unknown
        result["valid_parts"] = sorted(course.parts)
    result["parts"] = []
    target, missing = [], []
    for pid in parts:
        infos = [course.lesson_info(lesson, args.depth, args.quiz, pid) for lesson in course.covering(pid)]
        result["parts"].append({**course.part_info(pid), "lessons": infos})
        if not infos:
            missing.append(pid)
        elif not any(not info["lacks"] for info in infos):
            best = min(infos, key=lambda info: len(info["lacks"]))
            target.append({"part": pid, "lesson": best["id"], "lacks": best["lacks"]})
    # A question with no word to match ("explain this") asks about what the reader was reading.
    worded = bool(tokens(question))
    if worded:
        result["hits"], result["hits_by"] = course.hits(question, parts, args.lesson), "words"
    elif question and (args.lesson or parts):
        result["hits"] = course.reading(parts, args.lesson, args.depth)
        result["hits_by"] = "the asked lesson" if args.lesson else "the asked parts' own lessons"
    else:
        result["hits"], result["hits_by"] = [], "nothing"
    if unknown:
        verdict = "unknown_parts"
    elif worded:
        verdict = "decide" if result["hits"] else "write"
    elif question and result["hits"]:
        verdict = "decide"
    elif not parts:
        verdict = "nothing_asked"
    elif missing:
        verdict = "write"
    elif target:
        verdict = "extend"
    else:
        verdict = "covered"
    if missing:
        result["parts_without_a_lesson"] = missing
    if target:
        result["target"] = target
    unfinished = course.unfinished()
    if unfinished:
        result["unfinished"] = unfinished
    result["verdict"] = verdict
    return emit(result, 1 if unknown else 0)


# ---------------------------------------------------------------- add, extend, raise, drop

def fail(message: str, **more) -> int:
    return emit({"error": message, **more}, 1)


def same_request(a: dict, b: dict) -> bool:
    """Two asked objects ask the same, whatever day they were asked on."""
    strip = lambda x: {k: v for k, v in (x or {}).items() if k != "on"}  # noqa: E731
    return isinstance(a, dict) and isinstance(b, dict) and strip(a) == strip(b)


def cmd_add(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="learn.py add", description="Plan a lesson on request in outline.json.")
    parser.add_argument("root")
    parser.add_argument("--id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--parts", required=True)
    parser.add_argument("--depth", type=depth_of, default=2)
    question_argument(parser)
    parser.add_argument("--quiz", action="store_true")
    parser.add_argument("--after", help="the lesson the reader was reading when they asked")
    parser.add_argument("--dir")
    args = parser.parse_intermixed_args(argv)
    root, course = load(args)
    if course is None:
        return no_course(root, args.dir)
    lesson_id, title = args.id.strip(), " ".join(args.title.split())
    question = read_question(args)
    known_lessons = [e["id"] for e in course.entries]
    known_lessons += [lesson.get("id") for lesson in course.lessons if lesson.get("id") not in known_lessons]
    if args.after is not None and args.after not in known_lessons:
        return fail(f"--after '{args.after}' is not a lesson of this course", valid_lessons=known_lessons)
    if not ID.match(lesson_id):
        return fail(f"'{lesson_id}' is not an id: lower case letters and digits with single dashes")
    parts, unknown = course.resolve_parts(split_ids(args.parts))
    if unknown:
        return fail(f"not on the map: {', '.join(unknown)}", valid_parts=sorted(course.parts))
    if not 1 <= len(parts) <= 8:
        return fail("a lesson names 1 to 8 parts")
    if not 1 <= len(title) <= 60:
        return fail(f"a title has 1 to 60 characters, this one {len(title)}")
    never, problems = compile_never(course.config.get("never_write", []))
    problems += [f"the question {problem}" for problem in question_problems(question, never)]
    if problems:
        return fail("; ".join(problems) + ". Nothing was written: ask the reader to put the question otherwise.")
    asked = {"question": question, "parts": parts, "depth": args.depth, "quiz": args.quiz,
             "on": datetime.date.today().isoformat()}
    if args.after is not None:
        asked["after"] = args.after
    reading = list(dict.fromkeys(path for pid in parts for path in course.parts[pid].get("paths", [])))
    entry, reused = course.entry(lesson_id), False
    if (course.folder / "lessons" / f"{lesson_id}.json").exists() or (entry is not None and "asked" not in entry):
        return fail(f"'{lesson_id}' is taken: outline.json or lessons/ already has it. Pick another id.")
    steps = course.outline["steps"]
    step = next((s for s in steps if isinstance(s, dict) and s.get("asked") is True), None)
    created = False
    if entry is not None:                         # an unfinished lesson on request: no file was written
        if not same_request(entry.get("asked"), asked):
            return fail(f"'{lesson_id}' is an unfinished lesson on request for another request "
                        f"({json.dumps(entry.get('asked'), ensure_ascii=False)}). Pick another id, or remove it "
                        f"first with: learn.py drop <repo> --id {lesson_id}", unfinished=entry)
        asked, reused = entry["asked"], True
        if entry.get("title") != title or entry.get("start_reading") != reading:
            entry.update(title=title, start_reading=reading)
            course.write_outline()
        step = step or {"id": entry.get("step")}
    else:
        if step is None:
            created = True
            numbers = [s.get("id") for s in steps if isinstance(s, dict) and isinstance(s.get("id"), int)]
            step = {"id": max(numbers) + 1 if numbers else 0, "name": "Asked for", "asked": True}
            steps.append(step)
        course.outline["lessons"].append({"id": lesson_id, "step": step["id"], "title": title, "parts": parts,
                                          "asked": asked, "start_reading": reading})
        course.write_outline()
    known = {}
    before = [lesson for lesson in course.lessons if lesson.get("id") == args.after]   # the lesson it follows first
    for lesson in before + [lesson for pid in parts for lesson in course.covering(pid)]:
        known.setdefault(lesson.get("id"), {"id": lesson.get("id"), "title": lesson.get("title"),
                                            "promise": lesson.get("promise")})
    return emit({"lesson": lesson_id, "file": f"{course.rel}/lessons/{lesson_id}.json", "folder": course.rel,
                 "step": step, "step_created": created, "reused": reused, "title": title,
                 "parts": [course.part_info(pid) for pid in parts], "asked": asked,
                 "lessons_on_these_parts": list(known.values()),
                 "never_read": course.config.get("never_read", []), "never_write": course.config.get("never_write", []),
                 "address": address(course.project, lesson_id)})


def asked_lesson(course: Course, lid: str) -> tuple[Path, dict | None, dict | None, str]:
    """A written lesson on request: its path, its JSON, its outline entry, and why not when it is none."""
    path = course.folder / "lessons" / f"{lid}.json"
    entry = course.entry(lid)
    lesson = read_json(path, None)
    if not isinstance(lesson, dict) or entry is None:
        return path, None, None, f"'{lid}' is not a written lesson of outline.json"
    if not isinstance(lesson.get("asked"), dict) or not isinstance(entry.get("asked"), dict):
        return path, None, None, f"'{lid}' is a built lesson; only a lesson on request is extended"
    return path, lesson, entry, ""


def wanted(asked: dict, depth: int | None, quiz: bool) -> tuple[int, bool]:
    """The request after this one: never lower than what was asked before."""
    before = asked.get("depth") if asked.get("depth") in (1, 2, 3) else 1
    return max(before, depth or 0), bool(asked.get("quiz")) or quiz


def cmd_extend(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="learn.py extend", description="Plan the extension of a lesson on request.")
    parser.add_argument("root")
    parser.add_argument("--id", required=True)
    parser.add_argument("--depth", type=depth_of)
    parser.add_argument("--quiz", action="store_true")
    parser.add_argument("--dir")
    args = parser.parse_intermixed_args(argv)
    root, course = load(args)
    if course is None:
        return no_course(root, args.dir)
    path, lesson, entry, why = asked_lesson(course, args.id)
    if lesson is None:
        return fail(why)
    depth, quiz = wanted(lesson["asked"], args.depth, args.quiz)
    sections = course.sections_of(lesson)
    levels = {s.get("level") for s in sections}
    questions = lesson.get("quiz") if isinstance(lesson.get("quiz"), list) else []
    add_levels = [d for d in range(1, depth + 1) if d not in levels]
    add_quiz = quiz and not questions
    return emit({"lesson": args.id, "file": f"{course.rel}/lessons/{args.id}.json", "asked": lesson["asked"],
                 "then_raise": {"depth": depth, "quiz": quiz},
                 "add_levels": add_levels, "add_quiz": add_quiz, "next_section": f"s{len(sections) + 1}",
                 "questions_now": len(questions),
                 "nothing_to_add": not add_levels and not add_quiz,
                 "parts": [course.part_info(pid) for pid in parts_of(lesson) if pid in course.parts],
                 "never_read": course.config.get("never_read", []), "never_write": course.config.get("never_write", []),
                 "address": address(course.project, args.id)})


def cmd_raise(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="learn.py raise",
                                     description="Set a lesson on request's asked depth and quiz to what it now has.")
    parser.add_argument("root")
    parser.add_argument("--id", required=True)
    parser.add_argument("--depth", type=depth_of)
    parser.add_argument("--quiz", action="store_true")
    parser.add_argument("--dir")
    args = parser.parse_intermixed_args(argv)
    root, course = load(args)
    if course is None:
        return no_course(root, args.dir)
    path, lesson, entry, why = asked_lesson(course, args.id)
    if lesson is None:
        return fail(why)
    depth, quiz = wanted(lesson["asked"], args.depth, args.quiz)
    levels = {s.get("level") for s in course.sections_of(lesson)}
    lacks = [f"level {d}" for d in range(1, depth + 1) if d not in levels]
    if quiz and not (isinstance(lesson.get("quiz"), list) and lesson["quiz"]):
        lacks.append("quiz")
    if lacks:
        return fail(f"'{args.id}' has no {', no '.join(lacks)} yet: the writer adds them first (learn.py extend "
                    f"says what), then raise. Nothing was written.", lacks=lacks)
    raised = {**lesson["asked"], "depth": depth, "quiz": quiz}
    changed = raised != lesson["asked"] or raised != entry.get("asked")
    if changed:
        original = path.read_text(encoding="utf-8")
        lesson["asked"] = raised
        entry["asked"] = dict(raised)
        write_like(path, lesson, original)
        course.write_outline()
    return emit({"lesson": args.id, "asked": raised, "changed": changed,
                 "address": address(course.project, args.id)})


def cmd_drop(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="learn.py drop",
                                     description="Remove an unfinished lesson on request from outline.json.")
    parser.add_argument("root")
    parser.add_argument("--id", required=True)
    parser.add_argument("--dir")
    args = parser.parse_intermixed_args(argv)
    root, course = load(args)
    if course is None:
        return no_course(root, args.dir)
    entry = course.entry(args.id)
    if entry is None:
        return fail(f"'{args.id}' is not in outline.json", unfinished=course.unfinished())
    if "asked" not in entry:
        return fail(f"'{args.id}' is a built lesson's entry; drop removes only a lesson on request's")
    if (course.folder / "lessons" / f"{args.id}.json").exists():
        return fail(f"'{args.id}' has its lesson file: drop removes only an entry whose lesson was never written")
    course.outline["lessons"] = [e for e in course.outline["lessons"] if e is not entry]
    step_dropped = False
    standing = {e.get("step") for e in course.outline["lessons"] if isinstance(e, dict)}
    standing |= {lesson.get("step") for lesson in course.lessons}
    for step in list(course.outline["steps"]):
        if isinstance(step, dict) and step.get("asked") is True and step.get("id") not in standing:
            course.outline["steps"].remove(step)
            step_dropped = True
    course.write_outline()
    return emit({"dropped": args.id, "asked": entry.get("asked"), "step_dropped": step_dropped})


def main(argv: list[str]) -> int:
    commands = {"find": cmd_find, "add": cmd_add, "extend": cmd_extend, "raise": cmd_raise, "drop": cmd_drop}
    if not argv or argv[0] not in commands:
        print(__doc__, file=sys.stderr)
        return 2
    return commands[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
