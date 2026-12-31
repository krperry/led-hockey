# LED Hockey

Mattel's little Hockey handheld of 1978, made again for blind and sighted
players. You can play it entirely by ear. Sighted players get a rink made of
lights. Both play the same game by the same rules.

Three defensemen and a goalie guard the net. Wait for an opening, step in, and
shoot before it closes.

There is also a new game, with aimed shots, bank shots and a net that you keep
yourself.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-hockey/releases/latest) and run it.
You do not need Python or an administrator password. The installer is not
signed, so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## The original game

Choose Play. It starts at speed 1. Options has speed 2, where the defense is
twice as fast, and a slow speed that is ours, for learning.

1. Visitor starts in the right corner of row 1, and Home in the left one. One
   person can play for both teams, or two people take turns.
2. Press an arrow to start. Each press is one step.
3. When you hear two quick bells, nobody is in the way. Press the Space bar to
   shoot.
4. After one beep or two, the puck is loose. Skate to it before a defender
   does.

The rules:

- The rink has 5 columns and 4 rows. The net is in the middle, between row 3
  and row 4. Row 4 is behind the net and has only the 3 middle places.
- A shot flies straight or diagonally. It goes in from the seven places below,
  unless a defender or the goalie is in its way.
- From row 3, just left or right of the middle, the shot passes the goalie.
- Each defender keeps to a part of the rink. The goalie leaves the net too.
- One bump into a defender is free in each turn. The second is a penalty: the
  other team gets the puck, and one defenseman is in the box for 2 minutes of
  the clock, or until that team loses the puck.
- A defender beside you may steal the puck or knock it loose. Standing still
  makes that likelier.
- After a goal, a steal or a penalty the other team has the puck.
- There are three periods of 2 and a half minutes. The clock counts 20.
  Visitor opens the first period. Then the computer decides.

The places to shoot from are marked X, and the net is between rows 3 and 4.
Your step has a second, higher note there.

    row 4     . . .
    row 3   . X X X .
    row 2   X . X . X
    row 1   . . X . .

| Key | What it does |
|---|---|
| Arrows | One step for each press |
| Space bar | Shoot |
| S | Score. Down Arrow also tells it before you start, as on the original. |
| C or T | Period and game clock, and how long a penalty still lasts |
| D | Where the goalie and the defensemen are |
| W | Where you are, and whether the way is clear |
| B | Where the loose puck or the net is |
| G | Everything about the game |
| Backspace, F1, Escape | As in the extended games |

## Options of the original

- **Speed:** 1; 2; slow. At first 1.
- **Defensemen in the original game:** 3, 2 or 1. At first 3.
- **Length of an original period:** 2 and a half minutes; 1 minute; 5 minutes.
  At first 2 and a half minutes.
- **The defense can take the puck from you:** on at first

Only games with the original's options count for the high score.

[RESEARCH.md](RESEARCH.md) says how the original was measured and what is not
known.

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game type** is original or extended. Original is the game of the
   handheld. Extended has the newer games.
3. **Extended game** chooses one of the newer games. This line is there only
   when Game type is extended.
4. **Options** has the options of that type.
5. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## How to play the extended games

Set Game type to extended, and choose one under Extended game. Their practice
is in Options, under Practice.

1. Press the Space bar for the face-off. Wait for the clack of the puck, and
   press Space again at once. If you are faster, you attack.
2. Press the Space bar to start your attack. The game says whether you attack
   to the right or to the left. Skate with the arrow keys, around the
   defenders.
3. Hold the Space bar to shoot. Choose a part of the net with Up or Down
   Arrow, and let go on the note with a bell in it, or on the marked light.
4. When the computer attacks, you are the goalie. Move with Up and Down Arrow
   to where the puck will go.

## Keys of the extended games

| Key | What it does |
|---|---|
| Arrows | Skate. Hold one to go faster. |
| Space bar | Start, and go for the puck at a face-off. Hold it to shoot, and let go. Tap it to push the puck ahead. |
| Up and Down Arrow, while you hold Space | Aim higher or lower |
| X | Aim at the next part of the net |
| B | Bank shot off the upper board, off the lower board, or a straight shot |
| F | Take a loose puck beside you |
| Q and P | The face-off for Home and for Visitor, in a game for two |
| S | Score |
| T | Period, time left, seconds left for this attack, and how long a power play still lasts |
| G | The net, the goalie and your aim, with the sound of the net |
| D | Where the defenders are |
| W | Where you and the puck are |
| K | Numbers of this game |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

The question keys never change the game.

## Rules of the extended games

- The rink has 9 columns and 7 rows. Row 1 is at the bottom. The net is at the
  end, in rows 3, 4 and 5: the low, middle and high part.
- Three periods of 2 minutes. The clock runs only during attacks. The sides
  change ends after each period.
- After a tie there is one more period, and the first goal wins. If nobody
  scores, it stays a tie.
- A face-off starts each period, and play after a goal. The puck drops after a
  wait that nobody can foresee. Too early gives the puck to the other side.
- Otherwise the sides attack in turn. An attack may last 30 seconds. The last
  5 tick.
- A shot that is on its way at the end of a period still counts.

### Skating

- The first step takes 0.27 seconds. If you keep going the same way, each step
  takes 0.18 seconds. Every turn starts slowly again.
- There is a way around behind the net. Skate along row 2 or 6 until you are
  beside the net. Then Up or Down Arrow takes you around it in half a second.
  You cannot shoot from there.

### Shooting

- The meter has 10 lights. Harder shots are faster. Light 8 is the hardest
  that stays low. With 9 or 10 the puck hits the glass and comes back.
- A weak shot goes only so far: about one and a half squares for each light.
  Then the puck lies free.
- A shot flies in a straight line to the part you aim at. If a defender stands
  on the line, it is blocked, and the puck jumps back a little.
- Too sharp an angle hits the post. You may aim at most one and a half rows
  higher or lower for each column to the net.
- A bank shot bounces from a board once. The goalie cannot tell where it goes
  before it has hit the board. It may come from any angle, but it takes
  longer.
- The goalie follows you, but sometimes wanders. After the shot it needs a
  moment to react, then moves one part at a time.
- The goalie holds a shot with up to 5 lights. Harder shots jump back from its
  pads, and you may shoot again.
- There is no luck in any shot. The same shot with everyone in the same place
  always ends the same way.

### Loose pucks

- Tap the Space bar to push the puck 3 squares, the way you last moved.
- A loose puck slides one square every 0.11 seconds and bounces once from the
  boards.
- Run onto it, or press F when it is beside you. If it is farther away, you
  lose a moment.
- A defender who gets to it takes it, and your attack is over.

### Defenders and the goalie's stick

- Each defender holds a lane in front of the net. The nearest one comes to
  you.
- A defender beside you warns, then checks you: the puck slides away 2
  squares, and you cannot skate for a moment. Step away in time and the
  defender loses its balance.
- Within 2 squares of the net, the goalie goes for the puck: four chirps, and
  half a second later it pokes the puck away. From 3 squares away you have
  time.

| Difficulty | A defender steps every | Warning before a check | The goalie reacts in |
|---|---|---|---|
| Easy | 0.75 seconds | 0.6 seconds | 0.5 seconds |
| Standard | 0.56 seconds | 0.48 seconds | 0.4 seconds |
| Challenging | 0.42 seconds | 0.36 seconds | 0.31 seconds |

### Penalties and power plays

1. A defender may check you only from the front. A check from the side or from
   behind is a penalty.
2. That defender goes to the penalty box. You keep the puck, and go on where
   you are.
3. The power play lasts 20 seconds of your own attacks. What is left goes on
   in your next attack. T tells how much.
4. You hear a sound when 5 seconds are left, and when the defender is back.
5. A goal ends the power play. There is never more than one penalty at a time.

### Keeping goal

You hear when the computer is about to shoot, but not where. The shot tells
the part of the net. For a bank shot, the note comes after the board. Start in
the middle: from there, each part is one step away. A hard shot jumps back
from you, and the computer may shoot again.

## The extended games

- **Play the computer:** you are Home, against two defenders. When the
  computer attacks, you are the goalie. Settings can have its attacks played
  in a moment instead.
- **Easy game:** the same, easy.
- **Challenge the computer:** three quick defenders and a quick goalie.
- **Two players:** two people take turns to attack at the keyboard. The
  computer's defenders and goalie play for the other side. Both sides' first
  attacks meet the same defense, and so on, so it is fair.
- **Custom game:** choose the difficulty, players, defenders, length, what
  happens in a tie, penalties, and the way behind the net.
- **Practice:** reading the goalie, empty ice, catching the puck, bank shots,
  moving defenders, power play, face-offs, and keeping goal. There are no
  clocks. Moving defenders, power play and face-offs use the difficulty
  in Options.

## Options of the extended games

The Custom game uses these. Moving defenders, Power play and Face-offs, in
Practice, use the Difficulty too. The other games have settings of their own.

- **Difficulty:** easy; standard; challenging. At first standard.
- **Players:** you and the computer; two players. At first you and the
  computer.
- **Defenders:** 1, 2 or 3. At first 2.
- **Minutes in a period:** 1, 2, 3 or 5. At first 2.
- **Tied games:** overtime; end in a tie. At first overtime.
- **Penalties:** on at first
- **The way behind the net:** open; closed. At first open.
- **Practice:** Reading the goalie; Empty ice; Catching the puck; Bank shots;
  Moving defenders; Power play; Face-offs; Keep goal; Practice guide.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### The original game

| Control | What it does |
| --- | --- |
| Directional pad or left stick | One step for each press. |
| A | Shoot. |
| B | Where the loose puck or the net is. |
| X | Where you are, and whether the way is clear. |
| Y | Where the goalie and the defensemen are. |
| Left bumper or Left trigger | Period and game clock, and how long a penalty still lasts. |
| Right bumper | Score. Down also tells it before you start, as on the original. |
| Right trigger | Everything about the game. |

### The extended games

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Skate. Hold one to go faster. |
| Directional pad or left stick, up and down, while you hold A | Aim higher or lower. |
| A | Start, and go for the puck at a face-off. Hold it to shoot, and let go. Tap it to push the puck ahead. |
| B | Take a loose puck beside you. |
| X | Aim at the next part of the net. |
| Y | Bank shot off the upper board, off the lower board, or a straight shot. |
| Left bumper | Where the defenders are. |
| Right bumper | The net, the goalie and your aim, with the sound of the net. |
| Left trigger | Where you and the puck are. |
| Right trigger | Score. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Period, time left, seconds left for this attack, and how long a power play still lasts; Numbers of this game. |
| Second controller | In a game for two with two controllers, each player presses A at the face-off. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in `%APPDATA%\LED Hockey`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono. Mono replaces left and right with ticks that you
  can count.
- The computer's attacks: you are the goalie, or quick, where you only hear
  how it ended
- Sound delay: makes up for wireless headphones when you shoot
- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDHockeySetup-<version>.exe` with Inno Setup 6. The installer
needs no administrator password, and players do not need Python. If Inno Setup
is not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `classic.py`: the rules of the original, with no sound, picture or keys
- `handheld.py`: the keys, words and sounds of the original
- `game.py`: the rules of the new game

- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Hockey is open source under the [MIT License](LICENSE). It is by Ken Perry
and builds on [LED Baseball](https://github.com/krperry/led-baseball) and [LED
Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a fan-made game. It is not connected with Mattel, and contains no part
of its programs, manuals, recordings or artwork.
