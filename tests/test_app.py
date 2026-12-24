"""Keys, sounds and words of LED Hockey."""
import random

import numpy as np
import pygame
import pytest
from helpers import heard, make_app, run_for

import main
import sounds
from game import (AHEAD, BACK, BEST, CENTER, FACE, FLIGHT, GOAL, LIVE, LOOSE,
                  METER, OVER, READY, SHOW, SPOTS, UP, Defender, Rules)
from waves import zone


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start(Rules(), seed=1)
    return app


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def attack(app, team=0):
    """A side has won the face-off and may start."""
    g = app.game
    g.face, g.team = False, team
    g.set_up(CENTER)
    g.tell("next")
    app.show_events()


def go(app, *defenders, place=(5, 3), goalie=3, team=0):
    """Start, with everyone standing still."""
    attack(app, team)
    press(app, pygame.K_SPACE)
    g = app.game
    g.place, g.goalie, g.goalie_wait = place, goalie, 1e9
    g.defenders = [Defender(spot, 1e9, n) for n, spot in enumerate(defenders)]
    app.played.clear()


def shoot(app, seconds=0.66, *more):
    """Hold the Space bar this long. The bell comes after 0.56 seconds."""
    app.key(pygame.K_SPACE)
    press(app, *more)
    run_for(app, seconds)
    app.key_up(pygame.K_SPACE)


# ---- keys ----------------------------------------------------------------
def test_an_attack_by_keyboard(app):
    attack(app)
    run_for(app, 0.2)
    assert app.spoken[-1].endswith(
        "Home's puck. You attack to the right. Press Space to start.")
    press(app, pygame.K_RIGHT)
    assert app.game.state == READY and heard(app, "not_now")
    go(app, place=(2, 3))
    app.key(pygame.K_RIGHT)
    run_for(app, 0.5)
    app.key_up(pygame.K_RIGHT)
    assert app.game.place == (5, 3) and len(heard(app, "step")) == 3
    run_for(app, 0.3)
    shoot(app, 0.6, pygame.K_UP)
    assert heard(app, "aim") == [("puck", "aim", 4)]
    assert heard(app, "meter")[-1][2:] == (BEST, True)
    assert app.game.state == FLIGHT and heard(app, "shot")[0][2] == 4
    run_for(app, 0.7)
    assert app.game.scores == [1, 0] and heard(app, "goal")


def test_a_face_off_by_keyboard(app):
    app.start(Rules(solo=True), seed=1)
    assert "Face-off. Press Space. When the puck drops, press it again." in \
        app.spoken[-1]
    press(app, pygame.K_SPACE)
    assert app.game.state == FACE and heard(app, "get_set")
    while not heard(app, "drop"):
        app.update(0.01)
    run_for(app, 0.2)
    press(app, pygame.K_SPACE)
    assert heard(app, "won") and app.game.team == 0
    run_for(app, 0.3)
    assert app.spoken[-1] == (
        "You won the face-off. Your puck. You attack to the right. Press "
        "Space to start.")


def test_two_players_have_a_key_each_at_a_face_off(app):
    for key, team in ((pygame.K_q, 0), (pygame.K_p, 1)):
        app.start(Rules(), seed=1)
        assert "Home presses Q and Visitor presses P." in app.spoken[-1]
        press(app, pygame.K_SPACE)
        press(app, pygame.K_SPACE)
        assert app.game.state == FACE        # Space is nobody's key
        while not app.game.dropped:
            app.update(0.01)
        press(app, key)
        assert app.game.team == team


def test_a_tap_pushes_and_p_takes(app):
    go(app, place=(2, 3))
    press(app, pygame.K_SPACE)
    assert app.game.state == LOOSE and heard(app, "push")
    run_for(app, 0.8)
    assert [r[2] for r in heard(app, "glassy")] == [3, 3, 3]
    assert heard(app, "loose") and app.game.puck == (5, 3)
    app.key(pygame.K_RIGHT)
    run_for(app, 0.28)
    app.key_up(pygame.K_RIGHT)
    assert app.game.place == (4, 3) and heard(app, "skate")
    press(app, pygame.K_p)
    assert app.game.state == LIVE and heard(app, "recover")


def test_a_bank_shot_by_keyboard(app):
    go(app, (6, 2), (6, 3), (6, 4), place=(4, 3), goalie=2)
    press(app, pygame.K_b)
    assert heard(app, "bank") == [("puck", "bank", 1)]
    app.key(pygame.K_g)
    assert app.spoken[-1].endswith(
        "You aim at the middle part, off the upper board.")
    shoot(app, 0.6, pygame.K_UP)
    assert heard(app, "shot") == [("puck", "shot", None)]
    run_for(app, 1.2)
    assert heard(app, "banked") == [("puck", "banked", 4)]
    assert app.game.scores == [1, 0]


def test_left_and_right_are_the_same_as_in_the_picture(app):
    from picture import spot
    for team in (0, 1):
        app.start(Rules(), seed=1)
        go(app, place=(4, 3), team=team)
        x = spot(app.game, app.game.place)[0]
        press(app, pygame.K_RIGHT)
        assert spot(app.game, app.game.place)[0] > x
        assert app.game.place == ((5, 3) if team == 0 else (3, 3))
        assert app.game.facing == (AHEAD if team == 0 else BACK)
        assert app.side(GOAL) > 0 if team == 0 else app.side(GOAL) < 0


def test_stopping_lets_go_of_the_keys_and_the_shot(app):
    go(app)
    app.key(pygame.K_UP)
    app.key(pygame.K_SPACE)
    assert app.game.state == METER
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert app.game.held is None and app.game.state == LIVE
    app.key(pygame.K_ESCAPE)
    before = app.game.place
    run_for(app, 1.6)
    assert app.game.place == before


def test_asking_never_changes_the_game(app):
    go(app, (7, 4), (5, 1), place=(4, 2), goalie=4)
    g = app.game
    g.scores, g.clock, g.attack_clock = [2, 1], 61, 9.5
    g.power[0], g.boxed = 12.5, Defender((0, 0), 0, 2)
    for key, words in (
            (pygame.K_s, "Home 2, Visitor 1."),
            (pygame.K_t, "Period 1, 1 minute 1 second left. 10 seconds for "
                         "this attack."),
            (pygame.K_d, "Defender 1: 3 right, 2 up. Defender 2: 1 right, "
                         "1 down. Defender 3 is in the penalty box."),
            (pygame.K_g, "The net is to the right, 4 away. The goalie is in "
                         "the high part. You aim at the middle part."),
            (pygame.K_l, "Column 5 of 9, row 3 of 7."),
            (pygame.K_n, "Home has 13 seconds of power play left."),
            (pygame.K_k, "Home: 0 goals from 0 shots")):
        before = app.board_view(), g.ticks
        app.key(key)
        assert app.spoken[-1].startswith(words)
        assert (app.board_view(), g.ticks) == before
    assert heard(app, "posts")
    g.team, g.place = 1, (3, 2)          # now the rink is turned round
    app.key(pygame.K_d)
    assert app.spoken[-1].startswith("Defender 1: 4 left, 2 up.")
    app.key(pygame.K_l)
    assert app.spoken[-1].startswith("Column 6 of 9")


# ---- sound tells what the picture tells ----------------------------------
def test_the_bell_is_on_the_hardest_safe_shot(app):
    go(app)
    app.key(pygame.K_SPACE)
    run_for(app, 1.0)
    assert [m[2] for m in heard(app, "meter") if m[3]] == [BEST]


def test_every_defender_and_the_goalie_are_heard_where_they_are(app):
    attack(app)
    press(app, pygame.K_SPACE)
    seen = set()
    for _ in range(200):
        app.played.clear()
        app.update(0.01)
        for _, _, number, above in heard(app, "defender"):
            place = app.game.defenders[number].place
            assert above == place[1] - app.game.place[1]
            seen.add(number)
        for _, _, row in heard(app, "goalie"):
            assert row == app.game.goalie
            seen.add("goalie")
        assert len(heard(app, "defender")) <= 1
    assert seen == {0, 1, "goalie"}


def test_defenders_keep_their_sound_in_a_power_play(app):
    go(app, (4, 3), (7, 6))
    app.game.check(app.game.defenders[0])
    app.show_events()
    assert heard(app, "penalty")
    run_for(app, 1)
    assert "Penalty for defender 1. Home has a power play, 20 seconds. " \
        "Press Space to go on." in app.spoken[-1]
    press(app, pygame.K_SPACE)
    app.played.clear()
    run_for(app, 2)
    assert {d[2] for d in heard(app, "defender")} == {1}


def test_a_closer_defender_is_heard_more_often(app):
    counts = []
    for spot in ((7, 6), (6, 2)):
        app.start(Rules(), seed=1)
        go(app, spot, place=(4, 2))
        run_for(app, 3)
        counts.append(len(heard(app, "defender")))
    assert counts[1] > counts[0] * 1.3


def test_a_goalie_that_moves_is_heard_at_once(app):
    go(app)
    app.goalie_wait = 9.0
    app.game.shift_goalie(1)
    app.update(0.01)
    assert heard(app, "goalie") == [("goalie", "goalie", 4)]


def test_warnings_have_their_own_channel(app):
    go(app, (6, 3))
    app.game.defenders[0].wait = 0.0
    app.update(0.01)
    assert heard(app, "reach") == [("warning", "reach")]
    assert app.channels["warning"].get_busy()
    app.start(Rules(), seed=1)
    go(app, place=(6, 3))
    app.update(0.01)
    assert heard(app, "comes_out") == [("warning", "comes_out")]


def test_every_place_is_different_in_mono(app):
    app.chosen["Speakers"] = "mono"
    for number in range(3):
        made = {pygame.sndarray.array(app.sound(
            "defender", number, above, side=side, reach=8)).tobytes()
            for above in range(-6, 7) for side in (-7, -4, -1, 0, 1, 4, 7)}
        assert len(made) == 13 * 7
    for name in ("step", "loose", "goalie", "aim", "shot", "banked"):
        made = {pygame.sndarray.array(app.sound(name, row)).tobytes()
                for row in range(7)}
        assert len(made) == 7


def test_the_computers_aim_stays_hidden_until_it_shoots(app):
    app.start(Rules(drill="goalie"), seed=2)
    shown = 0
    while shown < 4:
        app.update(0.01)
        g = app.game
        if g.state != METER:
            continue
        assert not heard(app, "aim") and not heard(app, "meter")
        aim, bank, views, pictures = g.aim, g.bank, set(), set()
        for g.aim, g.bank in ((2, 0), (4, 1), (3, -1)):
            app.panel.case(app.screen)
            app.panel.draw(app.screen, g)
            pictures.add(pygame.image.tobytes(app.screen, "RGB"))
            views.add(app.board_view())
        assert len(pictures) == len(views) == 1
        g.aim, g.bank = aim, bank
        shown += 1
    assert heard(app, "winds_up")
    app.game.bank = 0
    while app.game.state == METER:
        app.update(0.01)
    assert heard(app, "shot")[-1][2] == app.game.aim


# ---- playing by ear ------------------------------------------------------
def attack_by_ear(app, near):
    """Skate to the net, around the buzzes, and aim away from the knocks.

    It knows only what it hears: names, notes, and in which third of the way
    to one side a sound is. It acts at most every quarter of a second.
    """
    heard_now = []
    really = app.play

    def listen(group, name, *details, side=0, reach=3, **how):
        heard_now.append((name, details, zone(side, reach)))
        really(group, name, *details, side=side, reach=reach, **how)
    app.play = listen
    column, row, goalie = 4, 3, 3            # it was told: the center
    wait, going, aim, hold = 0.0, 0, 3, False
    buzz: dict[int, tuple] = {}              # above, zone
    press(app, pygame.K_SPACE)
    try:
        for _ in range(4000):
            app.update(0.01)
            wait -= 0.01
            alarm = loose = False
            for name, details, where in heard_now:
                if name == "step":
                    row = details[0]
                    column += going
                    going = 0
                elif name == "goalie":
                    goalie = details[0]
                elif name == "defender":
                    buzz[details[0]] = details[1], where
                elif name in ("reach", "comes_out"):
                    alarm = name
                elif name == "loose":
                    loose = True
                    hold = False
                elif name == "meter" and details[1]:
                    app.key_up(pygame.K_SPACE)
                    hold = False
                elif name in ("goal", "save", "lost"):
                    return name
            heard_now.clear()
            if app.game.state == READY:      # a penalty: it was told where
                buzz.clear()
                press(app, pygame.K_SPACE)
            if wait > 0 and not alarm:
                continue
            wait = 0.25
            shut = {above for above, where in buzz.values() if where >= 1}
            if hold:                         # the stick is back: aim
                best = 2 if goalie >= 3 else 4
                if aim != best:
                    press(app, pygame.K_UP if best > aim else pygame.K_DOWN)
                    aim += 1 if best > aim else -1
            elif loose:                      # near the ears, or where P is
                app.key(pygame.K_l)          # it may ask where the puck is
                words = app.spoken[-1].partition("The puck: ")[2]
                key = (pygame.K_RIGHT if "right" in words else
                       pygame.K_LEFT if "left" in words else
                       pygame.K_UP if "up" in words else pygame.K_DOWN)
                press(app, pygame.K_p if words.count("1") == 1
                      and "," not in words else key)
                column = app.game.place[0]   # L told it too
                going = 0
            elif alarm == "comes_out":
                going = -1
                press(app, pygame.K_LEFT)
            elif alarm or 0 in shut and column < GOAL - 2:
                up = (1 not in shut, row < 3)
                down = (-1 not in shut, row > 3)
                press(app, pygame.K_UP if up >= down else pygame.K_DOWN)
            elif column >= GOAL - near:
                app.key(pygame.K_SPACE)
                hold = True
            else:
                going = 1
                press(app, pygame.K_RIGHT)
        raise AssertionError("the attack never ended")
    finally:
        app.key_up(pygame.K_SPACE)
        app.play = really


@pytest.mark.parametrize("level, least", [("easy", 16), ("standard", 10)])
def test_goals_can_be_scored_by_ear_alone(tmp_path, level, least):
    app = make_app(tmp_path)
    app.welcoming = False
    app.draw = lambda: pytest.fail("no looking")
    ends = []
    for seed in range(40):
        app.start(Rules(level), seed=seed)
        attack(app)
        ends.append(attack_by_ear(app, 3))
    print(level, {end: ends.count(end) for end in set(ends)})
    assert ends.count("goal") >= least, ends


def test_goal_can_be_kept_by_ear_alone(tmp_path):
    """Move to the note of the shot, a third of a second after it."""
    saves = {}
    for listens in (True, False):
        app = make_app(tmp_path)
        app.welcoming = False
        app.start(Rules("easy", drill="goalie"), seed=5)
        while app.game.tally[1].shots < 40:
            app.played.clear()
            while app.game.state != FLIGHT:
                app.update(0.01)
            row = heard(app, "shot")[-1][2]
            run_for(app, 0.3)
            if listens and row != 3:
                app.key(pygame.K_UP if row > 3 else pygame.K_DOWN)
            while app.game.state == FLIGHT:
                app.update(0.01)
            app.key_up(pygame.K_UP)
            app.key_up(pygame.K_DOWN)
            while app.game.state == SHOW:
                app.update(0.01)
        saves[listens] = app.game.tally[1].saved
    assert saves[True] >= 34 and saves[False] < 25, saves


def test_sounds_and_speech_never_change_the_game(tmp_path):
    logs = []
    for choices in ({}, {"Speakers": "mono", "Announcements": "short"},
                    {"Sounds for blind players": "off"}):
        app = make_app(tmp_path)
        app.chosen.update(choices)
        app.welcoming, log, dice = False, [], random.Random(5)
        app.start(Rules(solo=True, period_seconds=60), seed=9)
        for _ in range(1500):
            key = dice.choice((pygame.K_UP, pygame.K_RIGHT, pygame.K_DOWN,
                               pygame.K_SPACE, pygame.K_p, pygame.K_d,
                               pygame.K_b))
            app.key(key)
            run_for(app, 0.05)
            app.key_up(key)
            if app.game is None:
                break
            log.append(app.board_view())
        logs.append(log)
    assert logs[0] == logs[1] == logs[2] and len(logs[0]) > 500


# ---- speech --------------------------------------------------------------
def test_results_are_told_with_the_next_attack(app):
    go(app, (6, 3))
    app.game.lose("cut off")
    count = len(app.spoken)
    run_for(app, 0.5)
    assert len(app.spoken) == count
    run_for(app, 1.5)
    assert app.spoken[-1] == (
        "A defender has the puck. Visitor's puck. You attack to the left. "
        "Press Space to start.")


def test_nothing_is_said_by_itself_during_an_attack(app):
    app.start(Rules(penalties=False), seed=1)
    attack(app)
    press(app, pygame.K_SPACE)
    count = len(app.spoken)
    while app.game.state != SHOW:
        app.update(0.01)
        assert len(app.spoken) == count


def test_a_goal_and_the_next_period_are_told(app):
    app.start(Rules(solo=True), seed=1)
    go(app, goalie=2)
    app.game.aim, app.game.clock = 4, 0.7
    shoot(app, 0.6)
    run_for(app, 2)
    assert app.spoken[-1] == (
        "Goal for you! End of the period. The sides change ends. Period 2. "
        "Home 1, Visitor 0. Face-off. Press Space. When the puck drops, "
        "press it again.")


@pytest.mark.parametrize("keep", [True, False])
def test_the_computers_attack(app, keep):
    app.start(Rules(solo=True, keep=keep), "You are Home. ", seed=4)
    assert "You are Home. Face-off." in app.spoken[-1]
    go(app)
    app.game.lose("cut off")
    app.show_events()
    count = len(app.spoken)
    run_for(app, 1.4)
    if keep:
        assert app.game.computer_has_puck
        assert app.spoken[-1] == (
            "A defender has the puck. The computer attacks, from your right. "
            "You are the goalie. Up and Down Arrow move you.")
        while app.game.state != LIVE:
            app.update(0.01)
        app.game.goalie = 3
        press(app, pygame.K_UP)
        assert app.game.goalie == 4 and heard(app, "goalie")
        press(app, pygame.K_LEFT)
        assert heard(app, "not_now") and not heard(app, "defender")
    else:
        assert len(app.spoken) == count
    for _ in range(9000):
        app.update(0.01)
        if not app.game.computer_has_puck:
            break
    run_for(app, 0.2)
    assert app.game.clock < 120
    assert len(app.spoken) > count
    assert "Your puck. You attack" in app.spoken[-1] or \
        "Goal for the computer! Home 0, Visitor 1. Face-off." in \
        app.spoken[-1]


def test_the_end_of_a_game_and_the_high_score(app):
    app.start(Rules(solo=True), "", "standard", seed=4)
    go(app)
    app.game.scores, app.game.clock, app.game.period = [3, 1], 0.02, 3
    run_for(app, 4)
    assert app.game.state == OVER
    assert "You win! Home 3, Visitor 1. A new high score!" in app.spoken[-1]
    assert app.records == {"standard": 3}
    app.draw()
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"


def test_every_kind_of_game_starts_and_draws(app):
    for page in ("Main menu", "Custom game", "Practice"):
        for line in main.App.PAGES[page]:
            if line in app.actions():
                app.leave_game()
                app.page, app.choice = page, main.App.PAGES[page].index(line)
                app.key(pygame.K_RETURN)
                assert app.page == "game", line
                press(app, pygame.K_SPACE)
                for _ in range(8):
                    run_for(app, 0.4)
                    app.draw()
                    press(app, pygame.K_F1)
                    app.page = "game"


def test_higher_notes_are_higher_in_the_picture():
    assert list(sounds.ROW_NOTES) == sorted(sounds.ROW_NOTES)
    assert np.diff(np.log2(sounds.ROW_NOTES)).min() > 0.2
    assert UP == (0, 1) and SPOTS == (2, 3, 4)
