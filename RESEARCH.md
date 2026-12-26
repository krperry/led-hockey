# Research

The main game is Mattel Electronics Hockey, model 2946, of 1978. This says
what is known about it, how it was found, and what is a guess.

## Sources

Read on 24 and 25 December 2026:

- **Manual:** [Internet
  Archive](https://archive.org/details/manuals-handheld-games-Mattel-Hockey)
- **Video A:** [Jon Gerow](https://www.youtube.com/watch?v=UHYylWLKzdk). The
  lights were measured here.
- **Video B:** [EMCEscher](https://www.youtube.com/watch?v=YHt-bdTxWx0). The
  whistles, the beeps and the ticking were measured here.
- **MAME:** the notes and light layout of its driver for this game. The game's
  program was not read or run.
- [Retro Tech Wiki on Mattel Hockey](https://retrotechwiki.com/Mattel_Hockey)
- [Retro Tech Wiki on its
  documentation](https://retrotechwiki.com/Mattel_Hockey_Documentation)
- [Toy Tales on the Mattel Electronics catalogue of
  1979](https://toytales.ca/mattel-electronics-catalogue-1979/)
- [Handheld Empire's list of Mattel
  games](https://handheldempire.com/manufacturer.jsp?manufacturer=40)
- [Retro Handheld Games on Mattel](https://www.retrohandheldgames.com/mattel)

A small program lined up the frames of video A, because the camera moves, and
read all lights 25 times a second. That gave about 45 seconds of play with
seven goals and one penalty.

## What other pages say

- Mattel Electronics released Hockey in 1978 as model 2946. It had an LED
  display, used one 9-volt battery and was made in Hong Kong.
- Retro Tech Wiki says that one or two players took turns to skate an attacker
  past three defenders and a goalie. It describes three periods of 20 minutes
  on a fast clock, a switch with two speeds, and a penalty for bumping twice
  in one possession.
- It also says that a different game was sold in Canada in the same case, and
  that older Hockey units run the same program as Mattel's Soccer.
- Toy Tales says that the catalogue of 1979 added electronic versions of
  Hockey, Soccer and Football II.
- The sources disagree about the number of players: Handheld Empire lists one,
  and Retro Tech Wiki says one or two.
- None of them names a designer.

## How it plays

| Fact | Finding | Source |
|---|---|---|
| Places | 18: 5 columns by 3 rows, and 3 behind the net | manual, video A |
| Start of the defense | goalie before the net, one man on each side of him and one behind | manual, videos |
| Start of the player | right corner for Visitor, left for Home | manual, videos |
| Places to shoot from | 7, in a picture | manual |
| A shot from beside the goalie | goes in, though the goalie is before the net | video A |
| Period | 3 of them, shown as 20 minutes | manual |
| A minute of the clock | about 7.5 s, so 150 s for a period | video A |
| A tick | about 0.31 s | video B |
| Second bump | two whistles, and the middle defenseman goes to the box | manual, video A |
| Dark after a goal | about 1.5 to 2 s | video A |

- All seven places have a straight or diagonal line to the net. That explains
  why these and no others count, and why shots from the sides pass the goalie.
- Which light is the shooter's: it blinks while the puck is loose (manual).

### The defense

The same method as in LED Basketball: each defender stays near its place and
leans toward the player. This table compares how often each light had a
defender or the goalie at speed 1. The numbers of the video come from a short
time, and they lean to one side because the player did.

| Row | Video A | This game |
|---|---|---|
| 4 | -- .10 .09 .06 -- | -- .09 .23 .09 -- |
| 3 | .11 .53 .75 .77 .23 | .08 .71 .73 .71 .08 |
| 2 | .09 .31 .69 .12 .13 | .04 .26 .68 .25 .05 |

The title of [another video](https://www.youtube.com/watch?v=wXUK-0kRCBI) says
that its player made 93 goals in a game. A simple program that waits for an
opening makes about as many here.

### The sounds

| Sound | Measured |
|---|---|
| Whistle | 1435, 1593 and 1765 Hz mixed, about 0.6 s; two for a penalty |
| Goal | four rising sirens in about 1.7 s |
| Bump | about 1970 Hz for 0.1 s |
| Beep | about 1765 Hz for 0.1 s |

## Guesses

- Speed 2 was not in the measured parts. It is twice as fast here, as in
  Mattel's Basketball, which has the same kind of processor.
- The puck takes 0.33 seconds for each light, also as in Basketball.
- How often a defender steals the puck or knocks it loose. The manual says
  that both happen, and more often if you stand still. In video A the player
  stood beside defenders for seconds and lost nothing, so both are rare here.
- Where a loose puck goes. The manual says only that it bounces freely.
- The exact notes of the sirens
- The siren at the end of a period is two of the goal's sirens, and at the end
  of the game seven.

## Not in the original

- The slow speed, fewer defensemen, other lengths of periods, and play without
  steals
- The sounds of steps, defenders and the loose puck, the bells when the way is
  clear, and all speech

## The new game

The new kinds of game are not from any handheld. These are their own ideas:

- A rink of 9 by 7 with a way around behind the net
- Skating that gets faster while you keep going the same way
- A net with three parts, an aim, a power meter, bank shots and rebounds
- A goalie who has to move to the puck, and a player who is the goalie
- Face-offs that are won by reacting, and a puck that slides and bounces
- Penalties against the defenders, with a power play
- Notes for the rows and sides for the ends of the rink
- The colours, shapes, layout and every sound

## Where everything here comes from

- **Rules, drawing and words:** written for this game.
- **Sounds:** made from arithmetic by `sounds.py` and `waves.py`. There are no
  recordings of any device, and no music.
- **Voice in the opening announcement:** the speech that comes with Windows.
- **Code for menus, speech and sound:** adapted from LED Baseball and LED
  Football, by the same author, under the MIT License.
- **Icon:** drawn by `picture.py`.

No program, picture or recording of the handheld is in this game. Its sounds
are made again from measured notes. The videos were only used to measure.
