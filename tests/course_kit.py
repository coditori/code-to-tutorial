"""A small repository with a small course, made in a temporary folder for the unit tests.

Three source files, a map of three parts (cart, pay, mail), two built lessons whose
evidence quotes stand word for word in those files, and a check file for each.
Lessons on request are made by asked_lesson() and put in place by put_asked().
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

SOURCES = {
    "src/shop/cart.py": '''"""The cart keeps the items a shopper picked until they pay."""

MAX_ITEMS = 50


def add_item(cart: list, item: str) -> list:
    """Add one item; a cart holds at most MAX_ITEMS items."""
    if len(cart) >= MAX_ITEMS:
        raise ValueError("the cart is full")
    return cart + [item]
''',
    "src/shop/pay.py": '''"""Paying for a cart: one card payment, tried at most twice."""

RETRIES = 2


def pay(cart: list, card: str) -> str:
    """Charge the card for the cart. A refused card is tried again once."""
    for attempt in range(RETRIES):
        if charge(card, total(cart)):
            return "paid"
    return "refused"
''',
    "src/shop/mail.py": '''"""Mail sends the receipt after a payment went through."""


def send_receipt(address: str, order: str) -> None:
    """Send one receipt per paid order, never for a refused one."""
''',
    "docs/rules.md": """# Rules

A cart never holds more than fifty items.
A refused payment is tried once more, then the shopper is told.
Receipts go out only for paid orders.
""",
    "README.md": "# Shop\n\nA small shop used by the tests.\n",
}

CONFIG = {"format": 1, "id": "shop", "name": "Shop", "line": "A small shop.", "language": "en",
          "folder": "tutorial", "never_read": [".env"], "never_write": ["SECRET-[0-9]+"]}

MAP = {"groups": [{"id": "shop", "name": "The shop"}], "parts": [
    {"id": "cart", "name": "Cart", "group": "shop", "line": "Keeps what a shopper picked.",
     "paths": ["src/shop/cart.py"], "needs": []},
    {"id": "pay", "name": "Payments", "group": "shop", "line": "Charges the card for a cart.",
     "paths": ["src/shop/pay.py"], "needs": ["cart"]},
    {"id": "mail", "name": "Receipts", "group": "shop", "line": "Sends a receipt after a payment.",
     "paths": ["src/shop/mail.py"], "needs": ["pay"]},
]}

TERMS = {"cart": "The list of items a shopper picked and has not paid for yet."}


def section(sid, level, kind, heading, text, claims, evidence):
    return {"id": sid, "level": level, "kind": kind, "heading": heading, "text": text, "claims": claims,
            "evidence": [{"path": p, "quote": q} for p, q in evidence]}


def one(level, source, question, options, why, test=False):
    q = {"type": "one", "level": level, "from": source, "question": question, "options": options, "answer": 0, "why": why}
    if test:
        q["test"] = True
    return q


CART = {
    "id": "cart-basics", "step": 1, "title": "The cart and its limit", "minutes": {"1": 1, "2": 1, "3": 1},
    "parts": ["cart", "pay"],
    "promise": "You can say how many items a cart holds and what happens when it is full.",
    "picture": {"kind": "map", "caption": "The cart and the payment.", "parts": ["cart", "pay"]},
    "sections": [
        section("s1", 1, "text", "A cart holds at most fifty items",
                "A shopper can put up to fifty items in a [[cart]]. One more is refused.",
                ["A cart holds at most fifty items."], [("docs/rules.md", "A cart never holds more than fifty items.")]),
        section("s2", 1, "rule", "A full cart turns the next item away",
                "Adding an item to a full cart fails with a message.",
                ["Adding an item to a full cart fails."], [("src/shop/cart.py", 'raise ValueError("the cart is full")')]),
        section("s3", 1, "example", "One shopper with fifty items",
                "A shopper with fifty items tries to add one more. The shop says the cart is full.",
                ["The shop tells a shopper with fifty items that the cart is full."],
                [("src/shop/cart.py", '    if len(cart) >= MAX_ITEMS:\n        raise ValueError("the cart is full")')]),
        section("s4", 2, "text", "Paying starts from the cart",
                "A payment charges the card for everything in the cart.",
                ["A payment charges the card for the whole cart."], [("src/shop/pay.py", "if charge(card, total(cart)):")]),
        section("s5", 2, "rule", "A refused card is tried once more",
                "When the card is refused, the shop tries it a second time.",
                ["A refused card is tried a second time."],
                [("docs/rules.md", "A refused payment is tried once more, then the shopper is told.")]),
        section("s6", 3, "text", "Where the limit lives",
                "The limit is `MAX_ITEMS` in `src/shop/cart.py`.",
                ["The cart's limit is the setting MAX_ITEMS."], [("src/shop/cart.py", "MAX_ITEMS = 50")]),
    ],
    "terms": {},
    "quiz": [
        one(1, "s1", "How many items can one cart hold?", ["Fifty", "Ten", "A hundred", "As many as the shopper likes"],
            "The rules say a cart never holds more than fifty items.", test=True),
        one(1, "s2", "What happens when a shopper adds an item to a full cart?",
            ["The item is turned away", "The oldest item is dropped", "A second cart opens", "The cart grows by ten"],
            "A full cart refuses the next item."),
        {"type": "part", "level": 2, "from": "s4", "question": "Which part charges the card for a cart?",
         "answer": "pay", "why": "Payments charge the card for the whole cart."},
        {"type": "order", "level": 2, "from": "s5", "question": "Put a refused payment in order.",
         "items": ["The shopper pays", "The card is refused", "The card is tried again", "The shopper is told"],
         "why": "A refused card is tried once more, then the shopper is told."},
    ],
    "open_questions": [],
}

PAYING = {
    "id": "paying", "step": 1, "title": "Paying and receipts", "minutes": {"1": 1, "2": 1, "3": 1},
    "parts": ["pay", "mail"],
    "promise": "You know how often a card is tried and when a receipt goes out.",
    "picture": {"kind": "flow", "caption": "From cart to receipt.", "steps": [
        {"part": "cart", "text": "The shopper fills the cart"},
        {"part": "pay", "text": "The card is charged, at most twice"},
        {"part": "mail", "text": "A receipt goes out for a paid order"}]},
    "sections": [
        section("s1", 1, "text", "A card is tried at most twice",
                "The shop charges the card. A refused card gets one more try.",
                ["A payment tries the card at most twice."],
                [("src/shop/pay.py", "Paying for a cart: one card payment, tried at most twice.")]),
        section("s2", 1, "rule", "Receipts only for paid orders",
                "A receipt is sent only when the order was paid.",
                ["A receipt is sent only for a paid order."], [("docs/rules.md", "Receipts go out only for paid orders.")]),
        section("s3", 1, "example", "A refused card, followed through",
                "A shopper's card is refused twice. The payment ends as refused and no receipt is sent.",
                ["After two refusals the payment ends as refused.", "No receipt is sent for a refused payment."],
                [("src/shop/pay.py", 'return "refused"'),
                 ("src/shop/mail.py", "Send one receipt per paid order, never for a refused one.")]),
        section("s4", 2, "text", "Mail waits for the payment",
                "Receipts go out after the payment went through, never before.",
                ["Receipts are sent after a payment went through."],
                [("src/shop/mail.py", "Mail sends the receipt after a payment went through.")]),
        section("s5", 3, "text", "The retry count is a setting",
                "The number of tries is `RETRIES` in `src/shop/pay.py`.",
                ["The number of tries is the setting RETRIES."], [("src/shop/pay.py", "for attempt in range(RETRIES):")]),
        section("s6", 3, "rule", "Change the receipt rule in one place",
                "The receipt rule is in `send_receipt`.",
                ["The rule for receipts sits in the function send_receipt."],
                [("src/shop/mail.py", "def send_receipt(address: str, order: str) -> None:")]),
    ],
    "terms": {},
    "quiz": [
        one(1, "s1", "How often is a card tried before a payment ends as refused?",
            ["Twice", "Once", "Three times", "Until the shopper stops"], "A refused card gets one more try.", test=True),
        one(1, "s2", "When does a shopper get a receipt?",
            ["Only after a paid order", "After every try", "Only when they ask", "Once a week"],
            "Receipts go out only for paid orders."),
        {"type": "part", "level": 2, "from": "s4", "question": "Which part sends the receipt?",
         "answer": "mail", "why": "Receipts sends it after the payment went through."},
        one(3, "s5", "Where is the number of tries set?",
            ["In the setting `RETRIES`", "In the cart's limit", "In the receipt rule", "In the rules document"],
            "The count is `RETRIES` in the payment file."),
    ],
    "open_questions": [],
}

OUTLINE = {"steps": [{"id": 0, "name": "Start"}, {"id": 1, "name": "The parts"}], "lessons": [
    {"id": "cart-basics", "step": 1, "title": "The cart and its limit", "parts": ["cart", "pay"], "writer": "A",
     "start_reading": ["src/shop/cart.py"]},
    {"id": "paying", "step": 1, "title": "Paying and receipts", "parts": ["pay", "mail"], "writer": "A",
     "start_reading": ["src/shop/pay.py", "src/shop/mail.py"]},
]}

MAIL_SECTIONS = {
    1: [section("s1", 1, "text", "A receipt follows a paid order",
                "A receipt goes out when an order was paid, and only then.",
                ["A receipt is sent only for a paid order."], [("docs/rules.md", "Receipts go out only for paid orders.")]),
        section("s2", 1, "example", "One order paid, one receipt",
                "A shopper pays for one order. One receipt goes out for it.",
                ["Each paid order gets one receipt."],
                [("src/shop/mail.py", "Send one receipt per paid order, never for a refused one.")]),
        section("s3", 1, "rule", "No receipt for a refused card",
                "When the card is refused, no receipt is sent.",
                ["A refused payment gets no receipt."],
                [("src/shop/mail.py", "Send one receipt per paid order, never for a refused one.")])],
    2: [section("s4", 2, "text", "Mail waits for the payment",
                "Receipts are sent once the payment went through.",
                ["Receipts are sent after a payment went through."],
                [("src/shop/mail.py", "Mail sends the receipt after a payment went through.")])],
    3: [section("s5", 3, "text", "One function holds the rule",
                "The rule is in `send_receipt` in `src/shop/mail.py`.",
                ["The receipt rule sits in the function send_receipt."],
                [("src/shop/mail.py", "def send_receipt(address: str, order: str) -> None:")])],
}


def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(root), "-c", "user.name=tests", "-c", "user.email=tests@example.invalid",
                           "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, check=True)
    return done.stdout.strip()


def write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


class Kit:
    """One temporary repository with a course in `folder`."""

    def __init__(self, folder: str = "tutorial", checks: bool = True):
        self._tmp = tempfile.TemporaryDirectory(prefix="c2t-test-")
        self.root = Path(self._tmp.name).resolve()
        self.folder = self.root / folder
        self.rel = folder
        git(self.root, "init", "-q")
        for name, text in SOURCES.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        (self.root / ".git" / "info" / "exclude").write_text(f"{folder}/\n", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "first")
        self.first = git(self.root, "rev-parse", "--short", "HEAD")
        write(self.folder / "config.json", {**CONFIG, "folder": folder})
        write(self.folder / "map.json", MAP)
        write(self.folder / "terms.json", TERMS)
        write(self.folder / "outline.json", OUTLINE)
        for lesson in (CART, PAYING):
            write(self.folder / "lessons" / f"{lesson['id']}.json", lesson)
            if checks:
                write(self.folder / "checks" / f"{lesson['id']}.json", self.check_of(lesson, self.first))

    def close(self) -> None:
        self._tmp.cleanup()

    @staticmethod
    def check_of(lesson: dict, commit: str, sections=None, questions=None) -> dict:
        blocks = [s for s in lesson["sections"] if sections is None or s["id"] in sections]
        numbers = range(len(lesson.get("quiz") or [])) if questions is None else questions
        return {"id": lesson["id"], "commit": commit, "sections": [
            {"section": s["id"], "claims": [{"claim": n, "verdict": "supported", "note": ""} for n in range(len(s["claims"]))],
             "text_ok": True, "level_ok": True, "note": ""} for s in blocks],
            "quiz": [{"question": n, "verdict": "ok", "note": ""} for n in numbers], "summary": "Checked."}

    def commit(self, name: str, text: str, message: str = "change") -> str:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", message)
        return git(self.root, "rev-parse", "--short", "HEAD")

    def read(self, name: str):
        return json.loads((self.folder / name).read_text(encoding="utf-8"))

    def asked_step(self) -> int:
        """The step for lessons on request, made when the outline has none."""
        outline = self.read("outline.json")
        for step in outline["steps"]:
            if step.get("asked") is True:
                return step["id"]
        step = {"id": max(s["id"] for s in outline["steps"]) + 1, "name": "Asked for", "asked": True}
        outline["steps"].append(step)
        write(self.folder / "outline.json", outline)
        return step["id"]

    def put_asked(self, lesson: dict, outline_asked: dict | None = "same") -> None:
        """Write a lesson on request and its outline entry ("same" asked object unless told otherwise)."""
        outline = self.read("outline.json")
        entry = {"id": lesson["id"], "step": lesson["step"], "title": lesson["title"], "parts": lesson["parts"]}
        given = lesson.get("asked") if outline_asked == "same" else outline_asked
        if given is not None:
            entry["asked"] = copy.deepcopy(given)
        outline["lessons"] = [e for e in outline["lessons"] if e["id"] != lesson["id"]] + [entry]
        write(self.folder / "outline.json", outline)
        write(self.folder / "lessons" / f"{lesson['id']}.json", lesson)

    def asked_lesson(self, lid: str = "receipts", depth: int = 1, quiz: bool = False, levels=None) -> dict:
        """A good lesson on request about receipts, with sections of `levels` (default 1 up to depth)."""
        levels = list(range(1, depth + 1)) if levels is None else levels
        sections = [copy.deepcopy(s) for level in sorted(levels) for s in MAIL_SECTIONS[level]]
        for n, s in enumerate(sections):
            s["id"] = f"s{n + 1}"
        questions = []
        if quiz:
            questions = [
                one(1, "s1", "When is a receipt sent?", ["Only for a paid order", "For every try", "Once a day", "When asked"],
                    "A receipt follows a paid order only.", test=True),
                one(1, "s2", "How many receipts does one paid order get?", ["One", "Two", "None", "One per item"],
                    "Each paid order gets one receipt."),
                one(1, "s3", "What does a refused payment get?", ["No receipt", "A receipt", "Two receipts", "A refund note"],
                    "A refused payment gets no receipt."),
            ]
            if 2 in levels:
                questions.append({"type": "part", "level": 2, "from": "s4", "question": "Which part sends a receipt?",
                                  "answer": "mail", "why": "Receipts sends it after the payment went through."})
        return {
            "id": lid, "step": self.asked_step(), "title": "When a receipt goes out",
            "minutes": {str(level): 1 for level in sorted(set(levels))}, "parts": ["mail", "pay"],
            "promise": "You know when a shopper gets a receipt and when not.",
            "picture": {"kind": "map", "caption": "Receipts after payments.", "parts": ["mail", "pay"]},
            "sections": sections, "terms": {}, "quiz": questions, "open_questions": [],
            "asked": {"question": "When is a receipt sent?", "parts": ["mail"], "depth": depth, "quiz": quiz,
                      "on": "2026-12-05"},
        }


def run_learn(*args: str, stdin: str = "") -> tuple[int, dict]:
    """learn.py's main, in this process, with its JSON answer; `stdin` is what it reads from standard input."""
    import learn
    out = io.StringIO()
    saved = sys.stdin
    sys.stdin = io.StringIO(stdin)
    try:
        with contextlib.redirect_stdout(out):
            code = learn.main(list(args))
    finally:
        sys.stdin = saved
    return code, json.loads(out.getvalue())


def validate(kit: Kit, only: list[str] | None = None):
    from validate import Checker
    checker = Checker(kit.root, kit.folder)
    checker.run(only or [])
    return checker.errors, checker.warnings


def script(name: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / name), *args], capture_output=True, text=True,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
