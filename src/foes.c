/* Everything that moves and is not Rafe: enemies, townsfolk, pickups, shots. */
#include "game.h"

static const struct { short hp, dmg, xp, coin; float hw, h; } stat_[F_COUNT] = {
    [F_CROW] = {8, 6, 4, 1, 7, 10},      [F_REVENANT] = {24, 9, 8, 2, 7, 28}, [F_PEASANT] = {26, 10, 10, 3, 7, 28}, [F_HOUND] = {20, 9, 9, 2, 13, 16},
    [F_BOWMAN] = {26, 11, 13, 4, 7, 28}, [F_BOGLING] = {30, 12, 13, 3, 8, 18}, [F_WISP] = {18, 11, 11, 3, 7, 14},    [F_LEECH] = {26, 10, 8, 2, 10, 8},
    [F_MONK] = {44, 14, 18, 4, 7, 28},   [F_CRAWLER] = {30, 13, 13, 3, 8, 13}, [F_GARGOYLE] = {60, 17, 25, 6, 11, 20}, [F_KNIGHT] = {90, 20, 34, 8, 8, 30},
    [F_CENSER] = {66, 18, 30, 7, 7, 30}};

static float dist(const Ent *e) { return hypotf(G.p.x - e->x, G.p.y - 12 - (e->y - 10)); }
Ent *ent_new(int kind, int type, float x, float y) {
    for (int i = 0; i < MAX_ENT; i++)
        if (!G.e[i].live) {
            Ent *e = &G.e[i];
            memset(e, 0, sizeof *e);
            e->live = 1; e->kind = (u8)kind; e->type = (u8)type;
            e->x = e->hx = x; e->y = e->hy = y; e->flag = -1;
            e->face = G.p.x < x ? -1 : 1;
            e->t = irnd(60);
            if (kind == K_FOE) e->hp = e->maxhp = type >= F_PEASANT ? stat_[type].hp * 4 / 3 : stat_[type].hp;
            if (i >= G.ne) G.ne = i + 1;
            return e;
        }
    return &G.e[MAX_ENT - 1];
}
void ents_spawn(const Room *r) {
    memset(G.e, 0, sizeof G.e);
    memset(G.sh, 0, sizeof G.sh);
    G.ne = 0;
    G.boss = -1;
    for (int i = 0; i < r->nspawn; i++) {
        const Spawn *s = &r->spawns[i];
        if (s->cond >= 0 && !flag_get(s->cond)) continue;
        if (s->flag >= 0 && flag_get(s->flag) && (s->kind == K_ITEM || s->kind == K_BOSS || s->kind == K_TALK)) continue;
        if (G.nofoes && (s->kind == K_FOE || (s->kind == K_BOSS && G.nofoes > 1))) continue;
        Ent *e = ent_new(s->kind, s->arg, s->x, s->y);
        e->arg = s->arg; e->flag = s->flag;
        if (s->kind == K_BOSS) { G.boss = (int)(e - G.e); e->face = -1; }
    }
    if (G.boss < 0) return;
    Ent *b = &G.e[G.boss];
    static const short bhp[] = {900, 1500, 3200, 900};
    b->hp = b->maxhp = bhp[b->type];
}
/* box against tiles; e->a counts wall bumps for the walkers */
void ent_move(Ent *e, float hw, float h, float grav) {
    e->vy += grav;
    if (e->vy > 5) e->vy = 5;
    float nx = e->x + e->vx, s = e->vx > 0 ? 1.f : -1.f;
    int c = (int)floorf((nx + s * hw) / TS);
    e->b = 0;
    for (float y = e->y - h + 1; ; y += 12) {
        if (y > e->y - 1) y = e->y - 1;
        if (e->vx != 0 && is_solid(TILE(&G.g, c, (int)floorf(y / TS)))) { nx = e->x; e->b = 1; }
        if (y >= e->y - 1) break;
    }
    if (nx < hw || nx > (float)(G.g.w * TS) - hw) nx = e->x, e->b = 1;
    e->x = nx;
    float ny = e->y + e->vy;
    e->ground = 0;
    int c0 = (int)floorf((e->x - hw + 1) / TS), c1 = (int)floorf((e->x + hw - 1) / TS);
    if (e->vy >= 0) {
        int row = (int)floorf((ny - .01f) / TS);
        for (int i = c0; i <= c1; i++) {
            char q = TILE(&G.g, i, row);
            if (is_solid(q) || (q == '-' && e->kind != K_BOSS && e->y <= (float)(row * TS) + .1f)) { ny = (float)(row * TS); e->vy = 0; e->ground = 1; }
        }
    } else {
        int row = (int)floorf((ny - h) / TS);
        for (int i = c0; i <= c1; i++) if (is_solid(TILE(&G.g, i, row))) { ny = (float)((row + 1) * TS) + h; e->vy = 0; }
    }
    e->y = ny;
    if (e->y > (float)(G.g.h * TS + 40)) e->live = 0;
}
static int ledge(const Ent *e, float d) { /* no floor ahead */
    char c = TILE(&G.g, (int)floorf((e->x + d) / TS), (int)floorf((e->y + 4) / TS));
    return !(is_solid(c) || c == '-');
}
void ent_drop(Ent *e, int coins) {
    if (G.s.relics >> IT_RAVEN & 1) coins *= 2;
    while (coins > 0) {
        int v = coins >= 10 ? 10 : coins >= 5 ? 5 : 1;
        Ent *c = ent_new(K_ITEM, 100, e->x, e->y - 10);
        c->arg = v; c->vx = frnd() * 1.6f; c->vy = -2.6f - frnd() * .8f; c->t = 0;
        coins -= v;
    }
    if (irnd(100) < (G.hp * 3 < max_hp() ? 40 : 14)) {
        Ent *c = ent_new(K_ITEM, 101, e->x, e->y - 10);
        c->vy = -3; c->t = 0;
    }
}
static void foe_die(Ent *e, float dir, int kind) {
    int t = e->type;
    e->live = 0;
    G.s.kills++;
    sfx(SFX_KILL);
    int bony = t == F_MONK || t == F_CRAWLER, stony = t == F_GARGOYLE;
    burst(bony ? P_BONE : stony ? P_STONE : t == F_WISP ? P_SOUL : t == F_CROW ? P_FEATHER : P_BLOOD, e->x, e->y - 12, 16, 2.6f);
    burst(P_SOUL, e->x, e->y - 12, 4, 1);
    if (kind == 2) burst(P_EMBER, e->x, e->y - 12, 12, 2);
    shake(2);
    (void)dir;
    add_xp(stat_[t].xp);
    ent_drop(e, stat_[t].coin);
    int feast = G.p.wolf ? 3 + G.s.level / 5 : G.s.relics >> IT_SAINT & 1 ? 3 : 0;
    if (feast && G.hp < max_hp()) { G.hp += feast; if (G.hp > max_hp()) G.hp = max_hp(); number(G.p.x, G.p.y - 34, feast, 2); }
}
void ent_hurt(Ent *e, int dmg, float dir, int kind) {
    if (e->kind == K_BOSS) {
        e->flash = 6;
        e->hp -= dmg;
        number(e->x, e->y - 50, dmg, 0);
        sfx(SFX_HIT);
        if (e->hp <= 0) boss_killed(e);
        return;
    }
    int t = e->type;
    if (t == F_KNIGHT && !e->stun && kind == 0 && dir * (float)e->face < 0 && e->st != 2) { /* shield */
        sfx(SFX_BLOCK);
        burst(P_SPARK, e->x + (float)e->face * 10, e->y - 18, 6, 2);
        G.p.vx = -dir * 2.4f;
        e->flash = 0;
        return;
    }
    if (t == F_GARGOYLE) dmg = kind == 0 ? dmg * 3 / 5 : kind == 4 ? dmg * 3 : dmg;
    if ((t == F_REVENANT || t == F_MONK) && kind == 2) dmg = dmg * 3 / 2;
    if (t == F_WISP && kind == 2) dmg = 1;
    dmg += irnd(3) - 1;
    if (dmg < 1) dmg = 1;
    e->hp -= dmg;
    e->flash = 6;
    number(e->x, e->y - stat_[t].h - 4, dmg, 0);
    burst(t == F_MONK || t == F_CRAWLER ? P_BONE : t == F_GARGOYLE ? P_STONE : t == F_WISP ? P_SOUL : P_BLOOD, e->x, e->y - stat_[t].h * .6f, 5, 1.8f);
    if (kind == 4) e->stun = 110;
    int braced = t == F_KNIGHT || t == F_GARGOYLE || ((t == F_PEASANT || t == F_REVENANT) && e->st == 3) || ((t == F_CENSER || t == F_BOWMAN || t == F_MONK) && e->st == 1);
    if (kind != 4 && !braced && e->stun < 12) e->stun = 12; /* a blow already on its way still lands */
    if (!braced) e->vx = dir * (kind == 3 ? 3.f : 1.6f);
    if (e->st == 0 && (t == F_CROW || t == F_GARGOYLE)) e->st = 1;
    sfx(SFX_HIT);
    if (e->hp <= 0) foe_die(e, dir, kind);
}
int hit_foes(float x0, float y0, float x1, float y1, int dmg, float dir, int id, int kind) {
    int n = 0;
    for (int i = 0; i < G.ne; i++) {
        Ent *e = &G.e[i];
        if (!e->live || (kind == 2 ? e->shot_id : e->hit_id) == (u8)id) continue; /* fire keeps its own count */
        float a0, b0, a1, b1;
        if (e->kind == K_BOSS) {
            if (!G.boss_on || !boss_box(e, &a0, &b0, &a1, &b1)) continue;
        } else if (e->kind == K_FOE) {
            if (e->type == F_REVENANT && e->st == 0) continue;
            if (e->type == F_BOGLING && e->st == 0 && kind != 4) continue;
            float w = stat_[e->type].hw + 2;
            a0 = e->x - w; a1 = e->x + w; b1 = e->y; b0 = e->y - stat_[e->type].h;
        } else if (e->kind == K_POT) {
            a0 = e->x - 6; a1 = e->x + 6; b0 = e->y - 14; b1 = e->y;
        } else continue;
        if (a1 < x0 || a0 > x1 || b1 < y0 || b0 > y1) continue;
        if (kind == 2) e->shot_id = (u8)id; else e->hit_id = (u8)id;
        if (e->kind == K_POT) {
            e->live = 0;
            sfx(SFX_BREAK);
            burst(P_WOOD, e->x, e->y - 7, 8, 1.8f);
            ent_drop(e, 1 + irnd(3));
            continue;
        }
        ent_hurt(e, dmg, dir, kind);
        n++;
    }
    return n;
}
Shot *shoot(int type, float x, float y, float vx, float vy, int dmg, int mine) {
    for (int i = 0; i < MAX_SHOT; i++)
        if (!G.sh[i].live) {
            Shot *s = &G.sh[i];
            *s = (Shot){1, (u8)type, (u8)mine, 0, vx < 0 ? -1 : 1, x, y, vx, vy, 0, 150, dmg};
            return s;
        }
    return &G.sh[0];
}
static int shot_no(void) { static int n; n = n % 250 + 1; return n; }
static void shots_step(void) {
    for (int i = 0; i < MAX_SHOT; i++) {
        Shot *s = &G.sh[i];
        if (!s->live) continue;
        s->t++;
        if (--s->life <= 0) { s->live = 0; continue; }
        s->x += s->vx; s->y += s->vy;
        float r = 5, h = 5;
        switch (s->type) {
        case SH_BRAND: s->vy += .14f; if (s->t % 2) part(P_EMBER, s->x, s->y, frnd() * .3f, -.3f, 18); break;
        case SH_BONE: s->vy += .13f; break;
        case SH_RUBBLE: s->vy += .16f; r = 7; h = 7; break;
        case SH_FLAME: r = 7; h = 12; s->vx *= .9f; if (s->t % 4 == 0) part(P_EMBER, s->x + frnd() * 7, s->y - 4, 0, -.8f, 20); break;
        case SH_WAVE: r = 9; h = 14; if (s->t % 3 == 0) part(P_DUST, s->x, s->y + 6, 0, -.5f, 14); break;
        case SH_COLUMN: r = 9; h = 90; if (s->t < 40) h = 0; break;
        case SH_FIRE: if (s->t % 3 == 0) part(P_EMBER, s->x, s->y, 0, 0, 14); break;
        case SH_SKULL: { float a = atan2f(G.p.y - 14 - s->y, G.p.x - s->x); s->vx += cosf(a) * .05f; s->vy += sinf(a) * .05f; float v = hypotf(s->vx, s->vy); if (v > 2.1f) s->vx *= 2.1f / v, s->vy *= 2.1f / v; r = h = 8; break; }
        default:;
        }
        char c = TILE(&G.g, (int)floorf(s->x / TS), (int)floorf(s->y / TS));
        int wall = is_solid(c) || (c == '-' && s->vy > 0 && fmodf(s->y, TS) < 8 && s->type == SH_BRAND);
        if (s->type == SH_BRAND) {
            if (c == 'T') { break_barrier('T', s->x - 8, s->y - 8, s->x + 8, s->y + 8); s->live = 0; continue; }
            int hit = hit_foes(s->x - 7, s->y - 7, s->x + 7, s->y + 7, s->dmg, (float)s->face, shot_no(), 2);
            if (hit || wall) {
                s->live = 0;
                burst(P_EMBER, s->x, s->y, 12, 1.8f);
                sfx(SFX_BURN);
                for (int k = -1; k <= 1; k++) { Shot *f = shoot(SH_FLAME, s->x - s->vx + (float)k * 9, s->y - (wall ? 6 : 0), 0, 0, s->dmg / 3 + 1, 1); f->life = 46 - 8 * (k != 0); }
            }
            continue;
        }
        if (s->type == SH_FLAME && s->mine) {
            if (c == 'T') break_barrier('T', s->x - 10, s->y - 10, s->x + 10, s->y + 10);
            if (!is_solid(TILE(&G.g, (int)floorf(s->x / TS), (int)floorf((s->y + 8) / TS)))) s->vy = 1.6f; else s->vy = 0;
            if (s->t % 14 == 1) hit_foes(s->x - 8, s->y - 12, s->x + 8, s->y + 8, s->dmg, 0, shot_no(), 2);
            continue;
        }
        if (wall && s->type != SH_COLUMN && s->type != SH_WAVE && s->type != SH_SKULL) {
            s->live = 0;
            burst(s->type == SH_FIRE ? P_EMBER : s->type == SH_RUBBLE ? P_STONE : P_SPARK, s->x, s->y, 5, 1.2f);
            continue;
        }
        if (s->type == SH_WAVE && is_solid(TILE(&G.g, (int)floorf((s->x + s->vx * 3) / TS), (int)floorf((s->y - 2) / TS)))) { s->live = 0; continue; }
        /* a swing knocks small shots out of the air */
        const Body *p = &G.p;
        if (G.atk_t > 2 && G.atk_t < 11 && s->type <= SH_FIRE + (s->type == SH_SKULL ? 9 : 0) && fabsf(s->y - (p->y - 16)) < 22 && (s->x - p->x) * (float)p->face > -4 && (s->x - p->x) * (float)p->face < 38) {
            s->live = 0; sfx(SFX_BLOCK); burst(P_SPARK, s->x, s->y, 6, 1.5f);
            continue;
        }
        float w = (float)body_hw(p->wolf), bh = (float)body_h(p->wolf);
        if (h > 0 && s->x + r > p->x - w && s->x - r < p->x + w && s->y + (s->type == SH_COLUMN ? 200.f : h) > p->y - bh && s->y - (s->type == SH_COLUMN ? 200.f : h) < p->y) {
            int before = G.inv;
            player_hurt(s->dmg, s->x - s->vx * 4);
            if (!before && s->type != SH_WAVE && s->type != SH_COLUMN) s->live = 0;
        }
    }
}
static void foe_step(Ent *e) {
    int t = e->type;
    float d = dist(e), dx = G.p.x - e->x, hw = stat_[t].hw, h = stat_[t].h;
    int fly = t == F_CROW || t == F_WISP || (t == F_GARGOYLE && e->st);
    e->t++;
    if (e->flash) e->flash--;
    if (e->stun) {
        e->stun--;
        e->vx *= .88f;
        if (fly) { e->x += e->vx; if (e->stun > 20) e->y += .5f * (float)!solid_at(e->x, e->y + 4); }
        else ent_move(e, hw - 1, h, .25f);
        if (e->stun > 30 && e->t % 12 == 0) part(P_SPARK, e->x + frnd() * 8, e->y - h - 4, 0, -.2f, 16);
        return;
    }
    int near = d < 150 && fabsf(G.p.y - e->y) < 70, to = dx > 0 ? 1 : -1;
    switch (t) {
    case F_CROW:
        if (!e->st) { if (d < 100) { e->st = 1; e->t = 0; sfx(SFX_CAW); } break; }
        e->vx += (float)to * .06f; e->vy += (G.p.y - 16 - e->y > 0 ? .05f : -.06f);
        if (e->t % 150 > 100) e->vy -= .11f;
        if (fabsf(e->vx) > 1.7f) e->vx *= .95f;
        if (fabsf(e->vy) > 1.3f) e->vy *= .9f;
        if (solid_at(e->x + e->vx * 4, e->y)) e->vx = -e->vx;
        if (solid_at(e->x, e->y + e->vy * 4 + 4)) e->vy = -fabsf(e->vy);
        e->x += e->vx; e->y += e->vy;
        if (fabsf(e->vx) > .2f) e->face = e->vx > 0 ? 1 : -1;
        break;
    case F_REVENANT:
        if (e->st == 0) { if (fabsf(dx) < 74 && near) { e->st = 1; e->t = 0; sfx(SFX_BONE); burst(P_DUST, e->x, e->y, 10, 1.4f); } break; }
        if (e->st == 1) { if (e->t > 30) e->st = 2; break; }
        if (e->st == 3) { e->vx = 0; if (e->t == 16) { e->vx = (float)e->face * 2; if (fabsf(dx) < 30 && dx * (float)e->face > -6 && fabsf(G.p.y - e->y) < 26) player_hurt(stat_[t].dmg + 3, e->x); } if (e->t > 30) e->st = 2; ent_move(e, hw, h, .25f); break; }
        e->face = (int8_t)(near ? to : e->face);
        e->vx = (float)e->face * .55f;
        if (ledge(e, (float)e->face * 10)) { e->vx = 0; if (!near) e->face = (int8_t)-e->face; }
        ent_move(e, hw, h, .25f);
        if (e->b && !near) e->face = (int8_t)-e->face;
        if (fabsf(dx) < 24 && near) { e->st = 3; e->t = 0; }
        break;
    case F_PEASANT:
        if (e->st == 3) {
            e->vx *= .8f;
            if (e->t == 18) { e->vx = (float)e->face * 2.4f; sfx(SFX_SLASH); if (dx * (float)e->face > 0 && fabsf(dx) < 44 && fabsf(G.p.y - e->y) < 24) player_hurt(stat_[t].dmg + 3, e->x); }
            if (e->t > 36) e->st = 0, e->t = 0;
            ent_move(e, hw, h, .25f);
            break;
        }
        if (near) e->face = (int8_t)to;
        e->vx = (float)e->face * (near ? .95f : .4f);
        if (ledge(e, (float)e->face * 12)) { e->vx = 0; if (!near) e->face = (int8_t)-e->face; }
        ent_move(e, hw, h, .25f);
        if (e->b && !near) e->face = (int8_t)-e->face;
        if (near && fabsf(dx) < 40 && e->t > 30) e->st = 3, e->t = 0;
        break;
    case F_HOUND:
        if (!e->st) { ent_move(e, hw - 2, h, .25f); if (near && d < 140) { e->st = 1; e->t = 0; sfx(SFX_BARK); } break; }
        if (e->ground) {
            if (e->t > 24 && fabsf(dx) > 20) e->face = (int8_t)to;
            float top = (float)e->face * 2.1f;
            e->vx += (top - e->vx) * .08f;
            if (e->t > 60 && fabsf(dx) < 76 && dx * (float)e->face > 0) { e->vy = -3.9f; e->vx = (float)e->face * 2.7f; e->t = 0; }
            else if (ledge(e, (float)e->face * 16)) { if (G.p.y > e->y + 10 || !near) e->face = (int8_t)-e->face, e->vx = 0; else e->vy = -4.4f; }
        }
        ent_move(e, hw - 2, h, .25f);
        if (e->b) { if (e->ground && near) e->vy = -4.6f; else if (e->ground) e->face = (int8_t)-e->face; }
        break;
    case F_BOWMAN:
        ent_move(e, hw, h, .25f);
        if (near || d < 210) {
            e->face = (int8_t)to;
            if (e->st == 0) {
                e->vx = fabsf(dx) < 60 && !ledge(e, (float)-to * 12) ? (float)-to * .8f : 0;
                if (e->t > 70 && fabsf(G.p.y - e->y) < 60) e->st = 1, e->t = 0;
            } else {
                e->vx = 0;
                if (e->t == 36) { shoot(SH_BOLT, e->x + (float)to * 14, e->y - 19, (float)to * 3.5f, (G.p.y - 12 - (e->y - 19)) / (fabsf(dx) + 30) * 3.f, stat_[t].dmg, 0); sfx(SFX_ARROW); }
                if (e->t > 52) e->st = 0, e->t = irnd(30);
            }
        } else e->vx = 0;
        break;
    case F_BOGLING: {
        int wet = TILE(&G.g, (int)floorf(e->x / TS), (int)floorf((e->y - 4) / TS)) == '~';
        if (e->st == 0) {
            float top = floorf(e->y / TS) * TS;
            while (TILE(&G.g, (int)(e->x / TS), (int)(top / TS) - 1) == '~') top -= TS;
            if (wet) e->y += (top + 3 - e->y) * .1f;
            if (d < 130 && wet) { float n = e->x + (float)to * .7f; if (TILE(&G.g, (int)floorf((n + (float)to * 8) / TS), (int)floorf((e->y + 4) / TS)) == '~') e->x = n; }
            e->face = (int8_t)to;
            if (fabsf(dx) < 46 && fabsf(G.p.y - e->y) < 90 && e->t > 50) { e->st = 1; e->t = 0; e->vy = G.p.y < e->y - 40 ? -6.f : -4.6f; e->vx = (float)to * 1.5f; e->y -= 4; sfx(SFX_SPLASH); burst(P_MIST, e->x, e->y, 9, 2); }
            break;
        }
        if (e->st == 1 && e->ground && e->t > 8) e->st = 2;
        if (e->st == 2) {
            e->face = (int8_t)to;
            e->vx = (float)to * 1.05f;
            if (e->ground && e->t > 50 && fabsf(dx) < 70) { e->vy = -4.f; e->vx = (float)to * 2; e->t = 0; e->st = 1; }
        }
        ent_move(e, hw, h, .22f);
        if (e->t > 10 && wet && e->vy > 0) e->st = 0, e->t = 0, e->vy = 0;
        break;
    }
    case F_WISP:
        e->vx += dx / (d + 1) * .035f * (float)(d < 170); e->vy += (G.p.y - 14 - e->y) / (d + 1) * .035f * (float)(d < 170) + sinf((float)e->t * .07f) * .03f;
        e->vx += (e->hx - e->x) * .0002f; e->vy += (e->hy - e->y) * .0002f;
        { float v = hypotf(e->vx, e->vy); if (v > 1.05f) e->vx *= 1.05f / v, e->vy *= 1.05f / v; }
        e->x += e->vx; e->y += e->vy; e->face = (int8_t)to;
        if (e->t % 8 == 0) part(P_SOUL, e->x + frnd() * 4, e->y, 0, -.4f, 20);
        break;
    case F_LEECH:
        e->vx = (float)e->face * (e->t % 40 < 24 ? .75f : .1f);
        if (ledge(e, (float)e->face * 12)) e->face = (int8_t)-e->face, e->vx = 0;
        ent_move(e, hw, h, .25f);
        if (e->b) e->face = (int8_t)-e->face;
        break;
    case F_MONK:
        if (near) e->face = (int8_t)to;
        if (e->st == 1) {
            e->vx = 0;
            if (e->t == 20) for (int k = 0; k < 2; k++) shoot(SH_BONE, e->x + (float)e->face * 8, e->y - 26, (float)to * (1.1f + fabsf(dx) * .012f + (float)k * .7f), -3.1f - (float)k * .4f, stat_[t].dmg, 0), sfx(SFX_BONE);
            if (e->t > 36) e->st = 0, e->t = 0;
        } else {
            e->vx = (float)e->face * (near ? fabsf(dx) < 60 ? -.4f : .5f : .3f);
            if (ledge(e, e->vx * 24)) { e->vx = 0; if (!near) e->face = (int8_t)-e->face; }
            if (near && e->t > 80) e->st = 1, e->t = 0;
        }
        ent_move(e, hw, h, .25f);
        if (e->b && !near) e->face = (int8_t)-e->face;
        break;
    case F_CRAWLER:
        if (e->ground) {
            e->vx = (float)e->face * 1.15f;
            if (near && e->t > 70 && fabsf(dx) < 90) { e->face = (int8_t)to; e->vy = -4.2f; e->vx = (float)to * 1.9f; e->t = 0; }
            else if (ledge(e, (float)e->face * 10)) e->face = (int8_t)-e->face, e->vx = 0;
        }
        ent_move(e, hw, h, .25f);
        if (e->b) e->face = (int8_t)-e->face;
        break;
    case F_GARGOYLE:
        if (!e->st) { e->face = (int8_t)to; if (d < 108) { e->st = 1; e->t = 0; e->y -= 14; sfx(SFX_BREAK); burst(P_STONE, e->x, e->y, 10, 1.6f); } break; }
        if (e->st == 1) { /* circle above, then stoop */
            float tx = G.p.x + sinf((float)e->t * .03f) * 60, ty = G.p.y - 76;
            e->vx += (tx - e->x) * .0016f; e->vy += (ty - e->y) * .002f;
            e->vx *= .97f; e->vy *= .95f;
            e->face = (int8_t)to;
            if (e->t > 110) { e->st = 2; e->t = 0; float a = atan2f(G.p.y - 10 - e->y, dx); e->vx = cosf(a) * 3.3f; e->vy = sinf(a) * 3.3f; sfx(SFX_POUNCE); }
        } else if (e->t > 42 || solid_at(e->x, e->y + 8)) { e->st = 1; e->t = 0; e->vy = -1.5f; e->vx *= .3f; }
        if (!solid_at(e->x + e->vx + (e->vx > 0 ? 9.f : -9.f), e->y)) e->x += e->vx; else e->vx = -e->vx;
        if (!solid_at(e->x, e->y + e->vy + (e->vy > 0 ? 8.f : -12.f))) e->y += e->vy; else e->vy = -e->vy * .5f;
        break;
    case F_KNIGHT:
        if (e->st == 2) {
            e->vx *= .8f;
            if (e->t == 22) { e->vx = (float)e->face * 2.8f; sfx(SFX_SLASH); if (dx * (float)e->face > -6 && fabsf(dx) < 44 && fabsf(G.p.y - e->y) < 30) player_hurt(stat_[t].dmg + 4, e->x); }
            if (e->t > 48) e->st = 0, e->t = 0;
        } else {
            if (near && e->t % 20 == 0) e->face = (int8_t)to;
            e->vx = (float)e->face * (near ? .7f : .35f);
            if (ledge(e, (float)e->face * 12)) { e->vx = 0; if (!near) e->face = (int8_t)-e->face; }
            if (near && fabsf(dx) < 38 && e->t > 34) e->st = 2, e->t = 0;
        }
        ent_move(e, hw, h, .25f);
        if (e->b && !near) e->face = (int8_t)-e->face;
        break;
    case F_CENSER:
        if (near) e->face = (int8_t)to;
        if (e->st == 1) {
            e->vx = 0;
            if (e->t % 14 == 10 && e->t < 48 && fabsf(dx) < 42 && fabsf(G.p.y - 14 - (e->y - 14)) < 34) player_hurt(stat_[t].dmg, e->x);
            if (e->t == 24) { shoot(SH_FIRE, e->x + (float)to * 14, e->y - 18, (float)to * 2.1f, (G.p.y - e->y) * .008f, stat_[t].dmg - 3, 0); sfx(SFX_FIRE); }
            if (e->t > 56) e->st = 0, e->t = 0;
        } else {
            e->vx = (float)e->face * .5f;
            if (ledge(e, (float)e->face * 12)) { e->vx = 0; if (!near) e->face = (int8_t)-e->face; }
            if (near && e->t > 60) e->st = 1, e->t = 0;
        }
        ent_move(e, hw, h, .25f);
        if (e->b && !near) e->face = (int8_t)-e->face;
        break;
    default:;
    }
    /* touch */
    if (!e->live || (t == F_REVENANT && e->st < 2) || (t == F_BOGLING && !e->st) || (t == F_GARGOYLE && !e->st)) return;
    float pw = (float)body_hw(G.p.wolf) - 1, ph = (float)body_h(G.p.wolf) - 2, cy = fly ? 7.f : 0;
    if (e->x + hw - 2 > G.p.x - pw && e->x - hw + 2 < G.p.x + pw && e->y + cy > G.p.y - ph && e->y - h + 3 + cy < G.p.y) player_hurt(stat_[t].dmg, e->x);
}
static void item_step(Ent *e) {
    e->t++;
    if (e->type >= 100) { /* loose coin or heart */
        e->vy += .16f;
        if (e->vy > 3) e->vy = 3;
        if (solid_at(e->x, e->y + e->vy + 4)) { e->vy = -e->vy * .45f; e->vx *= .7f; if (fabsf(e->vy) < .5f) e->vy = 0; } else e->y += e->vy;
        if (!solid_at(e->x + e->vx, e->y)) e->x += e->vx; else e->vx = -e->vx;
        float d = hypotf(G.p.x - e->x, G.p.y - 12 - e->y);
        if (e->t > 26 && d < 46) { e->x += (G.p.x - e->x) / d * 2.8f; e->y += (G.p.y - 12 - e->y) / d * 2.8f; }
        if (e->t > 12 && d < 15) {
            e->live = 0;
            if (e->type == 100) { G.s.coins += (u32)e->arg; G.coin_show = 120; sfx(SFX_COIN); }
            else { int v = 8 + max_hp() / 12; G.hp += v; if (G.hp > max_hp()) G.hp = max_hp(); number(G.p.x, G.p.y - 32, v, 2); sfx(SFX_HEART); }
        }
        if (e->t > 900) e->live = 0;
        return;
    }
    if (e->t % 9 == 0) part(P_SOUL, e->x + frnd() * 9, e->y - 14 + frnd() * 6, 0, -.35f, 26);
    if (fabsf(G.p.x - e->x) < 14 && fabsf(G.p.y - e->y + 4) < 26 && !G.dead_t) { e->live = 0; give_item(e->type, e->flag); }
}
void ents_step(void) {
    G.near_ = -1;
    if (G.s.vials > 9) G.s.vials = 9;
    for (int i = 0; i < G.ne; i++) {
        Ent *e = &G.e[i];
        if (!e->live) continue;
        float dx = fabsf(G.p.x - e->x), dy = fabsf(G.p.y - e->y);
        switch (e->kind) {
        case K_FOE: foe_step(e); break;
        case K_BOSS: boss_step(e); break;
        case K_ITEM: item_step(e); break;
        case K_NPC: e->t++; if (e->type != NPC_SHEEP) e->face = G.p.x < e->x ? -1 : 1; /* fall through */
        case K_SHRINE: case K_SIGN: case K_LEVER:
            if (dx < 20 && dy < 22 && G.p.ground && !G.boss_on) {
                if (e->kind == K_LEVER && flag_get(e->flag)) break;
                G.near_ = i;
            }
            break;
        case K_TALK: if (dx < 26 && dy < 60 && G.p.ground && G.screen == S_PLAY && !G.dead_t) { e->live = 0; if (e->flag >= 0) flag_set(e->flag); talk(e->arg); } break;
        default:;
        }
    }
    shots_step();
    if (G.near_ >= 0 && (G.press & B_UP) && !G.atk_t && !G.dead_t) {
        Ent *e = &G.e[G.near_];
        if (e->kind == K_NPC) talk_npc(e->type);
        else if (e->kind == K_SIGN) talk(100 + e->arg);
        else if (e->kind == K_LEVER) { flag_set(e->flag); sfx(SFX_LEVER); sfx(SFX_GATE); shake(3); grid_load(&G.g, G.room, G.s.flags); G.hint = 3; G.hint_t = 180; save_now(); }
        else {
            flag_set(e->flag);
            G.s.room = (u16)G.room; G.s.sx = (short)e->x; G.s.sy = (short)e->y;
            G.hp = max_hp();
            if (G.moon < 30) G.moon = 30;
            if (!G.s.vials) G.s.vials = 1;
            burst(P_EMBER, e->x, e->y - 26, 22, 1.8f);
            burst(P_SOUL, e->x, e->y - 26, 12, 1.4f);
            sfx(SFX_SAVE);
            G.hint = 4; G.hint_t = 200;
            save_now();
        }
    }
}
static int bob(const Ent *e) { return (int)(sinf((float)e->t * .06f) * 2.4f); }
void ents_draw(void) {
    static const short icon[IT_COUNT] = {SPR_item_billhook, SPR_item_wolf, SPR_item_brand, SPR_item_pounce, SPR_item_leap, SPR_item_claw, SPR_item_howl, SPR_item_heartmax,
        SPR_item_moonshard, SPR_item_confession, SPR_item_relic, SPR_item_relic, SPR_item_relic, SPR_item_relic, SPR_item_coin, SPR_item_vial};
    static const short npc[] = {SPR_merrin_idle, SPR_godric_idle, SPR_tam_idle, SPR_ysolde_idle, SPR_villager_a_idle, SPR_villager_b_idle, SPR_sheep_idle};
    for (int pass = 0; pass < 3; pass++)
        for (int i = 0; i < G.ne; i++) {
            Ent *e = &G.e[i];
            if (!e->live) continue;
            int layer = e->kind == K_PROP || e->kind == K_PROPF ? 0 : e->kind == K_ITEM ? 2 : 1;
            if (layer != pass) continue;
            int f = e->face < 0, fx = e->flash > 2 ? FX_FLASH : 0, T = G.tick;
            float x = e->x, y = e->y;
            switch (e->kind) {
            case K_PROP: case K_PROPF: {
                int h = spr_info[e->arg].hold;
                spr(e->arg, T / (h ? h : 8), x, y, e->kind == K_PROPF, 0, 0);
                if (e->arg == SPR_prop_lantern) { light(x, y - 34, 80); glow(x, y - 34, 26, 255, 150, 60, 90); }
                else if (e->arg == SPR_prop_candles) { light(x, y - 12, 70 + (float)(T / 6 % 3)); glow(x, y - 12, 18, 255, 150, 60, 80); }
                else if (e->arg == SPR_prop_chandelier) { light(x, y + 26, 92); glow(x, y + 24, 24, 255, 150, 60, 70); }
                else if (e->arg == SPR_prop_altar) light(x, y - 24, 60);
                else if (e->arg == SPR_prop_window) light(x, y - 46, 66);
                else if (e->arg == SPR_prop_house_a || e->arg == SPR_prop_house_b) light(x, y - 24, 90);
                break;
            }
            case K_SHRINE: {
                int on = flag_get(e->flag);
                spr(on ? SPR_prop_shrine_lit : SPR_prop_shrine, T / 8, x, y, 0, 0, 0);
                light(x, y - 26, on ? 96 : 40);
                if (on) glow(x, y - 28, 30, 255, 170, 80, 80);
                break;
            }
            case K_SIGN: spr(SPR_prop_sign, 0, x, y, 0, 0, 0); break;
            case K_NPC: spr(npc[e->type], T / 10 + i, x, y, f, 0, 0); light(x, y - 16, 40); break;
            case K_LEVER: tile_draw(rooms[G.room].biome, flag_get(e->flag) ? 14 : 13, 3, (int)x - 8 - camx, (int)y - 16 - camy); light(x, y - 8, 44); break;
            case K_POT: tile_draw(rooms[G.room].biome, 15, 3, (int)x - 8 - camx, (int)y - 16 - camy); break;
            case K_BOSS: boss_draw(e); break;
            case K_ITEM:
                if (e->type == 100) { spr(SPR_item_coin, e->t / 6, x, y, 0, e->t > 780 && e->t % 8 < 4 ? FX_GHOST : 0, rgb(0, 0, 0)); break; }
                if (e->type == 101) { spr(SPR_item_heart, 0, x, y - 3, 0, 0, 0); break; }
                glow(x, y - 14, 24, 150, 180, 220, 70 + bob(e) * 8);
                light(x, y - 14, 60);
                spr(icon[e->type], T / 16, x, y - 14 + (float)bob(e), 0, 0, 0);
                break;
            case K_FOE:
                if (e->stun > 12 && !fx && T / 4 % 2) fx = FX_TINT;
                switch (e->type) {
#define D(s, n) spr(s, n, x, y, f, fx, fx == FX_FLASH ? 0 : rgb(120, 170, 255))
                case F_CROW: if (e->st) D(SPR_crow_fly, T / 4); else D(SPR_crow_sit, 0); break;
                case F_REVENANT: if (e->st == 1) D(SPR_revenant_rise, e->t / 8 > 3 ? 3 : e->t / 8); else if (e->st == 3) D(SPR_revenant_attack, e->t / 8 > 3 ? 3 : e->t / 8); else if (e->st) D(SPR_revenant_walk, e->t / 9); break;
                case F_PEASANT: if (e->st == 3) D(SPR_peasant_attack, e->t < 18 ? e->t / 9 : e->t < 28 ? 2 : 3); else D(SPR_peasant_walk, e->t / 8); light(x, y - 24, 56); break;
                case F_HOUND: if (!e->ground && e->st) D(SPR_hound_leap, 0); else if (e->st) D(SPR_hound_run, e->t / 4); else D(SPR_hound_idle, e->t / 16); break;
                case F_BOWMAN: if (e->st) D(SPR_bowman_aim, e->t > 36); else if (fabsf(e->vx) > .1f) D(SPR_bowman_walk, e->t / 7); else D(SPR_bowman_idle, e->t / 20); if (e->st && e->t < 36 && e->t > 14 && T / 3 % 2) glow(x + (float)e->face * 14, y - 19, 9, 255, 60, 40, 160); break;
                case F_BOGLING: if (!e->st) D(SPR_bogling_swim, e->t / 10); else if (!e->ground) D(SPR_bogling_leap, e->vy > 0); else D(SPR_bogling_walk, e->t / 6); break;
                case F_WISP: glow(x, y - 2, 28, 60, 220, 190, 110); light(x, y, 60); D(SPR_wisp, e->t / 6); break;
                case F_LEECH: D(SPR_leech_crawl, e->t / 10); break;
                case F_MONK: if (e->st) D(SPR_monk_throw, e->t < 12 ? 0 : e->t < 20 ? 1 : 2); else D(SPR_monk_walk, e->t / 9); break;
                case F_CRAWLER: D(SPR_crawler_walk, e->t / 5); break;
                case F_GARGOYLE: if (!e->st) D(SPR_gargoyle_perch, 0); else if (e->st == 2) D(SPR_gargoyle_dive, 0); else D(SPR_gargoyle_fly, e->t / 6); break;
                case F_KNIGHT: if (e->st == 2) D(SPR_knight_attack, e->t < 22 ? e->t / 11 : e->t < 32 ? 2 : 3); else if (fabsf(e->vx) < .1f) D(SPR_knight_guard, 0); else D(SPR_knight_walk, e->t / 8); break;
                case F_CENSER: if (e->st) D(SPR_censer_swing, e->t / 6); else D(SPR_censer_walk, e->t / 9); light(x, y - 16, 64); break;
                default:;
                }
                if (e->hp < e->maxhp && e->hp > 0) { int w = 18 * e->hp / e->maxhp, sx = (int)x - 9 - camx, sy = (int)(y - stat_[e->type].h) - 8 - camy; rect(sx - 1, sy - 1, 20, 3, rgb(8, 8, 14)); rect(sx, sy, w > 0 ? w : 1, 1, rgb(226, 60, 44)); }
                break;
            default:;
            }
        }
    for (int i = 0; i < MAX_SHOT; i++) {
        const Shot *s = &G.sh[i];
        if (!s->live) continue;
        int f = s->vx < 0;
        switch (s->type) {
        case SH_BOLT: spr(SPR_bolt, 0, s->x, s->y, f, 0, 0); break;
        case SH_BONE: spr(SPR_bone, s->t / 4, s->x, s->y, f, 0, 0); break;
        case SH_FIRE: glow(s->x, s->y, 22, 255, 130, 40, 120); light(s->x, s->y, 50); spr(SPR_fireball, s->t / 4, s->x, s->y, f, 0, 0); break;
        case SH_BRAND: glow(s->x, s->y, 26, 255, 140, 50, 130); light(s->x, s->y, 80); spr(SPR_firebrand, s->t / 3, s->x, s->y, f, 0, 0); break;
        case SH_FLAME: light(s->x, s->y, 60); glow(s->x, s->y, 20, 255, 120, 30, 120); for (int k = 0; k < 9; k++) { int q = (s->t * 3 + k * 7) % 21; rect((int)s->x - camx + (k * 5) % 13 - 6, (int)s->y + 8 - q - camy, 2 + (q < 9), 2, q < 7 ? rgb(255, 240, 168) : q < 14 ? rgb(255, 150, 50) : rgb(190, 44, 16)); } break;
        case SH_WAVE: for (int k = 0; k < 14; k++) { int hh = 4 + (k * 7 + s->t * 5) % 15; rect((int)s->x - camx + k * 2 - 14, (int)s->y + 8 - hh - camy, 2, hh, k % 3 ? rgb(150, 178, 210) : rgb(236, 240, 246)); } light(s->x, s->y, 40); break;
        case SH_COLUMN: { int X = (int)s->x - camx; if (s->t < 40) { if (s->t / 3 % 2) rect(X - 1, 0, 2, VH, rgb(120, 40, 34)); } else { int w = s->t < 46 ? (s->t - 40) * 3 : s->life < 6 ? s->life * 3 : 18; blend(X - w / 2 - 3, 0, w + 6, VH, rgb(232, 100, 26), 120); rect(X - w / 2, 0, w, VH, rgb(255, 171, 60)); rect(X - w / 4, 0, w / 2, VH, rgb(255, 246, 200)); light(s->x, G.p.y, 90); } break; }
        case SH_RUBBLE: tile_draw(rooms[G.room].biome, 12 + (i & 3), 2, (int)s->x - 8 - camx, (int)s->y - 8 - camy); break;
        case SH_SKULL: glow(s->x, s->y, 22, 60, 220, 190, 90); spr(SPR_wisp, s->t / 5, s->x, s->y, f, 0, 0); light(s->x, s->y, 44); break;
        default:;
        }
    }
}
