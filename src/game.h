/* WEREWOLF: The Wintermere Curse. Shared types. One C core for every platform. */
#ifndef GAME_H
#define GAME_H
#include <math.h>
#include <stdint.h>
#include <string.h>
#include "assets.gen.h"
#include "audio.h"

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;

enum { VH = 240, VW_MAX = 428, TS = 16, CELL_W = 20, CELL_H = 15, WORLD_W = 24, WORLD_H = 16 };

/* ---- buttons (same bits as the web shell) ---- */
enum { B_UP = 1, B_DOWN = 2, B_LEFT = 4, B_RIGHT = 8, B_JUMP = 16, B_ATK = 32, B_SHIFT = 64, B_SPEC = 128,
       B_POUNCE = 256, B_MAP = 512, B_START = 1024 };

/* ---- what Rafe can do ---- */
enum { A_BILL = 1, A_WOLF = 2, A_BRAND = 4, A_POUNCE = 8, A_LEAP = 16, A_CLAW = 32, A_HOWL = 64 };
enum { IT_BILL, IT_WOLF, IT_BRAND, IT_POUNCE, IT_LEAP, IT_CLAW, IT_HOWL, /* abilities: bit = 1 << id */
       IT_HEART, IT_SHARD, IT_CONF, IT_BONE, IT_RAVEN, IT_BANE, IT_SAINT, IT_PURSE, IT_VIAL, IT_COUNT };

/* ---- level data ---- */
typedef struct { u8 kind; short x, y; short arg; short flag, cond; } Spawn; /* flag: persistent bit, cond: needs this bit (-1 none) */
typedef struct { u8 kind, x, y, w, h; short flag; } Barrier;
typedef struct {
    const char *name; u8 biome, cx, cy, w, h, music; int moon; float dark;
    const char *tiles; const Spawn *spawns; int nspawn; const Barrier *bars; int nbar;
} Room;
enum { K_PROP, K_PROPF, K_ITEM, K_NPC, K_SHRINE, K_LEVER, K_SIGN, K_FOE, K_BOSS, K_TALK, K_POT };
enum { F_CROW, F_REVENANT, F_PEASANT, F_HOUND, F_BOWMAN, F_BOGLING, F_WISP, F_LEECH, F_MONK, F_CRAWLER, F_GARGOYLE,
       F_KNIGHT, F_CENSER, F_COUNT };
enum { BOSS_GUY, BOSS_SHUCK, BOSS_CHOIR, BOSS_ABBOT, BOSS_COUNT };
enum { NPC_MERRIN, NPC_GODRIC, NPC_TAM, NPC_YSOLDE, NPC_VILA, NPC_VILB, NPC_SHEEP };

typedef struct { char t[CELL_W * 4 * CELL_H * 3 + 1]; int w, h; } Grid; /* largest room: 4x1, 2x2 or 1x3 cells */
extern const Room rooms[];
extern const int room_count;
#define TILE(g, x, y) ((x) < 0 || (y) < 0 || (x) >= (g)->w || (y) >= (g)->h ? tile_out(g, x, y) : (g)->t[(y) * (g)->w + (x)])
static inline char tile_out(const Grid *g, int x, int y) { /* beyond the edge the border tile repeats, so exits stay open */
    x = x < 0 ? 0 : x >= g->w ? g->w - 1 : x;
    if (y >= g->h) { char c = g->t[(g->h - 1) * g->w + x]; return c == '-' ? ' ' : c; } /* one ledge per floor exit, not two */
    return g->t[(y < 0 ? 0 : y) * g->w + x];
}
static inline int is_solid(char c) { return c == '#' || c == 'C' || c == 'W' || c == 'T' || c == 'G'; }

/* ---- player physics: pure function of state + input, shared with the route-finding tests ---- */
typedef struct {
    float x, y, vx, vy; /* x = centre, y = feet */
    int8_t face, wall, wjdir;
    u8 wolf, ground, jumps, pounce, pcd, apounce, coyote, jbuf, drop, wjlock, water, jumping;
    u16 held;
} Body;
enum { EV_JUMP = 1, EV_LAND = 2, EV_POUNCE = 4, EV_SHIFT = 8, EV_DENY = 16, EV_DJUMP = 32, EV_WJUMP = 64, EV_SPIKE = 128, EV_TIMBER = 256, EV_SPLASH = 512 };
int phys_step(Body *b, const Grid *g, unsigned btn, unsigned abil);
int body_fits(const Grid *g, float x, float y, int wolf);
int body_cross(Body *b, int room); /* returns the room the body is now in, translating coordinates */
void grid_load(Grid *g, int room, const u8 *flags);
static inline int body_hw(int wolf) { return wolf ? 9 : 5; }
static inline int body_h(int wolf) { return wolf ? 14 : 26; }

/* ---- entities ---- */
typedef struct {
    u8 kind, type, live, ground, flash, stun, shot_id, hit_id;
    int8_t face;
    float x, y, vx, vy, hx, hy;
    int hp, maxhp, t, st, arg, flag, a, b;
} Ent;
enum { MAX_ENT = 96, MAX_SHOT = 40, MAX_PART = 260, MAX_NUM = 20 };
enum { SH_BOLT, SH_BONE, SH_FIRE, SH_BRAND, SH_FLAME, SH_WAVE, SH_COLUMN, SH_RUBBLE, SH_SKULL };
typedef struct { u8 live, type, mine, pierce; int8_t face; float x, y, vx, vy; int t, life, dmg; } Shot;
enum { P_BLOOD, P_SPARK, P_DUST, P_EMBER, P_LEAF, P_FEATHER, P_SOUL, P_BONE, P_WOOD, P_STONE, P_MIST, P_GHOST };
typedef struct { u8 type, live; float x, y, vx, vy; int t, life; } Part;

/* ---- save ---- */
typedef struct {
    u32 magic; u16 size, version;
    u16 abil, hearts, shards, vials, relics, confess, level, billhook, claws;
    u32 xp, coins, ticks, kills, deaths;
    u16 room; short sx, sy; /* last shrine */
    u8 flags[40], seen[(WORLD_W * WORLD_H + 7) / 8], opt[8]; /* opt: music, sfx, gentle, done, shake */
} Save;
enum { OPT_MUS, OPT_SFX, OPT_GENTLE, OPT_DONE, OPT_SHAKE };
enum { BARROWB, VILLB, WOODB, FENB, CRYPTB, ABBEYB };
enum { SAVE_MAGIC = 0x464c4f57, SAVE_VERSION = 1 };

typedef enum { S_TITLE, S_STORY, S_PLAY, S_TALK, S_PAUSE, S_MAP, S_SHOP, S_GOT, S_DEAD, S_WARP, S_CREDITS } Screen;
typedef struct {
    Screen screen, back; int t; /* ticks in this screen */
    unsigned btn, press; int platform, vw;
    Save s; int saved_dirty, has_save;
    int room, next_room, fade; Grid g;
    Body p; int hp, moon, combo, atk_t, atk_n, atk_hit, throw_t, howl_t, inv, hurt_t, frenzy, shift_t, dead_t, safe_t;
    float camx, camy, shake, moonshow; int hitstop, slow, rumble, lvl_t, coin_show;
    Ent e[MAX_ENT]; int ne; Shot sh[MAX_SHOT]; Part pt[MAX_PART];
    struct { float x, y; int v, t, c; } num[MAX_NUM];
    int boss, boss_on, boss_t, area_t, near_, menu, menu2, got, story, story_i, talk_n, talk_i, talk_c, after, god, nofoes, calm;
    int hint, hint_t; float dim; int tick, wolf_snd; unsigned pend; /* presses made while the world is frozen */
} Game;
extern Game G;

/* world.c */
void room_enter(int r, int keep_music);
void flag_set(int f);
static inline int flag_get(int f) { return f >= 0 && (G.s.flags[f >> 3] >> (f & 7) & 1); }
void world_draw_back(void);
void world_draw_front(void);
int solid_at(float x, float y);
void break_barrier(int kind, float x0, float y0, float x1, float y1);
void boss_doors(int closed);

/* player.c */
void player_step(void);
void player_draw(void);
void player_hurt(int dmg, float from);
void player_new(void);
int max_hp(void);
int max_moon(void);
void give_item(int it, int flag);
void add_xp(int n);
int man_damage(void);
int wolf_damage(void);

/* foes.c, boss.c */
void ents_spawn(const Room *r);
void ents_step(void);
void ents_draw(void);
int hit_foes(float x0, float y0, float x1, float y1, int dmg, float dir, int id, int kind); /* kind 0 blade, 1 claw, 2 fire, 3 pounce, 4 howl */
Shot *shoot(int type, float x, float y, float vx, float vy, int dmg, int mine);
Ent *ent_new(int kind, int type, float x, float y);
void ent_move(Ent *e, float hw, float h, float grav);
void ent_hurt(Ent *e, int dmg, float dir, int kind);
void ent_drop(Ent *e, int coins);
void boss_step(Ent *e);
void boss_draw(Ent *e);
int boss_box(Ent *e, float *x0, float *y0, float *x1, float *y1);
void boss_killed(Ent *e);
extern const char *const boss_names[];

/* fx */
void part(int type, float x, float y, float vx, float vy, int life);
void burst(int type, float x, float y, int n, float power);
void number(float x, float y, int v, int c);
void fx_step(void);
void fx_draw(void);
void sfx(int id);
void snd(int kind, int v);
void music(int id);
void shake(float a);
float frnd(void);
int irnd(int n);

/* ui.c */
void ui_step(void);
void ui_draw(void);
void hud_draw(void);
void talk(int id);
void talk_npc(int npc);
void story_start(int id);
void save_now(void);
void game_boot(int vw);
void game_tick(unsigned btn);
void game_draw(void);
void go(Screen s);
void game_new(void);
void game_continue(void);
int ui_tap(int x, int y);

/* gfx.c */
extern u32 fb[VW_MAX * VH];
u32 rgb(int r, int g, int b);
void gfx_init(void);
void spr(int id, int frame, float x, float y, int flip, int fx, u32 tint); /* world coordinates */
void spr_s(int id, int frame, int x, int y, int flip, int fx, u32 tint);  /* screen coordinates */
enum { FX_NONE, FX_FLASH, FX_TINT, FX_GHOST, FX_SHADE };
void spr_big(int id, int frame, int x, int y, int k);
void tile_draw(int biome, int col, int row, int x, int y);
void bg_draw(int id, float scroll, int dy, int opaque);
void image_draw(int id, int x, int y);
void rect(int x, int y, int w, int h, u32 c);
void blend(int x, int y, int w, int h, u32 c, int a);
void pset(int x, int y, u32 c);
void glow(float x, float y, float r, int cr, int cg, int cb, int a);
void light(float x, float y, float r);
void light_apply(float ambient);
int text_w(const char *s, int scale);
void text(int x, int y, const char *s, u32 c, int scale);
void text_c(int cx, int y, const char *s, u32 c, int scale);
int text_wrap(int x, int y, int w, const char *s, u32 c, int limit, int draw);
void panel(int x, int y, int w, int h);
extern int camx, camy, VW;
#endif
