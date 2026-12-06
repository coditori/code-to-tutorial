#!/usr/bin/env python3
"""Turn a tutorial folder into a site (no model, standard library only).

    python3 assemble.py <repo root> [--dir tutorial] [--viewer <index.html>] [--allow-errors]

Validates the folder, reads the lessons, the weeks and the checker's verdicts,
and writes site/index.html (the viewer, copied), site/data.js (the course),
REPORT.md and OPEN_QUESTIONS.md. It refuses when the validator finds an error or
when a claim the checker called wrong is still unresolved.

The course is checked at the commit most check files name. A lesson whose check
file names another commit (a lesson on request, written later) carries that
commit in data.js, and so does a section whose verdicts name another commit than
its lesson's (a section added later). A claim taken out after the check
("resolved": "removed") counts in the first check and is no longer in the lesson. learn.py uses section_marks and course_commit from here, so
"what holds for a section today" has one rule.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from validate import Checker  # noqa: E402

WORST = ["supported", "rewritten", "partly", "not_found", "wrong"]


def load(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    return done.stdout.strip() if done.returncode == 0 else ""


def standing(verdict: dict, good: str) -> str:
    """What holds for a claim or a question today: its second verdict when it has one,
    "rewritten" when it was changed after the first check and not checked again,
    else its first verdict."""
    second = verdict.get("second")
    if isinstance(second, dict) and second.get("verdict"):
        return second["verdict"]
    if verdict.get("resolved"):
        return "rewritten"
    return verdict.get("verdict", "not_found" if good == "supported" else "unclear")


def apply_checks(subject: dict, check: dict | None, counts: dict, review: list) -> None:
    """Put on each section what holds for it today and add its claims to the counts."""
    blocks = subject.get("sections") or subject.get("items") or []
    verdicts = {s.get("section"): s for s in (check or {}).get("sections", [])}
    for block in blocks:
        if not isinstance(block, dict):
            continue
        claims = block.get("claims") or []
        found = verdicts.get(block.get("id"))
        if found is None:
            counts["claims"] += len(claims)
            counts["unchecked"] += len(claims)
            if claims:
                block["check"] = "unchecked"
            continue
        worst = "supported"
        notes: list[str] = []
        entries = sorted(found.get("claims", []), key=lambda c: c.get("claim", 0))
        counts["claims"] += len(entries)                             # as checked, those taken out too
        position = 0
        for claim in entries:
            counts[claim.get("verdict", "not_found")] += 1          # the first check
            if claim.get("resolved") == "removed":                   # no longer in the lesson
                counts["removed"] += 1
                continue
            text = claims[position] if position < len(claims) else ""
            position += 1
            now = standing(claim, "supported")
            if claim.get("resolved"):
                counts["resolved"] += 1
            if "second" in claim:
                counts["second"] += 1
                counts["second_supported"] += now == "supported"
            if now not in ("supported", "rewritten"):
                last = claim.get("second") or claim
                review.append({"where": f"{subject['id']}.{block['id']}", "verdict": now, "claim": text,
                               "note": last.get("note", ""), "fix": claim.get("fix", "")})
                if last.get("note"):
                    notes.append(last["note"])
            if WORST.index(now) > WORST.index(worst):
                worst = now
        if not claims:                    # every claim taken out: the section says nothing to mark (kind unknown)
            continue
        # A text the checker flagged: fine once a second look says so, else it marks the section.
        flagged = found.get("text_ok") is False or found.get("level_ok") is False
        if flagged or "second_text_ok" in found:
            if found.get("second_text_ok") is False:
                text_now = "partly"
                review.append({"where": f"{subject['id']}.{block['id']}", "verdict": "partly", "claim": "(the section's text)",
                               "note": found.get("second_note", ""), "fix": ""})
                if found.get("second_note") and found["second_note"] not in notes:
                    notes.append(found["second_note"])
            elif found.get("second_text_ok") is True:
                text_now = "supported"
            elif found.get("resolved") or found.get("text_resolved"):
                text_now = "rewritten"
            else:
                text_now = "partly"
            if WORST.index(text_now) > WORST.index(worst):
                worst = text_now
        block["check"] = worst
        if notes:
            block["check_notes"] = notes
    for index, verdict in enumerate((check or {}).get("quiz", [])):
        counts["questions_checked"] += 1
        counts["questions_ok"] += verdict.get("verdict") == "ok"          # the first check
        counts["questions_resolved"] += bool(verdict.get("resolved"))
        now = standing(verdict, "ok")
        if "second" in verdict:
            counts["questions_second"] += 1
            counts["questions_second_ok"] += now == "ok"
        if now not in ("ok", "rewritten"):
            last = verdict.get("second") or verdict
            review.append({"where": f"{subject['id']}.quiz[{verdict.get('question', index)}]",
                           "verdict": now, "claim": "", "note": last.get("note", ""), "fix": ""})
    counts["questions"] += len(subject.get("quiz") or [])


def section_marks(subject: dict, check: dict | None) -> dict[str, str]:
    """What holds today for each section (or week item) that has claims, by its id.
    The same rule as the site's marks: apply_checks run on a copy."""
    copy = json.loads(json.dumps(subject))
    try:
        apply_checks(copy, check if isinstance(check, dict) else None, collections.defaultdict(int), [])
    except (AttributeError, TypeError, KeyError, IndexError, ValueError):
        copy = json.loads(json.dumps(subject))           # a check file of an odd shape counts as none
        apply_checks(copy, None, collections.defaultdict(int), [])
    return {block.get("id"): block["check"] for block in copy.get("sections") or copy.get("items") or []
            if isinstance(block, dict) and "check" in block}


def same_commit(a: str, b: str) -> bool:
    """Two commit names are the same commit when one is a prefix of the other (short and long hashes)."""
    return bool(a) and bool(b) and (a.startswith(b) or b.startswith(a))


def course_commit(checks: dict[str, dict]) -> str:
    """The commit the course was checked at: the one most check files name ("" when none names one)."""
    named = collections.Counter(c.get("commit") for _, c in sorted(checks.items())
                                if isinstance(c.get("commit"), str) and c.get("commit"))
    return named.most_common(1)[0][0] if named else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--dir", default="tutorial")
    parser.add_argument("--viewer", type=Path, default=Path(__file__).parent.parent / "viewer" / "index.html")
    parser.add_argument("--allow-errors", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    folder = root / args.dir

    checker = Checker(root, folder)
    checker.run([])
    for line in checker.errors:
        print(f"ERROR    {line}")
    if checker.errors and not args.allow_errors:
        print(f"{len(checker.errors)} errors: nothing assembled.")
        return 1

    config = load(folder / "config.json", {})
    course_map = load(folder / "map.json", {"groups": [], "parts": []})
    outline = load(folder / "outline.json", {"steps": [], "lessons": []})
    terms = dict(load(folder / "terms.json", {}))
    order = [entry["id"] for entry in outline.get("lessons", [])]
    written = {p.stem: load(p, {}) for p in (folder / "lessons").glob("*.json")}
    lessons = [written[i] for i in order if i in written] + [written[i] for i in sorted(written) if i not in order]
    weeks = sorted((load(p, {}) for p in (folder / "weeks").glob("*.json")), key=lambda w: w.get("to", ""), reverse=True)
    checks = {p.stem: load(p, {}) for p in (folder / "checks").glob("*.json")}

    counts = dict.fromkeys(["claims", "supported", "partly", "wrong", "not_found", "unchecked", "resolved",
                            "removed", "second", "second_supported",
                            "questions", "questions_checked", "questions_ok", "questions_resolved",
                            "questions_second", "questions_second_ok"], 0)
    review: list[dict] = []
    open_questions: list[dict] = []
    test: list[dict] = []
    for lesson in lessons:
        apply_checks(lesson, checks.get(lesson["id"]), counts, review)
        for key, definition in (lesson.get("terms") or {}).items():
            terms.setdefault(key, definition)
        for question in lesson.get("open_questions") or []:
            open_questions.append({"lesson": lesson["id"], **question})
        for question in lesson.get("quiz") or []:
            if question.get("test"):
                test.append({**question, "lesson": lesson["id"]})
    for week in weeks:
        apply_checks(week, checks.get(week["id"]), counts, review)
    if weeks:
        for lesson in lessons:
            if lesson["id"] in (weeks[0].get("updates") or {}):
                lesson["updated"] = weeks[0]["id"]

    wrong = [r for r in review if r["verdict"] == "wrong"]
    if wrong and not args.allow_errors:
        for row in wrong:
            print(f"WRONG    {row['where']}: {row['claim']}  ({row['note']})")
        print(f"{len(wrong)} claims the checker called wrong are not resolved: nothing assembled.")
        return 1

    parts = course_map.get("parts", [])
    for part in parts:
        part["lessons"] = [lesson["id"] for lesson in lessons if part["id"] in lesson.get("parts", [])]
    head = git(root, "log", "-1", "--format=%h|%ad", "--date=short").split("|")
    # The course is checked at the commit most check files name; HEAD when no check names one.
    checked_at = course_commit(checks)
    checked = (git(root, "log", "-1", "--format=%h|%ad", "--date=short", checked_at).split("|")
               if checked_at else head)
    if checked_at and not (checked and checked[0]):
        checked = [checked_at, ""]                      # a commit this clone does not have
    for lesson in lessons:
        own = (checks.get(lesson["id"]) or {}).get("commit")
        if isinstance(own, str) and own and checked and not same_commit(own, checked[0]):
            lesson["commit"] = own
        # A section checked later than its lesson (added when the lesson was extended) names its own commit.
        base = lesson.get("commit") or (checked[0] if checked else "")
        by_id = {s.get("section"): s for s in (checks.get(lesson["id"]) or {}).get("sections", []) if isinstance(s, dict)}
        for block in lesson.get("sections") or []:
            mine = (by_id.get(block.get("id")) or {}).get("commit")
            if isinstance(mine, str) and mine and not same_commit(mine, base):
                block["commit"] = mine
    asked = sum(1 for lesson in lessons if lesson.get("asked"))
    behind = git(root, "rev-list", "--count", "HEAD..@{u}")
    note = f"This checkout was {behind} commits behind its upstream when the course was built." if behind.isdigit() and int(behind) else ""
    report = {"lessons": len(lessons), "lessons_asked": asked, **counts, "open_questions": open_questions,
              "parts": len(parts), "parts_with_a_lesson": sum(1 for p in parts if p["lessons"])}
    course = {"format": 1, "built": datetime.date.today().isoformat(), "projects": [{
        "id": config.get("id", root.name), "name": config.get("name", root.name), "owner": config.get("owner", ""),
        "line": config.get("line", ""),
        "checked": {"commit": checked[0] if checked else "", "date": checked[1] if len(checked) > 1 else "",
                    "note": note},
        "groups": course_map.get("groups", []), "parts": parts, "terms": terms,
        "steps": outline.get("steps", []), "lessons": lessons, "weeks": weeks, "test": test, "report": report,
    }]}

    site = folder / "site"
    site.mkdir(exist_ok=True)
    (site / "data.js").write_text(
        "window.COURSE = " + json.dumps(course, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n",
        encoding="utf-8")
    if args.viewer.exists():
        shutil.copyfile(args.viewer, site / "index.html")
    else:
        print(f"warning  no viewer at {args.viewer}: data.js written, index.html not")

    later = [lesson["id"] for lesson in lessons if lesson.get("commit")]
    checked_claims = counts["claims"] - counts["unchecked"]
    lines = [f"# How this course was checked", "",
             f"Built {course['built']} from commit {checked[0] if checked and checked[0] else '?'}"
             + (f" ({checked[1]})" if len(checked) > 1 and checked[1] else "") + "."
             + (f" The repository was at {head[0]} when this was assembled."
                if head and head[0] and checked and not same_commit(head[0], checked[0]) else ""), note, "",
             f"- {len(lessons)} lessons, {len(weeks)} weekly lessons, {len(parts)} parts on the map, "
             f"{report['parts_with_a_lesson']} of them with a lesson.",
             f"- Lessons on request, asked for by a reader: {asked}"
             + (f"; checked at another commit: {', '.join(later)}." if later else "."),
             f"- {counts['claims']} statements. {checked_claims} were checked by a second agent that did not write them.",
             f"- First check: {counts['supported']} supported, {counts['partly']} partly, "
             f"{counts['wrong']} wrong, {counts['not_found']} not found in the repo.",
             f"- {counts['resolved']} statements were rewritten after the first check, by their writer, from the checker's notes."
             + (f" {counts['removed']} taken out by their writer after the last round (a statement still wrong "
                f"is never published)." if counts["removed"] else ""),
             (f"- Second check, of the rewritten statements only: {counts['second']} checked, "
              f"{counts['second_supported']} supported." if counts["second"]
              else "- A rewritten statement was not checked a second time."),
             f"- {counts['questions']} quiz questions, {counts['questions_checked']} checked. First check: "
             f"{counts['questions_ok']} without a remark. {counts['questions_resolved']} were rewritten afterwards.",
             (f"- Second check, of the rewritten questions only: {counts['questions_second']} checked, "
              f"{counts['questions_second_ok']} without a remark." if counts["questions_second"]
              else "- A rewritten question was not checked a second time."),
             f"- Every evidence quote was found word for word in its file by the validator "
             f"({len(checker.errors)} validator errors, {len(checker.warnings)} warnings).", ""]
    if review:
        lines += ["## Still open", "", "| Where | Verdict | Statement | The checker's note |", "|---|---|---|---|"]
        lines += [f"| {r['where']} | {r['verdict']} | {r['claim']} | {r['note']} |".replace("\n", " ") for r in review]
    (folder / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    questions = ["# Open questions", "", "What a reader would ask and the repo does not answer. An answer dropped in "
                 "`context/` as a note counts as evidence in the next build.", ""]
    questions += [f"- **{q['lesson']}**: {q['question']}" + (f" ({q['where']})" if q.get("where") else "") for q in open_questions]
    (folder / "OPEN_QUESTIONS.md").write_text("\n".join(questions) + "\n", encoding="utf-8")

    marks = {}
    for subject in lessons + weeks:
        for block in subject.get("sections") or subject.get("items") or []:
            marks[block.get("check", "none")] = marks.get(block.get("check", "none"), 0) + 1
    print("sections as they stand: " + ", ".join(f"{count} {word}" for word, count in sorted(marks.items())))
    print(f"{len(lessons)} lessons, {len(weeks)} weeks, {counts['claims']} statements "
          f"({counts['supported']} supported, {counts['partly']} partly, {counts['wrong']} wrong, "
          f"{counts['not_found']} not found, {counts['unchecked']} unchecked, {counts['resolved']} resolved, "
          f"{counts['removed']} taken out).")
    print(f"Open: {site / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
