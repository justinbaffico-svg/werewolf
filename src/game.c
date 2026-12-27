/* One tick, one frame. */
#include "game.h"
Game G;

void game_boot(int vw) {
    VW = vw < 320 ? 320 : vw > VW_MAX ? VW_MAX : vw & ~1;
    gfx_init();
    audio_init();
    memset(&G, 0, sizeof G);
    G.s.opt[OPT_MUS] = 7; G.s.opt[OPT_SFX] = 8;
    G.next_room = -1; G.near_ = -1; G.boss = -1; G.dim = 1;
    G.vw = VW;
    go(S_TITLE);
    snd(2, 7); snd(3, 8);
    music(MUS_TITLE);
}
static void see(void) {
    const Room *m = &rooms[G.room];
    int cx = m->cx + (int)(G.p.x / 320), cy = m->cy + (int)((G.p.y - 8) / 240), k = cy * WORLD_W + cx;
    if (cx >= 0 && cy >= 0 && cx < WORLD_W && cy < WORLD_H) G.s.seen[k >> 3] |= (u8)(1 << (k & 7));
}
static void camera(void) {
    float tx = G.p.x + (float)G.p.face * 26 - (float)VW / 2, ty = G.p.y - 142;
    float w = (float)(G.g.w * TS), h = (float)(G.g.h * TS);
    if (G.p.vy > 3.5f) ty += 34;
    G.camx += (tx - G.camx) * .075f;
    G.camy += (ty - G.camy) * .11f;
    if (G.camx > w - (float)VW) G.camx = w - (float)VW;
    if (G.camx < 0) G.camx = 0;
    if (w < (float)VW) G.camx = (w - (float)VW) / 2;
    if (G.camy > h - VH) G.camy = h - VH;
    if (G.camy < 0) G.camy = 0;
}
void game_tick(unsigned btn) {
    G.press = btn & ~G.btn;
    G.btn = btn;
    G.tick++;
    if (G.screen != S_PLAY) { G.p.held = (u16)btn; G.pend = 0; ui_step(); if (G.screen == S_GOT || G.screen == S_TALK) fx_step(); return; }
    G.press |= G.pend;
    G.pend = G.press; /* kept until a tick that uses it */
    G.t++;
    G.s.ticks++;
    if (G.fade) { /* step through the doorway between rooms */
        if (G.fade > 0 && ++G.fade > 9) { room_enter(G.next_room, 1); G.fade = -9; G.calm = 45; camera(); G.camx = G.p.x + (float)G.p.face * 26 - (float)VW / 2; G.camy = G.p.y - 142; camera(); see(); }
        else if (G.fade < 0) G.fade++;
        if (G.fade > 0) return;
    }
    if (G.hitstop) { G.hitstop--; return; }
    if (G.slow) { G.slow--; if (G.slow % 3) return; }
    G.pend = 0;
    if (G.press & B_START) { if (!G.dead_t) { sfx(SFX_MENU); go(S_PAUSE); } return; }
    if ((G.press & B_MAP) && !G.boss_on && !G.dead_t) { sfx(SFX_MENU); go(S_MAP); return; }
    if (G.area_t) G.area_t--;
    if (G.hint_t) G.hint_t--;
    if (G.lvl_t) G.lvl_t--;
    if (G.coin_show) G.coin_show--;
    player_step();
    if (G.fade > 0) return;
    ents_step();
    fx_step();
    camera();
    see();
}
void game_draw(void) {
    int world = G.screen != S_TITLE && G.screen != S_STORY && G.screen != S_CREDITS && G.screen != S_DEAD;
    if (world) {
        camx = (int)floorf(G.camx + (G.shake > 0 ? frnd() * G.shake : 0));
        camy = (int)floorf(G.camy + (G.shake > 0 ? frnd() * G.shake * .7f : 0));
        if (camy < 0) camy = 0;
        if (camy > G.g.h * TS - VH) camy = G.g.h * TS - VH;
        world_draw_back();
        world_draw_front();
        ents_draw();
        if (G.screen != S_DEAD) player_draw();
        light(G.p.x, G.p.y - 14, G.p.wolf ? 92 : 84);
        light_apply(rooms[G.room].dark * G.dim);
        fx_draw();
        if (G.frenzy) blend(0, 0, VW, VH, rgb(150, 10, 10), 22 + (int)(10 * sinf((float)G.tick * .16f)));
        if (G.hp * 4 < max_hp() && G.hp > 0) { int a = 40 + (int)(26 * sinf((float)G.tick * .1f)); blend(0, 0, 6, VH, rgb(170, 10, 14), a); blend(VW - 6, 0, 6, VH, rgb(170, 10, 14), a); blend(6, 0, VW - 12, 4, rgb(170, 10, 14), a); blend(6, VH - 4, VW - 12, 4, rgb(170, 10, 14), a); }
        if (G.screen == S_PLAY || G.screen == S_TALK || G.screen == S_GOT) hud_draw();
        if (G.fade) blend(0, 0, VW, VH, rgb(5, 5, 10), G.fade > 0 ? G.fade * 28 : -G.fade * 28 > 256 ? 256 : -G.fade * 28);
    }
    ui_draw();
}
