# Parcel Point: the truth sheet

An invented project for the mockup. Later it is written as a real small repo
for the tool's own tests, with these facts planted in it.

## What it is

A small system for a shop where customers pick up parcels with a code.

## Parts

| Group | Part | What it does | Files |
|---|---|---|---|
| What people see | Shop page | The customer types a code and sees if the parcel is ready | `site/pickup.html`, `site/pickup.js` |
| What people see | Counter app | The shop assistant registers parcels and hands them over | `counter/` |
| The middle | API | The one door to the data. Every screen asks it | `api/routes/` |
| The middle | Code maker | Makes a pick-up code and checks one | `api/codes.py` |
| The middle | Queue | The waiting line of messages to send (new in week 1) | `workers/queue.py` |
| The middle | Notifier | Sends the customer the code by text or email | `workers/notifier.py` |
| Behind | Database | Parcels, code fingerprints, hand-overs | `db/schema.sql` |
| Behind | Night job | At 02:00 removes parcels whose code ran out | `jobs/night.py` |

## Rules

| # | Rule | Why | Where |
|---|---|---|---|
| 1 | A code works for 7 days (10 from week 2) | The shop's shelf is small | `docs/decisions/001-code-lifetime.md` |
| 2 | A code is never written to a log. The database keeps only its fingerprint | Anyone who reads a log could collect a parcel | `docs/decisions/002-codes-are-secrets.md` |
| 3 | Only the Night job deletes | One place to look when something is gone | `docs/decisions/003-one-deleter.md` |

## Facts

1. Every screen reaches the data through the API and nothing else.
2. The Code maker makes a code of 8 characters (6 before week 1).
3. A code has no 0, O, 1 or I, because people read them wrong.
4. The database stores a code's fingerprint, never the code.
5. A code works for 7 days (10 from week 2).
6. The API puts a message in the Queue; it does not send anything itself.
7. The Notifier takes messages from the Queue and tries up to 3 times.
8. A message that fails 3 times is marked failed and shown in the Counter app.
9. The Night job runs at 02:00.
10. The Night job is the only code that deletes rows.
11. A removed parcel is reported to the shop to send back.
12. A hand-over is recorded with the assistant and the time.
13. The Shop page shows "ready" or "not yet" and never the parcel's content.
14. From week 2 the Counter app hands over several parcels of one customer at once.
15. Shop Billing, another team's product, reads the hand-overs to make the shop's invoice.

## Changes

**Week 1.** The Notifier sends through the new Queue and tries up to 3 times.
Codes grew from 6 to 8 characters.

**Week 2.** The Counter app hands over several parcels at once. Rule 1 changed
from 7 to 10 days.

## A second product

**Shop Billing** (another team): counts the hand-overs per shop each month,
makes the invoice and sends a payment link. Parts: Usage counter, Invoice
maker, Payment link.
