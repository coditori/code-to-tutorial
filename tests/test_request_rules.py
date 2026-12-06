"""The rules that keep a lesson on request whole from the first request to the built site.

One class per rule: extending only plans and `raise` follows the lesson (1), levels without a gap (2),
`add` checks the question (3), a statement still wrong is taken out (4), an unfinished entry is
reused or dropped (5), what is not checked says so (6), never_read is kept out of the evidence (7),
a question of stop words (8), the question read from standard input (9), odd shapes give errors (10),
and a section checked at its own commit (data.js and the viewer's source sheet).

    python3 -m unittest discover -s tests -p 'test_*.py'
"""

from __future__ import annotations

import copy
import json
import unittest

from course_kit import Kit, run_learn, script, validate, write


def outline_entry(kit: Kit, lid: str):
    return next((e for e in kit.read("outline.json")["lessons"] if e["id"] == lid), None)


def assembled(kit: Kit) -> dict:
    text = (kit.folder / "site" / "data.js").read_text(encoding="utf-8")
    return json.loads(text[len("window.COURSE = "):].rstrip().rstrip(";"))["projects"][0]


class KitCase(unittest.TestCase):
    def setUp(self):
        self.kit = Kit()
        self.root = str(self.kit.root)

    def tearDown(self):
        self.kit.close()

    def snapshot(self) -> dict:
        return {p.relative_to(self.kit.folder).as_posix(): p.read_bytes()
                for p in sorted(self.kit.folder.rglob("*.json"))}

    def checked(self, lesson: dict, **kw) -> None:
        """Write a check file that finds every claim and question of the lesson."""
        write(self.kit.folder / "checks" / f"{lesson['id']}.json", Kit.check_of(lesson, self.kit.first, **kw))


class ExtendOnlyPlansTest(KitCase):
    """Point 1: the files are valid at every moment; extend writes nothing, raise follows the lesson."""

    def test_extend_writes_nothing_and_can_run_again(self):
        self.kit.put_asked(self.kit.asked_lesson(depth=1))
        before = self.snapshot()
        code, first = run_learn("extend", self.root, "--id", "receipts", "--depth", "deep", "--quiz")
        self.assertEqual(code, 0, first)
        self.assertEqual((first["add_levels"], first["add_quiz"], first["next_section"]), ([2, 3], True, "s4"))
        self.assertEqual(first["asked"]["depth"], 1)                     # as it stands; raise sets it later
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(validate(self.kit)[0], [])
        code, again = run_learn("extend", self.root, "--id", "receipts", "--depth", "deep", "--quiz")
        self.assertEqual((code, again), (0, first))

    def test_raise_refuses_what_the_lesson_does_not_have(self):
        self.kit.put_asked(self.kit.asked_lesson(depth=1))
        before = self.snapshot()
        code, out = run_learn("raise", self.root, "--id", "receipts", "--depth", "3", "--quiz")
        self.assertEqual(code, 1)
        self.assertIn("level 2", out["error"])
        self.assertIn("quiz", out["error"])
        self.assertEqual(self.snapshot(), before)

    def test_raise_after_the_writer_added_the_sections(self):
        lesson = self.kit.asked_lesson(depth=3, quiz=True)
        lesson["asked"].update(depth=1, quiz=False)                      # more than asked: still valid
        self.kit.put_asked(lesson)
        self.assertEqual(validate(self.kit)[0], [])
        code, out = run_learn("raise", self.root, "--id", "receipts", "--depth", "deep", "--quiz")
        self.assertEqual(code, 0, out)
        self.assertTrue(out["changed"])
        self.assertEqual(self.kit.read("lessons/receipts.json")["asked"], outline_entry(self.kit, "receipts")["asked"])
        self.assertEqual((out["asked"]["depth"], out["asked"]["quiz"]), (3, True))
        self.assertEqual(validate(self.kit)[0], [])
        code, out = run_learn("raise", self.root, "--id", "receipts", "--depth", "2")
        self.assertEqual((code, out["changed"]), (0, False))             # never lowers, harmless again
        code, out = run_learn("raise", self.root, "--id", "paying", "--depth", "3")
        self.assertEqual(code, 1)                                       # a built lesson


class LevelsWithoutAGapTest(KitCase):
    """Point 2: every level from 1 up to the deepest, so a level added later goes at the end."""

    def test_a_gap_fails(self):
        self.kit.put_asked(self.kit.asked_lesson(depth=1, levels=[1, 3]))
        errors, _ = validate(self.kit)
        self.assertTrue(any("has a section of level 3 and none of level 2" in e for e in errors), errors)

    def test_deeper_without_a_gap_passes(self):
        self.kit.put_asked(self.kit.asked_lesson(depth=1, levels=[1, 2, 3]))
        self.assertEqual(validate(self.kit)[0], [])


class AddChecksTheQuestionTest(KitCase):
    """Point 3: the validator's own question rules, applied before anything is written."""

    def test_add_refuses_a_question_the_lesson_could_never_carry(self):
        before = self.snapshot()
        for question, words in (("Why " * 80, "at most 300"), ("Is SECRET-42 kept?", "never_write forbids")):
            code, out = run_learn("add", self.root, "--id", "new-one", "--title", "New", "--parts", "pay",
                                  "--question", "-", stdin=question)
            self.assertEqual(code, 1, out)
            self.assertIn(words, out["error"])
        self.assertEqual(self.snapshot(), before)

    def test_one_shared_rule(self):
        import learn
        import validate as checker
        self.assertIs(learn.question_problems, checker.question_problems)


class WrongStatementTakenOutTest(KitCase):
    """Point 4: after the last round a statement still wrong leaves the lesson; the course builds."""

    def lesson_with_a_removed_claim(self) -> dict:
        lesson = self.kit.asked_lesson(depth=1)
        s3 = lesson["sections"][2]
        # As checked: two claims, the first wrong (still wrong after the rounds), the second partly.
        check = Kit.check_of(lesson, self.kit.first)
        check["sections"][2]["claims"] = [
            {"claim": 0, "verdict": "wrong", "note": "A refused card is tried again.", "resolved": "removed",
             "second": {"verdict": "wrong", "note": "Still not so."}},
            {"claim": 1, "verdict": "partly", "note": "Only for card payments."}]
        s3["claims"] = ["A refused payment gets no receipt."]             # what is left: the old claim 1
        self.kit.put_asked(lesson)
        write(self.kit.folder / "checks" / "receipts.json", check)
        return lesson

    def test_the_check_file_keeps_its_numbers_and_validates(self):
        self.lesson_with_a_removed_claim()
        errors, warnings = validate(self.kit)
        self.assertEqual((errors, warnings), ([], []))

    def test_a_claim_list_that_does_not_add_up_still_fails(self):
        self.lesson_with_a_removed_claim()
        lesson = self.kit.read("lessons/receipts.json")
        lesson["sections"][2]["claims"].append("One more claim nobody checked.")
        self.kit.put_asked(lesson)
        errors, _ = validate(self.kit)
        self.assertTrue(any("needs one verdict for each claim" in e for e in errors), errors)

    def test_assemble_builds_and_counts_it(self):
        self.lesson_with_a_removed_claim()
        done = script("assemble.py", self.root)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        course = assembled(self.kit)
        s3 = next(lesson for lesson in course["lessons"] if lesson["id"] == "receipts")["sections"][2]
        self.assertEqual(s3["check"], "partly")                          # the claim that stayed, not the removed one
        self.assertEqual(s3["check_notes"], ["Only for card payments."])
        self.assertEqual((course["report"]["wrong"], course["report"]["removed"]), (1, 1))
        self.assertIn("1 taken out", (self.kit.folder / "REPORT.md").read_text(encoding="utf-8"))

    def test_a_section_whose_only_claim_went(self):
        lesson = self.kit.asked_lesson(depth=2)
        check = Kit.check_of(lesson, self.kit.first)
        check["sections"][3]["claims"][0].update(verdict="wrong", note="Not so.", resolved="removed")
        s4 = lesson["sections"][3]
        s4.update(kind="unknown", text="The repo does not say when mail waits.", claims=[], evidence=[])
        del s4["claims"], s4["evidence"]
        lesson["open_questions"] = [{"question": "When does mail wait?", "where": "src/shop/mail.py"}]
        self.kit.put_asked(lesson)
        write(self.kit.folder / "checks" / "receipts.json", check)
        self.assertEqual(validate(self.kit), ([], []))
        done = script("assemble.py", self.root)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        receipts = next(x for x in assembled(self.kit)["lessons"] if x["id"] == "receipts")
        self.assertNotIn("check", receipts["sections"][3])

    def test_a_wrong_claim_not_taken_out_still_blocks(self):
        self.lesson_with_a_removed_claim()
        check = self.kit.read("checks/receipts.json")
        del check["sections"][2]["claims"][0]["resolved"]
        lesson = self.kit.read("lessons/receipts.json")
        lesson["sections"][2]["claims"].insert(0, "A refused card gets a receipt.")
        self.kit.put_asked(lesson)
        write(self.kit.folder / "checks" / "receipts.json", check)
        done = script("assemble.py", self.root)
        self.assertEqual(done.returncode, 1)
        self.assertIn("called wrong", done.stdout)


class UnfinishedEntryTest(KitCase):
    """Point 5: an entry left by add without its lesson is reused for the same request, else dropped."""

    ADD = ("add", "--id", "card-tries", "--title", "How often a card is tried", "--parts", "pay", "--question", "-")

    def add(self, *more, question="Why twice?"):
        return run_learn(self.ADD[0], self.root, *self.ADD[1:], *more, stdin=question)

    def test_same_request_reuses_the_entry(self):
        code, first = self.add()
        self.assertEqual(code, 0, first)
        code, again = self.add()
        self.assertEqual(code, 0, again)
        self.assertTrue(again["reused"])
        self.assertEqual(again["asked"], first["asked"])
        self.assertEqual([e["id"] for e in self.kit.read("outline.json")["lessons"]].count("card-tries"), 1)

    def test_another_request_is_refused_and_find_lists_the_entry(self):
        self.add()
        code, out = self.add(question="Something else?")
        self.assertEqual(code, 1)
        self.assertIn("drop", out["error"])
        code, out = run_learn("find", self.root, "--parts", "pay")
        self.assertEqual([e["id"] for e in out["unfinished"]], ["card-tries"])
        self.assertEqual(out["unfinished"][0]["asked"]["question"], "Why twice?")

    def test_drop(self):
        original = self.kit.read("outline.json")
        self.add()
        code, out = run_learn("drop", self.root, "--id", "card-tries")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.kit.read("outline.json"), original)        # its step went too: nothing stood on it
        self.kit.put_asked(self.kit.asked_lesson(depth=1))
        for lid in ("receipts", "paying", "nowhere"):                    # written, built, unknown
            code, out = run_learn("drop", self.root, "--id", lid)
            self.assertEqual(code, 1, lid)
        self.assertIsNotNone(outline_entry(self.kit, "receipts"))


class NotCheckedSaysSoTest(KitCase):
    """Point 6: a section or a question of a lesson on request without a verdict is a warning, 'not checked'."""

    def test_no_check_file(self):
        self.kit.put_asked(self.kit.asked_lesson(depth=1, quiz=True))
        errors, warnings = validate(self.kit)
        self.assertEqual(errors, [])
        self.assertTrue(any("sections ['s1', 's2', 's3'] are not checked" in w for w in warnings), warnings)
        self.assertTrue(any("questions [0, 1, 2] are not checked" in w for w in warnings), warnings)

    def test_part_of_it_checked(self):
        lesson = self.kit.asked_lesson(depth=2, quiz=True)
        self.kit.put_asked(lesson)
        self.checked(lesson, sections=["s1", "s2", "s3"], questions=[0])
        errors, warnings = validate(self.kit)
        self.assertEqual(errors, [])
        self.assertTrue(any("sections ['s4'] are not checked" in w for w in warnings), warnings)
        self.assertTrue(any("questions [1, 2, 3] are not checked" in w for w in warnings), warnings)
        self.assertFalse(any("added after" in w for w in warnings), warnings)

    def test_wholly_checked_is_clean(self):
        lesson = self.kit.asked_lesson(depth=2, quiz=True)
        self.kit.put_asked(lesson)
        self.checked(lesson)
        self.assertEqual(validate(self.kit), ([], []))


class NeverReadTest(KitCase):
    """Point 7: evidence from a path config.json's never_read names is an error."""

    def test_matcher(self):
        from validate import never_read_match
        cases = [(".env", ".env", True), (".env", "src/.env", True), ("docs/", "docs/rules.md", True),
                 ("docs/", "docs", False), ("docs", "docs/rules.md", True), ("/docs/", "a/docs/x.md", False),
                 ("docs/*.md", "docs/rules.md", True), ("docs/*.md", "docs/a/rules.md", False),
                 ("doc/", "docs/rules.md", False), ("*.lock", "uv.lock", True), ("src/shop/", "src/shop/pay.py", True)]
        for pattern, path, hit in cases:
            self.assertEqual(never_read_match(path, pattern), hit, (pattern, path))

    def test_evidence_under_never_read_fails(self):
        config = self.kit.read("config.json")
        config["never_read"] = [".env", "docs/"]
        write(self.kit.folder / "config.json", config)
        lesson = self.kit.asked_lesson(depth=1)                          # s1 quotes docs/rules.md
        self.kit.put_asked(lesson)
        errors, _ = validate(self.kit)
        self.assertTrue(any("receipts.json.s1.evidence[0]" in e and "never_read" in e for e in errors), errors)
        lesson["sections"][0]["evidence"][0]["path"] = "src/../docs/rules.md"    # no way around it
        self.kit.put_asked(lesson)
        errors, _ = validate(self.kit)
        self.assertTrue(any("receipts.json.s1.evidence[0]" in e and "never_read" in e for e in errors), errors)


class StopWordQuestionTest(KitCase):
    """Point 8: a question of stop words reads the asked lesson; Unicode words stay whole."""

    def test_with_a_lesson(self):
        code, out = run_learn("find", self.root, "--question", "-", "--lesson", "paying", stdin="explain this")
        self.assertEqual(out["verdict"], "decide")
        self.assertEqual({h["lesson"] for h in out["hits"]}, {"paying"})
        self.assertTrue(out["hits"] and all(h["asked_lesson"] for h in out["hits"]))

    def test_with_parts(self):
        code, out = run_learn("find", self.root, "--question", "-", "--parts", "mail", stdin="why")
        self.assertEqual(out["verdict"], "decide")
        self.assertEqual({h["lesson"] for h in out["hits"]}, {"paying"})      # mail's own lesson

    def test_with_neither(self):
        code, out = run_learn("find", self.root, "--question", "-", stdin="explain this, why?")
        self.assertEqual(out["verdict"], "nothing_asked")

    def test_unicode_words(self):
        import learn
        self.assertEqual(learn.tokens("Wie läuft die Zahlung über café-Karten?"),
                         ["wie", "läuft", "die", "zahlung", "über", "café", "karten"])


class QuestionFromStandardInputTest(KitCase):
    """Point 9: the question never rides in the command line."""

    def test_find_reads_it_as_it_is(self):
        for question in ("--depth", "What does $(touch hacked) do in `pay`?", 'He said "twice"\nand left'):
            code, out = run_learn("find", self.root, "--question", "-", "--parts", "pay", stdin=question)
            self.assertEqual(code, 0, out)
            self.assertEqual(out["request"]["question"], " ".join(question.split()))
            self.assertEqual(out["request"]["depth"], 2)
        self.assertFalse((self.kit.root / "hacked").exists())

    def test_add_reads_it(self):
        code, out = run_learn("add", self.root, "--id", "card-tries", "--title", "Tries", "--parts", "pay",
                              "--question", "-", stdin="--quiz me on `RETRIES`?\n")
        self.assertEqual(code, 0, out)
        self.assertEqual((out["asked"]["question"], out["asked"]["quiz"]), ("--quiz me on `RETRIES`?", False))

    def test_command_line_with_a_heredoc_like_input(self):
        done = script_input(["find", self.root, "--question", "-", "--lesson", "paying"], "Why `twice`? $(id)\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout)["request"]["question"], "Why `twice`? $(id)")


def script_input(args, text):
    import os
    import subprocess
    import sys
    from course_kit import SCRIPTS
    return subprocess.run([sys.executable, str(SCRIPTS / "learn.py"), *args], input=text, capture_output=True,
                          text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


class OddShapesTest(KitCase):
    """Point 10: an error line for every odd shape, never a traceback."""

    def test_odd_shapes(self):
        changes = [
            ("asked parts null", lambda l: l["asked"].update(parts=None), "parts must be part ids"),
            ("asked parts nested", lambda l: l["asked"].update(parts=[["mail"]]), "parts must be part ids"),
            ("lesson parts null", lambda l: l.update(parts=None), "needs 1 to 8 part ids"),
            ("lesson parts nested", lambda l: l.update(parts=[["mail"], "pay"]), "needs 1 to 8 part ids"),
            ("after a list", lambda l: l["asked"].update(after=["paying"]), "'after' must name another lesson"),
            ("asked a list", lambda l: l.update(asked=["x"]), "must be an object"),
            ("sections null", lambda l: l.update(sections=None), "needs 3 to 10 sections"),
            ("a section a text", lambda l: l["sections"].__setitem__(1, "s2"), "s2"),
            ("quiz entries", lambda l: l.update(quiz=["q"]), "quiz"),
        ]
        for label, change, words in changes:
            lesson = self.kit.asked_lesson(depth=1)
            change(lesson)
            self.kit.put_asked(lesson, outline_asked=copy.deepcopy(lesson.get("asked")))
            try:
                errors, _ = validate(self.kit)
            except Exception as error:                                   # noqa: BLE001
                self.fail(f"{label}: {type(error).__name__}: {error}")
            self.assertTrue(any(words in e for e in errors), f"{label}: {errors}")

    def test_odd_check_files_and_outline(self):
        lesson = self.kit.asked_lesson(depth=1, quiz=True)
        self.kit.put_asked(lesson)
        for check in ({"sections": [{"section": ["s1"], "claims": []}]},
                      {"sections": [{"section": "s1", "claims": [{"claim": "0", "verdict": "supported"}]}]},
                      {"sections": "none", "quiz": [{"question": None, "verdict": "ok"}]}):
            write(self.kit.folder / "checks" / "receipts.json", check)
            try:
                errors, _ = validate(self.kit)
            except Exception as error:                                   # noqa: BLE001
                self.fail(f"{check}: {type(error).__name__}: {error}")
            self.assertTrue(errors, check)
        outline = self.kit.read("outline.json")
        outline["lessons"].append({"id": ["x"], "step": 1})
        write(self.kit.folder / "outline.json", outline)
        try:
            errors, _ = validate(self.kit)
        except Exception as error:                                       # noqa: BLE001
            self.fail(f"outline: {type(error).__name__}: {error}")
        self.assertTrue(any("outline.json" in e for e in errors), errors)
        code, out = run_learn("find", self.root, "--question", "-", "--parts", "pay", stdin="card")
        self.assertEqual(code, 0)


class SectionCommitTest(KitCase):
    """A section checked at another commit than its lesson carries that commit into data.js."""

    def test_section_commit(self):
        lesson = self.kit.asked_lesson(depth=2)
        self.kit.put_asked(lesson)
        later = self.kit.commit("README.md", "# Shop\n\nLater.\n")
        check = Kit.check_of(lesson, self.kit.first)
        check["sections"][3]["commit"] = later                          # s4, added and checked later
        write(self.kit.folder / "checks" / "receipts.json", check)
        done = script("assemble.py", self.root)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        receipts = next(x for x in assembled(self.kit)["lessons"] if x["id"] == "receipts")
        self.assertNotIn("commit", receipts)
        self.assertEqual([s.get("commit") for s in receipts["sections"]], [None, None, None, later])


if __name__ == "__main__":
    unittest.main()
