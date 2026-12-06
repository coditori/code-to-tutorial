// The viewer's test course: the mockup's two invented projects in the assembled format
// (skills/tutorial-build/references/format.md, "The assembled course"). Nothing here is real:
// the files the evidence quotes do not exist. Parcel Point's map is grown to 19 parts in 4
// groups, the size of a real course's map, and 7 of its parts have no lesson yet. Two of its
// lessons were written on request (step "Asked for"): one asked with a question at depth Quick,
// with no quiz and only level 1 sections; one asked for a part at depth Normal, with a quiz,
// checked at a later commit than the course.
window.COURSE = {
  "format": 1,
  "built": "2026-12-05",
  "projects": [
    {
      "id": "parcel-point",
      "name": "Parcel Point",
      "owner": "Your team",
      "line": "Customers pick up parcels in a shop with a code.",
      "checked": {"commit": "4c1e9a2", "date": "2026-12-02", "note": "An invented project, used to test the viewer. The files it quotes do not exist."},
      "groups": [
        {"id": "see", "name": "What people see"},
        {"id": "mid", "name": "The middle"},
        {"id": "behind", "name": "Behind"},
        {"id": "tools", "name": "Tools around it"}
      ],
      "parts": [
        {"id": "shop-page", "name": "Shop page", "group": "see", "line": "The customer types a code and sees if the parcel is ready.", "paths": ["site/pickup.html", "site/pickup.js"], "needs": ["api"], "lessons": ["overview", "screens", "journey"]},
        {"id": "counter-app", "name": "Counter app", "group": "see", "line": "The shop assistant registers parcels and hands them over.", "paths": ["counter/"], "needs": ["api"], "lessons": ["overview", "screens", "journey"]},
        {"id": "courier-scanner", "name": "Courier scanner", "group": "see", "line": "The courier scans a parcel at the shop's door so the shop knows it is coming.", "paths": ["courier/scan.js"], "needs": ["api"], "lessons": []},
        {"id": "shop-admin", "name": "Shop administration page", "group": "see", "line": "The shop owner sets opening hours and sees how full the shelf is.", "paths": ["admin/"], "needs": ["api", "settings"], "lessons": []},
        {"id": "status-page", "name": "Status page", "group": "see", "line": "Shows customers whether texts and emails are going out.", "paths": ["site/status.html"], "needs": ["notifier"], "lessons": []},
        {"id": "api", "name": "API", "group": "mid", "line": "The one door to the data. Every screen asks it.", "paths": ["api/routes/"], "needs": ["code-maker", "queue", "database", "shelf-planner"], "lessons": ["overview", "journey", "asked-shelf"]},
        {"id": "code-maker", "name": "Code maker", "group": "mid", "line": "Makes a pick-up code and checks one.", "paths": ["api/codes.py"], "needs": ["database"], "lessons": ["codes", "journey", "rules"]},
        {"id": "queue", "name": "Queue", "group": "mid", "line": "The waiting line of messages to send.", "paths": ["workers/queue.py"], "needs": [], "lessons": ["codes", "journey"]},
        {"id": "notifier", "name": "Notifier", "group": "mid", "line": "Sends the customer the code by text or email.", "paths": ["workers/notifier.py"], "needs": ["queue", "database", "text-service-link"], "lessons": ["codes", "journey", "asked-texts"]},
        {"id": "text-service-link", "name": "Text and email service link", "group": "mid", "line": "Talks to the outside service that delivers texts and emails.", "paths": ["workers/providers/"], "needs": [], "lessons": ["asked-texts"]},
        {"id": "shelf-planner", "name": "Shelf planner", "group": "mid", "line": "Picks a free place on the shelf for each new parcel.", "paths": ["api/shelf.py"], "needs": ["database"], "lessons": ["asked-shelf"]},
        {"id": "database", "name": "Database", "group": "behind", "line": "Parcels, code fingerprints and hand-overs.", "paths": ["db/schema.sql", "db/roles.sql"], "needs": [], "lessons": ["overview", "codes", "rules"]},
        {"id": "night-job", "name": "Night job", "group": "behind", "line": "At 02:00 removes parcels whose code ran out.", "paths": ["jobs/night.py"], "needs": ["database"], "lessons": ["overview", "journey", "rules"]},
        {"id": "backups", "name": "Backups", "group": "behind", "line": "Copies the Database every hour to a second place.", "paths": ["ops/backup.sh"], "needs": ["database"], "lessons": []},
        {"id": "audit-log", "name": "Audit log", "group": "behind", "line": "Keeps who did what at the counter, without any code.", "paths": ["api/audit.py"], "needs": ["database"], "lessons": []},
        {"id": "rule-tests", "name": "Rule tests", "group": "tools", "line": "Tests that fail when a rule is broken, such as a code in a log.", "paths": ["tests/test_rules.py"], "needs": [], "lessons": ["rules"]},
        {"id": "decision-records", "name": "Decision records", "group": "tools", "line": "The written rules of the project and the reason for each.", "paths": ["docs/decisions/"], "needs": [], "lessons": ["rules"]},
        {"id": "deploy-script", "name": "Deploy script", "group": "tools", "line": "Puts a new version on the shop's server.", "paths": ["ops/deploy.sh"], "needs": [], "lessons": []},
        {"id": "settings", "name": "Settings", "group": "tools", "line": "The values each shop may change, such as its opening hours.", "paths": ["config/settings.toml"], "needs": [], "lessons": []}
      ],
      "terms": {
        "pick-up code": "The code a customer shows at the counter. 8 characters, with no 0, O, 1 or I.",
        "API": "The part every screen asks. It is the only one that touches the Database.",
        "fingerprint": "A scrambled form of a code. The same code always gives the same fingerprint, and the code cannot be worked out from it.",
        "hand-over": "The record that a parcel was given to its customer: which parcel, which assistant, what time.",
        "Queue": "A waiting line of messages to send. A message that fails goes back in line."
      },
      "steps": [
        {"id": 0, "name": "The project in ten minutes"},
        {"id": 1, "name": "The parts"},
        {"id": 2, "name": "Journeys"},
        {"id": 3, "name": "Rules and why"},
        {"id": 4, "name": "Asked for", "asked": true}
      ],
      "lessons": [
        {
          "id": "overview", "step": 0, "title": "Parcel Point in ten minutes",
          "minutes": {"1": 2, "2": 4, "3": 6},
          "parts": ["shop-page", "counter-app", "api", "database", "night-job"],
          "promise": "You can say what Parcel Point does, name its parts and its three rules.",
          "picture": {"kind": "map", "caption": "The main parts, lit up on the map. Tap one.", "parts": ["shop-page", "counter-app", "api", "database", "night-job"]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "text", "heading": "What it is for",
             "text": "A shop keeps parcels for customers. When a parcel arrives, the customer gets a [[pick-up code]]. They show the code at the counter and take the parcel home. Parcel Point is the system behind that.",
             "claims": ["Parcel Point lets customers collect parcels in a shop with a pick-up code.", "The customer shows the code at the counter to take the parcel home."],
             "evidence": [{"path": "README.md", "quote": "# Parcel Point\nCustomers pick up parcels in a shop with a code."}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "text", "heading": "Four groups of parts",
             "text": "What people see: the Shop page for customers and the Counter app for the shop assistant.\n\nThe middle: the API, the Code maker, the Queue and the Notifier.\n\nBehind: the Database and the Night job.\n\nTools around it: the rule tests and the decision records.",
             "claims": ["The Shop page is for customers and the Counter app is for the shop assistant.", "The API, the Code maker, the Queue and the Notifier sit between the screens and the Database."],
             "evidence": [{"path": "README.md", "quote": "site/      the Shop page, for customers\ncounter/   the Counter app, for shop staff"}],
             "check": "supported"},
            {"id": "s3", "level": 1, "kind": "rule", "heading": "Three rules",
             "text": "A code works for 10 days. A code is never written down where staff could read it. Only the Night job deletes anything. Each rule has a written reason. The last lesson explains them.",
             "claims": ["A pick-up code works for 10 days.", "Only the Night job deletes anything."],
             "evidence": [{"path": "docs/decisions/001-code-lifetime.md", "quote": "# 1. A code works for 10 days"}, {"path": "docs/decisions/003-one-deleter.md", "quote": "# 3. Only the Night job deletes"}],
             "check": "supported"},
            {"id": "s4", "level": 2, "kind": "text", "heading": "One door to the data",
             "text": "Neither screen talks to the Database. Both ask the [[API]], and only the API reads and writes. So a rule that is checked in the API holds for every screen.",
             "claims": ["Neither screen reads or writes the Database directly.", "Only the API reads and writes the Database."],
             "evidence": [{"path": "api/routes/__init__.py", "quote": "# every read and write of the database starts here"}],
             "check": "supported"},
            {"id": "s5", "level": 3, "kind": "text", "heading": "Where the code lives",
             "text": "`site/` is the Shop page and `counter/` the Counter app. `api/` holds the routes and the Code maker. `workers/` holds the Queue and the Notifier. `jobs/night.py` is the Night job. `db/schema.sql` describes the tables.",
             "claims": ["The Shop page lives in the site folder and the Counter app in the counter folder.", "The Night job is the file jobs/night.py."],
             "evidence": [{"path": "README.md", "quote": "site/      the Shop page, for customers"}, {"path": "jobs/night.py", "quote": "# runs at 02:00, the only code that deletes"}],
             "check": "supported"}
          ],
          "terms": {},
          "quiz": [
            {"type": "one", "level": 1, "from": "s1", "test": true, "question": "What does a customer need to collect a parcel?", "options": ["An account", "A pick-up code", "An email address such as parcelpoint.notifications.amsterdam@example.org", "The courier’s name"], "answer": 1, "why": "The pick-up code, shown at the counter. An address such as /pp/en/shops/amsterdam/parcels/812/handover/confirmation/ never holds it."},
            {"type": "one", "level": 1, "from": "s2", "question": "Who uses the Counter app?", "options": ["The customer at home", "The shop assistant", "The courier", "The Night job"], "answer": 1, "why": "The Counter app is the assistant’s screen: register a parcel, hand it over. The customer uses the Shop page."},
            {"type": "part", "level": 1, "from": "s2", "question": "A customer wants to see if their parcel is ready. Which part do they use?", "answer": "shop-page", "why": "The Shop page answers one thing: ready, or not yet."},
            {"type": "one", "level": 2, "from": "s4", "question": "Which part may read and write the Database?", "options": ["The Shop page", "The Counter app", "The API", "All three"], "answer": 2, "why": "Both screens ask the API. Only the API touches the Database."}
          ],
          "open_questions": []
        },
        {
          "id": "screens", "step": 1, "title": "The two screens", "updated": "2026-w49",
          "minutes": {"1": 2, "2": 4, "3": 6},
          "parts": ["shop-page", "counter-app"],
          "promise": "You know what each screen can do and what it never shows.",
          "picture": {"kind": "table", "caption": "The two screens side by side.", "rows": [["", "Shop page", "Counter app"], ["Who", "The customer", "The shop assistant"], ["Can", "See ready or not yet", "Register a parcel, hand it over"], ["Never shows", "What is in the parcel", "A code after it was sent"]]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "text", "heading": "The Shop page",
             "text": "The customer types their code. The page answers one of two things: ready, or not yet. It never shows what is in the parcel or who sent it.",
             "claims": ["The Shop page answers only ready or not yet for a code.", "The Shop page never shows what is in the parcel or who sent it."],
             "evidence": [{"path": "site/pickup.js", "quote": "show(answer.ready ? \"Ready\" : \"Not yet\")\n// nothing else about the parcel is shown"}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "text", "heading": "The Counter app",
             "text": "The assistant registers a parcel when it arrives and types the customer’s code at pick-up. A right code records a [[hand-over]]: which parcel, which assistant, what time.",
             "claims": ["A right code typed in the Counter app records a hand-over.", "A hand-over records the parcel, the assistant and the time."],
             "evidence": [{"path": "counter/handover.js", "quote": "// a right code records a hand-over\nawait api.handOver({ parcel, assistant, at: now() })"}],
             "check": "supported"},
            {"id": "s3", "level": 1, "kind": "example", "week": "2026-w49", "heading": "Several parcels at once",
             "text": "A customer with three parcels used to show three codes. Now one code brings up every parcel waiting for that customer, and the assistant hands them over together. Each parcel still gets its own hand-over record.",
             "claims": ["One code brings up every parcel waiting for that customer.", "Each parcel handed over gets its own hand-over record."],
             "evidence": [{"path": "counter/handover.js", "quote": "for (const parcel of parcelsFor(customer)) {\n  await api.handOver({ parcel, assistant, at: now() })\n}"}],
             "check": "supported"},
            {"id": "s4", "level": 2, "kind": "text", "heading": "When a message did not arrive",
             "text": "If the customer could not be reached after three tries, the parcel gets a red mark in the Counter app. The assistant can then phone the customer.",
             "claims": ["After three failed tries the parcel gets a red mark in the Counter app.", "The assistant can then phone the customer."],
             "evidence": [{"path": "counter/list.js", "quote": "if (parcel.message === \"failed\") row.mark(\"red\")"}],
             "check": "not_found"},
            {"id": "s5", "level": 3, "kind": "rule", "heading": "How a screen asks",
             "text": "Both screens send the code in the body of a request to `POST /pickups/check`, never in the address. An address ends up in logs, and rule 2 forbids a code in a log.",
             "claims": ["Both screens send the code in the body of the request, never in the address.", "Rule 2 forbids a code in a log."],
             "evidence": [{"path": "api/routes/pickups.py", "quote": "@post(\"/pickups/check\")\ndef check(body: CheckBody):      # the code is in the body,\n    fp = fingerprint(body.code)  # never in the address"}],
             "check": "supported"}
          ],
          "terms": {"hand-over": "The record that a parcel was given to its customer: which parcel, which assistant, what time."},
          "quiz": [
            {"type": "one", "level": 1, "from": "s1", "test": true, "question": "What does the Shop page show for a right code?", "options": ["What is in the parcel", "Ready, or not yet", "The sender’s name", "The assistant’s name"], "answer": 1, "why": "Only ready or not yet. Nothing about the parcel itself."},
            {"type": "one", "level": 1, "from": "s2", "question": "What does a right code at the counter record?", "options": ["A new code", "A hand-over", "A message to the customer", "Nothing"], "answer": 1, "why": "A hand-over: which parcel, which assistant, what time."},
            {"type": "one", "level": 1, "from": "s3", "question": "A customer has three parcels waiting. How many codes do they show?", "options": ["One", "Three", "One per shop", "None, a name is enough"], "answer": 0, "why": "One code brings up every parcel waiting for that customer."},
            {"type": "one", "level": 2, "from": "s4", "question": "A message to a customer failed three times. Where does a person see that?", "options": ["On the Shop page", "In the Counter app", "Nowhere", "In the customer’s email"], "answer": 1, "why": "The parcel gets a red mark in the Counter app."}
          ],
          "open_questions": [{"question": "Can the assistant phone a customer from the Counter app?", "where": "counter/list.js"}]
        },
        {
          "id": "codes", "step": 1, "title": "Pick-up codes",
          "minutes": {"1": 2, "2": 4, "3": 6},
          "parts": ["code-maker", "database", "queue", "notifier"],
          "promise": "You know how a code is made, how long it lives and why nobody can read it back.",
          "picture": {"kind": "flow", "caption": "A code from the moment it is made.", "steps": [
            {"part": "code-maker", "text": "A code of 8 characters is made"},
            {"part": "database", "text": "Its fingerprint is stored, not the code"},
            {"part": "queue", "text": "A message with the code waits to be sent"},
            {"part": "notifier", "text": "The customer gets the code"}]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "text", "heading": "A code is made once",
             "text": "When a parcel is registered, the Code maker makes a code of 8 characters. It leaves out 0, O, 1 and I, because people mix them up when they read a code from a phone.",
             "claims": ["The Code maker makes a code of 8 characters when a parcel is registered.", "A code leaves out 0, O, 1 and I."],
             "evidence": [{"path": "api/codes.py", "quote": "ALPHABET = \"ABCDEFGHJKLMNPQRSTUVWXYZ23456789\"  # no 0 O 1 I"}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "rule", "heading": "It lives 10 days",
             "text": "After 10 days the code stops working, and that night the Night job takes the parcel off the shelf list.",
             "claims": ["A code stops working after 10 days.", "The Night job removes the parcel the night after the code ran out."],
             "evidence": [{"path": "docs/decisions/001-code-lifetime.md", "quote": "# 1. A code works for 10 days"}],
             "check": "supported"},
            {"id": "s3", "level": 1, "kind": "text", "heading": "Nobody can read it back",
             "text": "The system does not keep the code. It keeps a [[fingerprint]] of it. When a customer shows a code, the Code maker makes the fingerprint again and compares the two. A person who reads the Database finds no code they could use.",
             "claims": ["The system keeps a fingerprint of each code, not the code.", "A code typed at the counter is checked by comparing fingerprints."],
             "evidence": [{"path": "db/schema.sql", "quote": "fingerprint text not null,   -- never the code itself"}, {"path": "docs/decisions/002-codes-are-secrets.md", "quote": "A code is never written\nto a log or put in an address. We store its fingerprint."}],
             "check": "supported"},
            {"id": "s4", "level": 2, "kind": "example", "week": "2026-w48", "heading": "Why 8 characters",
             "text": "With 6 characters a guess had a small but real chance in a busy shop. Each character is one of 32, so two more make a right guess about a thousand times less likely. That changed in the week of 19 November.",
             "claims": ["Codes had 6 characters before they had 8.", "Each character of a code is one of 32."],
             "evidence": [{"path": "api/codes.py", "quote": "def make_code(length=8):\n    return \"\".join(secrets.choice(ALPHABET) for _ in range(length))"}],
             "check": "supported"},
            {"id": "s5", "level": 3, "kind": "text", "heading": "In the code",
             "text": "`make_code()` picks 8 characters from an alphabet of 32. `fingerprint()` is an HMAC with a key from the environment, so the same code gives the same fingerprint only on this system.",
             "claims": ["make_code picks 8 characters from an alphabet of 32.", "fingerprint is an HMAC with a key from the environment."],
             "evidence": [{"path": "api/codes.py", "quote": "def fingerprint(code):\n    return hmac.new(KEY, code.encode(), \"sha256\").hexdigest()"}],
             "check": "unchecked"}
          ],
          "terms": {"fingerprint": "A scrambled form of a code. The same code always gives the same fingerprint, and the code cannot be worked out from it."},
          "quiz": [
            {"type": "one", "level": 1, "from": "s1", "question": "Why does a code never contain the letter O?", "options": ["It is reserved for shops", "People mix it up with 0", "It makes codes too long", "The text service refuses it"], "answer": 1, "why": "0 and O, 1 and I are left out because they are read wrong from a phone."},
            {"type": "one", "level": 1, "from": "s3", "test": true, "question": "What does the Database keep of a code?", "options": ["The code", "Its fingerprint", "The first two characters", "Nothing at all"], "answer": 1, "why": "Only the fingerprint. The code itself is never stored."},
            {"type": "part", "level": 1, "from": "s3", "question": "Which part checks a code at the counter?", "answer": "code-maker", "why": "The Code maker makes the fingerprint of the typed code and compares it with the stored one."},
            {"type": "one", "level": 2, "from": "s4", "question": "Why did codes grow from 6 to 8 characters?", "options": ["Customers asked for it", "To make a right guess far less likely", "The text service changed", "To match the shop numbers"], "answer": 1, "why": "Two more characters make a guess about a thousand times less likely."}
          ],
          "open_questions": []
        },
        {
          "id": "journey", "step": 2, "title": "A parcel’s life",
          "minutes": {"1": 3, "2": 5, "3": 7},
          "parts": ["counter-app", "api", "code-maker", "queue", "notifier", "shop-page", "night-job"],
          "promise": "You can follow one parcel from arrival to hand-over and say which part acts at each step.",
          "picture": {"kind": "flow", "caption": "One parcel, seven steps.", "steps": [
            {"part": "counter-app", "text": "The assistant registers the parcel"},
            {"part": "api", "text": "The API asks for a code"},
            {"part": "code-maker", "text": "A code is made, its fingerprint stored"},
            {"part": "queue", "text": "A message waits in the Queue"},
            {"part": "notifier", "text": "The Notifier sends the code"},
            {"part": "shop-page", "text": "The customer checks: ready"},
            {"part": "counter-app", "text": "The code is typed in `counter/src/screens/handover/ConfirmHandoverWithPickUpCode.tsx`, the hand-over recorded"}]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "example", "heading": "Arrival",
             "text": "The courier brings a parcel. The assistant registers it in the Counter app. From here everything runs without a person until the customer comes in.",
             "claims": ["The assistant registers an arriving parcel in the Counter app.", "No person acts between registering a parcel and the customer coming in."],
             "evidence": [{"path": "counter/register.js", "quote": "// the assistant registers a parcel as it arrives\nawait api.register({ parcel, shelf })"}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "text", "heading": "The customer hears about it",
             "text": "The API does not send anything itself. It puts a message in the [[Queue]]. The Notifier takes it from there and sends the code by text or email.",
             "claims": ["The API puts a message in the Queue instead of sending it.", "The Notifier takes the message from the Queue and sends the code by text or email."],
             "evidence": [{"path": "workers/queue.py", "quote": "def put(message): ...        # called by the API\ndef take(): ...               # called by the Notifier"}],
             "check": "supported"},
            {"id": "s3", "level": 1, "kind": "example", "heading": "Pick-up",
             "text": "The customer shows the code. The assistant types it. A right code records the hand-over, and the parcel leaves the shelf list.",
             "claims": ["A right code typed by the assistant records the hand-over."],
             "evidence": [{"path": "counter/handover.js", "quote": "// a right code records a hand-over"}],
             "check": "supported"},
            {"id": "s4", "level": 1, "kind": "text", "heading": "If nobody comes",
             "text": "After 10 days the code stops working. That night the Night job removes the parcel and tells the shop to send it back.",
             "claims": ["The Night job removes a parcel whose code ran out.", "The Night job tells the shop to send the parcel back."],
             "evidence": [{"path": "jobs/night.py", "quote": "for parcel in parcels_with_ended_code():\n    report_to_shop(parcel)\n    delete(parcel)"}],
             "check": "supported"},
            {"id": "s5", "level": 2, "kind": "text", "heading": "If the message fails",
             "text": "The Notifier tries up to three times. After the third failure the message is marked failed, and the Counter app shows it.",
             "claims": ["The Notifier tries a message up to three times.", "After the third failure the Counter app shows the message as failed."],
             "evidence": [{"path": "workers/notifier.py", "quote": "while message := queue.take():\n    if not send(message) and message.tries < MAX_TRIES:\n        queue.back(message)"}],
             "check": "supported"},
            {"id": "s6", "level": 3, "kind": "text", "heading": "Why the API does not send",
             "text": "Sending can take seconds, or fail. If the API sent the message itself, registering a parcel would wait for it. With the Queue, registering takes the same time whether the message goes out or not.",
             "claims": ["Registering a parcel does not wait for the message to be sent.", "The Queue was added so that registering takes the same time whether the message goes out or not."],
             "evidence": [{"path": "workers/queue.py", "quote": "def put(message): ...        # called by the API"}],
             "check": "partly"}
          ],
          "terms": {"Queue": "A waiting line of messages to send, kept in the table `outgoing_customer_notification_messages`. A message that fails goes back in line."},
          "quiz": [
            {"type": "order", "level": 1, "from": "s1", "question": "Put these in the order they happen.", "items": ["The assistant registers the parcel", "A code is made", "A message waits in the Queue", "The Notifier sends the code", "The customer shows the code", "The hand-over is recorded"], "why": "Register, make the code, queue the message, send it, show the code, record the hand-over."},
            {"type": "part", "level": 1, "from": "s2", "question": "A message waits in `outgoing_customer_notification_messages`. Which part holds it?", "answer": "queue", "why": "The API puts it in the Queue. The Notifier takes it from there."},
            {"type": "part", "level": 1, "from": "s2", "test": true, "question": "Which part sends the code to the customer?", "answer": "notifier", "why": "The Notifier takes the message from the Queue and sends it."},
            {"type": "one", "level": 1, "from": "s4", "question": "What happens to a parcel nobody picks up?", "options": ["It stays on the list for ever", "The Night job removes it and tells the shop", "The Counter app deletes it", "A new code is sent every week"], "answer": 1, "why": "When the code has run out, the Night job removes the parcel and reports it to the shop."},
            {"type": "one", "level": 2, "from": "s5", "question": "The text service is down for a minute. What happens to a new parcel’s message?", "options": ["It is lost", "It waits in the Queue and is tried again", "Registering the parcel fails", "The assistant must send it by hand"], "answer": 1, "why": "The message waits in the Queue. The Notifier tries up to three times."}
          ],
          "open_questions": [{"question": "How long does the Notifier wait between two tries?", "where": "workers/notifier.py"}]
        },
        {
          "id": "rules", "step": 3, "title": "The three rules and why", "updated": "2026-w49",
          "minutes": {"1": 3, "2": 5, "3": 7},
          "parts": ["night-job", "code-maker", "database", "rule-tests", "decision-records"],
          "promise": "You know the three rules, the reason for each, what breaks them and how `tests/test_rules_hold_in_every_log_call_and_database_role.py` holds them.",
          "picture": {"kind": "table", "caption": "Each rule with its reason.", "rows": [["Rule", "Why"], ["A code works for 10 days", "The shop’s shelf is small"], ["A code is a secret", "Whoever has it gets the parcel, so it is never in an address such as /pp/en/shops/amsterdam/parcels/812/handover/confirmation/"], ["Only the Night job deletes", "One place to look when something is gone"]]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "rule", "heading": "Rule 1: a code works for 10 days",
             "text": "The shelf in a shop is small. A parcel that waits for weeks blocks a place for a new one. So a code has an end date.",
             "claims": ["A code works for 10 days.", "A code has an end date because the shelf in a shop is small."],
             "evidence": [{"path": "docs/decisions/001-code-lifetime.md", "quote": "Reason: the shelf in a shop is small. A parcel that waits\nfor weeks blocks a place for a new one."}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "text", "week": "2026-w49", "heading": "Rule 1 changed: 7 days became 10",
             "text": "Shops reported that customers on holiday lost their parcels. The decision record was changed in the week of 26 November, and the Night job now waits 10 days.",
             "claims": ["A code worked for 7 days before it worked for 10.", "The change was made because customers on holiday lost their parcels."],
             "evidence": [{"path": "docs/decisions/001-code-lifetime.md", "quote": "Changed from 7 to 10 days: customers on holiday lost their parcels."}],
             "check": "supported"},
            {"id": "s3", "level": 1, "kind": "rule", "heading": "Rule 2: a code is a secret",
             "text": "Whoever has the code gets the parcel. So a code is never written to a log, never put in an address such as /pp/en/shops/amsterdam/parcels/812/handover/confirmation/, and the Database keeps only its fingerprint. The hand-over screen, `counter/src/screens/handover/ConfirmHandoverWithPickUpCode.tsx`, sends the code in the body of a request."
             ,"claims": ["A code is never written to a log or put in an address.", "The Database keeps only a code's fingerprint.", "The hand-over screen counter/src/screens/handover/ConfirmHandoverWithPickUpCode.tsx sends the code in the body of a request."],
             "evidence": [{"path": "docs/decisions/002-codes-are-secrets.md", "quote": "Whoever has the code gets the parcel. A code is never written\nto a log or put in an address. We store its fingerprint."}, {"path": "counter/src/screens/handover/ConfirmHandoverWithPickUpCode.tsx", "quote": "// the code goes in the body, never in /pp/en/shops/amsterdam/parcels/812/handover/confirmation/\nawait api.post('/handover', { code })"}],
             "check": "supported"},
            {"id": "s4", "level": 1, "kind": "rule", "heading": "Rule 3: only the Night job deletes",
             "text": "When a parcel is gone from the list, there is one place to look. No screen and no other job removes anything.",
             "claims": ["Only the Night job deletes parcels.", "The reason is that there is one place to look when a parcel is gone."],
             "evidence": [{"path": "docs/decisions/003-one-deleter.md", "quote": "Reason: when a parcel is gone from the list there is one\nplace to look."}],
             "check": "supported"},
            {"id": "s5", "level": 2, "kind": "example", "heading": "What breaks a rule without anyone noticing",
             "text": "A helpful log line such as \"checked code KQ7M2X9P\" breaks rule 2. A \"cancel parcel\" button that deletes a row breaks rule 3. Both look harmless in a review.",
             "claims": ["A log line that holds a code breaks rule 2.", "A button that deletes a parcel breaks rule 3."],
             "evidence": [{"path": "docs/decisions/002-codes-are-secrets.md", "quote": "A code is never written\nto a log or put in an address."}, {"path": "docs/decisions/003-one-deleter.md", "quote": "# 3. Only the Night job deletes"}],
             "check": "supported"},
            {"id": "s6", "level": 2, "kind": "unknown", "heading": "Why 02:00 is not written down",
             "text": "The Night job runs at 02:00. Nothing in the repo says why that hour. This is a question for the project’s owner."},
            {"id": "s7", "level": 3, "kind": "text", "heading": "How the rules are held",
             "text": "A test reads every log call and fails on a variable named `code`. The database user of the API has no right to delete. Only the Night job’s user has.",
             "claims": ["A test fails when a log call holds a variable named code.", "The API's database user has no right to delete."],
             "evidence": [{"path": "tests/test_rules_hold_in_every_log_call_and_database_role.py", "quote": "def test_no_code_in_a_log():\n    for call in every_log_call():\n        assert \"code\" not in call.variables"}, {"path": "db/roles.sql", "quote": "grant select, delete on parcels, codes to night_user;\n-- api_user has no delete"}],
             "check": "supported"}
          ],
          "terms": {},
          "quiz": [
            {"type": "one", "level": 1, "from": "s4", "question": "A developer adds a \"cancel parcel\" button that deletes the row. Which rule does it break?", "options": ["Rule 1: the code’s end date", "Rule 2: a code is a secret", "Rule 3: only the Night job deletes", "None"], "answer": 2, "why": "Only the Night job may delete. A button that deletes makes a second place where parcels disappear."},
            {"type": "one", "level": 1, "from": "s1", "question": "Why does a code have an end date?", "options": ["Codes wear out", "The shop’s shelf is small", "The law asks for it", "To sell more parcels"], "answer": 1, "why": "A parcel that waits for weeks blocks a place on a small shelf."},
            {"type": "one", "level": 1, "from": "s4", "test": true, "question": "Which part may delete a parcel?", "options": ["The Counter app", "The API", "The Night job", "Any of them"], "answer": 2, "why": "Rule 3: only the Night job deletes."},
            {"type": "one", "level": 2, "from": "s5", "question": "Which of these log lines breaks a rule?", "options": ["parcel 812 registered at /pp/en/shops/amsterdam/parcels/812/handover/confirmation/", "hand-over recorded for parcel 812", "checked code KQ7M2X9P for parcel 812", "night job removed 3 parcels"], "answer": 2, "why": "It writes a code to a log. Rule 2: a code is a secret. An address such as /pp/en/shops/amsterdam/parcels/812/handover/confirmation/ holds no code, so it may be logged."}
          ],
          "open_questions": [{"question": "Why does the Night job run at 02:00?", "where": "jobs/night.py"}]
        },
        {
          "id": "asked-shelf", "step": 4, "title": "How a parcel gets its place on the shelf",
          "asked": {"question": "How does a new parcel get its place on the shelf?", "parts": ["shelf-planner"], "depth": 1, "quiz": false, "on": "2026-12-04"},
          "minutes": {"1": 2},
          "parts": ["shelf-planner", "api"],
          "promise": "You know who picks a new parcel’s place on the shelf, and what happens when the shelf is full.",
          "picture": {"kind": "flow", "caption": "A new parcel finds its place.", "steps": [
            {"part": "counter-app", "text": "The assistant registers a new parcel"},
            {"part": "api", "text": "The API asks for a free place"},
            {"part": "shelf-planner", "text": "The Shelf planner picks one and keeps it"}]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "text", "heading": "The Shelf planner picks the place",
             "text": "When the assistant registers a parcel, the [[API]] asks the Shelf planner for a free place. The Shelf planner picks one and keeps it for that parcel until it is handed over.",
             "claims": ["The API asks the Shelf planner for a free place when a parcel is registered.", "A parcel keeps its place until it is handed over."],
             "evidence": [{"path": "api/shelf.py", "quote": "def free_place(shop):  # asked by the API for every new parcel"}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "example", "heading": "A full shelf says so at the counter",
             "text": "A small shop has 40 places. The 41st parcel of the day gets no place. The Counter app then says the shelf is full, and the assistant keeps the parcel aside.",
             "claims": ["A parcel that finds no free place gets none.", "The Counter app says when the shelf is full."],
             "evidence": [{"path": "api/shelf.py", "quote": "if not places:\n    raise ShelfFull(shop)"}],
             "check": "supported"},
            {"id": "s3", "level": 1, "kind": "rule", "heading": "No screen frees a place by hand",
             "text": "A place comes free when its parcel is handed over, or when the Night job removes a parcel whose code ran out. No screen and no other job frees a place.",
             "claims": ["A place comes free when its parcel is handed over or removed by the Night job.", "No screen frees a place by hand."],
             "evidence": [{"path": "docs/decisions/003-one-deleter.md", "quote": "# 3. Only the Night job deletes"}],
             "check": "supported"}
          ],
          "terms": {},
          "open_questions": []
        },
        {
          "id": "asked-texts", "step": 4, "title": "The link to the text and email service",
          "asked": {"question": "", "parts": ["text-service-link"], "depth": 2, "quiz": true, "on": "2026-12-05"},
          "commit": "7d3b5e8",
          "minutes": {"1": 2, "2": 3},
          "parts": ["text-service-link", "notifier"],
          "promise": "You know what the link to the outside text and email service does, and what happens when that service is down.",
          "picture": {"kind": "map", "caption": "The two parts of this lesson, lit up on the map.", "parts": ["notifier", "text-service-link"]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "text", "heading": "One part talks to the outside service",
             "text": "The Notifier does not know which company delivers texts and emails. It hands each message to the Text and email service link, and only that link talks to the outside service.",
             "claims": ["The Notifier hands each message to the Text and email service link.", "Only the Text and email service link talks to the outside service."],
             "evidence": [{"path": "workers/providers/__init__.py", "quote": "# the only code that talks to the outside text and email service"}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "example", "heading": "A text that cannot go out waits",
             "text": "The outside service is down for a minute. The link reports the failure, the Notifier puts the message back in the [[Queue]], and it is tried again later.",
             "claims": ["When the outside service fails, the Notifier puts the message back in the Queue.", "A message put back in the Queue is tried again later."],
             "evidence": [{"path": "workers/notifier.py", "quote": "if not send(message) and message.tries < MAX_TRIES:\n        queue.back(message)"}],
             "check": "supported"},
            {"id": "s3", "level": 2, "kind": "text", "heading": "Another company means one part changes",
             "text": "To move to another text or email company, only the link changes. The Notifier, the Queue and the screens stay as they are, because none of them knows the company.",
             "claims": ["Moving to another text or email company changes only the Text and email service link."],
             "evidence": [{"path": "workers/providers/__init__.py", "quote": "# swap the provider here; nothing else needs to change"}],
             "check": "supported", "commit": "b81f04c"}
          ],
          "terms": {},
          "quiz": [
            {"type": "one", "level": 1, "from": "s1", "test": true, "question": "Which part talks to the outside text and email service?", "options": ["The Notifier", "The Text and email service link", "The Queue", "The API"], "answer": 1, "why": "Only the link talks to the outside service. The Notifier hands it each message."},
            {"type": "part", "level": 1, "from": "s2", "question": "The outside service is down. Which part holds the message until it is tried again?", "answer": "queue", "why": "The Notifier puts the message back in the Queue."},
            {"type": "one", "level": 2, "from": "s3", "question": "The project moves to another text company. What has to change?", "options": ["Only the Text and email service link", "The Notifier and the Queue", "Every screen", "The Database"], "answer": 0, "why": "None of the other parts knows the company, so only the link changes."}
          ],
          "open_questions": []
        }
      ],
      "weeks": [
        {
          "id": "2026-w49", "title": "Several parcels at once, codes live longer",
          "from": "2026-11-26", "to": "2026-12-02", "minutes": 5,
          "items": [
            {"id": "c1", "part": "counter-app", "heading": "One code, all of a customer’s parcels",
             "before": "One code, one parcel. A customer with three parcels showed three codes.",
             "after": "One code brings up every parcel waiting for that customer. The assistant hands them over together, and each gets its own hand-over record under /pp/en/shops/amsterdam/parcels/812/handover/confirmation/.",
             "why": "Long lines at the counter in December.",
             "for_you": "Shop Billing counts hand-overs: three parcels are still three hand-overs.",
             "claims": ["One code now brings up every parcel waiting for a customer.", "Each parcel still gets its own hand-over record."],
             "evidence": [{"path": "counter/handover.js", "quote": "for (const parcel of parcelsFor(customer)) {\n  await api.handOver({ parcel, assistant, at: now() })\n}"}],
             "changes": ["#14"]},
            {"id": "c2", "part": "night-job", "heading": "A code now lives 10 days",
             "before": "A code worked for 7 days.",
             "after": "A code works for 10 days. The Night job removes a parcel on the night after day 10.",
             "why": "Customers on holiday lost their parcels.",
             "for_you": "Expect more parcels on the shelf at the same time.",
             "claims": ["A code works for 10 days instead of 7."],
             "evidence": [{"path": "docs/decisions/001-code-lifetime.md", "quote": "Changed from 7 to 10 days: customers on holiday lost their parcels."}, {"path": "jobs/night.py", "quote": "for parcel in parcels_with_ended_code():"}],
             "changes": ["#15", "a91c03e"]}
          ],
          "quiz": [
            {"type": "one", "level": 1, "from": "c1", "question": "A customer with three parcels shows one code. How many hand-overs are recorded?", "options": ["One", "Three", "None until all codes are shown", "It depends on the shop"], "answer": 1, "why": "Each parcel gets its own hand-over record."},
            {"type": "one", "level": 1, "from": "c2", "question": "How long does a code work now?", "options": ["7 days", "10 days", "14 days", "Until the parcel is picked up"], "answer": 1, "why": "Rule 1 changed from 7 to 10 days."},
            {"type": "one", "level": 2, "from": "c2", "question": "Which rule changed this week?", "options": ["Rule 1: how long a code works", "Rule 2: a code is a secret", "Rule 3: only the Night job deletes", "None"], "answer": 0, "why": "Rule 1. The other two are as they were."}
          ],
          "updates": {"screens": ["s3"], "codes": ["s2"], "rules": ["s1", "s2"]}
        },
        {
          "id": "2026-w48", "title": "A waiting line for messages, longer codes",
          "from": "2026-11-19", "to": "2026-11-25", "minutes": 5,
          "items": [
            {"id": "c1", "part": "queue", "heading": "Messages now wait in a Queue",
             "before": "The API sent the text itself while the assistant waited. A slow text service made registering slow, and a failed text was lost.",
             "after": "The API puts a message in the Queue. The Notifier sends it and tries up to three times.",
             "why": "Registering a parcel must not wait for a text service.",
             "for_you": "When a customer says they got no message, look for the red mark in the Counter app first.",
             "claims": ["The API puts a message in the Queue instead of sending it.", "The Notifier tries a message up to three times."],
             "evidence": [{"path": "workers/queue.py", "quote": "def put(message): ...        # called by the API"}, {"path": "workers/notifier.py", "quote": "MAX_TRIES = 3\nTIMEOUT_SECONDS = 10"}],
             "changes": ["#11", "#12"]},
            {"id": "c2", "part": "code-maker", "heading": "Codes are 8 characters, not 6",
             "before": "A code had 6 characters.",
             "after": "A code has 8 characters. Old codes of 6 keep working until they run out.",
             "why": "A guessed code was a small but real risk in a busy shop.",
             "for_you": "Tell shop staff that both lengths are right for the next 10 days.",
             "claims": ["A new code has 8 characters.", "Old codes of 6 characters keep working until they run out."],
             "evidence": [{"path": "api/codes.py", "quote": "def make_code(length=8):"}],
             "changes": ["#13"]}
          ],
          "quiz": [
            {"type": "one", "level": 1, "from": "c1", "question": "Who sends the text to the customer now?", "options": ["The API", "The Notifier", "The Counter app", "The Queue"], "answer": 1, "why": "The API only puts a message in the Queue. The Notifier sends it."},
            {"type": "one", "level": 1, "from": "c2", "question": "An old code has 6 characters. Does it still work?", "options": ["No, not since this week", "Yes, until it runs out", "Only on the Shop page", "Only once more"], "answer": 1, "why": "Old codes keep working until their end date."},
            {"type": "part", "level": 1, "from": "c1", "question": "Which part was new that week?", "answer": "queue", "why": "The Queue: the waiting line of messages between the API and the Notifier."}
          ],
          "updates": {"journey": ["s2", "s5"], "codes": ["s4"]}
        }
      ],
      "test": [
        {"type": "one", "level": 1, "from": "s1", "test": true, "lesson": "overview", "question": "What does a customer need to collect a parcel?", "options": ["An account", "A pick-up code", "An email address such as parcelpoint.notifications.amsterdam@example.org", "The courier’s name"], "answer": 1, "why": "The pick-up code, shown at the counter. An address such as /pp/en/shops/amsterdam/parcels/812/handover/confirmation/ never holds it."},
        {"type": "one", "level": 1, "from": "s1", "test": true, "lesson": "screens", "question": "What does the Shop page show for a right code?", "options": ["What is in the parcel", "Ready, or not yet", "The sender’s name", "The assistant’s name"], "answer": 1, "why": "Only ready or not yet. Nothing about the parcel itself."},
        {"type": "one", "level": 1, "from": "s3", "test": true, "lesson": "codes", "question": "What does the Database keep of a code?", "options": ["The code", "Its fingerprint", "The first two characters", "Nothing at all"], "answer": 1, "why": "Only the fingerprint. The code itself is never stored."},
        {"type": "part", "level": 1, "from": "s2", "test": true, "lesson": "journey", "question": "Which part sends the code to the customer?", "answer": "notifier", "why": "The Notifier takes the message from the Queue and sends it."},
        {"type": "one", "level": 1, "from": "s4", "test": true, "lesson": "rules", "question": "Which part may delete a parcel?", "options": ["The Counter app", "The API", "The Night job", "Any of them"], "answer": 2, "why": "Rule 3: only the Night job deletes."},
        {"type": "one", "level": 1, "from": "s1", "test": true, "lesson": "asked-texts", "question": "Which part talks to the outside text and email service?", "options": ["The Notifier", "The Text and email service link", "The Queue", "The API"], "answer": 1, "why": "Only the link talks to the outside service. The Notifier hands it each message."}
      ],
      "report": {
        "lessons": 7, "parts": 19, "parts_with_a_lesson": 12,
        "claims": 71, "supported": 63, "partly": 3, "wrong": 1, "not_found": 2,
        "unchecked": 2, "resolved": 4,
        "questions": 30, "questions_checked": 29, "questions_ok": 28, "questions_resolved": 1,
        "open_questions": [
          {"lesson": "screens", "question": "Can the assistant phone a customer from a parcel row, through `call_customer_about_parcel_waiting_at_the_counter()`?", "where": "counter/src/screens/customer-list/call-customer-from-parcel-row.tsx"},
          {"lesson": "journey", "question": "How long does the Notifier wait between two tries?", "where": "workers/notifier.py"},
          {"lesson": "rules", "question": "Why does the Night job run at 02:00?", "where": "jobs/night.py"}
        ]
      }
    },
    {
      "id": "shop-billing",
      "name": "Shop Billing",
      "owner": "Another team",
      "line": "Makes each shop’s monthly invoice for the parcels it handed over.",
      "checked": {"commit": "9e02b71", "date": "2026-12-01", "note": ""},
      "groups": [{"id": "all", "name": "The parts"}],
      "parts": [
        {"id": "usage-counter", "name": "Usage counter", "group": "all", "line": "Counts the hand-overs of each shop per month.", "paths": ["billing/usage.py"], "needs": [], "lessons": ["overview"]},
        {"id": "invoice-maker", "name": "Invoice maker", "group": "all", "line": "Turns the month’s count into an invoice.", "paths": ["billing/invoice.py"], "needs": ["usage-counter"], "lessons": ["overview"]},
        {"id": "payment-link", "name": "Payment link", "group": "all", "line": "Sends the shop a link to pay.", "paths": ["billing/pay.py"], "needs": ["invoice-maker"], "lessons": ["overview"]}
      ],
      "terms": {"hand-over": "The record in Parcel Point that a parcel was given to its customer. Shop Billing counts them."},
      "steps": [{"id": 0, "name": "The product in ten minutes"}],
      "lessons": [
        {
          "id": "overview", "step": 0, "title": "Shop Billing in ten minutes",
          "minutes": {"1": 2, "2": 3, "3": 4},
          "parts": ["usage-counter", "invoice-maker", "payment-link"],
          "promise": "You can say what Shop Billing does and what it takes from Parcel Point.",
          "picture": {"kind": "flow", "caption": "From hand-overs to a paid invoice.", "steps": [
            {"part": "usage-counter", "text": "Count the month’s hand-overs per shop"},
            {"part": "invoice-maker", "text": "Make the invoice"},
            {"part": "payment-link", "text": "Send the shop a link to pay"}]},
          "sections": [
            {"id": "s1", "level": 1, "kind": "text", "heading": "What it is for",
             "text": "A shop pays a small fee for every parcel it hands over. Shop Billing counts a month’s hand-overs, makes the invoice and sends the shop a link to pay.",
             "claims": ["A shop pays a fee for every parcel it hands over.", "Shop Billing sends the shop a link to pay its invoice."],
             "evidence": [{"path": "billing/invoice.py", "quote": "fee = handovers * FEE_PER_HANDOVER"}, {"path": "billing/pay.py", "quote": "send(shop.email, link_for(invoice))"}],
             "check": "supported"},
            {"id": "s2", "level": 1, "kind": "rule", "heading": "What it takes from Parcel Point",
             "text": "Only the [[hand-over]] records: which shop, which day. It never sees a code, a customer or what is in a parcel.",
             "claims": ["Shop Billing reads only the hand-overs per shop and day from Parcel Point."],
             "evidence": [{"path": "billing/usage.py", "quote": "# the contract with Parcel Point: one view, nothing else\nrows = db.read(\"handovers_per_shop_day\")"}],
             "check": "supported"},
            {"id": "s3", "level": 2, "kind": "example", "heading": "Why that matters to you",
             "text": "If Parcel Point changes what a hand-over is, the invoices change. Three parcels handed over with one code are three hand-overs, and three fees.",
             "claims": ["Each hand-over is one fee on the invoice."],
             "evidence": [{"path": "billing/invoice.py", "quote": "fee = handovers * FEE_PER_HANDOVER"}],
             "check": "supported"},
            {"id": "s4", "level": 3, "kind": "text", "heading": "In the code",
             "text": "`billing/usage.py` reads the view `handovers_per_shop_day`. That view is the contract between the two teams.",
             "claims": ["billing/usage.py reads the view handovers_per_shop_day."],
             "evidence": [{"path": "billing/usage.py", "quote": "rows = db.read(\"handovers_per_shop_day\")"}],
             "check": "supported"}
          ],
          "terms": {"hand-over": "The record in Parcel Point that a parcel was given to its customer. Shop Billing counts them."},
          "quiz": [
            {"type": "one", "level": 1, "from": "s2", "test": true, "question": "What does Shop Billing read from Parcel Point?", "options": ["The pick-up codes", "The hand-overs", "The customers’ emails", "The parcels’ content"], "answer": 1, "why": "Only the hand-overs: which shop, which day."},
            {"type": "one", "level": 2, "from": "s3", "question": "A customer collects three parcels with one code. How many fees does the shop pay?", "options": ["One", "Three", "None", "It depends on the code"], "answer": 1, "why": "Three parcels are three hand-overs, so three fees."}
          ],
          "open_questions": []
        }
      ],
      "weeks": [],
      "test": [
        {"type": "one", "level": 1, "from": "s2", "test": true, "lesson": "overview", "question": "What does Shop Billing read from Parcel Point?", "options": ["The pick-up codes", "The hand-overs", "The customers’ emails", "The parcels’ content"], "answer": 1, "why": "Only the hand-overs: which shop, which day."}
      ],
      "report": {
        "lessons": 1, "parts": 3, "parts_with_a_lesson": 3,
        "claims": 5, "supported": 5, "partly": 0, "wrong": 0, "not_found": 0,
        "unchecked": 0, "resolved": 0,
        "questions": 2, "questions_checked": 2, "questions_ok": 2,
        "open_questions": []
      }
    }
  ]
};
