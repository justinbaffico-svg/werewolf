/* Synthesised music and effects. No samples, no libraries beyond libm (tables built once at init).
   One mono 22050 Hz signed 16-bit stream. The same file runs on the Miyoo, in WebAssembly and natively. */
#ifndef AUDIO_H
#define AUDIO_H
#include <stdint.h>

enum { MUS_NONE, MUS_TITLE, MUS_BARROW, MUS_VILLAGE, MUS_WOOD, MUS_FEN, MUS_CRYPT, MUS_ABBEY,
       MUS_BOSS, MUS_FINAL, MUS_ENDING, MUS_GAMEOVER, MUS_COUNT };

enum { SFX_NONE, SFX_JUMP, SFX_LAND, SFX_SLASH, SFX_HIT, SFX_KILL, SFX_HURT, SFX_DIE,
       SFX_SHIFT_WOLF, SFX_SHIFT_MAN, SFX_CLAW, SFX_POUNCE, SFX_HOWL, SFX_FRENZY, SFX_FIRE, SFX_BURN,
       SFX_BREAK, SFX_LEVER, SFX_GATE, SFX_COIN, SFX_HEART, SFX_ITEM, SFX_LEVELUP, SFX_SAVE,
       SFX_MENU, SFX_SELECT, SFX_DENY, SFX_TALK, SFX_ARROW, SFX_BLOCK, SFX_ROAR, SFX_BELL,
       SFX_SPLASH, SFX_BONE, SFX_CAW, SFX_BARK, SFX_THUNDER, SFX_WARP, SFX_COUNT };

void audio_init(void);
void audio_command(uint8_t kind, uint8_t value); /* kind 0 = music, 1 = sfx, 2 = music volume 0-10, 3 = sfx volume 0-10, 4 = wolf 0/1 */
void audio_render(int16_t *out, int samples);
#endif
