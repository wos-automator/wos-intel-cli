"""Persistent run state in ``state.json``: boss lock (TS-3.4), event hold (TS-5.2) and the
learned Bear Trap times (TS-6.6)."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from pathlib import Path
from typing import Any

from wos_intel.config import PolarConfig

log = logging.getLogger(__name__)


MINUTES_PER_DAY = 24 * 60


def parse_hhmm(text: str) -> time | None:
    """A daily time written ``HH:MM`` (24 h); ``None`` if it is not one."""
    try:
        return datetime.strptime(text, "%H:%M").time()
    except ValueError:
        return None


def hhmm(moment: datetime | time) -> str:
    return moment.strftime("%H:%M")


def day_distance(a: time, b: time) -> int:
    """Minutes between two daily times, measured around midnight."""
    delta = abs((a.hour - b.hour) * 60 + a.minute - b.minute) % MINUTES_PER_DAY
    return min(delta, MINUTES_PER_DAY - delta)


@dataclass(frozen=True)
class BearTrap:
    """A learned daily Bear Trap start (UTC, ``HH:MM``) and its windows in a row without it."""

    start: str
    misses: int = 0

    @property
    def time(self) -> time:
        parsed = parse_hhmm(self.start)
        assert parsed is not None, self.start
        return parsed


class BearState:
    """The Bear Trap times the hunt knows: configured and learned, with their misses (TS-6.6).

    The learned traps live in ``state.json`` through the store; the configured ones are never
    written and never forgotten.
    """

    def __init__(self, polar: PolarConfig, store: StateStore) -> None:
        self._polar = polar
        self._store = store
        self._configured: list[time] = []
        for text in (polar.bear_trap_1, polar.bear_trap_2):
            if not text:
                continue
            parsed = parse_hhmm(text)
            if parsed is None:
                log.warning("ignoring invalid Bear Trap time %r in the configuration", text)
            else:
                self._configured.append(parsed)

    @property
    def traps(self) -> list[BearTrap]:
        """The learned traps, as stored."""
        return self._store.bear_traps()

    def starts(self) -> list[time]:
        """Every known daily start: the configured ones, then the learned ones."""
        starts = list(self._configured)
        for trap in self.traps:
            if trap.time not in starts:
                starts.append(trap.time)
        return starts

    def window(self, now: datetime) -> datetime | None:
        """The trap start whose window holds ``now`` (lead before it, grace after it)."""
        lead = timedelta(minutes=self._polar.bear_trap_lead_minutes)
        grace = timedelta(minutes=self._polar.bear_trap_grace_minutes)
        for daily in self.starts():
            for day in (-1, 0, 1):
                start = datetime.combine(now.date() + timedelta(days=day), daily, tzinfo=now.tzinfo)
                if start - lead <= now < start + grace:
                    return start
        return None

    def grace_end(self, start: datetime) -> datetime:
        return start + timedelta(minutes=self._polar.bear_trap_grace_minutes)

    def learn(self, now: datetime, minutes_left: int) -> str | None:
        """Record the start of a running trap (now - duration + minutes left, to the minute).

        A start within ``bear_trap_same_minutes`` of a known time is that trap: a learned one
        takes the start and the count 0, a configured one stays as it is. Any other start is
        added. Returns the start if it was added or moved, else ``None``.
        """
        polar = self._polar
        moment = now - timedelta(minutes=polar.bear_trap_duration_minutes - minutes_left)
        moment = (moment + timedelta(seconds=30)).replace(second=0, microsecond=0)
        start = hhmm(moment)
        traps = self.traps
        known: list[tuple[int, int | None]] = [
            (day_distance(daily, moment.time()), None) for daily in self._configured
        ]
        known += [
            (day_distance(trap.time, moment.time()), index) for index, trap in enumerate(traps)
        ]
        distance, index = min(known, key=lambda item: item[0], default=(MINUTES_PER_DAY, None))
        if distance <= polar.bear_trap_same_minutes:
            if index is None or traps[index] == BearTrap(start):
                return None  # a configured time, or the learned one as it is
            moved = traps[index].start != start
            traps[index] = BearTrap(start)
            self._store.remember_bear_traps(traps)
            return start if moved else None
        self._store.remember_bear_traps([*traps, BearTrap(start)])
        return start

    def hit(self, start: datetime) -> None:
        """The trap of this start showed in its window: its count goes back to 0."""
        traps = self.traps
        changed = [BearTrap(trap.start) if trap.start == hhmm(start) else trap for trap in traps]
        if changed != traps:
            self._store.remember_bear_traps(changed)

    def miss(self, start: datetime) -> int | None:
        """The window of this start passed without the trap.

        Returns the misses in a row of the learned trap after this one (``bear_trap_max_misses``
        or more: it is forgotten), ``None`` for a configured time.
        """
        traps = self.traps
        for index, trap in enumerate(traps):
            if trap.start == hhmm(start):
                misses = trap.misses + 1
                if misses >= self._polar.bear_trap_max_misses:
                    del traps[index]
                else:
                    traps[index] = BearTrap(trap.start, misses)
                self._store.remember_bear_traps(traps)
                return misses
        return None


class StateStore:
    """Remembers until when the boss must not be attacked and rewards must not be claimed."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def _load(self) -> dict[str, Any]:
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as exc:
            log.warning("ignoring unreadable state file %s: %s", self._path, exc)
            return {}
        return data if isinstance(data, dict) else {}

    def boss_locked_until(self) -> datetime | None:
        boss = self._load().get("boss")
        if not isinstance(boss, dict):
            return None
        try:
            return datetime.fromisoformat(str(boss.get("locked_until")))
        except ValueError:
            log.warning("ignoring invalid boss lock in %s", self._path)
            return None

    def boss_locked(self, now: datetime) -> bool:
        until = self.boss_locked_until()
        return until is not None and now < until

    def lock_boss(self, now: datetime, cycle_seconds: float) -> datetime:
        """Lock the boss until the current refresh cycle ends; returns the end time."""
        until = now + timedelta(seconds=cycle_seconds)
        data = self._load()
        data["boss"] = {"attacked_at": now.isoformat(), "locked_until": until.isoformat()}
        self._save(data)
        return until

    def holding(self, now: datetime) -> bool:
        """True while rewards are held for the Flame and Fangs event that starts later."""
        event = self._load().get("event")
        if not isinstance(event, dict):
            return False
        try:
            until = datetime.fromisoformat(str(event.get("hold_until")))
        except ValueError:
            log.warning("ignoring invalid event hold in %s", self._path)
            return False
        return now < until

    def hold(self, until: datetime) -> None:
        """Claim nothing until the event starts at ``until``, also in later runs."""
        data = self._load()
        data["event"] = {"hold_until": until.isoformat(timespec="seconds")}
        self._save(data)

    def bear_traps(self) -> list[BearTrap]:
        """The learned Bear Traps with their miss counts; empty before the first one."""
        bear_trap = self._load().get("bear_trap")
        if not isinstance(bear_trap, dict) or not isinstance(bear_trap.get("traps"), list):
            return []
        traps: list[BearTrap] = []
        for entry in bear_trap["traps"]:
            start = entry.get("start") if isinstance(entry, dict) else None
            misses = entry.get("misses", 0) if isinstance(entry, dict) else None
            valid_start = isinstance(start, str) and parse_hhmm(start) is not None
            valid_misses = isinstance(misses, int) and not isinstance(misses, bool) and misses >= 0
            if valid_start and valid_misses:
                traps.append(BearTrap(str(start), int(misses)))  # type: ignore[arg-type]
            else:
                log.warning("ignoring invalid Bear Trap %r in %s", entry, self._path)
        return traps

    def remember_bear_traps(self, traps: list[BearTrap]) -> None:
        """Keep the learned Bear Traps for later runs (TS-6.6)."""
        data = self._load()
        data["bear_trap"] = {"traps": [{"start": t.start, "misses": t.misses} for t in traps]}
        self._save(data)

    def _save(self, data: dict[str, Any]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_suffix(self._path.suffix + ".tmp")
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, self._path)
