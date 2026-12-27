/* Rafe: attacks, damage, growth. Movement itself lives in phys.c. */
#include "game.h"

int max_hp(void) { return 60 + G.s.level * 5 + G.s.hearts * 20; }
int max_moon(void) { return 60 + G.s.shards * 20; }
static int relic(int it) { return G.s.relics >> it & 1; }
int man_damage(void) { int d = 9 + G.s.level + G.s.billhook * 5; return relic(IT_BONE) ? d * 5 / 4 : d; }
int wolf_damage(void) { int d = 11 + G.s.level * 3 / 2 + G.s.claws * 5; return G.frenzy ? d * 2 : d; }
static int xp_need(int lv) { return (int)(34.f * powf((float)(lv + 1), 1.55f)); }

void player_new(void) {
    memset(&G.p, 0, sizeof G.p);
    G.p.face = 1;
    G.hp = max_hp();
    G.moon = 30;
    G.atk_t = G.inv = G.hurt_t = G.frenzy = G.throw_t = G.howl_t = G.shift_t = G.dead_t = 0;
}
void add_xp(int n) {
    G.s.xp += (u32)n;
    while (G.s.level < 30 && G.s.xp >= (u32)xp_need(G.s.level)) {
        G.s.xp -= (u32)xp_need(G.s.level);
        G.s.level++;
        G.hp += 20;
        if (G.hp > max_hp()) G.hp = max_hp();
        G.lvl_t = 110;
        sfx(SFX_LEVELUP);
        burst(P_SOUL, G.p.x, G.p.y - 12, 24, 2.2f);
    }
}
static void moon_add(int n) {
    int full = G.moon >= max_moon();
    G.moon += n;
    if (G.moon >= max_moon()) {
        G.moon = max_moon();
        if (!full && (G.s.abil & A_HOWL) && !G.frenzy) sfx(SFX_FRENZY), G.hint = 1, G.hint_t = 200;
    }
}
void player_hurt(int dmg, float from) {
    if (G.inv || G.calm || G.god || G.screen != S_PLAY || G.dead_t || G.p.pounce) return;
    if (G.s.opt[OPT_GENTLE]) dmg = (dmg + 1) / 2;
    if (relic(IT_BANE)) dmg = dmg * 4 / 5;
    if (dmg < 1) dmg = 1;
    G.hp -= dmg;
    number(G.p.x, G.p.y - 30, dmg, 1);
    G.inv = 75; G.hurt_t = 14; G.atk_t = G.throw_t = G.howl_t = 0;
    G.p.vx = G.p.x < from ? -2.6f : 2.6f;
    G.p.vy = -2.6f;
    G.p.ground = 0;
    G.hitstop = 5; G.rumble = 150;
    shake(4);
    burst(P_BLOOD, G.p.x, G.p.y - 14, 9, 2);
    sfx(SFX_HURT);
    moon_add(4);
    if (G.hp <= 0) {
        if (G.s.vials) { /* a vial breaks at the last breath */
            G.s.vials--;
            G.hp = max_hp() * 3 / 5;
            G.inv = 150;
            burst(P_SOUL, G.p.x, G.p.y - 14, 30, 2.6f);
            sfx(SFX_HEART);
            G.hint = 2; G.hint_t = 160;
        } else {
            G.hp = 0; G.dead_t = 1; G.s.deaths++; G.frenzy = 0;
            G.slow = 40;
            music(MUS_NONE);
            sfx(SFX_DIE);
        }
    }
}
static void swing(void) {
    int wolf = G.p.wolf;
    G.combo = G.atk_t > 0 || G.combo > 0 ? (G.atk_n + 1) % (wolf ? 2 : 3) : 0;
    G.atk_n = G.combo;
    G.atk_t = 1;
    G.atk_hit++;
    sfx(wolf ? SFX_CLAW : SFX_SLASH);
    if (G.p.ground) G.p.vx = (float)G.p.face * (wolf ? 2.4f : G.atk_n == 2 ? 2.2f : 1.1f);
}
static int swing_len(void) { return G.p.wolf ? (G.frenzy ? 10 : 13) : G.atk_n == 2 ? 25 : 17; }

void player_step(void) {
    Body *b = &G.p;
    static int cool, queued;
    if (G.dead_t) {
        queued = 0;
        G.dead_t++;
        Body t = *b;
        phys_step(&t, &G.g, 0, 0);
        *b = t;
        if (G.dead_t > 100) go(S_DEAD);
        return;
    }
    if (G.inv) G.inv--;
    if (G.calm) G.calm--;
    if (G.shift_t) G.shift_t--;
    if (cool) cool--;
    if (cool == 0) G.combo = 0;
    if (G.frenzy) {
        G.frenzy--;
        G.moon = max_moon() * G.frenzy / 480;
        if (G.tick % 3 == 0) part(P_EMBER, b->x + frnd() * 12, b->y - 6 - frnd() * 8, frnd() * .4f, -.6f, 26);
    } else if (G.moon < 30 && G.tick % 14 == 0) G.moon++;

    unsigned in = G.btn;
    int busy = G.throw_t || G.howl_t;
    if (G.hurt_t) { G.hurt_t--; in = 0; queued = 0; }
    if (busy) in &= ~(unsigned)(B_LEFT | B_RIGHT | B_JUMP | B_SHIFT | B_POUNCE);
    if (G.atk_t && !b->wolf && b->ground) in &= ~(unsigned)(B_LEFT | B_RIGHT);
    if (G.near_ >= 0) in &= ~(unsigned)B_UP;

    float ox = b->x, oy = b->y;
    int was_g = b->ground, was_room = G.room;
    int ev = phys_step(b, &G.g, in, G.s.abil);
    b->held = (u16)G.btn;
    if (G.wolf_snd != b->wolf) G.wolf_snd = b->wolf, snd(4, b->wolf);
    if (ev & EV_TIMBER) break_barrier('W', b->x - 14, b->y - 24, b->x + 26 * (float)(b->face > 0) + 14, b->y + 2);
    if ((ev & EV_TIMBER) && b->face < 0) break_barrier('W', b->x - 30, b->y - 24, b->x, b->y + 2);
    if (ev & (EV_JUMP | EV_WJUMP)) { sfx(b->water ? SFX_SPLASH : SFX_JUMP); burst(P_DUST, ox, oy, 4, 1); }
    if (ev & EV_DJUMP) { sfx(SFX_JUMP); burst(P_SOUL, ox, oy, 9, 1.4f); }
    if (ev & EV_LAND) { sfx(SFX_LAND); burst(P_DUST, b->x, b->y, 5, 1); }
    if (ev & EV_SPLASH) { sfx(SFX_SPLASH); burst(P_MIST, b->x, b->y - 12, 8, 1.5f); }
    if (ev & EV_POUNCE) { sfx(SFX_POUNCE); G.atk_t = 0; G.atk_hit++; burst(P_DUST, b->x, b->y, 6, 1.4f); G.rumble = 40; }
    if (ev & EV_DENY) sfx(SFX_DENY);
    if (ev & EV_SHIFT) {
        sfx(b->wolf ? SFX_SHIFT_WOLF : SFX_SHIFT_MAN);
        G.shift_t = 12; G.atk_t = 0; G.rumble = 70;
        burst(b->wolf ? P_BLOOD : P_MIST, b->x, b->y - 12, 12, 2);
        if (b->wolf) shake(2);
    }
    if (ev & EV_SPIKE) {
        if (!G.inv && !G.god) player_hurt(12, b->x - (float)b->face);
        b->vy = -5.2f; b->jumps = 0; b->y -= 3; b->ground = 0;
    }
    if (b->ground && was_g && !G.inv) G.safe_t++;

    /* attacks */
    if ((G.press & B_ATK) && (b->wolf || (G.s.abil & A_BILL)) && !busy && !b->pounce && !G.hurt_t) {
        if (!G.atk_t) swing();
        else if (G.atk_t > 4) queued = 1;
    }
    if (G.atk_t) {
        int len = swing_len(), wolf = b->wolf, a0 = wolf ? 3 : G.atk_n == 2 ? 5 : 4, a1 = wolf ? 9 : G.atk_n == 2 ? 14 : 10;
        if (G.atk_t >= a0 && G.atk_t <= a1) {
            float f = (float)b->face, reach = wolf ? 37 : G.atk_n == 2 ? 38 : 34;
            float x0 = f > 0 ? b->x - 6 : b->x - reach, x1 = f > 0 ? b->x + reach : b->x + 6;
            int d = wolf ? wolf_damage() : man_damage();
            if (!wolf && G.atk_n == 2) d = d * 8 / 5;
            int n = hit_foes(x0, b->y - 34, x1, b->y + (b->ground ? 0 : 10), d, f, G.atk_hit, wolf);
            if (n) {
                moon_add(n * 4);
                G.hitstop = !wolf && G.atk_n == 2 ? 6 : 3;
                G.rumble = 90;
                if (!b->ground && b->vy > 0) b->vy = -1.4f; /* hang in the air while connecting */
                if (G.frenzy) G.hp += 2;
                if (G.hp > max_hp()) G.hp = max_hp();
            }
        }
        if (++G.atk_t > len) {
            G.atk_t = 0;
            cool = 14;
            if (queued) { G.atk_t = 1; swing(); }
            queued = 0;
        }
    }
    if (b->pounce) {
        int n = hit_foes(b->x - 14, b->y - 20, b->x + 14, b->y, wolf_damage() * 5 / 4, (float)b->face, G.atk_hit, 3);
        if (n) { moon_add(n * 4); G.hitstop = 4; shake(2); }
        if (G.tick % 2) part(P_GHOST, b->x, b->y, (float)b->face, 0, 12);
    }
    /* fire and voice */
    if ((G.press & B_SPEC) && !busy && !G.atk_t && !G.hurt_t && !b->pounce) {
        if (!b->wolf && (G.s.abil & A_BRAND)) {
            if (G.moon >= 10) { G.moon -= 10; G.throw_t = 1; }
            else sfx(SFX_DENY);
        } else if (b->wolf && (G.s.abil & A_HOWL)) {
            if (G.moon >= max_moon() && !G.frenzy) {
                G.frenzy = 480; G.howl_t = 1;
                sfx(SFX_HOWL);
            } else if (G.moon >= 20 && !G.frenzy) { G.moon -= 20; G.howl_t = 1; sfx(SFX_HOWL); }
            else sfx(SFX_DENY);
        } else sfx(SFX_DENY);
    }
    if (G.throw_t && ++G.throw_t == 8) {
        shoot(SH_BRAND, b->x + 8.f * (float)b->face, b->y - 20, 3.3f * (float)b->face + b->vx * .3f, -2.1f, 12 + G.s.level * 2, 1);
        sfx(SFX_FIRE);
    }
    if (G.throw_t > 14) G.throw_t = 0;
    if (G.howl_t) {
        if (++G.howl_t == 14) {
            shake(5); G.rumble = 200;
            G.atk_hit++;
            hit_foes(b->x - 110, b->y - 100, b->x + 110, b->y + 70, wolf_damage() * 2 / 3, (float)b->face, G.atk_hit, 4);
            break_barrier('C', b->x - 96, b->y - 90, b->x + 96, b->y + 60);
        }
        if (!b->ground) b->vy *= .6f;
        if (G.howl_t > 44) G.howl_t = 0;
    }
    /* leaving the room */
    int r = body_cross(b, was_room);
    if (r != was_room) { G.next_room = r; G.fade = 1; }
}

void player_draw(void) {
    const Body *b = &G.p;
    int id, fr = 0, wolf = b->wolf, flip = b->face < 0, fx = 0, moving = fabsf(b->vx) > .4f;
    u32 tint = 0;
    if (wolf) {
        id = SPR_wolf_idle; fr = G.tick / 8;
        if (G.shift_t) id = SPR_wolf_shift, fr = (12 - G.shift_t) / 5;
        else if (G.dead_t || G.hurt_t) id = SPR_wolf_hurt;
        else if (G.howl_t) id = SPR_wolf_howl, fr = G.howl_t / 5;
        else if (b->pounce) id = SPR_wolf_pounce, fr = G.tick / 3;
        else if (G.atk_t) { id = G.atk_n ? SPR_wolf_claw2 : SPR_wolf_claw1; fr = G.atk_t * 3 / (swing_len() + 1); }
        else if (b->wall && !b->ground) id = SPR_wolf_wall, flip = b->wall < 0;
        else if (!b->ground) id = b->vy < .4f ? SPR_wolf_jump : SPR_wolf_fall;
        else if (moving) id = SPR_wolf_run, fr = G.tick / 4;
    } else {
        id = SPR_man_idle; fr = G.tick / 9;
        if (G.dead_t) id = SPR_man_die, fr = G.dead_t / 12 > 2 ? 2 : G.dead_t / 12;
        else if (G.shift_t) id = SPR_wolf_shift, fr = G.shift_t > 6 ? 1 : 0;
        else if (G.hurt_t) id = SPR_man_hurt;
        else if (G.throw_t) id = SPR_man_throw, fr = G.throw_t > 6;
        else if (G.atk_t) {
            id = G.atk_n == 0 ? SPR_man_slash1 : G.atk_n == 1 ? SPR_man_slash2 : SPR_man_slash3;
            fr = G.atk_t / (G.atk_n == 2 ? 5 : 4);
            int n = G.atk_n == 2 ? 4 : 3;
            if (fr > n) fr = n;
        } else if (!b->ground) id = b->vy < .4f ? SPR_man_jump : SPR_man_fall, fr = G.tick / 6;
        else if (moving) id = SPR_man_run, fr = G.tick / 5;
    }
    if (G.inv && !G.boss_t && !G.dead_t && !G.hurt_t && G.tick / 3 % 2) return;
    if (G.hurt_t > 10) fx = FX_FLASH;
    else if (G.frenzy) fx = FX_TINT, tint = rgb(214, 26, 20);
    if (G.frenzy && G.tick % 5 == 0) part(P_GHOST, b->x, b->y, (float)b->face, 0, 10);
    spr(id, fr, b->x, b->y, flip, fx, tint);
}
