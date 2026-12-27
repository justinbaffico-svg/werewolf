# WEREWOLF: The Wintermere Curse — design contract

A complete 16-bit-style gothic metroidvania. One C core, no libraries, built for
Miyoo Mini Plus (640x480 framebuffer, 320x240 doubled) and WebAssembly (phone + PC).

**Rights rule.** Everything is original. Sources are public-domain folklore only: the 12th-century
lay *Bisclavret* (a man who cannot turn back because his clothes were stolen), the wolf-belt,
Black Shuck, will-o'-the-wisps, and medieval English revenant tales. No film, its characters or its artwork is used or referenced.

## Tone
England, 1297. Fen fog, moonlight, tallow candles. Cold slate-blue night, bone-white moon, ONE warm
accent (tallow/ember orange) and ONE violent accent (blood red). Grim but playful to hold: fast, juicy, readable.
Nostalgia target: late-SNES / PS1 gothic action games.

## Story
Rafe Holloway, woodward of Wintermere, has always been a werewolf, and a harmless one. Once a moon he leaves his clothes
under the chapel stone, runs till dawn, and comes home. On the Hunter's Moon someone took the clothes and the wolf-belt with them.
He is dragged down, buried as a monster, and wakes in his own grave. Someone in Wintermere is being torn apart each night. It is not Rafe.
- **Ysolde**, his wife: hid the clothes because the Abbot told her it would save him. In hiding at the mill.
- **Sir Guy Tarrant**, the Huntsman: hunts Rafe for the bounty. Boss 1.
- **Black Shuck**, the hound of the fen: old, wild, not evil. Boss 2.
- **The Charnel Choir**: monks the Abbot fed to the crypt. Boss 3.
- **Abbot Aldous**: wears Rafe's stolen wolf-belt; he is the true killer. Final boss, phase 2 is the **Old Wolf**.
- Village: **Merrin** (herbwife, explains things), **Godric** (smith, shop), **Tam** (boy who lost his sheep, comic relief).
- Ending A: Rafe kills the Abbot and burns the belt, stays a man. Ending B (all 5 Confessions found): the truth is known, the village leaves
  its doors open on full-moon nights, Rafe keeps both skins.

## Forms and verbs
MAN 10x26 px hitbox: billhook 3-hit combo, thrown Firebrand (burns thorns), levers, talk, shop.
WOLF 20x14 px hitbox, on all fours, rears up to claw: faster, fits 1-tile tunnels, Pounce (dash through cracked timber), Claw-climb (wall jump), Howl (shatters
cracked stone, stuns), Frenzy at full moon gauge. Moonleap (double jump) works in both.

## Biomes (index = biome id)
0 barrow (graveyard, leaning crosses, open graves) · 1 village (thatched timber-frame, warm windows) · 2 wood (black oaks, roots, bone charms) ·
3 fen (reeds, drowned trees, rotten boardwalk, watermill) · 4 crypt (charnel niches, skull walls, green-grey candlelight) · 5 abbey (pale gothic stone, lancet windows, red moon)

## Asset formats (all written under art/out/, all Python scripts live in art/, run from repo root)
Native pixels, hard-edged alpha (0 or 255 only), no antialiasing, no text baked into anything but the logo.
Use `art/lib.py`: ramps, the `Fig` body renderer, `save_sprite`, `sheet`. Every sprite faces RIGHT. Light falls from above and slightly in front.

- `art/out/sprites/<name>.png` + `<name>.json` via `save_sprite(name, frames, anchor)`; anchor = the feet-centre pixel (flyers: body centre).
  At most 255 colours per sprite.
- `art/out/tiles/<biome 0-5>.png`: 256x128, 16 columns x 8 rows of 16x16 tiles:
  - rows 0 and 1: solid ground, two variants. Column = neighbour mask, bit set when the neighbour IS solid: 1=N 2=E 4=S 8=W.
    A side without a neighbour shows a lit/worn edge (top edges the brightest: grass, snow, moss or worn stone, up to 3 px).
  - row 2: 0-7 interior fill variants (mask 15; quiet and dark so rooms read well), 8-11 inner-corner overlays, transparent elsewhere (NE, SE, SW, NW diagonal is open), 12-15 interior details (skull, root, fossil, brick).
  - row 3: 0-3 one-way platform left/mid/right/single (solid look in top 6 px) · 4 spikes up · 5 spikes down · 6 thorn barrier (burnable) ·
    7 cracked stone (howl) · 8 cracked timber (pounce) · 9 iron gate · 10 ladder/chain · 11 water surface · 12 water body · 13 lever off · 14 lever on · 15 breakable pot/urn
  - rows 4-5: background wall, mask tiles as rows 0-1 but recessed: much darker and lower contrast than solid ground
  - row 6: 0-7 floor decor (transparent, sits on ground), 8-15 ceiling decor (hangs from top)
  - row 7: 0-15 background-wall decor (windows, niches, banners, icons, roots)
- `art/out/bg/<biome>_0.png` 512x240 opaque sky/far layer, tiles horizontally, no moon (the engine draws it). `_1.png` far silhouettes and `_2.png` near silhouettes, 512x240 with alpha, tile horizontally.
  Atmospheric perspective: farther = paler/bluer/foggier. Playfield must stay readable in front.
- `art/out/panels/<name>.png` 320x240 story panels in a **medieval woodcut** style: ink, bone paper, plus one red. Bold carved hatching.
- `art/out/logo.png`: WEREWOLF wordmark ~ 260x80 alpha, hand-cut woodcut letterforms with claw or moon detail. `art/out/icon512.png` app icon.
