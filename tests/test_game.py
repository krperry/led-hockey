"""The rules of LED Hockey, with no window, sound or real clock."""
import random

import pytest
from helpers import ROOT                                       # noqa: F401

from engine import TICK
from game import (AHEAD, AROUND, ATTACK, BACK, BEHIND, BEST, CENTER, DOWN,
                  FACE, FLIGHT, GOAL, HOLDS, LEVELS, LEVELS_OF_PLAY, LIVE,
                  LOOSE, METER, METER_STEP, MOVING, OVER, OWN_END, POWER_PLAY,
                  PUSH, PUSH_OFF, READY, ROWS, SHOW, SPOTS, STRIDE, UP,
                  Defender, Game, Rules, Shot, distance, on_ice, puck_range,
                  puck_speed)


def attack(*defenders, place=(5, 3), goalie=3, seed=7, **rules):
    """An attack that is on. Defenders and goalie stand still."""
    game = Game(Rules(**rules), seed)
    game.face = False
    game.set_up(CENTER)
    game.begin()
    game.state, game.puck = LIVE, None
    game.place, game.goalie, game.goalie_wait = place, goalie, 1e9
    game.defenders = [Defender(spot, 1e9, n)
                      for n, spot in enumerate(defenders)]
    game.take_events()
    return game


def kinds(game):
    return [event[0] for event in game.events]


def shoot(game, power, aim=3, bank=0, frozen=True):
    """Shoot. A frozen goalie stays where it is."""
    game.aim, game.bank = aim, bank
    game.press_shot()
    game.meter = (power + 0.5) * METER_STEP
    game.release()
    if frozen:
        game.goalie_wait = 1e9


def until(game, *states, limit=60):
    """Go on until one of these states."""
    for _ in range(round(limit / TICK)):
        if game.state in states:
            return
        game.update(TICK)
    raise AssertionError(f"still {game.state}")


# ---- skating -------------------------------------------------------------
def test_skating_and_the_boards():
    game = attack(place=(4, 3))
    for way, end in ((UP, (4, 6)), (BACK, (0, 6)), (DOWN, (0, 0))):
        game.hold(way)
        game.update(3)
        game.hold(None)
        game.update(0.5)
        assert game.place == end and ("edge",) in game.events
        game.take_events()


def test_gliding_the_same_way_is_faster():
    game = attack(place=(0, 0))
    game.hold(UP)
    game.update(PUSH_OFF + STRIDE * 2 + TICK)
    assert game.place == (0, 4)              # one at once, then three more
    game.hold(AHEAD)
    assert game.place == (0, 4)              # a turn waits for the stride
    game.update(STRIDE)
    assert game.place == (1, 4)
    game.update(PUSH_OFF - 2 * TICK)
    assert game.place == (1, 4)              # and starts slowly


def test_a_quick_tap_waits_its_turn():
    game = attack(place=(2, 3))
    for _ in range(2):
        game.hold(AHEAD)
        game.hold(None)
    assert game.place == (3, 3)
    game.update(1)
    assert game.place == (4, 3)


def test_the_way_behind_the_net():
    for start, way, end in ((BEHIND[0], UP, BEHIND[1]),
                            (BEHIND[1], DOWN, BEHIND[0])):
        game = attack(place=(GOAL - 1, start[1]))
        game.hold(AHEAD)
        game.update(PUSH_OFF)
        assert game.place == start
        game.hold(None)
        game.hold(way)
        while game.place == start:
            game.update(TICK)
        assert game.place == end
        game.hold(BACK)
        game.update(AROUND - 3 * TICK)
        assert game.place == end             # going around takes longer
        game.update(5 * TICK)
        assert game.place == (GOAL - 1, end[1])


def test_you_cannot_shoot_or_leave_the_ice_behind_the_net():
    game = attack(place=BEHIND[0])
    game.press_shot()
    assert game.state == LIVE and ("no angle",) in game.events
    for way in (DOWN, AHEAD):
        game.hold(way)
        game.hold(None)
        game.update(1)
        assert game.place == BEHIND[0]


def test_the_way_behind_the_net_can_be_closed():
    game = attack(place=(GOAL - 1, 1), behind=False)
    game.hold(AHEAD)
    assert game.place == (GOAL - 1, 1) and ("edge",) in game.events
    game = attack(place=(GOAL - 1, 3))       # and the net is never ice
    game.hold(AHEAD)
    assert game.place == (GOAL - 1, 3)


# ---- shots ---------------------------------------------------------------
def test_the_meter_climbs_and_shoots_by_itself_at_the_end():
    game = attack()
    game.press_shot()
    game.update(METER_STEP * 8 + TICK)
    levels = [e[1] for e in game.events if e[0] == "meter"]
    assert levels == list(range(1, 10))
    game.update(METER_STEP * 2)
    assert game.state == FLIGHT and game.shot.power == LEVELS


def test_a_delay_counts_from_what_was_heard():
    game = attack()
    game.press_shot()
    game.meter = 9.5 * METER_STEP
    game.release(delay=METER_STEP)
    assert game.shot.power == 8


def test_harder_is_faster_and_farther():
    speeds = [puck_speed(p) for p in range(1, 11)]
    ranges = [puck_range(p) for p in range(1, 11)]
    assert speeds == sorted(speeds) and ranges == sorted(ranges)


@pytest.mark.parametrize("aim", SPOTS)
@pytest.mark.parametrize("goalie", SPOTS)
def test_a_shot_goes_in_unless_the_goalie_is_there(aim, goalie):
    for power in (HOLDS, HOLDS + 1, BEST):
        game = attack(place=(5, 3), goalie=goalie)
        shoot(game, power, aim)
        until(game, SHOW, LOOSE, LIVE)
        if aim != goalie:
            assert game.ended == "goal" and game.scores == [1, 0]
        elif power <= HOLDS:
            assert game.ended == "save"
        else:
            assert "pads" in kinds(game) and game.state != SHOW
        assert game.tally[0].saved == (aim == goalie)


def test_too_hard_hits_the_glass_and_comes_back():
    game = attack(place=(4, 3), goalie=2)
    shoot(game, BEST + 1, 4)
    until(game, LOOSE)
    assert ("glass",) in game.events and game.scores == [0, 0]
    game.update(0.5)
    assert game.puck == (GOAL - 3, 4)


def test_too_weak_stops_on_the_way():
    game = attack(place=(2, 3))
    shoot(game, 3)
    until(game, LOOSE)
    assert ("weak",) in game.events and game.puck == (7, 3)


def test_which_angles_are_too_sharp():
    for place, aim, legal in (
            ((7, 3), 2, True), ((7, 3), 4, True), ((7, 0), 2, False),
            ((7, 6), 4, False), ((7, 1), 4, False), ((6, 0), 3, True),
            ((6, 0), 4, False), ((4, 0), 4, True), ((4, 6), 2, True)):
        game = attack(place=place, goalie=2 if aim != 2 else 4)
        shoot(game, 8, aim)
        while game.state == FLIGHT:
            game.update(TICK)
        assert (game.ended == "goal") == legal, (place, aim)
        assert ("post" in kinds(game)) != legal


def test_a_shot_is_a_straight_line_that_ends_in_the_net():
    for column in range(GOAL):
        for row in range(ROWS):
            for aim in SPOTS:
                for bank in (0, 1, -1):
                    shot = Shot((column, row), aim, 8, bank)
                    path = [(column, row), *shot.path]
                    assert path[-1] == (GOAL, aim)
                    assert (shot.bounce > 0) == (bank != 0)
                    for a, b in zip(path, path[1:]):
                        assert abs(a[0] - b[0]) <= 1
                        assert abs(a[1] - b[1]) <= 1
                        assert 0 <= b[1] < ROWS


def test_a_bank_shot_touches_the_right_board_once():
    for bank, board in ((1, ROWS - 1), (-1, 0)):
        shot = Shot((3, 3), 3, 8, bank)
        rows = [row for _, row in shot.path]
        turn = rows.index(board)
        ahead = [bank * (b - a) for a, b in zip(rows, rows[1:])]
        assert all(step >= 0 for step in ahead[:turn])
        assert all(step <= 0 for step in ahead[turn + 1:])


def test_a_bank_shot_goes_around_defenders():
    wall = ((6, 2), (6, 3), (6, 4))
    game = attack(*wall, place=(4, 3), goalie=2)
    shoot(game, 8, 4)
    until(game, LOOSE)
    assert ("block",) in game.events
    game = attack(*wall, place=(4, 3), goalie=2)
    shoot(game, 8, 4, bank=1)
    until(game, SHOW)
    assert game.ended == "goal" and ("banked", 4) in game.events


def test_the_goalie_reads_a_bank_shot_only_after_the_board():
    game = attack(place=(3, 3), goalie=2, level="challenging")
    shoot(game, 6, 4, bank=1, frozen=False)
    while not game.shot.seen:
        assert game.goalie == 2
        game.update(TICK)
    assert game.goalie_wait > 0.8 * game.level.react


def test_the_same_shot_always_ends_the_same_way():
    ends = set()
    for seed in range(20):
        game = attack(place=(4, 2), goalie=3, seed=seed)
        shoot(game, 8, 4, frozen=False)
        until(game, SHOW, LOOSE)
        ends.add((game.ended, game.goalie, tuple(game.scores)))
    assert len(ends) == 1


def test_the_aim_can_change_until_the_shot():
    game = attack()
    game.press_shot()
    game.turn_aim(1)
    game.turn_aim(1)
    assert game.aim == 4
    game.next_aim()
    assert game.aim == 2
    banks = []
    for _ in range(3):
        game.next_bank()
        banks.append(game.bank)
    assert banks == [1, -1, 0]
    shoot(game, 8, 2)
    game.next_aim()
    game.next_bank()
    assert game.shot.aim == game.aim == 2 and game.bank == 0


# ---- the loose puck ------------------------------------------------------
def test_a_tap_pushes_the_puck():
    game = attack(place=(2, 3))
    game.press_shot()
    game.release()
    assert game.state == LOOSE
    game.update(1)
    assert game.puck == (2 + PUSH, 3) and not game.slide
    game.hold(AHEAD)
    until(game, LIVE)
    assert game.place == (2 + PUSH, 3) and game.puck is None


def test_the_puck_bounces_once_from_the_boards():
    for place, way, end in (((3, 5), UP, (3, 4)), ((3, 1), DOWN, (3, 2)),
                            ((1, 3), BACK, (2, 3)), ((6, 3), AHEAD, (5, 3))):
        game = attack(place=(5, 0) if place[1] else (5, 6))
        game.send(place, way, 3)
        game.update(1)
        assert kinds(game).count("boards") == 1
        assert game.puck == end and game.state == LOOSE
    game = attack(place=(5, 0))              # never between two boards
    game.send((3, 0), DOWN, 20)
    game.update(4)
    assert kinds(game).count("boards") == 2 and not game.slide
    assert game.puck == (3, 6)


def test_taking_a_puck_beside_you_and_reaching_too_far():
    game = attack(place=(2, 3))
    game.send((3, 4), AHEAD, 0)
    game.reach_puck()
    assert game.state == LOOSE and ("stretch",) in game.events
    game.hold(UP)
    game.hold(None)
    assert game.place == (2, 3)              # you are off balance
    game.update(1)
    assert game.place == (2, 4)
    game.reach_puck()
    assert game.state == LIVE and game.place == (3, 4)


def test_a_puck_that_stops_at_your_feet_is_yours():
    game = attack(place=(3, 1))
    game.shaken = 0.45
    game.send((3, 1), DOWN, 2)
    game.update(0.3)
    assert game.puck == (3, 1) and game.state == LOOSE
    game.update(0.3)
    assert game.state == LIVE


def test_a_defender_cuts_off_a_sliding_puck():
    game = attack((4, 3), place=(2, 3))
    game.press_shot()
    game.release()
    until(game, SHOW)
    assert game.ended == "cut off" and game.tally[0].lost == 1


def test_a_defender_goes_for_a_loose_puck():
    game = attack((6, 6), place=(0, 0))
    game.defenders[0].wait = 0.1
    game.send((4, 6), AHEAD, 0)
    until(game, SHOW)
    assert game.ended == "cut off"


def test_a_blocked_shot_jumps_back():
    game = attack((6, 3), place=(2, 3))
    shoot(game, 8, 3)
    until(game, LOOSE)
    assert ("block",) in game.events
    game.update(0.25)
    assert game.puck == (4, 3) and game.state == LOOSE


# ---- defenders -----------------------------------------------------------
@pytest.mark.parametrize("level", LEVELS_OF_PLAY)
def test_a_check_from_the_front_can_be_avoided(level):
    game = attack((6, 3), level=level)
    defender = game.defenders[0]
    defender.wait = 0.0
    game.update(TICK)
    assert ("reach", 0) in game.events
    game.update(0.25)                        # time to hear it and act
    game.hold(UP)
    game.hold(None)
    game.update(TICK)
    assert ("slip", 0) in game.events and game.state == LIVE
    game = attack((6, 3), level=level)
    game.defenders[0].wait = 0.0
    game.update(game.level.check + 2 * TICK)
    assert ("check", 0) in game.events and game.state == LOOSE
    assert game.shaken > 0


@pytest.mark.parametrize("spot", [(4, 3), (5, 4), (5, 2)])
def test_a_check_from_the_side_or_behind_is_a_penalty(spot):
    game = attack(spot, (7, 6))
    game.check(game.defenders[0])
    assert ("penalty", 0) in game.events and game.state == READY
    assert game.power_play == POWER_PLAY and game.boxed.number == 0
    assert len(game.defenders) == 1 and game.place == (5, 3)
    game.begin()
    assert game.state == LIVE
    game.check(game.defenders[0])            # one penalty at a time
    assert ("check", 1) in game.events


def test_no_penalties_when_they_are_off():
    game = attack((4, 3), penalties=False)
    game.check(game.defenders[0])
    assert ("check", 0) in game.events and not game.power_play


def test_a_check_behind_the_net_keeps_the_puck_on_the_ice():
    for spot in BEHIND:
        for seed in range(10):
            game = attack((GOAL - 1, spot[1]), place=spot, seed=seed,
                          penalties=False)
            game.check(game.defenders[0])
            game.defenders = []
            game.update(1)
            assert on_ice(game.puck)


def test_a_power_play_ends_on_time():
    game = attack((4, 3), (7, 6), place=(1, 0))
    game.place = (5, 3)
    game.check(game.defenders[0])
    game.update(5)
    assert game.power_play == POWER_PLAY     # it waits for you
    game.begin()
    game.defenders, game.place, game.attack_clock = [], (0, 0), 99
    game.update(POWER_PLAY - 5.1)
    assert "power ends" not in kinds(game)
    game.update(0.2)
    assert "power ends" in kinds(game)
    game.update(4.8)
    assert game.boxed
    game.update(0.2)
    assert not game.boxed and [d.number for d in game.defenders] == [0]
    assert "full strength" in kinds(game)
    assert distance(game.defenders[0].place, game.place) > 1


def test_a_power_play_goes_on_in_the_next_attack_of_that_side():
    game = attack((4, 3), (7, 6))
    game.check(game.defenders[0])
    game.begin()
    game.update(1)
    left = game.power_play
    assert 0 < left < POWER_PLAY
    game.lose("cut off")
    game.update(2)
    assert game.team == 1 and game.power_play == 0
    assert len(game.defenders) == 2 and game.power[0] == left
    game.lose("cut off")
    game.update(2)
    assert game.team == 0 and len(game.defenders) == 1


def test_a_goal_ends_the_power_play():
    game = attack((4, 3), goalie=2)
    game.check(game.defenders[0])
    game.begin()
    shoot(game, 8, 4)
    until(game, SHOW)
    assert game.ended == "goal" and game.power == [0.0, 0.0]


@pytest.mark.parametrize("level", LEVELS_OF_PLAY)
def test_defenders_stay_on_the_ice_and_apart(level):
    for seed in range(25):
        dice = random.Random(seed)
        game = Game(Rules(level, 3, solo=True), seed)
        game.draw_wait = 0
        for _ in range(2500):
            if game.state == READY and not game.computer_has_puck:
                game.begin()
            elif game.state == FACE and game.dropped:
                game.draw_puck(0)
            elif dice.random() < 0.06 and not game.computer_has_puck:
                game.hold(dice.choice((AHEAD, BACK, UP, DOWN, None)))
                if dice.random() < 0.2:
                    game.press_shot()
                    game.release()
                if game.state == LOOSE:
                    game.reach_puck()
            game.update(TICK)
            game.take_events()
            places = [d.place for d in game.defenders]
            assert len(set(places)) == len(places)
            assert all(map(on_ice, places))
            assert game.can_be(game.place) and game.place not in places
            assert game.puck is None or on_ice(game.puck) or (
                game.puck in [(GOAL, r) for r in range(ROWS)])
            assert len(places) + bool(game.boxed) in (0, 3)


# ---- the goalie ----------------------------------------------------------
@pytest.mark.parametrize("level", LEVELS_OF_PLAY)
def test_the_goalie_waits_before_it_moves(level):
    game = attack(place=(1, 3), goalie=3, level=level)
    shoot(game, 5, 4, frozen=False)
    game.update(game.level.react - 2 * TICK)
    assert game.goalie == 3
    game.update(4 * TICK)
    assert game.goalie == 4


def test_the_goalie_pokes_the_puck_away_when_you_are_near():
    game = attack(place=(6, 3))
    game.update(TICK)
    assert ("comes out",) in game.events
    game.update(0.5)
    assert ("poke",) in game.events and game.state == LOOSE
    game = attack(place=(6, 3))
    game.update(0.2)
    game.hold(BACK)
    game.hold(None)
    game.update(1)
    assert "poke" not in kinds(game)         # you got away
    game = attack(place=(5, 3))
    game.update(5)
    assert "comes out" not in kinds(game)


def test_your_goalie_can_move_right_after_the_shot():
    game = Game(Rules("challenging", drill="goalie"), 3)
    until(game, FLIGHT)
    game.goalie, game.goalie_wait = 3, 0.0
    game.keep(1)
    assert game.goalie == 4


def test_a_goalie_who_moves_to_the_note_saves_more():
    saved = {}
    for reaction in (None, 0.3):
        saved[reaction] = 0
        for seed in range(80):
            game = Game(Rules("easy", drill="goalie"), seed)
            since = 0.0
            while game.state != SHOW:
                game.update(TICK)
                if game.state == FLIGHT and reaction and game.shot.seen:
                    since += TICK
                    if since > reaction:
                        game.keep((game.shot.aim > game.goalie)
                                  - (game.shot.aim < game.goalie))
            saved[reaction] += game.tally[1].saved
    assert saved[None] < 45 and saved[0.3] > 65, saved


# ---- face-offs -----------------------------------------------------------
def test_a_face_off_goes_to_the_faster_side():
    for team in (0, 1):
        game = Game(Rules(), 1)
        assert game.face and game.state == READY
        game.begin()
        until(game, FACE)
        while not game.dropped:
            game.update(TICK)
        game.draw_puck(team)
        assert game.team == team and game.state == READY and not game.face
        assert game.tally[team].draws == 1


def test_too_early_gives_the_puck_away():
    game = Game(Rules(), 1)
    game.begin()
    game.draw_puck(0)
    assert game.team == 1 and ("draw", 1, True) in game.events


@pytest.mark.parametrize("level", LEVELS_OF_PLAY)
def test_the_computer_can_be_beaten_at_a_face_off(level):
    for reaction, winner in ((0.24, 0), (0.8, 1)):
        for seed in range(10):
            game = Game(Rules(level, solo=True), seed)
            game.begin()
            while not game.dropped:
                game.update(TICK)
            game.update(reaction)
            game.draw_puck(0)
            assert game.team == winner


def test_when_the_puck_drops_cannot_be_foreseen():
    waits = set()
    for seed in range(20):
        game = Game(Rules(), seed)
        game.begin()
        while not game.dropped:
            game.update(TICK)
        waits.add(game.ticks)
    assert len(waits) > 12 and min(waits) >= 80 and max(waits) <= 241


# ---- the match -----------------------------------------------------------
def test_sides_take_turns_and_a_goal_brings_a_face_off():
    game = attack()
    game.lose("cut off")
    game.update(2)
    assert game.team == 1 and game.place == OWN_END and not game.face
    game.finish("goal")
    game.update(2)
    assert game.face and game.place == CENTER


def test_an_attack_has_a_time_limit():
    game = attack(place=(0, 0))
    game.update(ATTACK + 0.1)
    assert game.ended == "too slow"
    assert [e[1] for e in game.events if e[0] == "hurry"] == [5, 4, 3, 2, 1]


def test_periods_change_ends_and_the_third_is_the_last():
    game = attack(place=(0, 0))
    ways = []
    game.scores = [1, 0]
    for period in (1, 2, 3):
        assert game.period == period
        game.team = 0
        ways.append(game.way)
        game.face, game.state, game.clock = False, LIVE, 0.02
        game.update(2)
    assert ways == [1, -1, 1] and game.state == OVER and game.winner == 0


def test_a_shot_on_its_way_counts_after_the_horn():
    game = attack(place=(2, 3), goalie=2)
    game.clock = 0.05
    shoot(game, 8, 4)
    game.update(3)
    assert game.scores == [1, 0] and game.period == 2


def test_overtime_ends_with_the_first_goal():
    game = attack(goalie=2)
    game.period, game.clock = 3, 0.02
    game.update(2)
    assert game.period == 4 and game.face
    game = attack(goalie=2)
    game.period = 4
    shoot(game, 8, 4)
    game.update(3)
    assert game.state == OVER and game.winner == 0
    game = attack()
    game.period, game.clock = 4, 0.02
    game.update(2)
    assert game.state == OVER and game.winner is None
    game = attack(overtime=False)
    game.period, game.clock = 3, 0.02
    game.update(2)
    assert game.state == OVER


def test_both_sides_meet_the_same_defense():
    logs = []
    for team in (0, 1):
        game = Game(Rules(), 5)
        game.face, game.team = False, team
        game.set_up(CENTER)
        game.begin()
        log = []
        for _ in range(300):
            game.update(TICK)
            log.append((game.goalie, [d.place for d in game.defenders]))
        logs.append(log)
    assert logs[0] == logs[1]


@pytest.mark.parametrize("level", LEVELS_OF_PLAY)
def test_whole_games_end(level):
    """The computer against a player who does something at random."""
    for seed in range(4):
        dice = random.Random(seed)
        game = Game(Rules(level, solo=True, period_seconds=60), seed)
        for _ in range(200_000):
            if game.state == OVER:
                break
            if game.state == READY and not game.computer_has_puck:
                game.begin()
            elif game.state == FACE and game.dropped:
                game.draw_puck(0)
            elif not game.computer_has_puck and dice.random() < 0.05:
                game.hold(dice.choice((AHEAD, AHEAD, UP, DOWN, None)))
                if game.place[0] > 3:
                    game.press_shot()
            game.update(TICK)
            game.take_events()
        assert game.state == OVER
        assert sum(t.shots for t in game.tally) > 10


@pytest.mark.parametrize("drill", ["skating", "puck", "shots", "banks",
                                   "defenders", "power", "draws", "goalie"])
def test_practice_has_no_clock_and_goes_on(drill):
    game = Game(Rules("easy", drill=drill), 2)
    clock, ends, dice = game.clock, 0, random.Random(3)
    for _ in range(20_000):
        if game.state == READY and not game.computer_has_puck:
            game.begin()
        elif game.state == FACE and game.dropped:
            game.draw_puck(0)
        elif not game.computer_has_puck and dice.random() < 0.05:
            game.hold(dice.choice((AHEAD, BACK, UP, DOWN, None)))
            game.reach_puck()
            if game.state == METER and game.meter_level > 5:
                game.release()
            elif game.state in MOVING:
                game.press_shot()
        game.update(TICK)
        ends += sum(e[0] == "next" for e in game.take_events())
    assert game.clock == clock and game.state != OVER
    assert ends > 1                          # nothing gets stuck


def test_a_blocked_puck_never_lies_under_a_defender():
    game = attack((6, 3), place=(5, 3))      # right in front of you
    shoot(game, 8, 3)
    game.update(1)
    assert game.state == LIVE and game.place == (5, 3)
