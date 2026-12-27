/* Rooms: loading, barriers, drawing, weather and the small effects that fill them. */
#define WORLD_TABLES
#include "game.h"
#include "world.gen.h"

static uint32_t rng = 0x9e3779b9u;
static uint32_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return rng; }
float frnd(void) { return (float)(rnd() & 0xffff) / 32768.f - 1.f; }
int irnd(int n) { return n > 0 ? (int)((rnd() >> 8) % (u32)n) : 0; }
static u32 hash(int x, int y) { u32 h = (u32)x * 374761393u + (u32)y * 668265263u + (u32)G.room * 1442695041u; h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }

void flag_set(int f) { if (f >= 0) G.s.flags[f >> 3] |= (u8)(1 << (f & 7)); }
int solid_at(float x, float y) { return is_solid(TILE(&G.g, (int)floorf(x / TS), (int)floorf(y / TS))); }

void room_enter(int r, int quiet) {
    int old = rooms[G.room].biome, ob = G.boss_on;
    G.room = r;
    const Room *m = &rooms[r];
    grid_load(&G.g, r, G.s.flags);
    memset(G.pt, 0, sizeof G.pt);
    memset(G.num, 0, sizeof G.num);
    G.boss_on = 0; G.boss_t = 0; G.dim = 1;
    ents_spawn(m);
    G.camx = G.p.x - (float)VW / 2; G.camy = G.p.y - 140;
    if (!quiet || old != m->biome || ob) { if (old != m->biome || !quiet) G.area_t = 170; }
    music(m->music);
}
void break_barrier(int kind, float x0, float y0, float x1, float y1) {
    const Room *m = &rooms[G.room];
    for (int i = 0; i < m->nbar; i++) {
        const Barrier *b = &m->bars[i];
        if (b->kind != kind || flag_get(b->flag)) continue;
        float bx = (float)(b->x * TS), by = (float)(b->y * TS), bw = (float)(b->w * TS), bh = (float)(b->h * TS);
        if (x1 < bx || x0 > bx + bw || y1 < by || y0 > by + bh) continue;
        flag_set(b->flag);
        grid_load(&G.g, G.room, G.s.flags);
        int p = kind == 'T' ? P_EMBER : kind == 'W' ? P_WOOD : P_STONE;
        for (int y = 0; y < b->h; y++) for (int x = 0; x < b->w; x++) burst(p, bx + (float)(x * TS + 8), by + (float)(y * TS + 8), 7, 2.6f);
        sfx(kind == 'T' ? SFX_BURN : SFX_BREAK);
        shake(5); G.rumble = 130; G.hitstop = 5;
        save_now();
    }
}
void boss_doors(int closed) { /* iron across every way out while a boss lives */
    grid_load(&G.g, G.room, G.s.flags);
    if (!closed) return;
    Grid *g = &G.g;
    for (int y = 2; y < g->h - 3; y++)
        for (int x = 0; x < g->w; x += g->w - 1) if (!is_solid(g->t[y * g->w + x])) g->t[y * g->w + x] = 'G';
    for (int x = 0; x < g->w; x++) {
        if (!is_solid(g->t[g->w + x])) g->t[g->w + x] = 'G';
        int y = (g->h - 3) * g->w + x;
        if (!is_solid(g->t[y])) g->t[y] = 'G';
    }
}

/* ---- drawing ---- */
static int rockish(char c) { return c == '#'; }
static int sky_lid(int x, int y) { /* the unseen lid over open-air rooms */
    const Grid *g = &G.g;
    if (y > 1 || rooms[G.room].biome == 4) return 0;
    int k = 2;
    x = x < 0 ? 0 : x >= g->w ? g->w - 1 : x;
    for (; k < g->h && !is_solid(g->t[k * g->w + x]); k++) if (g->t[k * g->w + x] == '.') return 0;
    if (k > 2) return 1;
    for (int d = 1; d < 3; d++) if (TILE(g, x - d, 2) == ' ' && x - d >= 0) return 0;
    return 0;
}
static int moon_phase(void) {
    if (rooms[G.room].moon == 5) return 5;
    int n = 0;
    for (int i = 0; i < 7; i++) n += G.s.abil >> i & 1;
    return n < 2 ? 0 : n < 4 ? 1 : n < 5 ? 2 : n < 7 ? 3 : 4;
}
void world_draw_back(void) {
    const Room *m = &rooms[G.room];
    const Grid *g = &G.g;
    int b = m->biome, bg = IMG_BG0_0 + b * 3, ph = moon_phase();
    float wx = (float)(m->cx * CELL_W * TS + camx);
    int wy = m->cy * CELL_H * TS + camy;
    bg_draw(bg, wx * .06f, 0, 1);
    if (m->moon) {
        float my = 62 - (float)(camy) * .05f;
        int mx = VW * 7 / 10 - (int)(wx * .02f) % 60;
        for (int r = 0; r < 3; r++) glow((float)(mx + camx), my + (float)camy, 62.f + (float)r * 16, ph == 5 ? 200 : 110, ph == 5 ? 40 : 130, ph == 5 ? 30 : 170, 26);
        spr_s(SPR_moon, ph, mx, (int)my, 0, 0, 0);
    }
    int par = (wy % 240) / 12;
    bg_draw(bg + 1, wx * .2f, par - 8, 0);
    if (m->moon) { /* drifting fog between the layers */
        u32 fog = b == ABBEYB ? rgb(120, 54, 58) : b == FENB ? rgb(96, 130, 128) : rgb(96, 112, 146);
        for (int y = 96; y < VH; y += 2) blend(0, y, VW, 2, fog, (int)(24 + 14 * sinf((float)y * .07f + (float)G.tick * .012f) + (float)(y - 96) * .22f));
    }
    bg_draw(bg + 2, wx * .42f, par - 4, 0);

    int x0 = (int)floorf((float)camx / TS), y0 = (int)floorf((float)camy / TS);
    for (int y = y0; y <= y0 + VH / TS + 1; y++)
        for (int x = x0; x <= x0 + VW / TS + 1; x++) {
            if (x < 0 || y < 0 || x >= g->w || y >= g->h) continue;
            char c = g->t[y * g->w + x];
            int px = x * TS - camx, py = y * TS - camy, in = c == '.';
            u32 h = hash(x, y);
            if (!in && c != ' ') in = TILE(g, x - 1, y) == '.' || TILE(g, x + 1, y) == '.' || TILE(g, x, y - 1) == '.' || TILE(g, x, y + 1) == '.' || TILE(g, x + 1, y - 1) == '.' || TILE(g, x - 1, y - 1) == '.';
            if (in) {
                tile_draw(b, 15, 4 + (h & 1), px, py);
                if (c == '.' && h % 19 == 0 && TILE(g, x, y + 1) == '.' && TILE(g, x, y - 1) == '.') tile_draw(b, (int)(h >> 8) & 15, 7, px, py);
            }
        }
}
void world_draw_front(void) {
    const Room *m = &rooms[G.room];
    const Grid *g = &G.g;
    int b = m->biome;
    int x0 = (int)floorf((float)camx / TS), y0 = (int)floorf((float)camy / TS);
    for (int y = y0; y <= y0 + VH / TS + 1; y++)
        for (int x = x0; x <= x0 + VW / TS + 1; x++) {
            int px = x * TS - camx, py = y * TS - camy;
            if (x < 0 || x >= g->w) { /* rooms narrower than the screen sit between dark walls */
                if (g->w * TS < VW) rect(px, py, TS, TS, rgb(7, 7, 13));
                continue;
            }
            char c = TILE(g, x, y);
            u32 h = hash(x, y);
            if (c == '#') {
                if (sky_lid(x, y)) continue;
                int mask = rockish(TILE(g, x, y - 1)) | rockish(TILE(g, x + 1, y)) << 1 | rockish(TILE(g, x, y + 1)) << 2 | rockish(TILE(g, x - 1, y)) << 3;
                if (mask == 15) {
                    tile_draw(b, h % 11 == 0 ? 12 + (int)(h >> 6) % 4 : (int)(h >> 4) & 7, 2, px, py);
                    if (!rockish(TILE(g, x + 1, y - 1))) tile_draw(b, 8, 2, px, py);
                    if (!rockish(TILE(g, x + 1, y + 1))) tile_draw(b, 9, 2, px, py);
                    if (!rockish(TILE(g, x - 1, y + 1))) tile_draw(b, 10, 2, px, py);
                    if (!rockish(TILE(g, x - 1, y - 1))) tile_draw(b, 11, 2, px, py);
                } else tile_draw(b, mask, (int)(h & 1), px, py);
                char up = TILE(g, x, y - 1), dn = TILE(g, x, y + 1);
                if (y > 0 && (up == ' ' || up == '.') && h % 3 == 0) tile_draw(b, (int)(h >> 5) & 7, 6, px, py - TS);
                if (y < g->h - 1 && (dn == ' ' || dn == '.') && h % 4 == 0) tile_draw(b, 8 + ((int)(h >> 7) & 7), 6, px, py + TS);
            } else if (c == '-') {
                int l = TILE(g, x - 1, y) == '-', r = TILE(g, x + 1, y) == '-';
                tile_draw(b, l && r ? 1 : l ? 2 : r ? 0 : 3, 3, px, py);
            } else if (c == '^') tile_draw(b, 4, 3, px, py);
            else if (c == 'T') tile_draw(b, 6, 3, px, py);
            else if (c == 'C') tile_draw(b, 7, 3, px, py);
            else if (c == 'W') tile_draw(b, 8, 3, px, py);
            else if (c == 'G') tile_draw(b, 9, 3, px, py);
            else if (c == '~') tile_draw(b, TILE(g, x, y - 1) == '~' ? 12 : 11, 3, px, py + (TILE(g, x, y - 1) == '~' ? 0 : (int)(sinf((float)x * .8f + (float)G.tick * .06f) * 1.5f)));
        }
}

/* ---- particles, numbers, sound glue ---- */
void part(int type, float x, float y, float vx, float vy, int life) {
    static int next;
    Part *p = &G.pt[next = (next + 1) % MAX_PART];
    *p = (Part){(u8)type, 1, x, y, vx, vy, 0, life};
}
void burst(int type, float x, float y, int n, float power) {
    for (int i = 0; i < n; i++) {
        float a = frnd() * 3.1416f, v = power * (.4f + .6f * fabsf(frnd()));
        part(type, x + frnd() * 4, y + frnd() * 4, cosf(a) * v, sinf(a) * v - power * .4f, 18 + irnd(22));
    }
}
void number(float x, float y, int v, int c) {
    static int next;
    next = (next + 1) % MAX_NUM;
    G.num[next].x = x + frnd() * 6; G.num[next].y = y; G.num[next].v = v; G.num[next].t = 46; G.num[next].c = c;
}
void fx_step(void) {
    for (int i = 0; i < MAX_PART; i++) {
        Part *p = &G.pt[i];
        if (!p->live) continue;
        if (++p->t > p->life) { p->live = 0; continue; }
        p->x += p->vx; p->y += p->vy;
        if (p->type == P_GHOST) continue;
        if (p->type == P_BLOOD || p->type == P_BONE || p->type == P_WOOD || p->type == P_STONE || p->type == P_SPARK) {
            p->vy += .16f;
            if (solid_at(p->x, p->y)) { p->vx *= .3f; p->vy = 0; p->x -= p->vx; }
        } else if (p->type == P_LEAF || p->type == P_FEATHER) { p->vx += sinf((float)(p->t + i * 9) * .09f) * .03f; p->vy = p->vy * .97f + .012f; }
        else if (p->type == P_EMBER || p->type == P_SOUL) { p->vy -= .018f; p->vx *= .97f; }
        else { p->vx *= .94f; p->vy *= .94f; }
    }
    for (int i = 0; i < MAX_NUM; i++) if (G.num[i].t) G.num[i].t--, G.num[i].y -= G.num[i].t > 30 ? .9f : .15f;
    /* weather */
    int b = rooms[G.room].biome;
    float lx = (float)camx + (float)irnd(VW), ty = (float)camy;
    if (b == WOODB && G.tick % 9 == 0) part(P_LEAF, lx + 40, ty - 4, -.7f, .55f, 420);
    if (b == VILLB && G.tick % 14 == 0) part(P_EMBER, lx, ty + 240, .3f, -.5f, 240);
    if (b == ABBEYB && G.tick % 8 == 0) part(P_EMBER, lx, ty - 4, -.4f, .9f, 300);
    if ((b == CRYPTB || b == BARROWB) && G.tick % 16 == 0) part(P_MIST, lx, ty + (float)irnd(240), .15f, -.08f, 120);
    if (G.shake > 0) G.shake = G.shake * .86f < .3f ? 0 : G.shake * .86f;
}
void fx_draw(void) {
    for (int i = 0; i < MAX_PART; i++) {
        const Part *p = &G.pt[i];
        if (!p->live) continue;
        int x = (int)floorf(p->x) - camx, y = (int)floorf(p->y) - camy, old = p->t * 3 > p->life * 2;
        switch (p->type) {
        case P_GHOST: spr(G.p.pounce ? SPR_wolf_pounce : SPR_wolf_run, G.tick / 4, p->x, p->y, p->vx < 0, FX_GHOST, G.frenzy ? rgb(200, 24, 20) : rgb(90, 120, 180)); break;
        case P_BLOOD: rect(x, y, old ? 1 : 2, old ? 1 : 2, old ? rgb(98, 12, 18) : rgb(184, 30, 30)); break;
        case P_SPARK: rect(x, y, old ? 1 : 2, 1, rgb(255, 236, 170)); break;
        case P_DUST: blend(x, y, old ? 1 : 3, old ? 1 : 2, rgb(150, 146, 150), 130); break;
        case P_EMBER: rect(x, y, old ? 1 : 2, old ? 1 : 2, old ? rgb(168, 44, 12) : rgb(255, 160, 60)); break;
        case P_LEAF: rect(x, y, (p->t >> 3) & 1 ? 2 : 1, (p->t >> 3) & 1 ? 1 : 2, i & 1 ? rgb(122, 60, 34) : rgb(90, 74, 40)); break;
        case P_FEATHER: rect(x, y, 2, 1, rgb(40, 42, 60)); break;
        case P_SOUL: rect(x, y, 1, old ? 1 : 2, old ? rgb(80, 120, 160) : rgb(206, 226, 240)); break;
        case P_BONE: rect(x, y, old ? 1 : 2, old ? 1 : 2, rgb(206, 194, 164)); break;
        case P_WOOD: rect(x, y, 3, 1 + (i & 1), i & 1 ? rgb(110, 74, 52) : rgb(66, 44, 40)); break;
        case P_STONE: rect(x, y, 2 + (i & 1), 2, i & 1 ? rgb(120, 128, 142) : rgb(74, 82, 98)); break;
        default: blend(x, y, old ? 1 : 2, old ? 1 : 2, rgb(170, 186, 206), 90);
        }
    }
    if (rooms[G.room].biome == FENB) /* thin rain */
        for (int i = 0; i < 46; i++) { int x = (i * 71 + G.tick * -2 + camx / -1) % (VW + 20), y = (i * 47 + G.tick * 7) % 250; if (x < 0) x += VW + 20; blend(x, y, 1, 7, rgb(140, 170, 180), 70); }
    for (int i = 0; i < MAX_NUM; i++) {
        if (!G.num[i].t) continue;
        char s[8]; int v = G.num[i].v, n = 0, q = 1;
        while (v / q >= 10) q *= 10;
        for (; q; q /= 10) s[n++] = (char)('0' + v / q % 10);
        s[n] = 0;
        text_c((int)G.num[i].x - camx, (int)G.num[i].y - camy, s, G.num[i].c == 1 ? rgb(238, 80, 60) : G.num[i].c == 2 ? rgb(130, 220, 130) : rgb(250, 240, 210), 1);
    }
}
void shake(float a) { if (!G.s.opt[OPT_SHAKE] && a > G.shake) G.shake = a; }
