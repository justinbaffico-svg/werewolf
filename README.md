# WEREWOLF: The Wintermere Curse

A complete 16-bit-style gothic metroidvania for phones, computers and the Miyoo Mini Plus handheld.

**Play:** https://werewolf.baffico.me · **About it:** https://baffico.me/projects/werewolf/ · **Handheld download:** [latest release](https://github.com/justinbaffico-svg/werewolf/releases/latest)

![Rafe, as the wolf, fights the Old Wolf in the belfry](docs/hero.png)

England, 1297. Rafe Holloway has always been a werewolf, and a harmless one, until somebody steals the clothes and the belt that let him change back. He is blamed for a killing, buried, and wakes in his own grave.

- 49 connected rooms across six places, from the barrows to the abbey belfry
- Two bodies to switch between at any time: a man with a billhook and fire, a wolf with claws
- Seven abilities, four bosses, thirteen kinds of enemy, two endings
- Levels, relics, a smith, a map, and fast travel between wayside crosses
- Saves by itself, works offline, no account, no tracking

## Controls

| | Keyboard | Gamepad (Xbox / PlayStation) | Miyoo |
| --- | --- | --- | --- |
| Move | Arrows or WASD | D-pad or left stick | D-pad |
| Jump | Z, K or Space | A / Cross | B |
| Attack | X or J | X / Square | Y |
| Change skin | V, I or Shift | Y / Triangle | X |
| Firebrand or Howl | C or L | B / Circle | A |
| Pounce | F or U | R1 or R2 | Any shoulder button |
| Talk, read, rest | Up | Up | Up |
| Drop through a ledge | Down | Down | Down |
| Map | M or Tab | View | Select |
| Pause | Enter or Esc | Menu | Start (Menu quits) |

On a phone, the buttons appear as you earn them. It plays upright or sideways, and can be added to the home screen.

## Miyoo Mini Plus (OnionOS)

1. Download `Werewolf-MiyooMini.zip` from the [latest release](https://github.com/justinbaffico-svg/werewolf/releases/latest).
2. Unzip it onto the root of the SD card. It adds `App/Werewolf`.
3. Open **Apps**, then **Werewolf**.

## How it is made

One C program with no libraries draws 320x240 pixels into memory and synthesises its own sound. The same files compile to WebAssembly for the browser and to an ARM binary that writes straight to the Miyoo's screen. There are no image or sound files from anywhere else: Python scripts in `art/` draw every sprite, tile, background and woodcut, and `src/audio.c` plays every note.

| Path | What it holds |
| --- | --- |
| `src/phys.c` | Movement rules for both bodies |
| `src/player.c`, `foes.c`, `boss.c` | Fighting |
| `src/world.c`, `gfx.c` | Rooms, light, weather and drawing |
| `src/ui.c` | Story, dialogue, map, menus |
| `src/audio.c` | Soundtrack and effects |
| `src/main.c` | Browser and Miyoo platform code |
| `tools/world.py` | All 49 rooms, with checks that every doorway lines up |
| `art/` | The scripts that draw everything |
| `tests/play.c` | A bot that finishes the game |

### Build

Needs [Zig](https://ziglang.org) 0.17 or newer (used as the C compiler) and Python 3 with NumPy and Pillow.

```sh
./build.sh              # everything
./build.sh web          # dist/
./build.sh miyoo        # miyoo/app/werewolf
npm start               # http://localhost:8080
npm run deploy          # Cloudflare; the address is in wrangler.jsonc
```

### Test

`npm test` searches the whole map with the game's own movement code, then plays it from the grave to the ending through the real game loop, collecting every item, opening every barrier and fighting every boss. A second bot, which can die, plays each boss twelve times to check the difficulty. The tests build on Apple silicon Macs; change the target in `build.sh` for other machines.

## Sources and licence

The story is original. It starts from *Bisclavret*, a 12th-century lay about a man who cannot turn back from a wolf because his clothes were stolen, and borrows Black Shuck and the restless dead from English folklore. All of that is in the public domain. The game has no connection to any film.

MIT licence. Made by Justin Baffico with Claude Code.
