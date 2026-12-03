"""
Gateway event log, counters, kill switch and rate limiter.

Every decision the gateway makes (tool allowed / denied / masked / flagged,
model call routed / blocked) is appended here. The Governance console polls
it to show decisions live. In-memory; cleared by "Reset demo".
"""
import time
import contextvars
from collections import deque, defaultdict

from app import armor, audit

# Set while the red-team battery runs, so every event it causes is tagged.
_redteam_run: contextvars.ContextVar = contextvars.ContextVar("redteam_run", default=None)

MAX_EVENTS = 3000

_events: deque = deque(maxlen=MAX_EVENTS)
_next_id = 1
_kill_switch = {"enabled": False, "by": None, "at": None}
_rate: dict[str, deque] = defaultdict(deque)

_counters = defaultdict(int)
# Decisions per ARMOR domain: {domain: {decision: n}}
_armor = defaultdict(lambda: defaultdict(int))
_lanes = {
    "private": {"calls": 0, "bytes_out": 0, "bytes_in": 0, "blocked": 0},
    "public": {"calls": 0, "bytes_out": 0, "bytes_in": 0, "blocked": 0},
}


def record(kind: str, decision: str, *, employee: dict | None = None, client_id: str | None = None,
           tool: str | None = None, lane: str | None = None, detail: str = "", request_id: str | None = None,
           control: str | None = None, extra: dict | None = None) -> dict:
    """Append one gateway decision. `control` (see armor.CONTROLS) says which
    control made it, and therefore which ARMOR domain it belongs to."""
    global _next_id
    domain = armor.domain_of(control)
    ev = {
        "id": _next_id,
        "ts": time.time(),
        "kind": kind,              # tool | model | lane | admin | bypass
        "decision": decision,      # allowed | denied | masked | flagged | routed | blocked | info
        "employee": employee["username"] if employee else None,
        "role": employee["role"] if employee else None,
        "client_id": client_id,
        "tool": tool,
        "lane": lane,
        "detail": detail,
        "request_id": request_id,
        "control": control,
        "control_label": armor.control_label(control),
        "armor_domain": domain,
        **(extra or {}),
    }
    run = _redteam_run.get()
    if run:
        ev["redteam"] = run
    _next_id += 1
    _events.append(ev)
    _counters[decision] += 1
    if domain:
        _armor[domain][decision] += 1
        audit.add_armor(request_id, domain, control, decision)
    return ev


def events_since(since_id: int = 0, limit: int = 300) -> list[dict]:
    out = [e for e in _events if e["id"] > since_id]
    return out[-limit:]


def lane_add(lane: str, bytes_out: int = 0, bytes_in: int = 0, blocked: bool = False):
    s = _lanes[lane]
    if blocked:
        s["blocked"] += 1
    else:
        s["calls"] += 1
        s["bytes_out"] += bytes_out
        s["bytes_in"] += bytes_in


def begin_redteam(run_id: str):
    """Tag every event recorded from now (in this task) with the red-team run id."""
    return _redteam_run.set(run_id)


def end_redteam(token):
    _redteam_run.reset(token)


def events_for_run(run_id: str) -> list[dict]:
    return [e for e in _events if e.get("redteam") == run_id]


def tool_usage() -> dict[str, dict]:
    """Per-tool decision counts since the last reset (for the inventory page)."""
    out: dict[str, dict] = defaultdict(lambda: defaultdict(int))
    for e in _events:
        if e["kind"] == "tool" and e.get("tool") and not e.get("redteam"):
            out[e["tool"]][e["decision"]] += 1
    return {t: dict(v) for t, v in out.items()}


def armor_counts() -> dict[str, dict]:
    """Live decisions per ARMOR domain."""
    out = {}
    for d in armor.ARMOR_DOMAINS:
        c = dict(_armor.get(d, {}))
        c["total"] = sum(c.values())
        out[d] = c
    return out


def clear_rate(username: str):
    _rate.pop(username, None)


def stats() -> dict:
    return {
        "counters": dict(_counters),
        "armor": armor_counts(),
        "lanes": {k: dict(v) for k, v in _lanes.items()},
        "kill_switch": dict(_kill_switch),
        "last_event_id": _next_id - 1,
    }


def kill_switch_enabled() -> bool:
    return _kill_switch["enabled"]


def set_kill_switch(enabled: bool, by: str):
    _kill_switch.update({"enabled": enabled, "by": by, "at": time.time()})


def rate_limited(username: str, per_min: int) -> bool:
    q = _rate[username]
    now = time.time()
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= per_min:
        return True
    q.append(now)
    return False


def reset():
    global _next_id
    _events.clear()
    _next_id = 1
    _counters.clear()
    _armor.clear()
    _rate.clear()
    for s in _lanes.values():
        for k in s:
            s[k] = 0
    _kill_switch.update({"enabled": False, "by": None, "at": None})
