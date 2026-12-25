"""The original Hockey, checked against its manual and videos."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import handheld
from classic import (BEATS, DOWN, FREE, GOALIE, HOME, LIVE, OVER, PAUSE,
                     READY, RIGHT, RINK, SHOT, SPOTS, UP, VISITOR, ZONES,
                     Original, Rules)


def alone(place=(2, 0), **men):
    """A game in play, with defenders that stay where they are."""
    game = Original()
    game.state, game.place = LIVE, place
    game.men = {home: spot for home, spot in zip(ZONES, men.values())}
    game.defend = lambda: None
    game.take_events()
    return game


def kinds(game):
    return [event[0] for event in game.take_events()]


def test_the_start():
    game = Original()
    assert game.team == VISITOR and game.place == (4, 0)
    assert set(game.defenders) == {(1, 2), (2, 2), (3, 2), (2, 1)}
    assert game.minutes == 20 and len(RINK) == 18 and len(SPOTS) == 7
    game.update(5)                       # nothing runs before an arrow
    assert game.state == READY and game.clock == 150
    game.move(UP)
    game.update(1)
    assert game.state == LIVE and game.clock == pytest.approx(149)


@pytest.mark.parametrize("place", sorted(RINK))
def test_a_free_shot_goes_in_from_seven_places_only(place):
    game = alone(place)
    game.shoot()
    while game.state == SHOT:
        game.update(0.01)
    assert (game.scores[VISITOR] == 1) == (place in SPOTS)
    if place in SPOTS:
        assert game.state == PAUSE
        game.update(2)
        assert game.team == HOME and game.place == (0, 0)


def test_a_shot_from_beside_the_net_passes_the_goalie():
    for place in ((1, 2), (3, 2)):
        assert alone(place, goalie=(2, 2)).is_open()
    for place in ((2, 1), (2, 0)):
        assert not alone(place, goalie=(2, 2)).is_open()


def test_a_blocked_shot_is_loose_and_can_be_won_back():
    game = alone((2, 0), goalie=(2, 1))
    game.shoot()
    game.update(0.4)
    assert game.state == FREE and "blocked" in kinds(game)
    game.dice.choice = lambda ways: (2, 0)
    game.update(0.4)
    assert game.state == LIVE and game.puck is None


def test_a_defender_that_gets_the_loose_puck_ends_the_turn():
    game = alone((0, 0), goalie=(2, 2), man=(3, 1))
    game.state, game.puck, game.wait = FREE, (4, 1), 0.1
    game.dice.choice = lambda ways: (3, 1)
    game.update(0.2)
    assert ("taken",) in game.events
    game.update(1)
    assert game.team == HOME


def test_the_second_bump_is_a_penalty():
    game = alone((2, 0), goalie=(2, 2), man=(2, 1))
    game.move(UP)
    assert kinds(game) == ["bump"] and game.state == LIVE
    game.move(DOWN)                      # the boards are not a bump
    game.move(UP)
    assert "penalty" in kinds(game)
    game.update(1.4)
    assert game.team == HOME and len(game.men) == 3 and game.minutes == 20
    assert game.box == pytest.approx(15)


def test_the_man_in_the_box_comes_back_after_2_minutes_of_the_clock():
    game = Original(Rules(steals=False), seed=2)
    game.line_up(short=True)
    game.move(UP)
    game.update(14.9)
    assert len(game.men) == 3
    game.update(0.2)
    assert len(game.men) == 4 and game.box == 0
    game.turnover("steal")
    game.line_up()
    assert len(game.men) == 4


def test_standing_beside_a_defender_costs_the_puck_in_the_end():
    lost = set()
    for seed in range(12):
        game = Original(seed=seed)
        game.move(UP)
        while game.state == LIVE:
            game.place = (2, 0)
            game.men = {GOALIE: (2, 2), (2, 1): (2, 1)}
            game.update(0.31)
            game.clock = 100
        lost.update(kinds(game))
    assert {"steal", "poke"} <= lost


def test_periods():
    game, opened = Original(seed=5), []
    for period in (1, 2, 3):
        assert game.period == period and game.clock == 150
        opened.append(game.team)
        game.move(UP)
        game.clock = 0.02
        game.update(2)
    assert game.state == OVER and opened[0] == VISITOR


def test_a_shot_in_the_air_at_the_siren_still_counts():
    game = alone((2, 1))
    game.shoot()
    game.clock = 0.1
    game.update(1)
    assert game.scores == [0, 1]
    game.update(3)
    assert game.period == 2


def test_each_defender_keeps_to_its_area():
    game = Original(Rules(steals=False), seed=1)
    game.move(UP)
    for _ in range(3000):
        game.clock = 100
        game.update(0.1)
        assert all(place in ZONES[home] for home, place in game.men.items())


@pytest.mark.parametrize("speed", BEATS)
def test_whole_games_stay_sound(speed):
    for seed in range(3):
        game, dice = Original(Rules(speed), seed), random.Random(seed)
        while game.state != OVER:
            if dice.random() < 0.2:
                game.shoot()
            else:
                game.move(dice.choice((UP, UP, (-1, 0), RIGHT, DOWN)))
            game.update(0.25)
            everyone = [game.place, *game.defenders]
            assert len(set(everyone)) == len(everyone)
            assert set(everyone) <= RINK


def test_the_same_presses_give_the_same_game():
    ends = []
    for step in (0.01, 0.05, 0.1):
        game = Original(seed=4)
        for turn in range(300):
            game.move((UP, (-1, 0), UP, RIGHT, DOWN)[turn % 5])
            if game.is_open():
                game.shoot()
            for _ in range(round(0.3 / step)):
                game.update(step)
        ends.append((game.scores, game.place, game.men))
    assert ends[0] == ends[1] == ends[2]


# ---- the app ---------------------------------------------------------------
@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start_original("1", seed=2)
    return app


def test_the_start_is_told(app):
    assert app.spoken[-1] == ("Period 1. Visitor's puck. You are in the "
                              "right corner. Press an arrow to start.")
    app.key(pygame.K_DOWN)
    assert app.spoken[-1] == ("Home 0, Visitor 0. Period 1, 20 on the "
                              "clock.")
    assert app.game.state == READY


def test_asking_changes_nothing(app):
    app.key(pygame.K_UP)
    for place in ((4, 1), (1, 3), (2, 3), (3, 3)):
        app.game.place = place
        before = app.board_view()
        for key in "sctdlbng":
            app.key(ord(key))
            assert app.spoken[-1].endswith(".")
        assert app.board_view() == before


def test_a_penalty_is_told(app):
    app.key(pygame.K_UP)
    run_for(app, 0.1)
    app.game.turnover("penalty")
    run_for(app, 2)
    assert heard(app, "two_whistles")
    assert app.spoken[-1].startswith(
        "Penalty! Home's puck. One defenseman is in the penalty box.")
    app.draw()


def test_a_blind_player_can_score(tmp_path):
    """Wander about, and shoot only when the two bells are heard."""
    app, goals = make_app(tmp_path), 0
    app.welcoming = False
    dice = random.Random(1)
    app.start_original("1", seed=3)
    for _ in range(500):
        app.key(dice.choice((pygame.K_UP, pygame.K_UP, pygame.K_LEFT,
                             pygame.K_RIGHT)))
        for _ in range(30):
            app.played.clear()
            app.update(0.01)
            if heard(app, "open_way"):
                app.key(pygame.K_SPACE)
            goals += len(heard(app, "sirens"))
    assert goals >= 3


def test_all_defenders_are_heard_and_the_goalie_differs(app):
    app.key(pygame.K_UP)
    app.game.defend = lambda: None
    app.played.clear()
    run_for(app, 0.8)
    made = [sound[2] for sound in heard(app, "defender")]
    assert made.count(1) >= 1 and made.count(0) >= 3


def test_the_end_and_the_high_score(app):
    app.key(pygame.K_UP)
    app.game.period, app.game.clock, app.game.scores = 3, 0.02, [6, 8]
    run_for(app, 4)
    assert ("Visitor wins! Home 6, Visitor 8. A new high score!"
            in app.spoken[-1])
    app.draw()
    app.key(pygame.K_RETURN)
    assert app.page == "Main menu" and app.records == {"original 1": 8}


def test_other_options_give_no_high_score(app):
    app.chosen[handheld.MEN] = "1"
    app.start_original("1")
    assert len(app.game.men) == 2 and app.original.record == ""


def test_the_menu_stops_the_original(app):
    app.key(pygame.K_UP)
    app.key(pygame.K_ESCAPE)
    clock = app.game.clock
    run_for(app, 2)
    assert app.page == "Game menu" and app.game.clock == clock
    app.actions()["Start this game again"]()
    assert app.original.speed == "1" and app.game.clock == 150


def test_random_keys_never_break_it(app):
    dice = random.Random(8)
    keys = [*handheld.ARROWS, pygame.K_SPACE, *map(ord, "sctdlbngpxb")]
    for turn in range(2500):
        app.key(dice.choice(keys))
        app.update(0.1)
        app.prompt(), app.what_to_do(), app.score_line()
        if turn % 25 == 0:
            app.draw()
        if app.page != "game":
            break
    app.actions()["Play the computer"]()
    assert app.original is None and app.HINT == app.NEW_HINT
