# DOA5LR AutoMove

A Windows keyboard-macro tool for practicing character moves in
**Dead or Alive 5 Last Round (Ver. 1.10C)**, for **offline free training only**.
Do not use it online or in menus/chat.

It ships with a bundled move library covering all 36 characters
(4,025 moves: holds, throws, strikes, and other actions such as appeals),
which you can filter by category and run with one click.

## Download

Download the latest zip from the
[Releases page](https://github.com/kame928/doa5lr-automove/releases/latest)
(`doa5lr-automove-v1.0.0.zip` for v1.0.0), extract it, and run
`AutoMove.pyw`. No installer is needed. If you already have a folder from
an earlier version, see "Updating an existing folder" below before
overwriting anything, and keep your `CharacterMoves.json`.

## Requirements

- Windows
- Python 3 with Tkinter (the `.pyw` files run without a console window)
- DOA5LR 1.10C, in a state where the keyboard `K` key produces a punch

If a gamepad takes priority and `K` does not respond, quit the game, run
`InputMode.pyw`, and choose "Yes" to enable AutoLink's `KeyboardOnly`
(pad disabled). Choose "No" to restore pad priority. The previous setting
is backed up next to the config file with a timestamped `.bak` name.

## Usage

1. Run `AutoMove.pyw`.
2. In free training (single match), press the 1P or 2P button at the top to
   show that character's moves. Character detection is re-checked about
   every 1.2 seconds; press the button again after changing characters.
   If detection fails, select the character manually under "Character".
   Player selection only affects display and where moves are saved; it does
   not change which side receives input or which way the character faces.
3. Pick a move from the list, or type a command in the Input field.
   Turn on "Facing left" when your character faces left (it is not switched
   automatically).
4. Use "Run once" to test and "Repeat" to run it a set number of times.
   Bring the game to the front within 6 seconds. Press F11 or move focus
   away to stop.
5. Type a move name and press "Save" to store it in `CharacterMoves.json`.
   Saving with an existing name updates that entry.

Blue entries are the selected character's moves; gray "Common" entries can
be used with any character. Select a common move and press "Save" to copy
it to the character. If a character move and a common move share a name,
the character move wins. "Copy to character" adds a move to another
character.

On first run, an old `MyMoves.json` is read and moves whose names start
with a character name are sorted into that character; the original file is
left untouched. After that, moves are saved to `CharacterMoves.json`.
Do not edit it with an old version at the same time. When moving the tool,
copy `CharacterMoves.json` along with it.

## Categories

The category buttons above the move list filter by
**All / Hold / Throw / Punch & Kick / Other** (appeals and special actions),
with counts shown on the buttons. Bundled move categories are stored in
`BuiltinCategories.json`; your own moves are classified automatically from
their name and command (commands containing `H+P` or `T` are throws,
direction+`H` or names containing "against" are holds, appeals and Synapse
macros are Other, everything else is Punch & Kick).

## Command notation

Directions use numpad notation: `6` is forward, `4` is back, `2` is down,
`3` is down-forward. Examples: `P`, `6P`, `66P`, `PPK`, `P+K`, `H+K`, `T`.

Conditional moves carry their condition in the move name, e.g.
`Move (with back to foe)`, `Move (against a high punch)`,
`Move (Power Blow, chargeable)`. Sidestep moves are written as
`88`+button and running moves as `66`+button.

### Adding a delay

Enter a frame count (1-300F) in the Delay field below the Input field and
press "Add delay" to insert `[frames]` at the cursor position. For example,
placing the cursor between `K` and `T` in `KT` and adding 18F gives
`K[18]T`, which inputs T 18 frames after K starts (a candidate timing for
Tina's Head Cutter). Placing the cursor inside or right after an existing
`[..]` and pressing the button changes that delay instead. Delays cannot be
inserted inside a simultaneous input (`+`) or at the start of a command.

Timing is converted from real time at 60 fps, so it does not stay in sync
during slowdown or pause. "Key input done" only means the input finished;
check on screen whether the move actually came out. If you use LiveCamera,
fix the camera angle before starting.

Charged moves, Power Blows, Power Launchers, and running moves may need
the button held longer: try increasing "Hold F". Throw combos and hold
follow-ups are sent as consecutive inputs; adjust "Hold F" / "Gap F" if the
timing does not connect.

## Razer Synapse 4 macros

- "Import XML" registers keyboard macros exported from Synapse 4 (multiple
  files allowed), using the macro name as the move name. If the name is
  already taken, a number is appended; re-importing the same name and
  content does not create duplicates.
- "Record playback" opens a dedicated screen. Focus it, play the assigned
  macro, then click "Register" with the mouse and enter a move name. The
  measured time from the first key to the last release is stored. If the
  game profile switches automatically, use XML import instead.
- "Input details" shows keys and timings; "Run once" tests playback.
  XML wait times are used, so the normal "Hold F" / "Gap F" settings do not
  apply. "Facing left" swaps A and D. Press "New command" before typing a
  regular move.
- Supported keys are W A S D U I O J K L M N; arrow keys are converted to
  WASD. XML containing mouse actions or program-launch events is not
  registered, and unsupported keys are ignored while recording. Very short
  inputs may be missed by the game.

Synapse macros are saved per character; registering one under "Common"
shows it in every character's list. Playback uses AutoMove's keyboard
input, so the game must accept keyboard controls. Your Synapse data and
assignments are never modified.

## Move data: sources and accuracy

- Main source: the character pages at https://gamers-high.com/doa5/
  (commands transcribed from the button icons)
- Naotora Ii and Mai Shiranui: official move-list PDFs
  (GameCity, DOA5 Ultimate Arcade)
- Alpha-152 and some cross-checks: the DOA5 Last Round command lists on
  the Dead or Alive Wiki (Fandom), which also supplied the English move
  names. Wiki content is available under the
  [CC BY-SA 3.0 license](https://creativecommons.org/licenses/by-sa/3.0/);
  the English move-name data derived from it is shared under the same
  terms. A few names not listed there (intermediate derivation steps etc.)
  are romanizations of the Japanese names.

The main source is DOA5-era data, so Last Round changes, new moves, and
transcription mistakes may remain. **All bundled moves are unverified
candidates.** Always test in offline free training; if a move does not come
out, check the command in the in-game move list, fix it in the Input field,
and press "Save".

Not included: START-button appeals (Naotora Ii, Mai Shiranui), which the
current input parser cannot send, and Jacky's Pak Sao, which needs no
input.

## Updating an existing folder

Copy `AutoMove.pyw`, `BuiltinMoves.json`, and `BuiltinCategories.json`
into your existing folder. On startup, moves that are not registered yet
and moves whose command is blank are filled in automatically; entries you
have already filled in are never overwritten. Do not overwrite or delete
your `CharacterMoves.json` (back it up first).

## License

BSD 3-Clause. See [LICENSE](LICENSE).

This is an unofficial fan-made tool and is not affiliated with Koei Tecmo.
