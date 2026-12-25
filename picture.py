"""Draws the rink, its lights and its numbers."""
import pygame

import classic
from game import (BEHIND, BEST, COLUMNS, FACE, FLIGHT, GOAL, LEVELS, LOOSE,
                  METER, MIDDLE, ROWS, SPOTS, Game)
from panel import BLACK, BOARD, RED, WHITE, YELLOW, Panel

BLUE, PALE, PURPLE = (90, 170, 255), (240, 240, 250), (230, 130, 255)
ORANGE, LINE = (255, 160, 60), (90, 120, 160)
WIDE, HIGH = 104, 66                         # between two lights
MIDDLE_X, BOTTOM = 600, 650
# Each defender has its own shape as well as its own colour.
SHAPES = (("frame", BLUE), ("ring", PALE), ("open diamond", PURPLE))


def spot(game: Game, place: tuple) -> tuple[int, int]:
    """Where a square is in the picture. Sides change ends each period."""
    return (round(MIDDLE_X + game.way * (place[0] - COLUMNS // 2) * WIDE),
            round(BOTTOM - place[1] * HIGH))


class Rink(Panel):
    CASE = (38, 62, 112)
    TRIM = (200, 225, 250)

    def draw(self, surface, game: Game) -> None:
        self.scoreboard(surface, game)
        self.lines(surface)
        squares = [(column, row) for column in range(GOAL)
                   for row in range(ROWS)]
        if game.rules.behind:
            squares += BEHIND
        for place in squares:
            self.light(surface, spot(game, place), "off")
        self.net(surface, game)
        for defender in game.defenders:
            shape, color = SHAPES[defender.number]
            place = spot(game, defender.place)
            self.light(surface, place, shape, color, 20)
            if defender.reach > 0:
                self.text(surface, "!", place, 36, YELLOW)
        self.light(surface, spot(game, game.place), "dot", RED, 19)
        self.puck(surface, game)
        self.meter(surface, game)

    def scoreboard(self, surface, game) -> None:
        if game.practice:
            self.text(surface, "PRACTICE", (600, 72), 46)
        else:
            self.window(surface, (250, 24), "HOME", f"{game.scores[0]:2d}",
                        28)
            self.window(surface, (950, 24), "VISITOR",
                        f"{game.scores[1]:2d}", 28)
            left = int(game.clock + 0.99)
            self.window(surface, (520, 24), "TIME",
                        f"{left // 60}:{left % 60:02d}", 28)
            self.window(surface, (700, 24), "PERIOD" if game.period < 4 else
                        "OVERTIME", str(game.period), 28)
        if not game.face:                        # who has the puck
            x = 130 if game.team == 0 else 1070
            self.light(surface, (x, 72), "right" if game.way > 0 else
                       "left", YELLOW, 16)

    def lines(self, surface) -> None:
        color = WHITE if self.contrast else LINE
        top = BOTTOM - ROWS * HIGH + HIGH // 2
        left, width = MIDDLE_X - COLUMNS * WIDE // 2, COLUMNS * WIDE
        pygame.draw.rect(surface, color, (left, top, width, ROWS * HIGH), 4,
                         border_radius=60)
        red = WHITE if self.contrast else (150, 50, 55)
        for x, thick in ((MIDDLE_X, 4), (left + WIDE, 2),
                         (left + width - WIDE, 2)):
            pygame.draw.line(surface, red, (x, top + 4),
                             (x, top + ROWS * HIGH - 5), thick)
        pygame.draw.circle(surface, color,
                           (MIDDLE_X, BOTTOM - MIDDLE * HIGH), 80, 2)

    def net(self, surface, game) -> None:
        """Both nets, the aim, and the goalie of the one attacked."""
        for column in (0, GOAL):
            x, high = spot(game, (column, SPOTS[-1]))
            low = spot(game, (column, SPOTS[0]))[1]
            box = pygame.Rect(x - 28, high - HIGH // 2 + 3, 56,
                              low - high + HIGH - 6)
            if column == GOAL:
                pygame.draw.rect(surface, BLACK, box)
                pygame.draw.rect(surface, WHITE, box, 3)
        x = spot(game, (GOAL, 0))[0]
        # Nobody can see where the computer aims until it is clear.
        hidden = game.computer_has_puck and not (
            game.state == FLIGHT and game.shot.seen)
        if not hidden and game.state != FACE:
            y = spot(game, (GOAL, game.aim))[1]
            pygame.draw.rect(surface, YELLOW, (x - 23, y - 27, 46, 54), 4)
            if game.bank:
                y = BOTTOM - (ROWS - 1) * HIGH if game.bank > 0 else BOTTOM
                self.light(surface, (MIDDLE_X + game.way * 2 * WIDE,
                                     y - 18 * game.bank),
                           "up" if game.bank > 0 else "down", YELLOW, 12)
        self.light(surface, spot(game, (GOAL, game.goalie)), "bars", ORANGE,
                   17)
        if game.goalie_poke > 0:
            self.text(surface, "!", spot(game, (GOAL, game.goalie)), 36,
                      YELLOW)

    def puck(self, surface, game) -> None:
        if game.state == FACE:
            if game.dropped:
                self.light(surface, spot(game, game.place), "diamond",
                           YELLOW, 30)
        elif game.puck:
            self.light(surface, spot(game, game.puck), "cross"
                       if game.state == LOOSE else "dot", YELLOW, 13)
        else:
            x, y = spot(game, game.place)
            self.light(surface, (x + 22 * game.way, y + 18), "dot", YELLOW,
                       7)

    def meter(self, surface, game) -> None:
        """Ten lights above the rink. The best one is marked."""
        if game.power_play > 0 and not game.face:
            self.text(surface, f"POWER PLAY {int(game.power_play + 0.99)}",
                      (985, 160), 22, YELLOW)
        hidden = game.computer_has_puck
        level = game.meter_level if game.state == METER and not hidden else 0
        left = 420
        self.text(surface, "SHOOTS!" if hidden and game.state == METER
                  else "POWER", (left - 60, 160), 18)
        for n in range(LEVELS):
            cell = pygame.Rect(left + n * 40, 146, 34, 28)
            color = (90, 60, 60) if n >= BEST else (46, 22, 26)
            if n < level:
                color = self.lit(YELLOW if self.contrast or n == BEST - 1
                                 else RED)
            pygame.draw.rect(surface, color, cell)
            if n == BEST - 1:
                pygame.draw.rect(surface, WHITE, cell.inflate(6, 8), 3)


    # ---- the original game -----------------------------------------------
    def original(self, surface, game) -> None:
        """Eighteen lights, the goal and two penalty boxes."""
        def place(where):
            return 600 + (where[0] - 2) * 150, 610 - where[1] * 115

        color = WHITE if self.contrast else LINE
        red = WHITE if self.contrast else (150, 50, 55)
        pygame.draw.rect(surface, color, (240, 215, 720, 450), 3,
                         border_top_left_radius=170,
                         border_top_right_radius=170)
        pygame.draw.line(surface, color, (243, 555), (957, 555), 3)
        pygame.draw.line(surface, red, (290, 322), (910, 322), 2)
        for x in (450, 750):
            pygame.draw.circle(surface, red, (x, 495), 56, 2)
        shown = game.state == classic.PAUSE and game.good
        net = pygame.Rect(540, 292, 120, 48)
        pygame.draw.rect(surface, YELLOW if shown else color, net,
                         0 if shown else 3)
        for x in range(560, 660, 20):
            pygame.draw.line(surface, color, (x, 292), (x, 339), 1)
        for where in classic.RINK:
            self.light(surface, place(where), "off")
            if where in classic.SPOTS:           # a shot can go in from here
                left, top = place(where)
                pygame.draw.line(surface, color, (left - 20, top + 34),
                                 (left + 20, top + 34), 3)
        for home, guard in game.men.items():
            shape, tint = (("ring", ORANGE) if home == classic.GOALIE else
                           ("frame", BLUE))
            self.light(surface, place(guard), shape, tint, 20)
        self.light(surface, place(game.place),
                   "dot" if game.puck is None else "open diamond", RED, 22)
        if game.puck:
            self.light(surface, place(game.puck), "dot", YELLOW, 12)
        for side, x in enumerate((180, 1020)):   # who committed the penalty
            box = pygame.Rect(x - 45, 235, 90, 50)
            pygame.draw.rect(surface, color, box, 3)
            self.text(surface, "PENALTY", (x, 218), 15, color)
            if game.box and side != game.team:
                self.light(surface, box.center, "frame", BLUE, 16)
        self.window(surface, (300, 24), "HOME", f"{game.scores[0]:2d}", 28)
        self.window(surface, (490, 24), "PERIOD", str(game.period), 28)
        self.window(surface, (690, 24), "MINUTES", f"{game.minutes:2d}", 28)
        self.window(surface, (900, 24), "VISITOR", f"{game.scores[1]:2d}",
                    28)
        x = 180 if game.team == classic.HOME else 1020
        self.light(surface, (x, 72), "right" if x < 600 else "left", YELLOW,
                   16)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (38, 62, 112), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (100, 100, 824, 824), border_radius=80)
    for way in (-1, 1):                          # two crossed sticks
        pygame.draw.line(big, YELLOW, (512 + 270 * way, 200),
                         (512 - 170 * way, 690), 62)
        pygame.draw.line(big, YELLOW, (512 - 170 * way, 690),
                         (512 - 310 * way, 690), 62)
    pygame.draw.ellipse(big, RED, (372, 750, 280, 110))


assert BOARD.right > MIDDLE_X + COLUMNS * WIDE // 2
