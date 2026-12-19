# ccstats — self-hosted Claude Code usage stats (badge firmware + server)
# Copyright (C) 2026 Zapador <zapador@zapador.net>
#
# This program is free software; you can redistribute it and/or modify it under
# the terms of version 2 of the GNU General Public License as published by the
# Free Software Foundation. See the LICENSE file for the full text.
#
# This program is distributed WITHOUT ANY WARRANTY; without even the implied
# warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

# Runtime user options (the /viewscreens _OPTS equivalent), backed by the
# persistent settings store. Accessors, not constants: a from-import of a
# value would freeze it at import time and the OPTIONS editors change these
# at runtime — screens call these at draw time instead.

import settings


def token_mode():
    return settings.get("token_mode")  # 'nocache' = input+output; 'all' = + cache


# The CLAUDE CODE avatar screen has two configurable info lines. Each can show a
# utilization bar (mine = accent1, the rival's = accent2), the daily
# tokens/prompts/words line, or nothing. Cycle order = AVATAR_LINE_MODES; the
# OPTIONS editor shows the AVATAR_LINE_LABELS text. Stored as avatar_line_1/_2.
AVATAR_LINE_MODES = ("my_session", "rival_session", "my_weekly", "rival_weekly",
                     "daily_stats", "none")
AVATAR_LINE_LABELS = {
    "my_session": "MY SESSION",
    "rival_session": "RIVAL SESSION",
    "my_weekly": "MY WEEKLY",
    "rival_weekly": "RIVAL WEEKLY",
    "daily_stats": "DAILY STATS",
    "none": "NONE",
}


def avatar_line(slot):
    return settings.get("avatar_line_%d" % slot)  # slot 1 or 2 -> AVATAR line mode


# Plans without a 5-hour session limit report no session bucket at all (the
# feed carries session: null while weekly still has a reading). A session bar
# could never fill there, so session-based displays fall back to weekly. The
# stored setting is left alone: the fallback is decided from the live feed at
# draw time and undoes itself if a session reading ever shows up.
def has_session_limit(limits):
    limits = limits or {}
    if (limits.get("session") or {}).get("utilization") is not None:
        return True
    return (limits.get("weekly") or {}).get("utilization") is None  # no data at all = unknown


def rival_limits(stats_payload):
    rival = (((stats_payload or {}).get("competition") or {}).get("peers") or [None])[0]
    return (rival or {}).get("limits") or {}


def effective_avatar_line(mode, stats_payload):
    """The mode actually drawn for a configured AVATAR line mode. With no
    session limit on my plan BOTH session lines show weekly (so the two bars
    stay comparable); a rival without one only moves the rival's line."""
    if mode not in ("my_session", "rival_session"):
        return mode
    if not has_session_limit((stats_payload or {}).get("limits")):
        return "my_weekly" if mode == "my_session" else "rival_weekly"
    if mode == "rival_session" and not has_session_limit(rival_limits(stats_payload)):
        return "rival_weekly"
    return mode


def stress_reading(limits):
    # (bucket name, utilization) driving the avatar's stress: session, or
    # weekly when the plan has no session limit
    limits = limits or {}
    bucket = "session" if has_session_limit(limits) else "weekly"
    return bucket, (limits.get(bucket) or {}).get("utilization")


def token_value(record):
    # tokVal(): resolve any record carrying token fields to one number per mode.
    if not record:
        return 0
    if token_mode() == "all":
        return record.get("tokens_total", 0)
    return record.get("tokens_input", 0) + record.get("tokens_output", 0)


def day_metric_key():
    # the per-day series field matching the token mode (daily_activity rows)
    return "tokens" if token_mode() == "all" else "tokens_io"
