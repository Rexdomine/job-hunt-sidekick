#!/usr/bin/env python3
"""Keeps the job tracker (a CSV file) tidy. Standard library only, no network.

  tracker.py FILE init
  tracker.py FILE add --company "Acme" --role "Nurse" [--status shortlisted] [--link ...]
  tracker.py FILE check --company "Acme" [--role "Nurse"]
  tracker.py FILE update --company "Acme" --role "Nurse" --status applied [--note "..."]
  tracker.py FILE followup --company "Acme" --role "Nurse"
  tracker.py FILE due
  tracker.py FILE summary

Put --today YYYY-MM-DD before the command to use the person's own date:
  tracker.py FILE --today 2030-01-31 due

Text copied from a job post belongs in JSON, not on the command line, where
quotes and symbols can go wrong. Write {"company": "...", "role": "..."} to a
file and pass it with --json FILE (or --json - to read standard input).
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import tempfile
import time
import unicodedata

COLUMNS = [
    "date_added", "company", "role", "location", "link", "source", "fit",
    "status", "date_applied", "last_contact", "last_update", "follow_ups", "deadline",
    "next_step", "contact", "cv_file", "notes",
]
FIELDS = ["location", "link", "source", "fit", "deadline", "next_step", "contact", "cv_file"]
OPEN = ["shortlisted", "drafted", "applied", "interview", "offer"]
FINAL = ["hired", "rejected", "no_response", "offer_declined", "withdrawn", "skipped"]
STATUSES = OPEN + FINAL
FOLLOW_UP_AFTER_DAYS = 10
MAX_FOLLOW_UPS = 2
DEADLINE_WARNING_DAYS = 7


class TrackerError(Exception):
    pass


def key(text):
    """Compare names without case, accents, punctuation or a legal ending."""
    kept = []
    for char in unicodedata.normalize("NFKD", (text or "").casefold()):
        if unicodedata.combining(char) and kept and unicodedata.name(kept[-1], "").startswith(("LATIN", "GREEK", "CYRILLIC")):
            continue  # an accent; in other scripts these marks change the word
        kept.append(char)
    text = unicodedata.normalize("NFC", "".join(kept))
    text = "".join(c if c in "+#" or unicodedata.category(c)[0] in "LMN" else " " for c in text)
    text = " ".join(text.split())
    shorter = re.sub(r"\b(inc|ltd|limited|llc|plc|gmbh|corp|corporation)$", "", text).strip()
    return shorter or text


def safe(value):
    """Keep text from job posts on one line and stop spreadsheets running it."""
    value = "".join(" " if unicodedata.category(c) == "Cc" else c for c in str(value or ""))
    value = " ".join(value.split())
    return "'" + value if value[:1] in ("=", "+", "-", "@") else value


def parse_date(value):
    try:
        return dt.date.fromisoformat((value or "").strip())
    except ValueError:
        return None


def load(path):
    if not os.path.exists(path):
        raise TrackerError(f"No tracker at {path}. Run init first.")
    csv.field_size_limit(10_000_000)
    with open(path, newline="", encoding="utf-8-sig") as handle:
        first = handle.readline()
        handle.seek(0)
        # Some spreadsheet programs save with semicolons.
        reader = csv.DictReader(handle, delimiter=";" if first.count(";") > first.count(",") else ",")
        missing = [c for c in ("company", "role", "status") if c not in (reader.fieldnames or [])]
        if missing:
            raise TrackerError("This file is not a tracker, missing: " + ", ".join(missing))
        extra = [c for c in reader.fieldnames if c and c not in COLUMNS]
        rows = []
        for row in reader:
            if None in row:
                raise TrackerError(f"Row for {row.get('company')!r} has too many cells. Fix it by hand first.")
            row = {c: (row.get(c) or "") for c in COLUMNS + extra}
            if not any(row.values()):
                continue
            row["status"] = "_".join(row["status"].lower().split())
            rows.append(row)
    return rows, COLUMNS + extra


def save(path, rows, columns):
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", newline="", encoding="utf-8-sig") as out:
            writer = csv.DictWriter(out, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temp, path)
    except BaseException:
        if os.path.exists(temp):
            os.unlink(temp)
        raise


def find(rows, company, role=None):
    return [r for r in rows if key(r["company"]) == key(company)
            and (role is None or key(r["role"]) == key(role))]


def one(rows, args):
    matches = find(rows, args.company, args.role)
    if not matches:
        raise TrackerError(f"Not in the tracker: {args.company}, {args.role}")
    if len(matches) > 1:
        link = getattr(args, "link", None)
        matches = [r for r in matches if link and r["link"] == safe(link)]
    if len(matches) != 1:
        raise TrackerError(f"More than one row fits {args.company}, {args.role}. Add its --link to pick one.")
    return matches[0]


def line(row):
    parts = [row["company"], row["role"], row["status"]]
    if row["date_applied"]:
        parts.append("applied " + row["date_applied"])
    if row["next_step"]:
        parts.append("next: " + row["next_step"])
    return " | ".join(parts)


def set_fields(row, args):
    for field in FIELDS:
        value = getattr(args, field, None)
        if value is None:
            continue
        if field == "deadline" and value:
            if not parse_date(value):
                raise TrackerError("Write the deadline as YYYY-MM-DD.")
            value = str(parse_date(value))
        row[field] = safe(value)


def add_note(row, note, today):
    if note:
        row["notes"] = safe("; ".join(x for x in (row["notes"], f"{today}: {note}") if x))


def cmd_add(rows, args, today):
    if not key(args.company) or not key(args.role):
        raise TrackerError("Company and role are both needed.")
    same = find(rows, args.company, args.role)
    if same:
        different = args.link and all(r["link"] and r["link"] != safe(args.link) for r in same)
        if not (args.allow_duplicate and different):
            hint = " If it's a separate opening, add --allow-duplicate." if different else ""
            raise TrackerError(f"Already in the tracker: {line(same[0])}.{hint}")
    others = [r for r in find(rows, args.company) if r["status"] in ("applied", "interview", "offer")]
    row = dict.fromkeys(COLUMNS, "")
    row.update(date_added=str(today), last_update=str(today), follow_ups="0",
               company=safe(args.company), role=safe(args.role), status=args.status)
    if args.status == "applied":
        row["date_applied"] = row["last_contact"] = str(today)
    set_fields(row, args)
    add_note(row, args.note, today)
    rows.append(row)
    return ["Added: " + line(row)] + ["Note: already in progress at this company: " + line(o) for o in others]


def cmd_update(rows, args, today):
    row = one(rows, args)
    if args.status:
        if row["status"] in FINAL and args.status in OPEN and not args.reopen:
            raise TrackerError(f"This one is closed ({row['status']}). Add --reopen if that is right.")
        if args.status == "applied" and (args.reopen or not row["date_applied"]):
            row["date_applied"] = str(today)
            row["follow_ups"] = "0"
            row["deadline"] = row["next_step"] = ""  # these were about getting it sent
        if args.status != row["status"]:
            row["last_contact"] = str(today)
        row["status"] = args.status
    if args.heard:
        row["last_contact"] = str(today)
    set_fields(row, args)
    add_note(row, args.note, today)
    row["last_update"] = str(today)
    return ["Updated: " + line(row)]


def count(row):
    return int(row["follow_ups"]) if row["follow_ups"].strip().isdigit() else 0


def cmd_followup(rows, args, today):
    row = one(rows, args)
    if row["status"] not in ("applied", "interview"):
        raise TrackerError(f"No follow-up for a role that is {row['status']}.")
    if count(row) >= MAX_FOLLOW_UPS:
        raise TrackerError(f"{MAX_FOLLOW_UPS} follow-ups already went out. Leave it there.")
    row["follow_ups"] = str(count(row) + 1)
    row["last_contact"] = row["last_update"] = str(today)
    add_note(row, "followed up", today)
    return [f"Logged follow-up {row['follow_ups']} of {MAX_FOLLOW_UPS}: " + line(row)]


def cmd_check(rows, args, today):
    matches = find(rows, args.company, args.role)
    return ["Found: " + line(r) for r in matches] or ["New: not in the tracker."]


def cmd_due(rows, args, today):
    out = []
    for row in rows:
        if row["status"] not in OPEN:
            continue
        text = line(row)
        deadline = parse_date(row["deadline"])
        if row["deadline"] and not deadline:
            out.append((4, f"CHECK DEADLINE, not readable: {text}"))
        # After applying, the closing date of the advert no longer matters, but a test or reply date does.
        waiting_on_us = row["status"] != "applied" or row["next_step"]
        if deadline and waiting_on_us:
            left = (deadline - today).days
            if left < 0:
                out.append((0, f"DEADLINE PASSED {deadline}: {text}"))
            elif left <= DEADLINE_WARNING_DAYS:
                out.append((1, f"DEADLINE in {left} days ({deadline}): {text}"))
        if row["status"] in ("interview", "offer") or (row["status"] == "applied" and row["next_step"]):
            out.append((2, f"NEXT STEP: {text}"))
        if row["status"] == "applied":
            last = parse_date(row["last_contact"]) or parse_date(row["date_applied"])
            if last is None:
                out.append((4, f"CHECK DATE, none readable: {text}"))
                continue
            quiet = (today - last).days
            if quiet >= FOLLOW_UP_AFTER_DAYS and count(row) < MAX_FOLLOW_UPS:
                out.append((3, f"FOLLOW UP, quiet {quiet} days, {count(row)} sent: {text}"))
            elif quiet >= FOLLOW_UP_AFTER_DAYS:
                out.append((4, f"ASK ABOUT CLOSING, quiet {quiet} days after {MAX_FOLLOW_UPS} follow-ups: {text}"))
    return [text for _, text in sorted(out)] or ["Nothing is due."]


def cmd_summary(rows, args, today):
    out = [f"{len(rows)} roles in the tracker"]
    for status in STATUSES:
        number = sum(r["status"] == status for r in rows)
        if number:
            out.append(f"{status}: {number}")
    unknown = sorted({r["status"] for r in rows} - set(STATUSES))
    if unknown:
        out.append("Unknown statuses to fix: " + ", ".join(repr(u) for u in unknown))
    return out


class Lock:
    """Lets one run change the file at a time, so none overwrites another."""

    def __init__(self, path):
        self.path = path + ".lock"

    def __enter__(self):
        for _ in range(200):
            try:
                os.close(os.open(self.path, os.O_CREAT | os.O_EXCL))
                return self
            except FileExistsError:
                try:
                    if time.time() - os.path.getmtime(self.path) > 60:
                        os.unlink(self.path)
                        continue
                except OSError:
                    pass
                time.sleep(0.1)
        raise TrackerError("The tracker is busy. If nothing else is using it, delete " + self.path)

    def __exit__(self, *_):
        try:
            os.unlink(self.path)
        except OSError:
            pass


def read_json(args):
    """Fill in company, role and the other fields from a JSON object."""
    if not getattr(args, "json", None):
        return
    if args.json == "-":
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    else:
        with open(args.json, encoding="utf-8-sig") as handle:
            data = json.load(handle)
    if not isinstance(data, dict):
        raise TrackerError("The JSON must be one object with fields such as company and role.")
    for name, value in data.items():
        if name not in ["company", "role", "note", "status"] + FIELDS or not hasattr(args, name):
            raise TrackerError(f"Not a field for this command: {name}")
        if name == "status" and value not in STATUSES:
            raise TrackerError("Status must be one of: " + ", ".join(STATUSES))
        if value is not None:
            setattr(args, name, str(value))


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file")
    parser.add_argument("--today", help="YYYY-MM-DD, the person's own date")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("due")
    commands.add_parser("summary")
    for name in ("add", "update", "check", "followup"):
        sub = commands.add_parser(name)
        sub.add_argument("--company")
        sub.add_argument("--role")
        sub.add_argument("--json", metavar="FILE")
        if name in ("add", "update"):
            sub.add_argument("--status", choices=STATUSES, default="shortlisted" if name == "add" else None)
            sub.add_argument("--note")
            for field in FIELDS:
                sub.add_argument("--" + field.replace("_", "-"))
        if name == "add":
            sub.add_argument("--allow-duplicate", action="store_true")
        if name == "followup":
            sub.add_argument("--link")
        if name == "update":
            sub.add_argument("--reopen", action="store_true")
            sub.add_argument("--heard", action="store_true", help="the employer replied today")
    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    commands = {"add": cmd_add, "update": cmd_update, "check": cmd_check,
                "followup": cmd_followup, "due": cmd_due, "summary": cmd_summary}
    changes = args.command in ("add", "update", "followup")
    try:
        today = parse_date(args.today) if args.today else dt.date.today()
        if today is None:
            raise TrackerError("Write --today as YYYY-MM-DD.")
        if args.command == "init":
            if os.path.exists(args.file):
                raise TrackerError("A tracker is already there, so it was left alone.")
            save(args.file, [], COLUMNS)
            print("Tracker ready: " + args.file)
            return 0
        read_json(args)
        if hasattr(args, "company") and not args.company:
            raise TrackerError("Say which company.")
        if changes and not args.role:
            raise TrackerError("Say which role.")
        if not changes:
            print("\n".join(commands[args.command](load(args.file)[0], args, today)))
            return 0
        if not os.path.exists(args.file):
            raise TrackerError(f"No tracker at {args.file}. Run init first.")
        with Lock(args.file):
            rows, columns = load(args.file)
            out = commands[args.command](rows, args, today)
            save(args.file, [{c: r.get(c, "") for c in columns} for r in rows], columns)
        print("\n".join(out))
        return 0
    except UnicodeDecodeError:
        print("Stopped: this file isn't saved as UTF-8. Save it again as 'CSV UTF-8'.", file=sys.stderr)
        return 1
    except (TrackerError, OSError, UnicodeError, csv.Error, json.JSONDecodeError) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
