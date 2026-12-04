"""The Polar Terror hunt against a scripted fake game built from ref/pb-hunt/ (US-7.2, US-7.3)."""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from tests.conftest import (
    CachingDetector,
    FakeClock,
    FakeGame,
    load_ref,
    near,
)
from wos_intel.config import Config
from wos_intel.detect import Detector, Image
from wos_intel.flow import Outcome
from wos_intel.hunt import PolarTerrorHunt
from wos_intel.state import BearTrap, StateStore

pytestmark = pytest.mark.component

Point = tuple[int, int]

SEARCH_BUTTON: Point = (45, 875)
TILE: Point = (244, 946)
LEVEL_PLUS: Point = (487, 1054)
SEARCH: Point = (360, 1215)
RALLY: Point = (361, 478)
HOLD: Point = (360, 810)
BOX_3MIN: Point = (130, 612)
TOGGLE: Point = (68, 1180)  # the button above its label "Withdraw All" / "Quick Select"
ROW_PLUS: tuple[Point, ...] = ((659, 718), (659, 857), (659, 997))
DEPLOY: Point = (549, 1199)
BACK_ARROW: Point = (43, 38)

# screens of ref/pb-hunt/ by short name
WORLD_1 = "pbh-search-icon"  # Marching 1/6
WORLD_2 = "pbh-hunting-rally-message"  # 2/6
WORLD_3 = "pbh-hunting-three-of-six"  # 3/6
WORLD_5 = "pbh-hunting-five-of-six"  # 5/6
WORLD_FULL = "hunt-2-world-queues-busy"  # 6/6, from the Intel run
WORLD_NO_COUNTER = "boss-2-world-no-popup"  # panel collapsed: counter unreadable
SELECT = "pbh-search-select-polarterror"  # Lv.6, plus blue
LEVEL_8 = "pbh-search-level-8"  # plus grey
TARGET = "pbh-search-rally-dialog"
TIME = "pbh-search-rally-time"
TIME_UNCHECKED = "rally-time-unchecked"
SQUAD = "pbh-search-rally-squad"  # Withdraw All, 172,470 troops
SQUAD_NONE = "pbh-search-rally-squad-none"  # Quick Select, 0 troops
SQUAD_ONE = "pbh-search-rally-squad-one"  # Withdraw All, 1 troop
SQUAD_RED = "pbh-stamina-red-deploy"  # red cost
WORLD_AFTER_BACK = "pbh-stamina-red-back"  # 1/6

PB_SCREENS = (
    WORLD_1,
    WORLD_2,
    WORLD_3,
    WORLD_5,
    SELECT,
    LEVEL_8,
    TARGET,
    TIME,
    SQUAD,
    SQUAD_NONE,
    SQUAD_ONE,
    SQUAD_RED,
    WORLD_AFTER_BACK,
)


# Bear Trap (SPEC.md §9.7), world maps of ref/pb-hunt/beartrap/
BEAR_21 = "ref-btrap-world-21min"  # Marching 5/6, icon "21min"
BEAR_20 = "ref-btrap-world-20min"  # Marching 6/6, icon "20min"
BEAR_UNREADABLE = "bear-trap-unreadable"  # Marching 1/6, icon without its label
BEAR_SCREENS = (BEAR_21, BEAR_20)
NOON = datetime(2026, 12, 4, 12, 0, tzinfo=UTC)  # far from every Bear Trap time of the tests


def make_bear_trap_unreadable() -> Image:
    """The world map of WORLD_1 with the Bear Trap icon pasted in, its label left out."""
    image = load_ref(f"pb-hunt/{WORLD_1}")
    bear = load_ref(f"pb-hunt/beartrap/{BEAR_21}")
    image[1008:1074, 520:598] = bear[1008:1074, 520:598]
    return image


def make_time_unchecked() -> Image:
    """The rally time dialog with the empty box of "5 min" pasted over the checked "3 min"."""
    image = load_ref(f"pb-hunt/{TIME}")
    image[592:632, 108:152] = image[592:632, 372:416]
    return image


@pytest.fixture(scope="module")
def detector(config: Config) -> Detector:
    """Cached detection: the hunt is under test here, the detection in test_detect.py."""
    return CachingDetector(config)


@pytest.fixture(scope="module")
def hunt_images(images: dict[str, Image]) -> dict[str, Image]:
    loaded = dict(images)
    for name in PB_SCREENS:
        loaded[name] = load_ref(f"pb-hunt/{name}")
    loaded[TIME_UNCHECKED] = make_time_unchecked()
    for name in BEAR_SCREENS:
        loaded[name] = load_ref(f"pb-hunt/beartrap/{name}")
    loaded[BEAR_UNREADABLE] = make_bear_trap_unreadable()
    loaded[WORLD_FULL + "-again"] = loaded[WORLD_FULL]
    return loaded


class HuntGame(FakeGame):
    """The fake game of the hunt: every deploy leads to the next world map of ``worlds``."""

    def __init__(self, images: dict[str, Image], worlds: list[str], **kwargs: object) -> None:
        super().__init__(images, start=worlds[0], **kwargs)  # type: ignore[arg-type]
        self.worlds = worlds[1:]
        self.tap_times: list[tuple[str, float]] = []
        for world in (
            WORLD_1,
            WORLD_2,
            WORLD_3,
            WORLD_5,
            WORLD_FULL,
            WORLD_NO_COUNTER,
            WORLD_AFTER_BACK,
        ):
            self.transitions[world] = [(SEARCH_BUTTON, SELECT)]
        self.transitions.update(
            {
                SELECT: [(TILE, SELECT), (LEVEL_PLUS, LEVEL_8)],
                LEVEL_8: [(TILE, LEVEL_8), (SEARCH, TARGET)],
                TARGET: [(RALLY, TIME)],
                TIME: [(HOLD, SQUAD)],
                TIME_UNCHECKED: [(BOX_3MIN, TIME)],
                SQUAD: [(TOGGLE, SQUAD_NONE)],
                SQUAD_NONE: [(ROW_PLUS[0], SQUAD_ONE), (TOGGLE, SQUAD)],
                SQUAD_ONE: [(TOGGLE, SQUAD_NONE)],
                SQUAD_RED: [(BACK_ARROW, WORLD_AFTER_BACK), (TOGGLE, SQUAD_NONE)],
            }
        )
        # BACK leaves every screen of the hunt to the world map, as on the device
        for screen in (SELECT, LEVEL_8, TARGET, TIME, TIME_UNCHECKED, SQUAD, SQUAD_NONE):
            self.back_transitions[screen] = worlds[0]
        self.back_transitions[SQUAD_ONE] = worlds[0]
        self.back_transitions[SQUAD_RED] = WORLD_AFTER_BACK

    def tap(self, x: int, y: int) -> None:
        self.tap_times.append((self.screen, self.clock.now if self.clock else 0.0))
        if self.screen == SQUAD_ONE and near((x, y), DEPLOY):
            self.taps.append((self.screen, (x, y)))
            self.screen = self.worlds.pop(0) if self.worlds else WORLD_AFTER_BACK
            return
        super().tap(x, y)

    def rallies(self) -> int:
        return sum(1 for screen, point in self.taps if screen == SQUAD_ONE and near(point, DEPLOY))


GameFactory = Callable[..., HuntGame]


@pytest.fixture
def hunt_game(hunt_images: dict[str, Image]) -> GameFactory:
    def factory(worlds: list[str], **kwargs: object) -> HuntGame:
        return HuntGame(hunt_images, worlds, **kwargs)

    return factory


def hunt_config(**polar: Any) -> Config:
    config = Config()
    limits = dataclasses.replace(config.limits, max_missions=1)
    return dataclasses.replace(
        config, limits=limits, polar=dataclasses.replace(config.polar, **polar)
    )


def with_limit(config: Config, rallies: int) -> Config:
    return dataclasses.replace(
        config, limits=dataclasses.replace(config.limits, max_missions=rallies)
    )


def make_hunt(
    game: HuntGame,
    detector: Detector,
    state_file: Path,
    config: Config | None = None,
    utc_start: datetime = NOON,
    **kwargs: object,
) -> PolarTerrorHunt:
    """The hunt on the fake game; its wall clock starts at ``utc_start``, runs with the fake one."""
    clock = FakeClock()
    game.clock = clock
    return PolarTerrorHunt(
        config or hunt_config(),
        game,
        detector,
        StateStore(state_file),
        sleep=clock.sleep,
        clock=clock.clock,
        now=lambda: utc_start + timedelta(seconds=clock.now),
        **kwargs,  # type: ignore[arg-type]
    )


def tapped_points(game: HuntGame) -> list[tuple[str, Point]]:
    return list(game.taps)


# ---------------------------------------------------------------------- US-7.2


def test_a_rally_follows_the_flow_of_the_stakeholder(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    hunt = make_hunt(game, detector, state_file)

    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert hunt.missions_started == 1
    assert game.checked == 1
    assert game.stray_taps == []
    expected = [
        (WORLD_1, SEARCH_BUTTON),
        (SELECT, TILE),
        (SELECT, LEVEL_PLUS),
        (LEVEL_8, SEARCH),
        (TARGET, RALLY),
        (TIME, HOLD),
        (SQUAD, TOGGLE),
        (SQUAD_NONE, ROW_PLUS[0]),
        (SQUAD_ONE, DEPLOY),
    ]
    assert len(game.taps) == len(expected)
    for (screen, point), (want_screen, want_point) in zip(game.taps, expected, strict=True):
        assert screen == want_screen
        assert near(point, want_point, 8), (screen, point, want_point)
    assert game.backs == []


def test_level_is_raised_until_the_plus_is_grey(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    # two taps on the plus are needed: the first one leaves the level below its maximum
    game.transitions[SELECT] = [(TILE, SELECT), (LEVEL_PLUS, "lv7")]
    game.transitions["lv7"] = [(LEVEL_PLUS, LEVEL_8)]
    game._images = {**game._images, "lv7": game._images[SELECT]}

    make_hunt(game, detector, state_file).run()

    assert len(game.taps_on(SELECT)) == 2  # tile, plus
    assert len(game.taps_on("lv7")) == 1
    assert game.stray_taps == []


def test_level_already_at_its_maximum_is_not_tapped(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[WORLD_1] = [(SEARCH_BUTTON, LEVEL_8)]

    hunt = make_hunt(game, detector, state_file)
    hunt.run()

    assert hunt.missions_started == 1
    assert [near(point, TILE, 8) for point in game.taps_on(LEVEL_8)] == [True, False]
    assert game.stray_taps == []


def test_rally_time_other_than_three_minutes_is_changed(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[TARGET] = [(RALLY, TIME_UNCHECKED)]

    hunt = make_hunt(game, detector, state_file)
    hunt.run()

    assert hunt.missions_started == 1
    assert [near(point, BOX_3MIN, 8) for point in game.taps_on(TIME_UNCHECKED)] == [True]
    assert game.stray_taps == []


def test_toggle_already_empty_is_not_tapped(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[TIME] = [(HOLD, SQUAD_NONE)]

    hunt = make_hunt(game, detector, state_file)
    hunt.run()

    assert hunt.missions_started == 1
    assert game.taps_on(SQUAD) == []
    assert not any(near(point, TOGGLE, 8) for point in game.taps_on(SQUAD_NONE))
    assert game.stray_taps == []


def test_quick_select_is_tapped_until_withdraw_all_empties_the_squad(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    """A squad with troops behind "Quick Select" is filled first, then emptied."""
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[TIME] = [(HOLD, "qs-full")]
    game.transitions["qs-full"] = [(TOGGLE, SQUAD)]
    # troops set (from the full squad) under the label "Quick Select" (from the empty one)
    image = game._images[SQUAD].copy()
    image[1220:1280, 0:160] = game._images[SQUAD_NONE][1220:1280, 0:160]
    game._images = {**game._images, "qs-full": image}

    hunt = make_hunt(game, detector, state_file)
    hunt.run()

    assert hunt.missions_started == 1
    assert [near(point, TOGGLE, 8) for point in game.taps_on("qs-full")] == [True]
    assert [near(point, TOGGLE, 8) for point in game.taps_on(SQUAD)] == [True]
    assert game.stray_taps == []


def test_a_row_without_troops_is_left_for_the_next_one(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[SQUAD_NONE] = [(ROW_PLUS[0], SQUAD_NONE), (ROW_PLUS[1], SQUAD_ONE)]

    hunt = make_hunt(game, detector, state_file)
    hunt.run()

    assert hunt.missions_started == 1
    taps = game.taps_on(SQUAD_NONE)
    assert near(taps[0], ROW_PLUS[0], 8)
    assert near(taps[1], ROW_PLUS[1], 8)
    assert game.stray_taps == []


def test_no_troop_row_means_no_deploy(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[SQUAD_NONE] = [(point, SQUAD_NONE) for point in ROW_PLUS]

    hunt = make_hunt(game, detector, state_file)
    outcome = hunt.run()

    assert outcome is Outcome.TOO_MANY_FAILURES
    assert hunt.missions_started == 0
    assert game.rallies() == 0
    assert game.taps_on(SQUAD_ONE) == []
    assert len(game.backs) == 2  # back to the world map after the first two failures
    assert game.stray_taps == []


def test_hunt_starts_from_another_screen_with_back(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.screen = "intel-x"
    game.back_transitions["intel-x"] = WORLD_1

    hunt = make_hunt(game, detector, state_file)
    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert game.backs == ["intel-x"]
    assert hunt.missions_started == 1


def test_hunt_ends_when_the_world_map_does_not_show(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.screen = "intel-x"

    outcome = make_hunt(game, detector, state_file).run()

    assert outcome is Outcome.NOT_ON_WORLD_MAP
    assert not outcome.ok
    assert game.taps == []


def test_quit_confirmation_is_only_cancelled(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.screen = "dialog-quit-game"
    game.transitions["dialog-quit-game"] = [((210, 787), WORLD_1)]

    hunt = make_hunt(game, detector, state_file)
    hunt.run()

    assert [near(point, (210, 787), 8) for point in game.taps_on("dialog-quit-game")] == [True]
    assert game.backs == []
    assert hunt.missions_started == 1


def test_three_failed_rallies_end_the_hunt(
    hunt_game: GameFactory, detector: Detector, state_file: Path, tmp_path: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[TARGET] = []  # "Rally" does nothing

    hunt = make_hunt(game, detector, state_file, failure_dir=tmp_path / "debug")
    outcome = hunt.run()

    assert outcome is Outcome.TOO_MANY_FAILURES
    assert hunt.missions_started == 0
    assert len(list((tmp_path / "debug").glob("failure-*.png"))) == 3
    assert game.backs == [TARGET, TARGET]  # the third failure ends the run where it is


def test_dry_run_taps_nothing(hunt_game: GameFactory, detector: Detector, state_file: Path) -> None:
    game = hunt_game([WORLD_1, WORLD_2])

    outcome = make_hunt(game, detector, state_file, dry_run=True).run()

    assert outcome is Outcome.DRY_RUN
    assert game.taps == []
    assert game.backs == []


def test_rally_limit_ends_the_hunt(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2, WORLD_3, WORLD_5])

    hunt = make_hunt(game, detector, state_file, with_limit(hunt_config(), 3))
    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert hunt.missions_started == 3
    assert game.rallies() == 3
    assert game.stray_taps == []


# ---------------------------------------------------------------------- US-7.3


def first_tap_time(game: HuntGame, screen: str) -> float:
    return next(time for name, time in game.tap_times if name == screen)


def test_queues_are_filled_until_the_counter_is_full(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2, WORLD_3, WORLD_5, WORLD_FULL])
    hunt = make_hunt(game, detector, state_file, with_limit(hunt_config(), 5))
    game.timed[WORLD_FULL] = (10_000.0, WORLD_AFTER_BACK)  # set once the clock runs

    def free_later() -> None:
        assert game.clock is not None
        game.timed[WORLD_FULL] = (game.clock.now + 45.0, WORLD_AFTER_BACK)

    original = game.tap

    def tap(x: int, y: int) -> None:
        original(x, y)
        if game.screen == WORLD_FULL:
            free_later()

    game.tap = tap  # type: ignore[method-assign]

    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert hunt.missions_started == 5
    assert game.taps_on(WORLD_FULL) == []  # no rally while all queues are busy
    assert len(game.taps_on(WORLD_AFTER_BACK)) == 1  # the fifth one, once a queue was free
    assert game.stray_taps == []


def test_full_queues_are_looked_at_every_30_s_until_one_is_free(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_FULL, WORLD_2])
    hunt = make_hunt(game, detector, state_file)
    game.timed[WORLD_FULL] = (70.0, WORLD_1)

    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert hunt.missions_started == 1
    assert first_tap_time(game, WORLD_1) == 90.0  # looks at 0, 30, 60 and 90 s
    assert game.taps_on(WORLD_FULL) == []


def test_unreadable_counter_is_waited_for_like_a_full_one(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_NO_COUNTER, WORLD_2])
    hunt = make_hunt(game, detector, state_file)
    game.timed[WORLD_NO_COUNTER] = (45.0, WORLD_1)

    hunt.run()

    assert hunt.missions_started == 1
    assert first_tap_time(game, WORLD_1) == 60.0
    assert game.taps_on(WORLD_NO_COUNTER) == []


def test_queues_busy_too_long_end_the_hunt(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_FULL])
    hunt = make_hunt(game, detector, state_file)

    outcome = hunt.run()

    assert outcome is Outcome.QUEUES_BUSY
    assert outcome.ok
    assert game.taps == []
    assert game.clock is not None and game.clock.now >= Config().polar.queue_timeout


def test_red_stamina_ends_the_hunt_without_deploying(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    game.transitions[TIME] = [(HOLD, SQUAD_RED)]

    hunt = make_hunt(game, detector, state_file, with_limit(hunt_config(), 5))
    outcome = hunt.run()

    assert outcome is Outcome.OUT_OF_STAMINA
    assert outcome.ok
    assert hunt.missions_started == 0
    taps = game.taps_on(SQUAD_RED)
    assert len(taps) == 1 and near(taps[0], BACK_ARROW, 8)
    assert game.screen == WORLD_AFTER_BACK
    assert game.stray_taps == []


# ---------------------------------------------------------------------- US-7.5


def test_bear_trap_pauses_the_hunt_for_the_minutes_shown_plus_one(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([BEAR_21, WORLD_2])
    game.timed[BEAR_21] = (60.0, WORLD_1)  # the trap is over long before the pause ends

    hunt = make_hunt(game, detector, state_file)
    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert game.taps_on(BEAR_21) == []
    assert first_tap_time(game, WORLD_1) == (21 + 1) * 60.0
    assert hunt.missions_started == 1
    assert game.stray_taps == []


def test_hunt_continues_when_the_bear_trap_is_over(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    game = hunt_game([BEAR_21, WORLD_2])
    game.timed[BEAR_21] = (60.0, WORLD_1)
    caplog.set_level("INFO")

    hunt = make_hunt(game, detector, state_file)
    hunt.run()

    messages = [record.getMessage() for record in caplog.records]
    assert "Bear Trap running, 21 min left: pausing for 22 min" in messages
    assert "Bear Trap over" in messages
    assert messages.index("Bear Trap over") < messages.index("rally 1 started")
    assert game.rallies() == 1


def test_unreadable_bear_trap_minutes_are_looked_at_again_every_30_s(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    game = hunt_game([BEAR_UNREADABLE, WORLD_2])
    game.timed[BEAR_UNREADABLE] = (75.0, WORLD_1)
    caplog.set_level("INFO")

    hunt = make_hunt(game, detector, state_file)
    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT  # the run does not end on unreadable minutes
    assert game.taps_on(BEAR_UNREADABLE) == []
    assert first_tap_time(game, WORLD_1) == 90.0  # looks at 0, 30, 60 and 90 s
    messages = [record.getMessage() for record in caplog.records]
    assert "Bear Trap running, minutes unreadable: looking again in 30 s" in messages


def test_full_queues_during_the_bear_trap_do_not_end_the_hunt(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([BEAR_20, WORLD_2])
    game.timed[BEAR_20] = (60.0, WORLD_1)  # 6/6 during the trap, free afterwards

    hunt = make_hunt(game, detector, state_file)
    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert first_tap_time(game, WORLD_1) == (20 + 1) * 60.0
    assert game.taps_on(BEAR_20) == []


def test_bear_trap_pause_does_not_count_towards_the_queue_wait(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    again = WORLD_FULL + "-again"
    game = hunt_game([WORLD_FULL, WORLD_2])
    game.timed[WORLD_FULL] = (300.0, BEAR_20)  # the trap starts during the queue wait
    game.timed[BEAR_20] = (600.0, again)  # over at the end of the pause, queues still full
    game.timed[again] = (300.0 + 21 * 60.0 + 600.0, WORLD_1)  # free 10 min after the pause
    game.transitions[again] = [(SEARCH_BUTTON, SELECT)]

    hunt = make_hunt(game, detector, state_file)
    outcome = hunt.run()

    # counted from the first look, the wait would pass polar.queue_timeout (900 s) during the
    # pause; it starts anew after it, and 600 s of full queues stay below the limit
    assert outcome is Outcome.MISSION_LIMIT
    assert first_tap_time(game, WORLD_1) == 300.0 + 21 * 60.0 + 600.0
    assert game.taps_on(WORLD_FULL) == [] and game.taps_on(again) == []


def test_dry_run_reports_the_bear_trap(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    game = hunt_game([BEAR_21, WORLD_2])
    caplog.set_level("INFO")

    outcome = make_hunt(game, detector, state_file, dry_run=True).run()

    assert outcome is Outcome.DRY_RUN
    assert game.taps == []
    assert game.clock is not None and game.clock.now == 0.0
    messages = [record.getMessage() for record in caplog.records]
    assert "dry run: Bear Trap running, 21 min left, the hunt would pause" in messages


# ---------------------------------------------------------------------- US-7.6


def at(hour: int, minute: int) -> datetime:
    return datetime(2026, 12, 4, hour, minute, tzinfo=UTC)


def test_no_rally_from_5_min_before_a_configured_bear_trap(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])  # no icon shows: the trap does not start
    caplog.set_level("INFO")

    hunt = make_hunt(game, detector, state_file, hunt_config(bear_trap_1="20:00"), at(19, 57))
    outcome = hunt.run()

    assert outcome is Outcome.MISSION_LIMIT
    assert first_tap_time(game, WORLD_1) == 13 * 60.0  # 19:57 + 13 min = 20:10, end of the grace
    messages = [record.getMessage() for record in caplog.records]
    assert (
        "Bear Trap expected at 20:00 UTC: no rally until it starts, at the latest until 20:10"
        in messages
    )
    assert "Bear Trap did not start by 20:10 UTC, continuing" in messages
    assert StateStore(state_file).bear_traps() == []  # a configured time is never written


def test_bear_trap_icon_teaches_its_start(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    game = hunt_game([BEAR_21, WORLD_2])
    game.timed[BEAR_21] = (60.0, WORLD_1)
    caplog.set_level("INFO")

    hunt = make_hunt(game, detector, state_file, utc_start=at(20, 9))
    hunt.run()

    assert StateStore(state_file).bear_traps() == [BearTrap("20:00")]  # 20:09 - 30 + 21 min
    messages = [record.getMessage() for record in caplog.records]
    assert "Bear Trap at 20:00 UTC remembered" in messages
    assert game.rallies() == 1


def test_a_new_trap_is_added_beside_the_known_ones(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    StateStore(state_file).remember_bear_traps([BearTrap("08:00"), BearTrap("14:00")])
    game = hunt_game([BEAR_21, WORLD_2])
    game.timed[BEAR_21] = (60.0, WORLD_1)

    make_hunt(game, detector, state_file, hunt_config(bear_trap_1="02:00"), at(20, 9)).run()

    assert StateStore(state_file).bear_traps() == [
        BearTrap("08:00"),
        BearTrap("14:00"),
        BearTrap("20:00"),
    ]


def test_icon_in_the_window_is_a_hit(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    StateStore(state_file).remember_bear_traps([BearTrap("20:00", 2)])
    game = hunt_game([WORLD_1, WORLD_2])
    game.timed[WORLD_1] = (300.0, BEAR_UNREADABLE)  # the trap starts at 20:02 ...
    game.timed[BEAR_UNREADABLE] = (420.0, WORLD_1)  # ... and is gone at 20:04
    caplog.set_level("INFO")

    make_hunt(game, detector, state_file, utc_start=at(19, 57)).run()

    assert StateStore(state_file).bear_traps() == [BearTrap("20:00", 0)]
    assert first_tap_time(game, WORLD_1) == 420.0  # no further wait for the window of 20:00
    messages = [record.getMessage() for record in caplog.records]
    assert not any("did not start" in message for message in messages)


def test_learned_trap_is_forgotten_after_three_windows_without_it(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    StateStore(state_file).remember_bear_traps([BearTrap("20:00", 2), BearTrap("08:00")])
    game = hunt_game([WORLD_1, WORLD_2])
    caplog.set_level("INFO")

    make_hunt(game, detector, state_file, utc_start=at(19, 57)).run()

    assert first_tap_time(game, WORLD_1) == 13 * 60.0
    assert StateStore(state_file).bear_traps() == [BearTrap("08:00")]
    messages = [record.getMessage() for record in caplog.records]
    assert "Bear Trap at 20:00 UTC forgotten after 3 windows without it" in messages


def test_unreadable_minutes_teach_nothing(
    hunt_game: GameFactory, detector: Detector, state_file: Path
) -> None:
    game = hunt_game([BEAR_UNREADABLE, WORLD_2])
    game.timed[BEAR_UNREADABLE] = (75.0, WORLD_1)

    make_hunt(game, detector, state_file, utc_start=at(20, 9)).run()

    assert StateStore(state_file).bear_traps() == []


def test_dry_run_reports_an_expected_bear_trap(
    hunt_game: GameFactory,
    detector: Detector,
    state_file: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    game = hunt_game([WORLD_1, WORLD_2])
    caplog.set_level("INFO")

    config = hunt_config(bear_trap_2="20:00")
    outcome = make_hunt(game, detector, state_file, config, at(19, 57), dry_run=True).run()

    assert outcome is Outcome.DRY_RUN
    assert game.clock is not None and game.clock.now == 0.0
    messages = [record.getMessage() for record in caplog.records]
    assert "dry run: Bear Trap expected at 20:00 UTC, the hunt would wait" in messages
