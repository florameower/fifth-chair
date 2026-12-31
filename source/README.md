# THE FIFTH CHAIR

A first-person party RPG for the Game Boy Advance, set in the archive of the firm Murder, Incorporated. Four people climb from the sub-basement to the fortieth floor to find out why the minutes list one chair too many. Nobody dies. There is a form about it.

## Controls

| Button | Walking | In a dispute |
|---|---|---|
| Up / Down | Step forward / back | Pick who acts next |
| Left / Right | Turn | Pick a command or an opponent |
| L / R | Step sideways | |
| A | Open, read, speak | Confirm |
| B | | Go back |
| Start | Map, items, party, music | |

## How disputes work

Every opponent carries a stack of seals. Break them from the lowest one up.

| Member | Breaks |
|---|---|
| Santos, Examiner | DATE (teal) |
| Welleson, Archivist | NUMBER (amber) |
| Kane, Courier | NAME (red) |
| Feld, Clerk | SEAL (violet) |

- The right seal hits harder and removes it. The wrong one barely scratches.
- With no seals left, an opponent is VOID. It loses its next turn and takes double harm, then it is refiled with fresh seals.
- Rest the cursor on a skill or an item, and the top of the screen says what it does.
- When a boss draws back (a red "!"), Void it or bring down Feld's Window Closed before its next turn.
- The clock at the top right is the encounter clock. When it comes round to twelve, something finds you.
- Records windows rest the party, sell supplies and save the game. The game also saves on arriving at each floor after the first.
- If all four are HELD you wake at the start of the floor, minus a fifteen percent handling fee.

## Building

Everything here runs from this folder. You need [devkitARM](https://devkitpro.org) in `/c/devkitPro`, and a bash shell.

`bash build.sh` makes `fifth-chair.gba`. The finished pictures, levels and songs are already in `data/`, so nothing else has to run first.

To remake the art and music as well, you need Windows (for its fonts) and Python with numpy, scipy, numba and Pillow. First make a `build` folder.

| Script | Makes |
|---|---|
| `tools/maps.py` | the five floor plans |
| `tools/bake.py` | the floors, ray-traced |
| `tools/things.py` | opponents, party and objects |
| `tools/stills.py` | the full-screen pictures |
| `tools/band.py`, `tools/solo.py`, `tools/songs.py` | the instruments, the soloist and the album |
| `tools/pack.py`, `tools/misc.py`, `tools/tables.py` | cartridge data from all of the above |

## Finding your way around the code

| File | Holds |
|---|---|
| `src/render.c` | the first-person view |
| `src/game.c` | walking, menus, story and saving |
| `src/fight.h` | disputes |
| `src/tables.h` | the words and numbers: people, opponents, items, documents |
| `src/main.c` | start-up, sound and the main loop |
| `src/bot.h` | a robot player, compiled only into test builds |

`tools/run.sh`, `bot.sh` and `pace.sh` were used for testing. They drive a small windowless mGBA program that is not included.

The story and its secrets are all in here. Play first if you mind spoilers.
