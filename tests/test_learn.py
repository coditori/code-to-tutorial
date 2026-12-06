"""learn.py find and add, and what assemble.py does with lessons on request (extend, raise, drop and
the other request rules: test_request_rules.py).

    python3 -m unittest discover -s tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import re
import shutil
import unittest

from course_kit import CART, OUTLINE, PAYING, Kit, run_learn, script, validate, write


class FindTest(unittest.TestCase):
    def setUp(self):
        self.kit = Kit()
        self.root = str(self.kit.root)

    def tearDown(self):
        self.kit.close()

    def test_course_folder_found_without_dir(self):
        code, out = run_learn("find", self.root, "--parts", "cart")
        self.assertEqual(code, 0)
        self.assertEqual(out["folder"], "tutorial")
        self.assertEqual(out["project"], "shop")
        self.assertEqual(out["site"], {"path": "tutorial/site/index.html", "built": False})

    def test_course_folder_found_in_docs_and_deeper(self):
        for folder in ("docs/tutorial", "guide/the/course"):
            kit = Kit(folder)
            try:
                code, out = run_learn("find", str(kit.root), "--parts", "cart")
                self.assertEqual((code, out["folder"]), (0, folder))
            finally:
                kit.close()

    def test_config_folder_is_followed(self):
        # A course too deep for the search, named by a config.json that is found.
        kit = Kit("a/b/c/d")
        try:
            stub = kit.root / "notes"
            write(stub / "config.json", {"folder": "a/b/c/d"})
            write(stub / "map.json", {"parts": []})
            code, out = run_learn("find", str(kit.root), "--parts", "cart")
            self.assertEqual((code, out["folder"]), (0, "a/b/c/d"))
        finally:
            kit.close()

    def test_no_course(self):
        shutil.rmtree(self.kit.folder)
        code, out = run_learn("find", self.root, "--parts", "cart")
        self.assertEqual(code, 1)
        self.assertEqual(out["verdict"], "no_course")
        self.assertIn("/tutorial-build", out["message"])
        code, out = run_learn("find", self.root, "--dir", "nowhere")
        self.assertEqual(out["verdict"], "no_course")

    def test_unknown_part(self):
        code, out = run_learn("find", self.root, "--parts", "cart,warehouse")
        self.assertEqual(code, 1)
        self.assertEqual(out["verdict"], "unknown_parts")
        self.assertEqual(out["unknown_parts"], ["warehouse"])
        self.assertEqual(out["valid_parts"], ["cart", "mail", "pay"])

    def test_part_named_by_its_name(self):
        code, out = run_learn("find", self.root, "--parts", "payments", "--depth", "3")
        self.assertEqual(out["request"]["parts"], ["pay"])
        self.assertEqual(out["request"]["depth"], 3)

    def test_covered_lists_lessons_that_name_the_part_first(self):
        code, out = run_learn("find", self.root, "--parts", "pay", "--depth", "normal")
        self.assertEqual(out["verdict"], "covered")
        lessons = out["parts"][0]["lessons"]
        self.assertEqual([lesson["id"] for lesson in lessons], ["paying", "cart-basics"])
        first = lessons[0]
        self.assertEqual(first["levels"], [1, 2, 3])
        self.assertEqual(first["minutes"], 1)
        self.assertEqual(first["questions"], 3)          # the level 3 question is not shown at normal depth
        self.assertEqual(first["questions_all"], 4)
        self.assertEqual(first["lacks"], [])
        self.assertEqual(first["not_supported"], 0)
        self.assertEqual(out["commit"]["changed_files"], 0)

    def test_marked_sections_follow_the_checks(self):
        check = self.kit.read("checks/cart-basics.json")
        check["sections"][4]["claims"][0].update(verdict="partly", note="Only once more.")
        write(self.kit.folder / "checks" / "cart-basics.json", check)
        code, out = run_learn("find", self.root, "--parts", "cart")
        info = out["parts"][0]["lessons"][0]
        self.assertEqual(info["not_supported"], 1)
        self.assertEqual(info["marked"][0]["section"], "s5")
        self.assertEqual(info["marked"][0]["check"], "partly")

    def test_write_when_a_part_has_no_lesson(self):
        (self.kit.folder / "lessons" / "paying.json").unlink()
        code, out = run_learn("find", self.root, "--parts", "mail")
        self.assertEqual(out["verdict"], "write")
        self.assertEqual(out["parts_without_a_lesson"], ["mail"])

    def test_extend_a_lesson_on_request_asked_deeper(self):
        (self.kit.folder / "lessons" / "paying.json").unlink()
        self.kit.put_asked(self.kit.asked_lesson(depth=1))
        code, out = run_learn("find", self.root, "--parts", "mail", "--depth", "1")
        self.assertEqual(out["verdict"], "covered")
        code, out = run_learn("find", self.root, "--parts", "mail", "--depth", "normal")
        self.assertEqual(out["verdict"], "extend")
        self.assertEqual(out["target"], [{"part": "mail", "lesson": "receipts", "lacks": ["level 2"]}])
        self.assertEqual(out["parts"][0]["lessons"][0]["asked"]["depth"], 1)

    def test_extend_for_a_quiz(self):
        (self.kit.folder / "lessons" / "paying.json").unlink()
        self.kit.put_asked(self.kit.asked_lesson(depth=2, quiz=False))
        code, out = run_learn("find", self.root, "--parts", "mail", "--depth", "normal")
        self.assertEqual(out["verdict"], "covered")
        code, out = run_learn("find", self.root, "--parts", "mail", "--depth", "normal", "--quiz")
        self.assertEqual(out["verdict"], "extend")
        self.assertEqual(out["target"][0]["lacks"], ["quiz"])

    def test_a_complete_built_lesson_wins_over_one_that_lacks(self):
        self.kit.put_asked(self.kit.asked_lesson(depth=1))           # mail: receipts (lacks level 2) and paying
        code, out = run_learn("find", self.root, "--parts", "mail", "--depth", "normal")
        self.assertEqual(out["verdict"], "covered")

    def test_decide_puts_the_best_section_first(self):
        code, out = run_learn("find", self.root, "Why", "are", "receipts", "only", "sent", "for", "paid", "orders?")
        self.assertEqual(out["verdict"], "decide")
        self.assertEqual(out["request"]["question"], "Why are receipts only sent for paid orders?")
        best = out["hits"][0]
        self.assertEqual((best["lesson"], best["section"]), ("paying", "s2"))
        self.assertEqual(best["address"], "site/index.html#/p/shop/lesson/paying/s2")
        scores = [hit["score"] for hit in out["hits"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertLessEqual(len(out["hits"]), 8)

    def test_question_with_parts_and_flags_between_words(self):
        code, out = run_learn("find", self.root, "when", "--depth", "deep", "is", "a", "receipt", "sent", "--quiz")
        self.assertEqual(out["request"]["question"], "when is a receipt sent")
        self.assertEqual((out["request"]["depth"], out["request"]["quiz"]), (3, True))

    def test_asked_parts_rank_first_at_a_similar_score(self):
        question = "When is the card tried again?"
        code, out = run_learn("find", self.root, question)
        self.assertEqual([(h["lesson"], h["section"]) for h in out["hits"][:2]], [("cart-basics", "s5"), ("paying", "s1")])
        self.assertFalse(any(h["asked_part"] for h in out["hits"]))
        code, out = run_learn("find", self.root, question, "--parts", "mail")      # only "paying" names mail
        first, second = out["hits"][:2]
        self.assertEqual((first["lesson"], first["section"], first["asked_part"]), ("paying", "s1", True))
        self.assertEqual((second["lesson"], second["asked_part"]), ("cart-basics", False))
        self.assertGreater(first["rank"], first["score"])
        self.assertLess(first["score"], second["score"])                          # it won on rank, not on words

    def test_asked_parts_best_sections_are_kept_when_their_score_is_low(self):
        question = "When is a receipt sent for a paid order, and is everything in it?"
        code, out = run_learn("find", self.root, question)
        self.assertNotIn(("cart-basics", "s4"), [(h["lesson"], h["section"]) for h in out["hits"]])
        code, out = run_learn("find", self.root, question, "--parts", "cart")
        kept = [h for h in out["hits"] if h["lesson"] == "cart-basics"]
        self.assertEqual([(h["section"], h["score"], h["asked_part"]) for h in kept], [("s4", 1, True)])
        self.assertEqual(out["verdict"], "decide")
        # Only a part's own lesson keeps a low section: "cart-basics" names "pay" second, "paying" first.
        code, out = run_learn("find", self.root, question, "--parts", "pay")
        self.assertNotIn("cart-basics", [h["lesson"] for h in out["hits"]])
        self.assertTrue(all(h["asked_part"] for h in out["hits"]))

    def test_unknown_lesson(self):
        code, out = run_learn("find", self.root, "a question", "--lesson", "nope")
        self.assertEqual(code, 1)
        self.assertEqual(out["verdict"], "unknown_lesson")
        self.assertEqual(out["valid_lessons"], ["cart-basics", "paying"])

    def test_a_question_about_one_lesson(self):
        code, out = run_learn("find", self.root, "When is the card tried again?", "--lesson", "paying")
        self.assertEqual(out["request"]["parts"], ["pay", "mail"])                # the lesson's parts
        self.assertEqual(out["request"]["lesson"], "paying")
        self.assertEqual([lesson["id"] for lesson in out["parts"][0]["lessons"]], ["paying", "cart-basics"])
        # Its own sections come first, even when another lesson's rank is higher.
        code, out = run_learn("find", self.root, "When is the card tried again?", "--lesson", "paying", "--parts", "cart")
        self.assertEqual(out["request"]["parts"], ["cart"])
        lessons = [h["lesson"] for h in out["hits"]]
        self.assertEqual(lessons, sorted(lessons, key=lambda lid: lid != "paying"))   # all of "paying" first
        self.assertTrue(all(h["asked_lesson"] == (h["lesson"] == "paying") for h in out["hits"]))
        other = next(h for h in out["hits"] if h["lesson"] != "paying")
        self.assertGreater(other["rank"], out["hits"][0]["rank"])

    def test_write_for_a_question_with_no_match(self):
        code, out = run_learn("find", self.root, "How does the warehouse ship parcels?")
        self.assertEqual(out["verdict"], "write")
        self.assertEqual(out["hits"], [])

    def test_nothing_asked(self):
        code, out = run_learn("find", self.root)
        self.assertEqual(out["verdict"], "nothing_asked")

    def test_changed_files_counted_after_a_new_commit(self):
        self.kit.commit("src/shop/pay.py", "RETRIES = 3\n")
        code, out = run_learn("find", self.root, "--parts", "pay")
        self.assertEqual(out["commit"]["course"], self.kit.first)
        self.assertNotEqual(out["commit"]["head"], self.kit.first)
        self.assertEqual(out["commit"]["changed_files"], 1)
        code, out = run_learn("find", self.root, "--parts", "mail")
        self.assertEqual(out["commit"]["changed_files"], 0)
        code, out = run_learn("find", self.root, "receipt")
        self.assertEqual((out["commit"]["changed_files"], out["commit"]["changed_under"]), (1, "the whole repository"))

    def test_addresses(self):
        import learn
        self.assertEqual(learn.address("shop", "paying"), "site/index.html#/p/shop/lesson/paying")
        self.assertEqual(learn.address("my shop", "a/b", "s1"), "site/index.html#/p/my%20shop/lesson/a%2Fb/s1")
        code, out = run_learn("find", self.root, "--parts", "cart")
        self.assertEqual(out["parts"][0]["lessons"][0]["address"], "site/index.html#/p/shop/lesson/cart-basics")

    def test_command_line(self):
        done = script("learn.py", "find", self.root, "--parts", "cart", "--depth", "quick")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout)["verdict"], "covered")
        done = script("learn.py", "find", self.root, "--depth", "very")
        self.assertEqual(done.returncode, 2)


class AddTest(unittest.TestCase):
    def setUp(self):
        self.kit = Kit()
        self.root = str(self.kit.root)
        self.before = {name: (self.kit.folder / "lessons" / name).read_bytes() for name in ("cart-basics.json", "paying.json")}

    def tearDown(self):
        self.kit.close()

    def test_add_makes_the_step_once_and_reuses_it(self):
        code, out = run_learn("add", self.root, "--id", "receipt-rules", "--title", "When receipts go out",
                              "--parts", "mail,pay", "--depth", "deep", "--question", "When is a receipt sent?", "--quiz")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["step"], {"id": 2, "name": "Asked for", "asked": True})
        self.assertTrue(out["step_created"])
        self.assertEqual(out["asked"]["depth"], 3)
        self.assertEqual(out["asked"]["parts"], ["mail", "pay"])
        self.assertTrue(out["asked"]["quiz"])
        self.assertRegex(out["asked"]["on"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(out["parts"][0], {"id": "mail", "name": "Receipts", "paths": ["src/shop/mail.py"]})
        self.assertEqual({lesson["id"] for lesson in out["lessons_on_these_parts"]}, {"paying", "cart-basics"})
        self.assertEqual(out["never_write"], ["SECRET-[0-9]+"])
        code, out = run_learn("add", self.root, "--id", "cart-limit", "--title", "The cart's limit", "--parts", "cart")
        self.assertEqual(code, 0, out)
        self.assertFalse(out["step_created"])
        self.assertEqual(out["asked"]["question"], "")
        self.assertEqual(out["asked"]["depth"], 2)
        outline = self.kit.read("outline.json")                       # still valid JSON
        self.assertEqual([s for s in outline["steps"] if s.get("asked")], [{"id": 2, "name": "Asked for", "asked": True}])
        self.assertEqual(outline["lessons"][:2], OUTLINE["lessons"])  # the built lessons' entries untouched
        self.assertEqual([e["step"] for e in outline["lessons"][2:]], [2, 2])
        self.assertEqual(list(outline["lessons"][2]), ["id", "step", "title", "parts", "asked", "start_reading"])
        for name, data in self.before.items():
            self.assertEqual((self.kit.folder / "lessons" / name).read_bytes(), data)
        text = (self.kit.folder / "outline.json").read_text(encoding="utf-8")
        self.assertTrue(text.startswith('{\n  "steps": [\n    {\n'))    # the file's indent kept
        self.assertTrue(text.endswith("}\n"))
        errors, warnings = validate(self.kit)
        self.assertEqual(errors, [])

    def test_add_after_a_lesson(self):
        code, out = run_learn("add", self.root, "--id", "card-tries", "--title", "How often a card is tried",
                              "--parts", "pay", "--question", "Why twice?", "--after", "paying")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["asked"]["after"], "paying")
        self.assertEqual(out["lessons_on_these_parts"][0]["id"], "paying")
        entry = [e for e in self.kit.read("outline.json")["lessons"] if e["id"] == "card-tries"][0]
        self.assertEqual(entry["asked"]["after"], "paying")
        self.assertEqual(validate(self.kit)[0], [])
        code, out = run_learn("add", self.root, "--id", "other", "--title", "Other", "--parts", "pay", "--after", "nope")
        self.assertEqual(code, 1)
        self.assertIn("valid_lessons", out)
        code, out = run_learn("add", self.root, "--id", "plain", "--title", "Plain", "--parts", "pay")
        self.assertNotIn("after", out["asked"])

    def test_add_keeps_a_tab_indent(self):
        (self.kit.folder / "outline.json").write_text(json.dumps(OUTLINE, indent="\t"), encoding="utf-8")
        code, out = run_learn("add", self.root, "--id", "cart-limit", "--title", "The cart's limit", "--parts", "cart")
        text = (self.kit.folder / "outline.json").read_text(encoding="utf-8")
        self.assertTrue(text.startswith('{\n\t"steps"'))
        self.assertFalse(text.endswith("\n"))

    def test_add_refuses_a_taken_id(self):
        for taken in ("paying", "cart-basics"):
            code, out = run_learn("add", self.root, "--id", taken, "--title", "Again", "--parts", "pay")
            self.assertEqual(code, 1)
            self.assertIn("taken", out["error"])
        run_learn("add", self.root, "--id", "once", "--title", "Once", "--parts", "pay")
        code, out = run_learn("add", self.root, "--id", "once", "--title", "Twice", "--parts", "cart")
        self.assertEqual(code, 1)                                     # unfinished, for another request

    def test_add_refuses_a_bad_id_a_part_off_the_map_and_a_long_title(self):
        before = (self.kit.folder / "outline.json").read_bytes()
        for args in (("--id", "Bad_Id", "--title", "T", "--parts", "pay"),
                     ("--id", "two--dashes", "--title", "T", "--parts", "pay"),
                     ("--id", "fine", "--title", "T", "--parts", "pay,warehouse"),
                     ("--id", "fine", "--title", "T" * 61, "--parts", "pay")):
            code, out = run_learn("add", self.root, *args)
            self.assertEqual(code, 1, args)
            self.assertIn("error", out)
        self.assertEqual((self.kit.folder / "outline.json").read_bytes(), before)


class AssembleTest(unittest.TestCase):
    def test_lesson_checked_at_another_commit_and_the_report(self):
        kit = Kit()
        try:
            later = kit.commit("README.md", "# Shop\n\nChanged.\n")
            lesson = kit.asked_lesson(depth=2, quiz=True)
            kit.put_asked(lesson)
            write(kit.folder / "checks" / "receipts.json", Kit.check_of(lesson, later))
            done = script("assemble.py", str(kit.root))
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            text = (kit.folder / "site" / "data.js").read_text(encoding="utf-8")
            course = json.loads(text[len("window.COURSE = "):].rstrip().rstrip(";"))["projects"][0]
            self.assertEqual(course["checked"]["commit"], kit.first)
            lessons = {lesson["id"]: lesson for lesson in course["lessons"]}
            self.assertEqual(lessons["receipts"]["commit"], later)
            self.assertEqual(lessons["receipts"]["asked"]["depth"], 2)
            self.assertNotIn("commit", lessons["paying"])
            self.assertEqual(course["report"]["lessons_asked"], 1)
            self.assertIn(2, [step["id"] for step in course["steps"]])
            report = (kit.folder / "REPORT.md").read_text(encoding="utf-8")
            self.assertRegex(report, r"- Lessons on request, asked for by a reader: 1.*receipts")
            self.assertIn(f"from commit {kit.first}", report)
        finally:
            kit.close()

    def test_head_when_no_check_names_a_commit(self):
        kit = Kit(checks=False)
        try:
            done = script("assemble.py", str(kit.root))
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            text = (kit.folder / "site" / "data.js").read_text(encoding="utf-8")
            course = json.loads(text[len("window.COURSE = "):].rstrip().rstrip(";"))["projects"][0]
            self.assertEqual(course["checked"]["commit"], kit.first)
            self.assertTrue(re.search(r"- Lessons on request, asked for by a reader: 0\.", (kit.folder / "REPORT.md").read_text()))
        finally:
            kit.close()


if __name__ == "__main__":
    unittest.main()
