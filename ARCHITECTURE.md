# Architecture

The design follows LED Baseball: a few flat files, with the rules apart from
everything else.

| File | Job | Knows about |
|---|---|---|
| `engine.py` | equal steps of time, and the list of events | nothing else |
| `classic.py` | rules of the original | `engine.py` |
| `handheld.py` | keys, words and sounds of the original | `classic.py`, `shell.py` |
| `game.py` | rules of the new game | `engine.py` |
| `waves.py` | tools for making sounds | nothing else |
| `sounds.py` | this game's sounds | `waves.py` |
| `panel.py` | lights, digits, menus and captions | nothing else |
| `picture.py` | the rinks | `game.py`, `classic.py`, `panel.py` |
| `gamemenu.py` | the main menu: games and options by type | nothing else |
| `shell.py` | menus, speech, settings, sound channels, main loop | `sounds.py`, `panel.py` |
| `together.py` | what the game shares with the pack: settings, reports, updates |
| `crashlog.py`, `speech.py`, `dialog.py`, `updates.py` | the log, safe speech, questions with buttons, new versions |
| `main.py` | this game's keys, words, menus and use of sounds | all of them |

`engine.py`, `waves.py`, `panel.py` and `shell.py` are the same, apart from
small fixes, in LED Basketball, LED Sub Chase, LED Tank Battle, LED Bowling,
LED Auto Race, LED Golf, LED Word Arcade, LED Codebreaker, LED Gravity, LED
Space Defense, LED Ski Slalom, LED Soccer and LED Hockey. Each game has its
own copy, so each stands alone.

## Two games

While the original is played, `App.original` is a `Handheld`. Methods of `App`
marked `or_original` pass their work to it. Menus, settings, speech and sound
are shared.

In a step of the original's time, the defense moves first, then the puck, then
the clock. Its states are `ready`, `live`, `shot`, `free`, `pause` and `over`.
The rest of this page is about the new game.

## The new game's state

    ready -> face -> ready -> live <-> meter -> flight -> show -> ready
                               ^ |                |
                               | v                v
                              loose <-------------+            over

- `ready` waits for the player.
- `face` is a face-off, before and after the puck drops.
- `meter` is the wind-up. Letting go early is a push.
- `loose` is a puck that slides or lies free.
- `show` is a short pause after a result.

`Rules` holds everything a kind of game may change, and `Level` holds a
difficulty. All other numbers are at the top of `game.py`.

## Which way is ahead

The rules know only one direction. Columns are counted from the attacker's own
end, so ahead is always +1. `way` says whether that is to the right or to the
left in the picture. The picture, the arrow keys, the sides of sounds and the
words all use it. So nothing in the rules can differ between periods.

## One step of time

The order settles anything that happens at once:

1. The attacker moves, or the meter climbs, or the puck moves one square.
2. The puck is blocked, taken, saved or in the net.
3. The defenders move, and a check is settled.
4. The goalie moves, or pokes at the puck.
5. The clocks: the period, the power play, then the attack. A shot on its way
   is not stopped by the horn.

So a player who steps away in the same step as a check gets away, and a goalie
who arrives in the same step as the puck is too late.

## Shots

`Shot` computes the whole path when the puck leaves the stick. A bank shot is
the same straight line on a rink that is folded at the board: the net is
mirrored behind the board, and every row past it is folded back. `bounce` is
the step at the board, and `seen` says whether anyone can tell where the puck
goes. The goalie, the picture and the sounds all ask `seen`.

A shot is settled by movement alone. Chance is used only for the goalie's
wandering before the shot, for the way a defender walks around a corner or
fouls, for where a check sends the puck, and for when the puck drops. All of
these can be seen and heard as they happen.

## One key instead of a shot mode

A short press is a push and a long one is a shot, so there is no mode to
remember. The aim changes with X, and with Up and Down Arrow while the Space
bar is held.

## Defenders and penalties

The nearest defender goes to the skater if it is close enough to see them. The
others stay near `lane()`, each in its own row in front of the net. After a
push, the nearest goes to the puck.

`is_foul()` is the whole penalty rule: the defender is not in front of the
skater. A defender who is beside the skater in such a place usually goes back
to its lane. How often it hits anyway is part of the difficulty.

## The computer's attacks

`ComputerPlayer` uses only what a player can use: hold a direction, press and
release. When you are the goalie, the same rules move you instead of the
computer's goalie, one part every 0.18 seconds. The computer's aim is not
told, drawn or played until it can be seen. A test compares pictures with
different aims.

## Same dice for both

Each side's n-th attack starts from the same seed. In a game for two players,
both meet the same defense. Face-offs have dice of their own.

## Time

`update(seconds)` cuts time into steps of a hundredth of a second and calls
`tick()` for each. The rules never look at a clock, a key or a sound device.
So the same presses at the same steps with the same seed always give the same
game. A test plays one game at several frame rates and compares them.

The main loop uses `time.perf_counter`, runs several hundred times a second,
and never catches up by more than a tenth of a second. The picture is drawn at
most 60 times a second, and only when something has changed.

## Events

The rules add to `events` when something happens. `main.py` reads them after
each step. Events make sounds and words, and never change the rules. A test
plays the same game with sounds on, in mono and off, and checks that nothing
differs.

## Sound

Each kind of sound has its own channel. A new sound takes the place of the old
one in its channel, and nothing is ever queued, so no sound comes late. The
mixer's buffer is 256 samples, about 6 thousandths of a second. The delay of a
real sound card has not been measured.

`play(..., side=)` places a sound. In stereo that is a place between the ears.
In mono, `with_ticks()` adds ticks that can be counted.

If the sound device does not open, the game says so, goes on in silence and
offers to try again.

## Speech

`make_speaker()` is LED Football's, using accessible_output2. `announce()`
waits until a result's sounds are over. Questions are answered at once, and
`duck` makes the game softer while they are.

## Stopping

Losing the window, Escape and F1 open the game menu. No time passes there, and
held keys are let go. Going on counts in for just over a second.

## Settings and high scores

`PAGES` lists the menu pages and `OPTIONS` lists every choice with its values
and default. Settings and high scores are two JSON files. They are written to
a new file which then replaces the old one. Values that make no sense are
ignored when they are read.

## The picture and the help page

The picture is made of lights, seven-segment digits and simple shapes. Each
kind of thing has its own shape as well as its own colour. `assets/help.html`
is made from README.md and ACCESSIBILITY.md by `make_help.py`.
