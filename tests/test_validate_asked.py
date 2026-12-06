"""validate.py on lessons on request: the good ones pass, each broken rule fails, built lessons keep their rules.

    python3 -m unittest discover -s tests -p 'test_*.py'
"""

from __future__ import annotations

import copy
import unittest

from course_kit import Kit, script, validate, write


class AskedLessonTest(unittest.TestCase):
    def setUp(self):
        self.kit = Kit()

    def tearDown(self):
        self.kit.close()

    def errors_of(self, lesson: dict, outline_asked="same") -> list[str]:
        self.kit.put_asked(lesson, outline_asked)
        errors, _ = validate(self.kit)
        return errors

    def assertFails(self, lesson: dict, words: str, outline_asked="same"):
        errors = self.errors_of(lesson, outline_asked)
        self.assertTrue(any(words in e for e in errors), f"no error with {words!r} in {errors}")

    def test_built_course_is_clean(self):
        self.assertEqual(validate(self.kit), ([], []))

    def test_good_lessons_on_request_pass(self):
        for depth, quiz, levels in ((1, False, None), (1, True, None), (2, True, None), (3, False, None),
                                    (1, False, [1, 2]), (2, False, [1, 2, 3])):
            lesson = self.kit.asked_lesson(depth=depth, quiz=quiz, levels=levels)
            self.assertEqual(self.errors_of(lesson), [], (depth, quiz, levels))
        write(self.kit.folder / "checks" / "receipts.json", Kit.check_of(lesson, self.kit.first))
        self.assertEqual(script("validate.py", str(self.kit.root), "--only", "receipts").stdout.strip().splitlines()[-1],
                         "0 errors, 0 warnings")
        lesson = self.kit.asked_lesson(depth=1)
        lesson["asked"]["after"] = "paying"                    # asked while reading the lesson "paying"
        write(self.kit.folder / "checks" / "receipts.json", Kit.check_of(lesson, self.kit.first))
        self.assertEqual(self.errors_of(lesson), [])

    def test_missing_level_below_the_depth(self):
        self.assertFails(self.kit.asked_lesson(depth=2, levels=[1]), "asked at depth 2 and has no section of level 2")
        self.assertFails(self.kit.asked_lesson(depth=3, levels=[1, 2]), "has no section of level 3")

    def test_quiz_asked_and_absent(self):
        lesson = self.kit.asked_lesson(depth=1, quiz=True)
        lesson["quiz"] = []
        self.assertFails(lesson, "was asked for and is missing")
        del lesson["quiz"]
        self.assertFails(lesson, "was asked for and is missing")

    def test_quiz_question_of_a_level_without_sections(self):
        lesson = self.kit.asked_lesson(depth=1, quiz=True)
        lesson["quiz"].append({"type": "part", "level": 2, "from": "s3", "question": "Which part sends a receipt?",
                               "answer": "mail", "why": "Receipts sends it."})
        self.assertFails(lesson, "is of level 2, and the lesson has no section of that level")

    def test_quiz_size_level_one_and_test_question(self):
        lesson = self.kit.asked_lesson(depth=1, quiz=True)
        lesson["quiz"] = lesson["quiz"][:2]
        self.assertFails(lesson, "needs 3 to 6 questions")
        lesson = self.kit.asked_lesson(depth=2, quiz=True)
        for q in lesson["quiz"]:
            q["level"] = 2
        self.assertFails(lesson, "needs at least 1 question of level 1")
        lesson = self.kit.asked_lesson(depth=1, quiz=True)
        lesson["quiz"][1]["test"] = True
        self.assertFails(lesson, 'exactly one question has "test": true')

    def test_a_quiz_not_asked_may_still_be_written_but_must_be_whole(self):
        lesson = self.kit.asked_lesson(depth=1, quiz=True)
        lesson["asked"]["quiz"] = False
        self.assertEqual(self.errors_of(lesson), [])
        lesson["quiz"] = lesson["quiz"][:1]
        self.assertFails(lesson, "needs 3 to 6 questions")

    def test_step_must_be_the_asked_step(self):
        lesson = self.kit.asked_lesson(depth=1)
        lesson["step"] = 1
        self.assertFails(lesson, "its step must be 2")

    def test_no_asked_step_in_the_outline(self):
        lesson = self.kit.asked_lesson(depth=1)
        outline = self.kit.read("outline.json")
        outline["steps"] = [s for s in outline["steps"] if not s.get("asked")]
        write(self.kit.folder / "outline.json", outline)
        self.assertFails(lesson, 'outline.json has no step with "asked": true')

    def test_asked_on_the_lesson_and_not_in_the_outline(self):
        lesson = self.kit.asked_lesson(depth=1)
        self.assertFails(lesson, "its outline.json entry has none", outline_asked=None)
        other = copy.deepcopy(lesson["asked"])
        other["depth"] = 2
        self.assertFails(lesson, "differs from the one in its outline.json entry", outline_asked=other)

    def test_asked_in_the_outline_and_not_on_the_lesson(self):
        lesson = self.kit.asked_lesson(depth=1)
        asked = lesson.pop("asked")
        self.assertFails(lesson, "outline.json names it a lesson on request", outline_asked=asked)

    def test_asked_parts_come_first(self):
        lesson = self.kit.asked_lesson(depth=1)
        lesson["parts"] = ["pay", "mail"]
        self.assertFails(lesson, "must start with the asked parts")

    def test_the_asked_object(self):
        for change, words in (({"depth": 4}, "depth must be 1, 2 or 3"), ({"quiz": "yes"}, "quiz must be true or false"),
                              ({"on": "today"}, "'on' must be a date"), ({"parts": ["warehouse"]}, "parts must be part ids"),
                              ({"question": "", "parts": []}, "needs a question or parts"),
                              ({"question": "Is SECRET-42 kept?"}, "never_write forbids"), ({"extra": 1}, "needs the fields"), ({"after": "nowhere"}, "'after' must name another lesson"),
                              ({"after": "receipts"}, "'after' must name another lesson")):
            lesson = self.kit.asked_lesson(depth=1)
            lesson["asked"].update(change)
            self.assertFails(lesson, words)

    def test_sections_count_and_level_one(self):
        lesson = self.kit.asked_lesson(depth=1)
        lesson["sections"] = lesson["sections"][:2]
        lesson["sections"][1]["kind"] = "example"
        self.assertFails(lesson, "a lesson on request needs 3 to 10 sections")
        lesson = self.kit.asked_lesson(depth=2, levels=[1, 2])
        lesson["sections"][1]["level"] = lesson["sections"][2]["level"] = 2     # levels 1, 2, 2, 2: in order
        self.assertFails(lesson, "needs at least 2 sections of level 1")
        lesson = self.kit.asked_lesson(depth=1)
        for s in lesson["sections"]:
            s["kind"] = "text"
        self.assertFails(lesson, "needs at least one section of kind 'example'")

    def test_minutes_have_the_levels_the_lesson_has(self):
        lesson = self.kit.asked_lesson(depth=2)
        del lesson["minutes"]["2"]
        self.assertFails(lesson, 'needs a whole number for "2"')
        lesson = self.kit.asked_lesson(depth=1)
        lesson["minutes"]["3"] = 1
        self.assertFails(lesson, 'has "3", and the lesson has no section of that level')

    def test_other_rules_are_unchanged(self):
        lesson = self.kit.asked_lesson(depth=1)
        lesson["sections"][0]["evidence"][0]["quote"] = "A sentence that is in no file of the repo."
        self.assertFails(lesson, "the quote does not stand in")
        lesson = self.kit.asked_lesson(depth=1)
        lesson["sections"][0]["text"] = "The rule is in `send_receipt`."
        self.assertFails(lesson, "names code")
        lesson = self.kit.asked_lesson(depth=1)
        lesson["sections"][0]["text"] = "A [[receipt]] goes out."
        self.assertFails(lesson, "uses the term [[receipt]]")

    def test_two_asked_steps(self):
        outline = self.kit.read("outline.json")
        outline["steps"] += [{"id": 7, "name": "Asked", "asked": True}, {"id": 8, "name": "Asked too", "asked": True}]
        write(self.kit.folder / "outline.json", outline)
        errors, _ = validate(self.kit)
        self.assertTrue(any("at most 1" in e for e in errors), errors)


class BuiltLessonTest(unittest.TestCase):
    """A built lesson's rules did not move."""

    def setUp(self):
        self.kit = Kit()

    def tearDown(self):
        self.kit.close()

    def broken(self, change) -> list[str]:
        lesson = self.kit.read("lessons/paying.json")
        change(lesson)
        write(self.kit.folder / "lessons" / "paying.json", lesson)
        errors, _ = validate(self.kit, ["paying"])
        return errors

    def test_built_rules_still_fail(self):
        cases = [
            (lambda l: l.update(sections=l["sections"][:3] + l["sections"][4:5]), "needs 6 to 10 sections"),
            (lambda l: l["sections"][2].update(level=2), "needs at least 3 of level 1"),
            (lambda l: l.update(quiz=l["quiz"][:3]), "needs 4 to 6 questions"),
            (lambda l: l["minutes"].pop("3"), 'needs a whole number for "3"'),
            (lambda l: l.update(quiz=[]), "needs 4 to 6 questions"),
        ]
        for change, words in cases:
            self.kit.close()
            self.kit = Kit()
            errors = self.broken(change)
            self.assertTrue(any(words in e for e in errors), f"{words!r} not in {errors}")

    def test_a_built_lesson_on_a_shorter_ladder_fails(self):
        # What a lesson on request may do, a built lesson may not: 3 sections of levels 1 and 2 only.
        errors = self.broken(lambda l: l.update(sections=l["sections"][:4], minutes={"1": 1, "2": 1}))
        self.assertTrue(any("needs 6 to 10 sections" in e for e in errors), errors)
        self.assertTrue(any("1 of level 3" in e for e in errors), errors)


class CheckFileTest(unittest.TestCase):
    def setUp(self):
        self.kit = Kit()

    def tearDown(self):
        self.kit.close()

    def test_extended_lesson_waits_for_its_new_verdicts(self):
        lesson = self.kit.asked_lesson(depth=2, quiz=True)
        self.kit.put_asked(lesson)
        # The check covers what the lesson had at depth 1 without a quiz: s1 to s3, no questions.
        write(self.kit.folder / "checks" / "receipts.json", Kit.check_of(lesson, self.kit.first, ["s1", "s2", "s3"], []))
        errors, warnings = validate(self.kit)
        self.assertEqual(errors, [])
        self.assertTrue(any("sections ['s4'] are not checked" in w for w in warnings), warnings)
        self.assertTrue(any("questions [0, 1, 2, 3] are not checked" in w for w in warnings), warnings)
        check = Kit.check_of(lesson, self.kit.first, None, [0, 0])
        write(self.kit.folder / "checks" / "receipts.json", check)
        errors, _ = validate(self.kit)
        self.assertTrue(any("names one question of the lesson" in e for e in errors), errors)

    def test_built_lesson_still_needs_every_verdict(self):
        write(self.kit.folder / "checks" / "paying.json", Kit.check_of(self.kit.read("lessons/paying.json"),
                                                                    self.kit.first, ["s1", "s2"], [0, 1]))
        errors, _ = validate(self.kit)
        self.assertTrue(any("has no verdicts for" in e for e in errors), errors)
        self.assertTrue(any("needs one verdict for each question" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
