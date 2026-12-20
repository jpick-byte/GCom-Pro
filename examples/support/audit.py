"""Replay fictional ticket histories at a specified reporting cutoff."""
import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")
SAMPLE = Path(__file__).with_name("events.csv")
CUTOFF = "2026-11-16T23:00:00-05:00"


def instant(value):
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError("Include a UTC offset for every event and cutoff.")
    return dt


@dataclass(frozen=True)
class Review:
    ticket: str
    subject: str
    reasons: tuple
    owner: str
    deadline: datetime

    @property
    def priority(self):
        return "Urgent" if len(self.reasons) >= 2 else "Review"


def score(history, cutoff):
    """Score one chronological history using only what the team knew then."""
    last = history[-1]
    if last["ticket_status"] not in {"Open", "On-hold"} or last["next_reply_from"] != "Team":
        return None
    promise, unanswered, transferred = None, 0, False
    for row in history:
        kind = row["event_type"]
        if kind == "Group handoff":
            transferred = True
        if row["visibility"] != "Public":
            continue
        if kind == "Agent reply":
            promise = instant(row["promised_reply_by_et"]) if row["promised_reply_by_et"] else None
            unanswered = 0
        elif kind == "Customer follow-up":
            unanswered += 1

    owner = last["reply_owner_after_event"].strip()
    reasons = []
    if promise and promise < cutoff:
        reasons.append("Missed promise")
    if unanswered >= 2:
        reasons.append("Repeat follow-ups")
    if transferred and not owner:
        reasons.append("No reply owner")
    if not reasons:
        return None
    tomorrow = cutoff.astimezone(EASTERN).date() + timedelta(days=1)
    due = datetime.combine(tomorrow, time(9 if len(reasons) > 1 else 11), EASTERN)
    return Review(last["ticket_id"], last["subject"], tuple(reasons),
                  owner or last["group_after_event"] + " Lead", due)


def audit(rows, cutoff):
    if cutoff.utcoffset() is None:
        raise ValueError("Use a cutoff with an explicit UTC offset.")
    histories = defaultdict(list)
    for row in rows:
        timestamp = instant(row["event_time_et"])
        if timestamp <= cutoff:
            histories[row["ticket_id"]].append((timestamp, row))
    queue = []
    for records in histories.values():
        records.sort(key=lambda pair: pair[0])
        result = score([row for _, row in records], cutoff)
        if result:
            queue.append(result)
    queue.sort(key=lambda item: (-len(item.reasons), item.ticket))
    return len(histories), queue


def sample():
    with SAMPLE.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def report(cutoff=CUTOFF):
    total, queue = audit(sample(), instant(cutoff))
    urgent = sum(item.priority == "Urgent" for item in queue)
    yield (f"{total} tickets | {urgent} urgent | {len(queue)-urgent} for review | "
           f"{total-len(queue)} with no alert")
    for item in queue:
        yield (f"{item.ticket}  {item.priority}  {item.owner}  "
               f"{item.deadline:%b %d, %H:%M %Z}  {', '.join(item.reasons)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cutoff", default=CUTOFF, help="ISO 8601 date and time with UTC offset")
    print(*report(parser.parse_args().cutoff), sep="\n")
