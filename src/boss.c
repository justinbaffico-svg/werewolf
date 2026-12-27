/* The Huntsman, Black Shuck, the Charnel Choir, the Abbot and what he becomes. */
#include "game.h"

const char *const boss_names[] = {"Sir Guy Tarrant, the Huntsman", "Black Shuck", "The Charnel Choir", "Abbot Aldous", "The Old Wolf"};
static struct { float x; int t, side; } hand;
static int last;

static float room_w(void) { return (float)(G.g.w * TS); }
static int hit_box(float x0, float y0, float x1, float y1, int dmg, float from) {
    float w = (float)body_hw(G.p.wolf), h = (float)body_h(G.p.wolf);
    if (G.p.x + w < x0 || G.p.x - w > x1 || G.p.y < y0 || G.p.y - h > y1) return 0;
    player_hurt(dmg, from);
    return 1;
}
int boss_box(Ent *e, float *x0, float *y0, float *x1, float *y1) {
    float w = 11, h = 40;
    if (e->st >= 80) return 0; /* changing or falling */
    if (e->type == BOSS_SHUCK) w = 34, h = 44;
    if (e->type == BOSS_CHOIR) w = 40, h = 88;
    if (e->type == BOSS_ABBOT) {
        if (e->a == 1) w = 26, h = 62;
        else if (e->st == 3) return 0; /* mist */
    }
    *x0 = e->x - w; *x1 = e->x + w; *y1 = e->y; *y0 = e->y - h;
    return 1;
}
static void state(Ent *e, int s) { e->st = s; e->t = 0; }
static int pick(int n) { int k = irnd(n - 1); if (k >= last) k++; last = k; return k; }
static void face(Ent *e) { e->face = G.p.x < e->x ? -1 : 1; }
static void waves(float x, float y, float v, int dmg, int both) {
    shoot(SH_WAVE, x, y - 8, v, 0, dmg, 0)->life = 130;
    if (both) shoot(SH_WAVE, x, y - 8, -v, 0, dmg, 0)->life = 130;
}

static void guy(Ent *e) {
    float dx = G.p.x - e->x;
    int rage = e->hp * 2 < e->maxhp;
    switch (e->st) {
    case 0:
        face(e);
        e->vx = (float)e->face * (fabsf(dx) > 90 ? 1.1f : -.5f);
        if (e->t > (rage ? 34 : 52)) {
            int k = pick(rage ? 4 : 3);
            if (k == 3 && G.ne < 60) { sfx(SFX_BARK); for (int i = 0, n = 0; i < G.ne; i++) { n += G.e[i].live && G.e[i].kind == K_FOE; if (n > 1) k = 0; } if (k == 3) for (int s = 0; s < 2; s++) { Ent *h = ent_new(K_FOE, F_HOUND, s ? room_w() - 30 : 30, e->y); h->st = 1; h->hp = h->maxhp = 14; } }
            state(e, k == 3 ? 0 : k + 1);
            if (k == 1) { e->vy = -6.1f; e->vx = dx / 50.f; if (e->vx > 3.2f) e->vx = 3.2f; if (e->vx < -3.2f) e->vx = -3.2f; e->ground = 0; e->y -= 2; }
        }
        break;
    case 1: /* crossbow: aimed, then a fan when angry */
        e->vx = 0;
        if (e->t < 30) face(e);
        if (e->t == 34 || (rage && e->t == 48)) {
            float a = atan2f(G.p.y - 14 - (e->y - 26), dx);
            for (int k = rage ? -1 : 0; k <= (rage ? 1 : 0); k++) shoot(SH_BOLT, e->x + (float)e->face * 18, e->y - 26, cosf(a + (float)k * .2f) * 3.9f, sinf(a + (float)k * .2f) * 3.9f, 12, 0);
            sfx(SFX_ARROW);
            e->vx = (float)-e->face * 1.5f;
        }
        if (e->t > (rage ? 66 : 56)) state(e, 0);
        break;
    case 2: /* leaping cut */
        if (e->ground && e->t > 6) { waves(e->x, e->y, 2.5f, 10, 1); shake(5); sfx(SFX_BREAK); state(e, 4); }
        if (fabsf(dx) < 22 && e->t > 14) hit_box(e->x - 20, e->y - 34, e->x + 20, e->y + 6, 14, e->x);
        break;
    case 3: /* boar-sword lunge */
        if (e->t < 24) { face(e); e->vx = (float)-e->face * .5f; }
        if (e->t == 24) { e->vx = (float)e->face * (rage ? 5.f : 4.2f); sfx(SFX_SLASH); }
        if (e->t > 24 && e->t < 42) { float f = (float)e->face; hit_box(f > 0 ? e->x : e->x - 46, e->y - 32, f > 0 ? e->x + 46 : e->x, e->y - 6, 15, e->x); e->vx *= .96f; }
        if (e->t > 42) e->vx *= .7f;
        if (e->t > 58) state(e, rage && irnd(2) ? 3 : 0);
        break;
    case 4: e->vx = 0; if (e->t > 34) state(e, 0); break;
    default:;
    }
    ent_move(e, 9, 40, .24f);
}
static void shuck(Ent *e) {
    float dx = G.p.x - e->x;
    int rage = e->hp * 2 < e->maxhp;
    if (rage && G.dim > .3f) G.dim -= .004f; /* the fen goes dark */
    switch (e->st) {
    case 0:
        face(e);
        e->vx = (float)e->face * -.45f;
        if (e->t > (rage ? 38 : 56)) { state(e, 1 + pick(rage ? 4 : 3)); if (e->st != 3) sfx(SFX_ROAR); }
        break;
    case 1: /* run the length of the pool */
        if (e->t < 26) { e->vx = (float)-e->face * .6f; if (e->t < 18) face(e); }
        else {
            e->vx = (float)e->face * (rage ? 4.7f : 4.f);
            if (e->t % 4 == 0) burst(P_MIST, e->x - (float)e->face * 30, e->y, 3, 1.2f);
            if (e->b || e->t > 120) { shake(6); sfx(SFX_BREAK); for (int i = 0; i < (rage ? 5 : 3); i++) shoot(SH_RUBBLE, 40 + (float)irnd(G.g.w * TS - 80), 36, 0, .5f, 10, 0); state(e, 4); e->a++; if (rage && e->a % 2) { state(e, 1); e->t = 10; } }
        }
        break;
    case 2: /* pounce */
        if (e->t < 22) { face(e); e->vx = 0; }
        if (e->t == 22) { e->vy = -5.6f; e->vx = dx / 46.f; e->ground = 0; e->y -= 2; }
        if (e->t > 28 && e->ground) { waves(e->x, e->y, 2.8f, 12, 1); shake(5); sfx(SFX_BREAK); if (rage && e->a++ % 3) state(e, 2); else state(e, 4); }
        break;
    case 3: /* corpse-fire */
        e->vx = 0;
        if (e->t < 24) face(e);
        if (e->t > 28 && e->t < 74 && e->t % (rage ? 7 : 10) == 0) { float a = (float)(e->t - 50) * .018f; shoot(SH_FIRE, e->x + (float)e->face * 40, e->y - 32, (float)e->face * 2.8f, a * 3.f + .4f, 11, 0); sfx(SFX_FIRE); }
        if (e->t > 90) state(e, 0);
        break;
    case 4:
        if (e->t == 1 && rage && irnd(3) == 0) { int n = 0; for (int i = 0; i < G.ne; i++) n += G.e[i].live && G.e[i].kind == K_FOE; if (n < 2) ent_new(K_FOE, F_WISP, e->x, e->y - 60)->hp = 10; }
        e->vx = 0;
        if (e->t > 44) state(e, 0);
        break;
    default:;
    }
    ent_move(e, 30, 42, .26f);
    if (e->st != 4 && e->st < 90) hit_box(e->x - 30, e->y - 34, e->x + 30, e->y - 2, 13, e->x);
}
static void choir(Ent *e) {
    int rage = e->hp * 2 < e->maxhp, fury = e->hp * 4 < e->maxhp;
    e->vx = e->vy = 0;
    if (hand.t) { /* a hand follows Rafe, hangs, then falls */
        hand.t++;
        if (hand.t < 40) hand.x += (G.p.x - hand.x) * .09f;
        if (hand.t == 54) { shake(6); sfx(SFX_BREAK); G.rumble = 120; waves(hand.x, e->y, 2.3f, 13, 1); hit_box(hand.x - 17, e->y - 40, hand.x + 17, e->y, 17, hand.x); burst(P_STONE, hand.x, e->y, 12, 2.4f); }
        if (hand.t > 80) hand.t = 0;
    }
    if (e->st == 0) {
        if (e->t > (fury ? 34 : rage ? 50 : 70)) state(e, 1 + pick(4));
    } else if (e->st == 1) { /* toll */
        int gap = rage ? 34 : 46, n = rage ? 3 : 2;
        if (e->t % gap == 20 && e->t / gap < n) { sfx(SFX_BELL); shake(4); waves(e->x, e->y, 2.1f + (float)(e->t / gap) * .5f, 13, 1); }
        if (e->t > gap * n + 14) state(e, 0);
    } else if (e->st == 2) { /* the choir sings */
        if (e->t % 18 == 10 && e->t < (rage ? 88 : 60)) { float a = (float)e->t * .8f; shoot(SH_SKULL, e->x + cosf(a) * 34, e->y - 72 + sinf(a) * 16, cosf(a) * 1.5f, -1.2f, 11, 0)->life = 260; sfx(SFX_BONE); }
        if (e->t > 100) state(e, 0);
    } else if (e->st == 3) { /* hands */
        if (!hand.t && e->t < (rage ? 130 : 20)) { hand.t = 1; hand.x = G.p.x; hand.side ^= 1; }
        if (e->t > (rage ? 170 : 90)) state(e, 0);
    } else if (e->st == 4) { /* candle-fire */
        if (e->t == 10 || (rage && e->t == 50) || (fury && e->t == 90)) for (int i = -1; i <= 1; i++) { shoot(SH_COLUMN, G.p.x + (float)i * 78, 0, 0, 0, 14, 0)->life = 70; }
        if (e->t % 40 == 11) sfx(SFX_FIRE);
        if (e->t > 110) state(e, 0);
    }
    hit_box(e->x - 30, e->y - 60, e->x + 30, e->y, 12, e->x);
}
static void abbot(Ent *e) {
    float dx = G.p.x - e->x;
    int rage = e->hp * 2 < e->maxhp;
    switch (e->st) {
    case 0:
        face(e);
        e->vx = (float)e->face * .5f;
        if (e->t > (rage ? 30 : 46)) state(e, fabsf(dx) < 54 && e->arg++ % 3 == 0 ? 3 : 1 + pick(4));
        break;
    case 1: /* fan of tallow fire */
        e->vx = 0; face(e);
        if (e->t == 26 || (rage && e->t == 48)) { float a = atan2f(G.p.y - 14 - (e->y - 24), dx); for (int k = -2; k <= 2; k++) shoot(SH_FIRE, e->x + (float)e->face * 14, e->y - 26, cosf(a + (float)k * .24f) * 2.3f, sinf(a + (float)k * .24f) * 2.3f, 13, 0); sfx(SFX_FIRE); }
        if (e->t > 64) state(e, 0);
        break;
    case 2: /* pillars */
        e->vx = 0;
        if (e->t % 24 == 8 && e->t < (rage ? 90 : 62)) { shoot(SH_COLUMN, G.p.x + G.p.vx * 16, 0, 0, 0, 15, 0)->life = 64; sfx(SFX_BURN); }
        if (e->t > (rage ? 120 : 96)) state(e, 0);
        break;
    case 3: /* mist-walk */
        e->vx = 0;
        if (e->t == 1) burst(P_MIST, e->x, e->y - 20, 24, 2), sfx(SFX_WARP);
        if (e->t == 26) { float n = G.p.x + (G.p.x < room_w() / 2 ? 130.f : -130.f); e->x = n < 40 ? 40 : n > room_w() - 40 ? room_w() - 40 : n; e->y = (float)(12 * TS); face(e); burst(P_MIST, e->x, e->y - 20, 24, 2); }
        if (e->t > 34) state(e, irnd(2) ? 4 : 1);
        break;
    case 4: /* crozier */
        e->vx = 0;
        if (e->t < 20) face(e);
        if (e->t == 24 || (rage && e->t == 40)) { waves(e->x + (float)e->face * 16, e->y, (float)e->face * 3.1f, 13, 0); shake(3); sfx(SFX_BELL); }
        if (e->t > 58) state(e, 0);
        break;
    default:;
    }
    ent_move(e, 8, 36, .25f);
}
static void oldwolf(Ent *e) {
    float dx = G.p.x - e->x, f;
    int rage = e->hp * 5 < e->maxhp * 2;
    switch (e->st) {
    case 0:
        face(e);
        e->vx = (float)e->face * (fabsf(dx) > 70 ? 1.8f : .3f);
        if (e->t > (rage ? 22 : 42)) { int k = fabsf(dx) < 80 && irnd(3) ? 1 : 1 + pick(4); state(e, k); if (k != 1) sfx(SFX_ROAR); }
        break;
    case 1: /* rake, rake */
        f = (float)e->face;
        if (e->t < 14) { face(e); e->vx = 0; }
        if (e->t == 18 || e->t == 38 || (rage && e->t == 56)) { if (e->t > 20) face(e); e->vx = (float)e->face * 3.7f; sfx(SFX_CLAW); }
        if ((e->t > 18 && e->t < 28) || (e->t > 38 && e->t < 48) || (rage && e->t > 56 && e->t < 66)) hit_box(f > 0 ? e->x : e->x - 62, e->y - 60, f > 0 ? e->x + 62 : e->x, e->y - 2, 17, e->x);
        e->vx *= .92f;
        if (e->t > (rage ? 78 : 62)) state(e, 0);
        break;
    case 2: /* bound */
        if (e->t < 20) { face(e); e->vx = 0; }
        if (e->t == 20) { e->vy = -7.f; e->vx = dx / 54.f; e->ground = 0; e->y -= 2; sfx(SFX_POUNCE); }
        if (e->t > 26 && !e->ground) hit_box(e->x - 28, e->y - 50, e->x + 28, e->y, 16, e->x);
        if (e->t > 28 && e->ground) { waves(e->x, e->y, 3.f, 14, 1); if (rage) waves(e->x, e->y, 1.8f, 14, 1); shake(8); G.rumble = 160; sfx(SFX_BREAK); burst(P_STONE, e->x, e->y, 14, 2.6f); if (++e->arg % 3 && rage) { state(e, 2); e->t = 8; } else state(e, 5); }
        break;
    case 3: /* charge */
        if (e->t < 26) { face(e); e->vx = (float)-e->face * .5f; }
        else { e->vx = (float)e->face * 5.1f; hit_box(e->x - 36, e->y - 44, e->x + 36, e->y - 2, 17, e->x); if (e->t % 3 == 0) burst(P_DUST, e->x, e->y, 2, 1.4f); if (e->b || e->t > 110) { shake(8); sfx(SFX_BREAK); for (int i = 0; i < 4; i++) shoot(SH_RUBBLE, 40 + (float)irnd(G.g.w * TS - 80), 36 - (float)i * 16, 0, .5f, 12, 0); state(e, 5); } }
        break;
    case 4: /* the howl brings the belfry down */
        e->vx = 0;
        if (e->t == 20) { sfx(SFX_HOWL); shake(6); }
        if (e->t > 24 && e->t < (rage ? 130 : 96) && e->t % (rage ? 8 : 12) == 0) shoot(SH_RUBBLE, e->t % 24 ? 30 + (float)irnd(G.g.w * TS - 60) : G.p.x, 34, 0, .6f, 13, 0);
        if (e->t > (rage ? 140 : 110)) state(e, 0);
        break;
    case 5: e->vx = 0; if (e->t > (rage ? 32 : 46)) state(e, 0); break;
    default:;
    }
    ent_move(e, 24, 60, .27f);
    if (e->st == 0 || e->st == 2) hit_box(e->x - 20, e->y - 46, e->x + 20, e->y - 4, 12, e->x);
}
void boss_step(Ent *e) {
    e->t++;
    if (e->flash) e->flash--;
    if (!G.boss_on) {
        if (e->st >= 90) { /* falling */
            ent_move(e, 9, 30, .25f);
            G.boss_t++;
            if (e->type != BOSS_GUY && G.boss_t < 130 && G.boss_t % 6 == 0) { burst(e->type == BOSS_CHOIR ? P_BONE : P_BLOOD, e->x + frnd() * 34, e->y - 10 - (float)irnd(60), 8, 2.4f); burst(P_SOUL, e->x + frnd() * 34, e->y - 10 - (float)irnd(60), 5, 1.6f); shake(3); if (G.boss_t % 18 == 0) sfx(SFX_BREAK); }
            if (G.boss_t == 140) {
                if (e->type == BOSS_ABBOT) { G.s.opt[OPT_DONE] = 1; save_now(); story_start(G.s.confess >= 5 ? 3 : 2); return; }
                if (e->type != BOSS_GUY) e->live = 0;
                const Room *r = &rooms[G.room];
                for (int i = 0; i < r->nspawn; i++)
                    if (r->spawns[i].cond == e->flag && r->spawns[i].kind == K_ITEM) {
                        Ent *n = ent_new(K_ITEM, r->spawns[i].arg, r->spawns[i].x, r->spawns[i].y);
                        n->flag = r->spawns[i].flag;
                        burst(P_SOUL, n->x, n->y - 14, 24, 2);
                    }
                boss_doors(0);
                music(rooms[G.room].music);
                talk(60 + e->type);
            }
            return;
        }
        if (e->type != BOSS_CHOIR) ent_move(e, 9, 30, .25f);
        float in = G.p.x < room_w() / 2 ? G.p.x : room_w() - G.p.x;
        int inside = G.p.y <= (float)((G.g.h - 3) * TS) && G.p.y - (float)body_h(G.p.wolf) >= 2 * TS; /* clear of both hatches */
        if (inside && G.p.ground && !G.dead_t && G.screen == S_PLAY && !G.fade && (in > 60 || fabsf(G.p.x - e->x) < 150)) {
            boss_doors(1);
            e->t = 0; last = 9; hand.t = 0;
            music(MUS_NONE);
            G.after = 1; /* fight starts when the talking stops */
            talk(50 + e->type);
        }
        return;
    }
    if (e->st == 80) { /* the habit splits */
        e->vx = 0;
        if (e->t % 5 == 0) { burst(P_BLOOD, e->x, e->y - 20, 5, 2.4f); shake(4); }
        if (e->t == 60) sfx(SFX_SHIFT_WOLF);
        if (e->t == 110) {
            e->a = 1; e->st = 4; e->t = 0;
            e->hp = e->maxhp = 3600;
            e->x = e->x < 60 ? 60 : e->x > room_w() - 60 ? room_w() - 60 : e->x;
            music(MUS_FINAL);
            sfx(SFX_ROAR);
            G.hint = 5; G.hint_t = 200;
        }
        return;
    }
    switch (e->type) {
    case BOSS_GUY: guy(e); break;
    case BOSS_SHUCK: shuck(e); break;
    case BOSS_CHOIR: choir(e); break;
    default: if (e->a) oldwolf(e); else abbot(e);
    }
}
void boss_killed(Ent *e) {
    if (e->type == BOSS_ABBOT && !e->a) { e->hp = 1; state(e, 80); G.slow = 40; memset(G.sh, 0, sizeof G.sh); music(MUS_NONE); return; }
    static const int xp[] = {160, 320, 520, 900};
    e->hp = 0;
    state(e, 90);
    G.boss_on = 0; G.boss_t = 0; G.dim = 1;
    G.slow = 70; G.hitstop = 14; G.rumble = 255;
    shake(9);
    memset(G.sh, 0, sizeof G.sh);
    for (int i = 0; i < G.ne; i++) if (G.e[i].live && G.e[i].kind == K_FOE) { G.e[i].live = 0; burst(P_SOUL, G.e[i].x, G.e[i].y - 8, 10, 2); }
    music(MUS_NONE);
    sfx(e->type == BOSS_GUY ? SFX_KILL : SFX_ROAR);
    if (e->type != BOSS_ABBOT) flag_set(e->flag); /* the last fight can always be had again, for the other ending */
    if (G.dead_t) G.dead_t = 0, G.hp = 1; /* a draw goes to Rafe */
    G.inv = 500;
    grid_load(&G.g, G.room, G.s.flags);
    boss_doors(1);
    add_xp(xp[e->type]);
    ent_drop(e, 30 + 20 * e->type);
    save_now();
}
void boss_draw(Ent *e) {
    int f = e->face < 0, fx = e->flash > 2 ? FX_FLASH : 0, t = e->t;
    float x = e->x, y = e->y;
#define D(s, n) spr(s, n, x, y, f, fx, 0)
    switch (e->type) {
    case BOSS_GUY:
        if (e->st >= 90) D(SPR_guy_kneel, 0);
        else if (e->st == 1) D(SPR_guy_aim, t > 34);
        else if (e->st == 2) D(SPR_guy_leap, 0);
        else if (e->st == 3) D(SPR_guy_slash, t < 24 ? t / 12 : t < 40 ? 2 : 3);
        else if (e->st == 4) D(SPR_guy_kneel, 0);
        else if (fabsf(e->vx) > .1f && G.boss_on) D(SPR_guy_walk, t / 7);
        else D(SPR_guy_idle, G.tick / 10);
        break;
    case BOSS_SHUCK:
        light(x + (float)e->face * 34, y - 36, 64);
        if (e->st >= 90) D(SPR_shuck_down, 0);
        else if (!e->ground && t > 4) D(SPR_shuck_leap, 0);
        else if (e->st == 3) D(SPR_shuck_breath, t > 26);
        else if (e->st == 1 && t > 26) D(SPR_shuck_run, t / 4);
        else if (e->st == 4) D(SPR_shuck_idle, t / 14);
        else D(SPR_shuck_idle, G.tick / 9);
        glow(x + (float)e->face * 36, y - 38, 20, 90, 255, 190, 110);
        break;
    case BOSS_CHOIR:
        light(x, y - 50, 130);
        spr(SPR_choir_body, G.tick / 20, x + (e->st == 1 && t % 34 > 18 ? frnd() * 3 : 0), y, 0, fx, 0);
        if (e->st < 90)
            for (int k = 0; k < 3; k++) { float a = (float)G.tick * .022f + (float)k * 2.1f; spr(SPR_choir_skull, e->st == 2 && t / 9 % 2, x + cosf(a) * 60, y - 76 + sinf(a * 1.7f) * 16, cosf(a) > 0, fx, 0); }
        if (hand.t) {
            float hy = hand.t < 46 ? y - 108 + sinf((float)hand.t * .3f) * 3 : hand.t < 54 ? y - 108 + (float)(hand.t - 46) * 12 : y - 16;
            if (hand.t < 46) blend((int)hand.x - 16 - camx, (int)y - 3 - camy, 32, 3, rgb(190, 30, 26), 150);
            spr(SPR_choir_hand, hand.t > 44, hand.x, hy, hand.side, 0, 0);
        }
        break;
    default:
        if (e->a) {
            light(x, y - 40, 110);
            if (e->hp * 5 < e->maxhp * 2 && !fx && G.tick % 8 < 4 && e->st < 90) fx = FX_TINT;
#undef D
#define D(s, n) spr(s, n, x, y, f, fx, fx == FX_FLASH ? 0 : rgb(200, 20, 16))
            if (e->st >= 90) D(SPR_oldwolf_down, 0);
            else if (!e->ground && t > 4) D(SPR_oldwolf_leap, 0);
            else if (e->st == 1) D(SPR_oldwolf_claw, t < 18 ? 0 : t < 28 ? 1 : t < 38 ? 2 : t < 48 ? 3 : 0);
            else if (e->st == 4) D(SPR_oldwolf_howl, t / 6);
            else if (fabsf(e->vx) > .6f) D(SPR_oldwolf_run, t / 5);
            else D(SPR_oldwolf_idle, G.tick / 9);
        } else {
            light(x, y - 24, 80);
            if (e->st == 80) D(SPR_abbot_change, t / 40);
            else if (e->st == 3 && t < 26) break;
            else if (e->st == 1 || e->st == 2 || e->st == 4) D(SPR_abbot_cast, t > 22);
            else if (fabsf(e->vx) > .1f && G.boss_on) D(SPR_abbot_walk, t / 9);
            else D(SPR_abbot_idle, G.tick / 10);
        }
    }
#undef D
}
