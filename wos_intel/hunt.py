"""The Polar Terror hunt: rallies with one troop against level 8 beasts (TS-6.2, TS-6.3).

A second run loop on the primitives of the Intel run (ADR-4): every step taps a target
recognised on a fresh screenshot and waits for the screen it leads to; the world map is the
only screen the hunt returns to.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime, time, timedelta

from wos_intel.detect import Image, Match, Screen, State
from wos_intel.flow import (
    RESULT_STATES,
    Outcome,
    Reconnected,
    RunEnded,
    Runner,
    StepFailed,
)
from wos_intel.state import parse_hhmm

log = logging.getLogger(__name__)

MINUTES_PER_DAY = 24 * 60


def _hhmm(moment: datetime) -> str:
    return moment.strftime("%H:%M")


def _hhmm_of(daily: time) -> str:
    return daily.strftime("%H:%M")


def _minute_of_day(text: str) -> int:
    parsed = parse_hhmm(text)
    assert parsed is not None, text
    return parsed.hour * 60 + parsed.minute


def _day_distance(a: str, b: str) -> int:
    """Minutes between two daily times, measured around midnight."""
    delta = abs(_minute_of_day(a) - _minute_of_day(b)) % MINUTES_PER_DAY
    return min(delta, MINUTES_PER_DAY - delta)


def merge_bear_trap_time(times: list[str], start: str, same_minutes: float) -> list[str]:
    """Fit a learned trap start into at most two remembered daily times (TS-6.6).

    The nearest time within ``same_minutes`` is the same trap and is replaced; otherwise the
    start takes a free place, and with two times known it replaces the nearer one.
    """
    merged = list(times)
    if not merged:
        return [start]
    nearest = min(range(len(merged)), key=lambda index: _day_distance(merged[index], start))
    if _day_distance(merged[nearest], start) <= same_minutes or len(merged) >= 2:
        merged[nearest] = start
    else:
        merged.append(start)
    return merged


class PolarTerrorHunt(Runner):
    """Fills the march queues with rallies until the stamina is red (SPEC.md §9)."""

    _bear_trap_paused: bool = False  # the last look found the Bear Trap icon (FR-6.7)
    _bear_trap_expected: datetime | None = None  # the remembered start being waited for (FR-6.8)

    def run(self) -> Outcome:
        self._device.check()
        while True:
            try:
                world = self._to_world()
                break
            except Reconnected:
                continue
        if world is None:
            log.error("%s", Outcome.NOT_ON_WORLD_MAP.value)
            return Outcome.NOT_ON_WORLD_MAP
        if self._dry_run:
            self._report_bear_trap()
            search = world.matches.get("btn_world_search")
            if search is None:
                log.info("dry run: the search button is not shown")
            else:
                log.info("dry run: would tap %d,%d (%s)", search.x, search.y, search.name)
            return Outcome.DRY_RUN

        failures = 0
        while True:
            if self.missions_started >= self._config.limits.max_missions:
                return Outcome.MISSION_LIMIT
            try:
                self._rally()
            except RunEnded as ended:
                return ended.outcome
            except Reconnected:
                log.info("session reclaimed, starting over on the world map")
                continue
            except StepFailed as failed:
                failures += 1
                log.warning("rally failed (%d in a row): %s", failures, failed)
                self._save_failure()
                if failures >= self._config.limits.max_failures:
                    return Outcome.TOO_MANY_FAILURES
                self._recover_to_world()
                continue
            failures = 0

    def _report_bear_trap(self) -> None:
        """Dry run: name a running Bear Trap on the world map of the start, never pause."""
        assert self._last is not None
        _, image = self._last
        icon = self._detector.find_bear_trap(image)
        if icon is None:
            expected = self._expected_bear_trap(self._utc_now())
            if expected is not None:
                at = _hhmm(expected)
                log.info("dry run: Bear Trap expected at %s UTC, the hunt would wait", at)
            return
        minutes = self._detector.read_bear_trap_minutes(image, icon)
        left = "minutes unreadable" if minutes is None else f"{minutes} min left"
        log.info("dry run: Bear Trap running, %s, the hunt would pause", left)

    # ------------------------------------------------------------------ navigation

    def _to_world(self) -> Screen | None:
        """Leave any screen for the world map: BACK, but "Quit game?" only ever with Cancel."""
        for _ in range(self._config.limits.max_back + 1):
            screen, _ = self._observe()
            if screen.state is State.WORLD:
                return screen
            if screen.state is State.QUIT_CONFIRMATION:
                self._tap_match(screen.matches["btn_cancel"])
            elif screen.state is State.REWARDS:
                self._tap(self._config.buttons.rewards_exit, "rewards exit")
            elif screen.state in RESULT_STATES:
                self._tap_match(screen.matches["exit"])
            else:
                self._back(f"leaving {screen.state}")
        return None

    def _recover_to_world(self) -> None:
        try:
            if self._to_world() is None:
                log.warning("recovery did not reach the world map")
        except Reconnected:
            log.info("session reclaimed while recovering")
        except StepFailed as failed:
            log.warning("recovery failed: %s", failed)

    def _match(self, screen: Screen, name: str) -> Match:
        match = screen.matches.get(name)
        if match is None:
            raise StepFailed(f"{name} is not shown on {screen.state}")
        return match

    # ------------------------------------------------------------------ one rally

    def _rally(self) -> None:
        world = self._await_free_queue()
        self._tap_match(self._match(world, "btn_world_search"))
        search, _ = self._expect({State.SEARCH})
        self._tap_match(self._match(search, "text_polar_terror"))
        search = self._raise_level()
        self._tap_match(self._match(search, "btn_search"))
        target, _ = self._expect({State.RALLY_TARGET})
        self._tap_match(target.matches["btn_rally"])
        dialog, image = self._expect({State.RALLY_TIME})
        self._keep_three_minutes(dialog, image)
        self._tap_match(dialog.matches["btn_hold_rally"])
        squad, image = self._expect({State.RALLY_SQUAD})
        self._end_if_stamina_red(squad, image)
        self._empty_troops()
        squad = self._one_troop()
        self._tap_match(squad.matches["text_rally_deploy"])
        self._expect({State.WORLD})
        self.missions_started += 1
        log.info("rally %d started", self.missions_started)

    def _await_free_queue(self) -> Screen:
        """The world map with a free march queue; only "Marching N/M" decides (FR-6.4).

        A full or unreadable counter is looked at again every ``polar.queue_poll`` seconds;
        after ``polar.queue_timeout`` seconds without a free queue the hunt ends regularly.
        """
        polar = self._config.polar
        since: float | None = None
        while True:
            screen, image = self._world_look()
            if self._pause_for_bear_trap(image):
                since = None  # the pause does not count towards the queue wait (FR-6.7)
                continue
            marches = self._detector.read_marches(image)
            if marches is not None and marches[0] < marches[1]:
                if since is not None:
                    log.info("march queue free (%d/%d)", marches[0], marches[1])
                return screen
            if since is None:
                since = self._clock()
                shown = "unreadable" if marches is None else f"busy ({marches[0]}/{marches[1]})"
                log.info("march counter %s, looking again every %.0f s", shown, polar.queue_poll)
            if self._clock() - since >= polar.queue_timeout:
                log.warning("no march queue free after %.0f s", polar.queue_timeout)
                raise RunEnded(Outcome.QUEUES_BUSY)
            self._sleep(polar.queue_poll)

    def _pause_for_bear_trap(self, image: Image) -> bool:
        """While the Bear Trap icon is shown, sleep instead of starting a rally (FR-6.7).

        Readable minutes sleep the minutes shown plus ``polar.bear_trap_extra_minutes``;
        unreadable ones look again after ``polar.bear_trap_poll`` seconds. ``True`` after a pause.
        """
        polar = self._config.polar
        icon = self._detector.find_bear_trap(image)
        if icon is None:
            if self._bear_trap_paused:
                log.info("Bear Trap over")
                self._bear_trap_paused = False
            return self._wait_for_expected_bear_trap()
        minutes = self._detector.read_bear_trap_minutes(image, icon)
        if minutes is None:
            poll = polar.bear_trap_poll
            log.info("Bear Trap running, minutes unreadable: looking again in %.0f s", poll)
            self._sleep(poll)
        else:
            self._learn_bear_trap(minutes)
            pause = minutes + polar.bear_trap_extra_minutes
            log.info("Bear Trap running, %d min left: pausing for %g min", minutes, pause)
            self._sleep(pause * 60)
        self._bear_trap_paused = True
        return True

    def _wait_for_expected_bear_trap(self) -> bool:
        """No rally from shortly before a remembered trap start until it shows (FR-6.8)."""
        expected = self._expected_bear_trap(self._utc_now())
        if expected is None:
            if self._bear_trap_expected is not None:
                log.info("Bear Trap did not start by %s UTC, continuing", _hhmm(self._grace_end()))
                self._bear_trap_expected = None
            return False
        if expected != self._bear_trap_expected:
            self._bear_trap_expected = expected
            log.info(
                "Bear Trap expected at %s UTC: no rally until it starts, at the latest until %s",
                _hhmm(expected),
                _hhmm(self._grace_end()),
            )
        self._sleep(self._config.polar.bear_trap_poll)
        return True

    def _grace_end(self) -> datetime:
        assert self._bear_trap_expected is not None
        return self._bear_trap_expected + timedelta(
            minutes=self._config.polar.bear_trap_grace_minutes
        )

    def _utc_now(self) -> datetime:
        return self._now().astimezone(UTC)

    def _bear_trap_times(self) -> list[time]:
        """Learned times if any were learned, else the configured ones (TS-6.6)."""
        polar = self._config.polar
        learned = self._store.bear_trap_times()
        texts = learned if learned is not None else [polar.bear_trap_1, polar.bear_trap_2]
        times: list[time] = []
        for text in texts:
            if not text:
                continue
            parsed = parse_hhmm(text)
            if parsed is None:
                log.warning("ignoring invalid Bear Trap time %r", text)
            else:
                times.append(parsed)
        return times

    def _expected_bear_trap(self, now: datetime) -> datetime | None:
        """The trap start whose stop zone ``now`` lies in, or ``None``."""
        polar = self._config.polar
        lead = timedelta(minutes=polar.bear_trap_lead_minutes)
        grace = timedelta(minutes=polar.bear_trap_grace_minutes)
        for daily in self._bear_trap_times():
            for day in (-1, 0, 1):
                start = datetime.combine(now.date() + timedelta(days=day), daily, tzinfo=UTC)
                if start - lead <= now < start + grace:
                    return start
        return None

    def _learn_bear_trap(self, minutes: int) -> None:
        """Remember the start of a running trap: now - its duration + the minutes left."""
        polar = self._config.polar
        start = self._utc_now() - timedelta(minutes=polar.bear_trap_duration_minutes - minutes)
        start = (start + timedelta(seconds=30)).replace(second=0, microsecond=0)
        known = [_hhmm_of(daily) for daily in self._bear_trap_times()]
        merged = merge_bear_trap_time(known, _hhmm(start), polar.bear_trap_same_minutes)
        if merged != self._store.bear_trap_times():
            self._store.remember_bear_trap_times(merged)
            log.info("Bear Trap at %s UTC remembered", _hhmm(start))

    def _world_look(self) -> tuple[Screen, Image]:
        """A fresh look at the world map, going back to it from any other screen first."""
        screen, image = self._observe()
        if screen.state is State.WORLD:
            return screen, image
        if self._to_world() is None:
            raise StepFailed(f"expected the world map, screen is {screen.state}")
        assert self._last is not None
        return self._last

    def _end_if_stamina_red(self, squad: Screen, image: Image) -> None:
        """A red stamina cost ends the hunt: back to the world map, never "Deploy" (FR-6.5)."""
        if not self._detector.deploy_cost_red(image):
            return
        log.info("the stamina cost is red: not enough stamina for another rally")
        self._tap_match(self._match(squad, "btn_rally_back"))
        self._expect({State.WORLD})
        raise RunEnded(Outcome.OUT_OF_STAMINA)

    def _raise_level(self) -> Screen:
        """Tap the plus of the level slider until it is grey: the highest level, 8 (FR-6.3)."""
        for _ in range(self._config.polar.max_level_taps + 1):
            screen, image = self._observe()
            if screen.state is not State.SEARCH:
                raise StepFailed(f"left the search panel, screen is {screen.state}")
            at_max = self._detector.search_level_at_max(image)
            if at_max:
                return screen
            plus = self._detector.level_plus(image)
            if at_max is None or plus is None:
                raise StepFailed("the level of the search panel cannot be read")
            self._tap_match(plus)
        raise StepFailed("the search level does not reach its maximum")

    def _keep_three_minutes(self, dialog: Screen, image: Image) -> None:
        """Keep the preselected rally time "3 min"; any other is changed to it (FR-6.3)."""
        if self._detector.rally_time_checked(image):
            return
        label = self._match(dialog, "text_rally_3min")
        dx, dy = self._config.polar.rally_time_box_offset
        self._tap((label.x + dx, label.y + dy), "check box of 3 min")
        screen, image = self._observe()
        if screen.state is not State.RALLY_TIME or not self._detector.rally_time_checked(image):
            raise StepFailed("the rally time 3 min cannot be selected")

    def _empty_troops(self) -> None:
        """Tap the troop toggle until no troop is set.

        The label shows what the next tap does (FR-6.3).
        """
        dx, dy = self._config.polar.toggle_tap_offset
        for _ in range(self._config.limits.max_back + 1):
            screen, image = self._observe()
            if screen.state is not State.RALLY_SQUAD:
                raise StepFailed(f"left the rally squad, screen is {screen.state}")
            if self._detector.read_troops(image) == 0:
                return
            toggle = self._detector.troop_toggle(image)
            if toggle is None:
                raise StepFailed("the troop toggle is not shown")
            label, match = toggle
            self._tap((match.x + dx, match.y + dy), f"troop toggle {label.value}")
        raise StepFailed("the troops cannot be emptied")

    def _one_troop(self) -> Screen:
        """One tap on the plus of a troop row; a row that adds no troop is left for the next."""
        screen, image = self._observe()
        for plus in self._detector.troop_plus_buttons(image):
            self._tap_match(plus)
            troops, screen = self._troops_after_tap()
            if troops == 1:
                return screen
            if troops != 0:
                raise StepFailed(f"{troops} troops set instead of one")
            log.info("this troop row adds no troop, trying the next one")
        raise StepFailed("no troop row adds a troop; the rally is not deployed")

    def _troops_after_tap(self) -> tuple[int | None, Screen]:
        """The troops once they changed from 0, or 0 when they did not within the step time."""
        timing = self._config.timing
        deadline = self._clock() + timing.expect_timeout
        while True:
            screen, image = self._observe()
            if screen.state is not State.RALLY_SQUAD:
                raise StepFailed(f"left the rally squad, screen is {screen.state}")
            troops = self._detector.read_troops(image)
            if troops != 0 or self._clock() >= deadline:
                return troops, screen
            self._sleep(timing.poll_interval)
