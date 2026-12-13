#!/usr/bin/env python3
"""Decide whether a scheduled run should build a brief now.

GitHub starts scheduled runs at unpredictable times (observed: anywhere from 3 a.m. to 10 p.m. Central), so there is
no time window. Instead the workflow is scheduled several times a day and each run asks one question:
"has a brief already been made today (Central time)?". The first run after 6 a.m. Central that finds the answer
"no" builds it; every later run that day stops here in a few seconds. Sundays are skipped.

  gate.py EVENT [--latest data/latest.json] [--now 2026-11-13T12:54:00+00:00]
Prints run=true|false for $GITHUB_OUTPUT. A manual run (workflow_dispatch) always goes ahead.
"""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
EARLIEST_HOUR = 6  # Central; before this the previous day's closes are still being posted


def last_brief_day(latest_path):
    """Central-time date on which the current data/latest.json was generated (None if unreadable)."""
    try:
        d = json.loads(Path(latest_path).read_text(encoding="utf-8"))
        ts = dt.datetime.fromisoformat(d["generated_at"].replace("Z", "+00:00"))
        return ts.astimezone(CT).date()
    except Exception:  # noqa: BLE001
        return None


def decide(event, now, last_day):
    if event != "schedule":
        return True
    ct = now.astimezone(CT)
    if ct.weekday() == 6 or ct.hour < EARLIEST_HOUR:
        return False
    return last_day is None or last_day < ct.date()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = lambda k, default: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else default  # noqa: E731
    now = dt.datetime.now(dt.timezone.utc)
    if "--now" in sys.argv:
        now = dt.datetime.fromisoformat(opt("--now", ""))
        args = [a for a in args if a != opt("--now", "")]
    latest = opt("--latest", "data/latest.json")
    args = [a for a in args if a != latest]
    event = (args + [""])[0]
    print(f"run={str(decide(event, now, last_brief_day(latest))).lower()}")
