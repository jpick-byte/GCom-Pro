"""Find a shared opening without moving existing appointments or sending invites."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")


def propose(window, busy, minutes=30, buffer=10):
    """Find the earliest slot. Inputs are timezone-aware pairs, end exclusive."""
    if minutes <= 0 or buffer < 0:
        raise ValueError("Check the meeting duration and buffer.")

    def utc(pair):
        start, end = pair
        if start.utcoffset() is None or end.utcoffset() is None:
            raise ValueError("Specify both time zones.")
        start, end = start.astimezone(timezone.utc), end.astimezone(timezone.utc)
        if end <= start:
            raise ValueError("An interval must have positive length.")
        return start, end

    cursor, close = utc(window)
    duration, gap = timedelta(minutes=minutes), timedelta(minutes=buffer)
    for start, end in sorted(utc(pair) for pair in busy):
        if cursor + duration <= start - gap:
            break
        cursor = max(cursor, end + gap)
    if cursor + duration <= close:
        return cursor.astimezone(window[0].tzinfo)
    return None


def report():
    day = datetime(2026, 11, 17, 9, tzinfo=ET)
    window = day, day.replace(hour=12)
    busy = [(day, day.replace(hour=10)), (day.replace(hour=10, minute=35), day.replace(hour=11))]
    for length in (30, 60):
        slot = propose(window, busy, minutes=length)
        action = f"Propose {slot:%H:%M %Z} for approval" if slot else "Ask for a wider window"
        yield f"{length} minutes | {action}"


if __name__ == "__main__":
    print(*report(), sep="\n")
