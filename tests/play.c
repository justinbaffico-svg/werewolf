/* Headless proof that the game can be finished.
   A breadth-first search over the real movement code plans each leg; a bot then plays it through the real game loop.
     ww_test play [seed] [shots-dir]   grave to ending, every item, bosses fought
     ww_test rooms <dir>               renders every map cell
     ww_test boss <n> <runs>           a mortal bot fights one boss; prints win rate and damage taken
     ww_test save                      save round trip
*/
#include "../src/game.h"
#include "../src/world.gen.h"
#include <stdio.h>
#include <stdlib.h>
int ppm(const char *path);

typedef struct { Body b; int parent; u16 btn; u8 room; } Node;
enum { MAXN = 9000000, HB = 25, STEP = 4 };
static Node *nodes; static uint64_t *seen_; static int *plan, plan_n, plan_i;
static Grid cache[64]; static u8 cached[64];
static const Grid *grid_of(int r) { if (!cached[r]) grid_load(&cache[r], r, G.s.flags), cached[r] = 1; return &cache[r]; }
static int coarse = 1;
static uint64_t key_of(const Body *b, int room) {
    uint64_t k = (uint64_t)room;
    if (coarse) {
        k = k << 8 | (uint64_t)((int)(b->x + 64) / 8 & 255);
        k = k << 8 | (uint64_t)((int)(b->y + 64) / 8 & 255);
        k = k << 3 | (uint64_t)((int)((b->vy + 6) / 2.4f) & 7);
        k = k << 2 | (uint64_t)(b->vx < -1 ? 0 : b->vx > 1 ? 2 : 1);
        k = k << 6 | (uint64_t)(b->wolf | b->ground << 1 | b->jumps << 2 | (b->pounce > 0) << 3 | b->apounce << 4 | (b->wjlock > 0) << 5);
        return k + 1;
    }
    k = k << 9 | (uint64_t)((int)(b->x + 64) / 5 & 511);
    k = k << 9 | (uint64_t)((int)(b->y + 64) / 5 & 511);
    k = k << 4 | (uint64_t)((int)((b->vy + 6) / 1.5f) & 15);
    k = k << 3 | (uint64_t)((int)((b->vx + 6) / 1.8f) & 7);
    k = k << 8 | (uint64_t)(b->wolf | b->ground << 1 | b->jumps << 2 | (b->pounce > 0) << 3 | b->apounce << 4 | (b->wjlock > 0) << 5 | !!(b->held & B_JUMP) << 6 | (b->pcd > 0) << 7);
    return k + 1;
}
static int visit(uint64_t k) {
    uint64_t h = k * 0x9E3779B97F4A7C15ull >> (64 - HB);
    while (seen_[h]) { if (seen_[h] == k) return 0; h = (h + 1) & ((1u << HB) - 1); }
    seen_[h] = k;
    return 1;
}
typedef struct { int kind, room, flag, x, y; const Barrier *bar; } Goal; /* kind: 1 item 2 lever 3 shrine 4 boss 5 barrier 6 unseen room */
static Goal goal;
static u8 roomseen[64];
static int goal_here(const Node *n, int ev, int allow_final) {
    const Room *r = &rooms[n->room];
    const Body *b = &n->b;
    for (int i = 0; i < r->nspawn; i++) {
        const Spawn *s = &r->spawns[i];
        float dx = fabsf(b->x - s->x), dy = fabsf(b->y - s->y);
        if (s->flag < 0 || flag_get(s->flag) || (s->cond >= 0 && !flag_get(s->cond))) continue;
        if (s->kind == K_ITEM && dx < 10 && dy < 16) { goal = (Goal){1, n->room, s->flag, s->x, s->y, 0}; return 1; }
        if (s->kind == K_LEVER && dx < 14 && dy < 8 && b->ground) { goal = (Goal){2, n->room, s->flag, s->x, s->y, 0}; return 1; }
        if (s->kind == K_SHRINE && dx < 14 && dy < 8 && b->ground) { goal = (Goal){3, n->room, s->flag, s->x, s->y, 0}; return 1; }
        if (s->kind == K_BOSS && b->ground && b->y <= (float)((r->h * CELL_H - 3) * TS) && b->y - (float)body_h(b->wolf) >= 2 * TS && (s->arg != BOSS_ABBOT || allow_final)) { goal = (Goal){4, n->room, s->flag, s->x, s->y, 0}; return 1; }
    }
    for (int i = 0; i < r->nbar; i++) {
        const Barrier *q = &r->bars[i];
        if (flag_get(q->flag)) continue;
        float cx = (float)(q->x * 16 + q->w * 8), dx = fabsf(b->x - cx), top = (float)(q->y * 16), bot = top + (float)(q->h * 16);
        int ok = 0;
        if (q->kind == 'T' && (G.s.abil & A_BRAND) && b->ground) ok = q->h > 1 ? dx > 24 && dx < 80 && b->y <= bot + 2 && b->y > top + 8 : dx > 84 && dx < 124 && fabsf(b->y - top) < 3;
        if (q->kind == 'C' && (G.s.abil & A_HOWL) && b->ground) ok = dx < 80 && b->y > top - 40 && b->y < bot + 72;
        if (q->kind == 'W' && (ev & EV_TIMBER)) ok = fabsf(b->x - cx) < 40 && b->y > top && b->y <= bot + 2;
        if (ok) { goal = (Goal){5, n->room, q->flag, (int)cx, 0, q}; return 1; }
    }
    return 0;
}
static int search(int allow_final) {
    static const u16 acts[] = {B_RIGHT, B_LEFT, B_RIGHT | B_JUMP, B_LEFT | B_JUMP, B_JUMP, 0, B_DOWN, B_SHIFT, B_RIGHT | B_POUNCE, B_LEFT | B_POUNCE};
    memset(seen_, 0, sizeof(uint64_t) << HB);
    memset(cached, 0, sizeof cached);
    int n = 1;
    nodes[0] = (Node){G.p, -1, 0, (u8)G.room};
    visit(key_of(&G.p, G.room));
    if (goal_here(&nodes[0], 0, allow_final)) { plan_n = plan_i = 0; return 1; }
    for (int i = 0; i < n && n < MAXN - 16; i++)
        for (int a = 0; a < 10; a++) {
            Node c = nodes[i];
            int ev = 0, bad = 0;
            for (int s = 0; s < STEP && !bad; s++) {
                int e = phys_step(&c.b, grid_of(c.room), acts[a], G.s.abil);
                if (e & EV_SPIKE) bad = 1;
                ev |= e;
                int r = body_cross(&c.b, c.room);
                if (r != c.room) { c.room = (u8)r; roomseen[r] = 1; }
                if (e & EV_TIMBER) break;
            }
            if (bad || !visit(key_of(&c.b, c.room))) continue;
            c.parent = i; c.btn = acts[a];
            nodes[n++] = c;
            if (goal_here(&c, ev, allow_final)) {
                int k = 0;
                for (int p = n - 1; p > 0; p = nodes[p].parent) k++;
                plan_n = k; plan_i = 0;
                for (int p = n - 1; p > 0; p = nodes[p].parent) plan[--k] = p;
                return n;
            }
        }
    printf("  searched %d states; rooms reached:", n);
    static u8 rr[64]; memset(rr, 0, 64);
    for (int i = 0; i < n; i++) rr[nodes[i].room] = 1;
    for (int i = 0; i < room_count; i++) if (rr[i]) printf(" %s;", rooms[i].name);
    puts("");
    return 0;
}
/* ---- a plain but honest fighter: closes in, swings, hops waves, pounces through trouble ---- */
static unsigned fighter(void) {
    static unsigned prev; static int hold;
    const Ent *e = &G.e[G.boss];
    float dx = e->x - G.p.x, reach = e->type == BOSS_CHOIR ? 62 : e->type == BOSS_SHUCK ? 58 : e->type == BOSS_ABBOT && e->a ? 48 : 28;
    unsigned b = 0;
    int danger = 0;
    for (int i = 0; i < MAX_SHOT; i++) {
        const Shot *s = &G.sh[i];
        if (!s->live || s->mine) continue;
        float sx = s->x - G.p.x, rel = s->vx - G.p.vx;
        if (s->type == SH_COLUMN && fabsf(sx) < 24) danger = sx > 0 ? 2 : 3;
        else if (s->type == SH_RUBBLE && fabsf(sx) < 20 && s->y < G.p.y) danger = sx > 0 ? 2 : 3;
        else if (sx * rel < 0 && fabsf(sx) < 46 && fabsf(s->y - G.p.y + 10) < 30) danger = 1;
    }
    if (hold > 0) { hold--; b |= B_JUMP; }
    if (danger == 1 && G.p.ground && !(prev & B_JUMP)) { b |= B_JUMP; hold = 14; }
    if (danger > 1) b |= danger == 2 ? B_LEFT : B_RIGHT;
    else if (fabsf(dx) > reach) b |= dx > 0 ? B_RIGHT : B_LEFT;
    else if (fabsf(dx) < reach * .45f && e->type != BOSS_CHOIR) b |= dx > 0 ? B_LEFT : B_RIGHT;
    else if ((dx > 0) != (G.p.face > 0) && !G.atk_t) b |= dx > 0 ? B_RIGHT : B_LEFT;
    if (fabsf(dx) <= reach + 8 && !(prev & B_ATK)) b |= B_ATK;
    if ((G.s.abil & A_WOLF) && !G.p.wolf && !(prev & B_SHIFT)) b = B_SHIFT;
    if (G.moon >= max_moon() && (G.s.abil & A_HOWL) && !(prev & B_SPEC)) b |= B_SPEC;
    if (G.s.abil & A_CLAW && G.p.wall) b &= ~(unsigned)B_JUMP;
    prev = b;
    return b;
}
static const char *const itn[] = {"billhook", "WOLF", "BRAND", "POUNCE", "MOONLEAP", "CLAW", "HOWL", "heart", "shard", "confession", "knucklebone", "raven", "bane", "saint", "purse", "vial"};
static void tick(unsigned b) { game_tick(b); static int16_t pcm[368]; if (G.tick % 8 == 0) audio_render(pcm, 368); }
static void snap(const char *dir, const char *n) { char p[300]; if (!dir) return; game_draw(); snprintf(p, sizeof p, "%s/%s.ppm", dir, n); ppm(p); }

static int play(unsigned seed, const char *dir) {
    game_boot(320);
    G.platform = 1;
    for (unsigned i = 0; i < seed % 977; i++) irnd(9);
    G.nofoes = 1; G.god = 1;
    int guard = 0, final = 0, legs = 0, bossfight = 0; long prev_ticks = 0;
    while (guard++ < 4000000) {
        if (G.screen == S_CREDITS) {
            int items = 0, got = 0, bars = 0, open = 0, rs = 0;
            for (int r = 0; r < room_count; r++) {
                for (int i = 0; i < rooms[r].nspawn; i++) if (rooms[r].spawns[i].kind == K_ITEM || rooms[r].spawns[i].kind == K_SHRINE || rooms[r].spawns[i].kind == K_LEVER) { items++; if (flag_get(rooms[r].spawns[i].flag)) got++; else printf("  MISSED %s in %s\n", rooms[r].spawns[i].kind == K_ITEM ? itn[rooms[r].spawns[i].arg] : "shrine/lever", rooms[r].name); }
                for (int i = 0; i < rooms[r].nbar; i++) { bars++; if (flag_get(rooms[r].bars[i].flag)) open++; else printf("  UNOPENED %c in %s\n", rooms[r].bars[i].kind, rooms[r].name); }
                rs += (roomseen[r] || !r); if (!roomseen[r] && r) printf("  UNVISITED %s\n", rooms[r].name);
            }
            printf("FINISHED: story %d, %d legs, %.1f min of play, things %d/%d, barriers %d/%d, rooms %d/%d, confessions %d, hearts %d, shards %d, level %d\n", G.story, legs, (double)G.s.ticks / 3600, got, items, open, bars, rs, room_count, G.s.confess, G.s.hearts, G.s.shards, G.s.level + 1);
            return G.story == 3 && got == items ? 0 : 3;
        }
        if (G.screen != S_PLAY) { if (dir && G.screen == S_STORY && G.t == 300) { char n[32]; snprintf(n, 32, "story%d_%d", G.story, G.story_i); snap(dir, n); } tick(guard % 24 < 2 ? B_JUMP : 0); continue; }
        if (G.fade || G.hitstop || G.slow) { tick(0); continue; }
        if (G.boss >= 0 && (G.boss_on || G.e[G.boss].st >= 90) && G.e[G.boss].live) {
            if (!G.boss_on) { tick(0); if (G.e[G.boss].type == BOSS_GUY && G.boss_t > 200) G.boss = -1; continue; }
            if (bossfight++ % 5000 == 700) { char n[32]; snprintf(n, 32, "boss%d_%d", G.e[G.boss].type, G.e[G.boss].a); snap(dir, n); }
            tick(fighter());
            continue;
        }
        coarse = 1;
        int found = search(final);
        if (!found) { coarse = 0; found = search(final); }
        if (!found) { if (!final) { final = 1; continue; } printf("STUCK in %s at %.0f,%.0f abil %x\n", rooms[G.room].name, G.p.x, G.p.y, G.s.abil); return 2; }
        legs++;
        int ok = 1;
        for (; plan_i < plan_n && ok; plan_i++) {
            const Node *n = &nodes[plan[plan_i]];
            for (int s = 0; s < STEP; s++) {
                while (G.fade > 0 || (G.screen == S_PLAY && (G.hitstop || G.slow))) tick(n->btn);
                if (G.screen != S_PLAY || G.boss_on) { ok = 0; break; }
                tick(n->btn);
                if (goal.flag >= 0 && flag_get(goal.flag)) break;
            }
            while (G.fade > 0) tick(n->btn);
            if (ok && G.screen == S_PLAY && (G.room != n->room || fabsf(G.p.x - n->b.x) > .5f || fabsf(G.p.y - n->b.y) > .5f)) ok = 0;
        }
        if (G.screen == S_PLAY && ok) { /* do the deed */
            if (goal.kind == 2 || goal.kind == 3) { for (int i = 0; i < 40 && !flag_get(goal.flag); i++) tick(i % 6 == 3 ? B_UP : 0); }
            if (goal.kind == 1 || goal.kind == 4) for (int i = 0; i < 90 && G.screen == S_PLAY && !G.boss_on && !flag_get(goal.flag); i++) tick((float)goal.x > G.p.x + 4 ? B_RIGHT : (float)goal.x < G.p.x - 4 ? B_LEFT : 0);
            if (goal.kind == 5 && goal.bar->kind != 'W')
                for (int t = 0; t < 400 && !flag_get(goal.flag) && G.screen == S_PLAY; t++) {
                    int want = goal.bar->kind == 'C';
                    G.moon = max_moon() - 1;
                    unsigned b = G.p.wolf != want ? (t % 12 == 0 ? B_SHIFT : 0) : (goal.x > G.p.x) != (G.p.face > 0) && !want ? (goal.x > G.p.x ? B_RIGHT : B_LEFT) : t % 70 == 30 ? B_SPEC : 0;
                    tick(b);
                }
        }
        if (goal.flag >= 0 && flag_get(goal.flag)) {
            const char *k = "?";
            for (int i = 0; i < rooms[goal.room].nspawn; i++) if (rooms[goal.room].spawns[i].flag == goal.flag) k = goal.kind == 1 ? itn[rooms[goal.room].spawns[i].arg] : goal.kind == 2 ? "lever" : goal.kind == 3 ? "shrine" : "boss";
            if (goal.kind == 5) k = goal.bar->kind == 'T' ? "thorns" : goal.bar->kind == 'W' ? "timber" : "stone";
            printf("%5.1f min (+%4.1f)  %-12s %s\n", (double)G.s.ticks / 3600, (double)(G.s.ticks - prev_ticks) / 3600, k, rooms[goal.room].name);
            prev_ticks = G.s.ticks; fflush(stdout);
        }
    }
    printf("ran out of time in %s\n", rooms[G.room].name);
    return 4;
}
static void render_rooms(const char *dir) {
    game_boot(320);
    G.s.abil = 127; G.s.vials = 1; G.platform = 1;
    for (int r = 0; r < room_count; r++) {
        G.s.room = (u16)r; G.s.sx = 40; G.s.sy = 12 * 16;
        for (int i = 0; i < rooms[r].nspawn; i++) if (rooms[r].spawns[i].kind != K_PROP) { G.s.sx = rooms[r].spawns[i].x; G.s.sy = rooms[r].spawns[i].y; break; }
        G.nofoes = 0; G.god = 1;
        game_continue();
        for (int t = 0; t < 30; t++) { G.press = 0; ents_step(); fx_step(); G.tick++; }
        G.screen = S_PLAY; G.area_t = 0; G.fade = 0; G.near_ = -1; G.boss_on = 0; G.shake = 0;
        for (int j = 0; j < rooms[r].h; j++) for (int i = 0; i < rooms[r].w; i++) {
            char p[300];
            G.camx = (float)i * 320; G.camy = (float)j * 240;
            game_draw();
            snprintf(p, sizeof p, "%s/r%02d_%d_%d.ppm", dir, r, i, j);
            ppm(p);
        }
    }
}
static int boss_trial(int who, int runs) {
    static const int rm[] = {RM_w8, RM_f9, RM_c9, RM_a10}, lv[] = {5, 8, 12, 15}, ab[] = {7, 31, 63, 127}, hearts[] = {1, 2, 3, 4}, up[] = {1, 1, 2, 3};
    int wins = 0; double hits = 0, secs = 0, left = 0;
    for (int k = 0; k < runs; k++) {
        game_boot(320);
        for (int i = 0; i < k * 7; i++) irnd(5);
        G.s.level = (u16)lv[who]; G.s.abil = (u16)ab[who]; G.s.hearts = (u16)hearts[who]; G.s.claws = G.s.billhook = (u16)up[who]; G.s.vials = 1;
        G.s.room = (u16)rm[who]; G.s.sx = 70; G.s.sy = 12 * 16;
        game_continue();
        int t = 0, start = 0;
        for (; t < 60 * 400; t++) {
            if (G.screen != S_PLAY) { if (G.screen == S_DEAD || G.screen == S_STORY) break; tick(t % 20 < 2 ? B_JUMP : 0); continue; }
            if (G.boss_on && !start) start = t;
            if (!G.boss_on && start && G.e[G.boss].st >= 90) { wins++; left += (double)G.hp / max_hp(); break; }
            int h = G.hp;
            tick(G.boss_on ? fighter() : B_RIGHT);
            if (G.hp < h) hits++;
        }
        if (t >= 60 * 400) printf("  timeout: screen %d boss st %d a %d hp %d t %d at %.0f,%.0f  rafe %.0f,%.0f hp %d\n", G.screen, G.e[G.boss].st, G.e[G.boss].a, G.e[G.boss].hp, G.e[G.boss].t, G.e[G.boss].x, G.e[G.boss].y, G.p.x, G.p.y, G.hp);
        secs += (t - start) / 60.0;
    }
    printf("%-32s bot wins %d/%d, %.1f hits taken, %.0f s, health left when winning %.0f%%\n", boss_names[who], wins, runs, hits / runs, secs / runs, wins ? left * 100 / wins : 0);
    return wins;
}
static void duels(void) { /* one foe at a time against a bot that walks up and swings */
    static const char *const nm[] = {"crow", "revenant", "peasant", "hound", "bowman", "bogling", "wisp", "leech", "monk", "crawler", "gargoyle", "knight", "censer"};
    static const int lv[] = {0, 0, 2, 2, 3, 5, 5, 5, 8, 8, 11, 12, 12};
    for (int wolf = 0; wolf < 2; wolf++) for (int f = 0; f < F_COUNT; f++) {
        double sec = 0, hurt = 0; int runs = 10, dead = 0;
        for (int k = 0; k < runs; k++) {
            game_boot(320);
            for (int i = 0; i < k * 11; i++) irnd(3);
            G.nofoes = 2; G.s.abil = 7; G.s.level = (u16)lv[f]; G.s.billhook = G.s.claws = (u16)(lv[f] / 5);
            G.s.room = RM_w8; G.s.sx = 200; G.s.sy = 192; game_continue();
            G.p.wolf = (u8)wolf;
            Ent *e = ent_new(K_FOE, f, 400, f == F_CROW || f == F_WISP ? 130 : f == F_BOGLING ? 188 : 192);
            if (f == F_BOGLING) e->st = 2;
            int t = 0, hp = G.hp; unsigned prev = 0;
            for (; t < 60 * 40 && e->live && e->kind == K_FOE && !G.dead_t; t++) {
                float dx = e->x - G.p.x; unsigned b = fabsf(dx) > (wolf ? 30 : 24) ? (dx > 0 ? B_RIGHT : B_LEFT) : (dx > 0) != (G.p.face > 0) ? (dx > 0 ? B_RIGHT : B_LEFT) : 0;
                if (fabsf(dx) < 38 && !(prev & B_ATK)) b |= B_ATK;
                if (e->y < G.p.y - 40 && fabsf(dx) < 40 && G.p.ground && !(prev & B_JUMP)) b |= B_JUMP; else if (prev & B_JUMP && G.p.vy < 0) b |= B_JUMP;
                prev = b; tick(b);
            }
            dead += !!G.dead_t; sec += t / 60.; hurt += (double)(hp - G.hp) / max_hp();
        }
        printf("%s vs %-9s level %2d: %4.1f s, loses %3.0f%% health, dies %d/%d\n", wolf ? "wolf" : "man ", nm[f], lv[f] + 1, sec / runs, hurt * 100 / runs, dead, runs);
    }
}
static void screens(const char *d) {
    char n[40];
    game_boot(426); G.platform = 1;
    for (int i = 0; i < 40; i++) tick(0);
    snap(d, "a_title");
    for (int s = 0; s < 4; s++) for (int i = 0; i < (s == 1 ? 0 : s == 3 ? 3 : s ? 2 : 4); i++) { G.story = s; G.story_i = i; go(S_STORY); G.t = 600; snprintf(n, 40, "b_story%d_%d", s, i); snap(d, n); }
    game_new(); game_continue();
    G.s.abil = 127; G.s.relics = 0xffff; G.s.coins = 146; G.s.vials = 2; G.s.confess = 3; G.s.hearts = 4; G.s.shards = 2; G.s.level = 9;
    memset(G.s.seen, 0xff, sizeof G.s.seen);
    G.s.room = RM_v2; G.s.sx = 280; G.s.sy = 192; game_continue();
    for (int i = 0; i < 90; i++) tick(i % 30 == 5 ? B_JUMP : 0);
    talk(53); G.talk_i = 2; G.talk_c = 400; snap(d, "c_talk");
    for (int i = 0; i < 7; i++) { G.got = i; go(S_GOT); G.t = 70; snprintf(n, 40, "d_got%d", i); snap(d, n); }
    go(S_PAUSE); snap(d, "e_pause"); go(S_MAP); G.t = 5; snap(d, "f_map"); go(S_SHOP); snap(d, "g_shop"); go(S_DEAD); G.t = 60; snap(d, "h_dead"); G.story = 3; go(S_CREDITS); G.t = 300; snap(d, "i_credits");
}
static void action(const char *d) { /* candid frames of real play, for the project page */
    static const int rm[] = {RM_w8, RM_f9, RM_c9, RM_a10};
    char n[40];
    for (int who = 0; who < 4; who++) {
        game_boot(426); G.platform = 1; G.god = 1;
        G.s.level = (u16)(5 + who * 3); G.s.abil = (u16)(who ? 127 : 7); G.s.hearts = (u16)(1 + who); G.s.vials = 2;
        G.s.room = (u16)rm[who]; G.s.sx = 70; G.s.sy = 192; game_continue();
        for (int t = 0, k = 0; t < 9000 && k < 14; t++) {
            if (G.screen != S_PLAY) { tick(t % 20 < 2 ? B_JUMP : 0); continue; }
            tick(G.boss_on ? fighter() : B_RIGHT);
            if (who == 3 && !G.e[G.boss].a) { if (G.boss_on && G.e[G.boss].st < 80 && G.e[G.boss].hp > 60) G.e[G.boss].hp = 60; continue; }
            if (G.boss_on && !G.hitstop && G.e[G.boss].flash < 3 && (G.atk_t == 6 || (G.tick % 97 == 0))) { snprintf(n, 40, "boss%d_%02d", who, k++); snap(d, n); for (int w = 0; w < 30; w++) if (G.screen == S_PLAY && G.boss_on) tick(fighter()); }
        }
    }
    static const struct { int room, x, wolf; const char *n; } sc[] = {{RM_v2, 300, 0, "village"}, {RM_w1, 150, 1, "wood"}, {RM_a1, 250, 1, "abbey"}, {RM_a3, 420, 1, "nave"}, {RM_f3, 420, 0, "fen"}, {RM_b4, 330, 1, "hill"}, {RM_f6, 380, 0, "mill"}};
    for (int i = 0; i < 7; i++) {
        game_boot(426); G.platform = 1; G.god = 1; G.s.level = 6; G.s.abil = 127; G.s.vials = 1; G.s.hearts = 2;
        G.s.room = (u16)sc[i].room; G.s.sx = (short)sc[i].x; G.s.sy = 160; game_continue(); G.p.wolf = (u8)sc[i].wolf; G.area_t = 0;
        for (int t = 0; t < 150; t++) { if (G.screen != S_PLAY) { tick(t % 10 < 2 ? B_JUMP : 0); continue; } tick(i == 0 || i == 5 || i == 6 ? 0 : t > 20 && t < 60 ? B_RIGHT : t % 14 == 0 ? B_ATK : 0); if (t % 25 == 24) { snprintf(n, 40, "s_%s_%d", sc[i].n, t / 25); snap(d, n); } }
    }
}
static int bad;
static void check(int ok, const char *what) { printf("%s  %s\n", ok ? "ok  " : "FAIL", what); bad += !ok; }
static void put(int room, float x, float y, int abil) { game_boot(320); G.nofoes = 1; G.s.abil = (u16)abil; G.s.vials = 1; G.s.room = (u16)room; G.s.sx = (short)x; G.s.sy = (short)y; game_continue(); for (int i = 0; i < 80 && (G.screen == S_PLAY || i < 5); i++) tick(0); }
static int regress(void) {
    int n = 0, pass = 0;
    for (int r = 0; r < room_count; r++) for (int cx = 0; cx < rooms[r].w; cx++) { /* one press of DOWN leaves by every floor exit */
        int W = rooms[r].w * 20, H = rooms[r].h * 15;
        if (rooms[r].tiles[(H - 1) * W + cx * 20 + 9] != '-') continue;
        put(r, (float)(cx * 320 + 160), (float)((H - 1) * 16), 127); G.boss = -1; n++;
        for (int i = 0; i < 60 && G.room == r; i++) tick(i == 2 ? B_DOWN : 0);
        pass += G.room != r;
    }
    check(n && n == pass, "every floor exit opens with one press of DOWN");
    put(RM_a10, 300, 192, 127);
    for (int i = 0; i < 900 && !G.boss_on; i++) tick(i % 20 < 2 ? B_JUMP : 0);
    check(G.boss_on, "the Abbot fight starts on the arena floor");
    Ent *e = &G.e[G.boss]; e->a = 1; e->st = 0; e->hp = 1; G.dead_t = 1; G.hp = 0;
    ent_hurt(e, 50, 1, 1);
    check(!G.dead_t && G.hp > 0 && !flag_get(e->flag), "a draw with the Abbot is a win, and he can be fought again");
    game_continue(); check(G.boss >= 0 && G.e[G.boss].type == BOSS_ABBOT, "quitting before the ending brings the fight back");
    put(RM_a10, 160, 224, 127); for (int i = 0; i < 200; i++) tick(0);
    check(!G.boss_on, "no fight starts while standing in the hatch");
    put(RM_v2, 700, 192, 127); G.s.coins = 500; go(S_SHOP);
    check(ui_tap(VW / 2, 76 + 14 * 3 + 4) && G.menu == 3, "tapping Leave in the forge selects Leave"); tick(B_JUMP); tick(0);
    check(G.s.coins == 500 && G.screen == S_PLAY, "and buys nothing"); check(G.p.ground, "closing a menu with JUMP does not jump");
    put(RM_v2, 760, 192, 127); e = ent_new(K_FOE, F_KNIGHT, 778, 192); e->hp = e->maxhp = 5000; e->stun = 200; G.p.wolf = 1;
    shoot(SH_BRAND, 600, 40, .1f, -2, 1, 1);
    for (int i = 0; i < 13; i++) tick(i == 0 ? B_ATK : 0);
    printf("      swing took %d, one hit is about %d\n", 5000 - e->hp, wolf_damage());
    check(5000 - e->hp > 0 && 5000 - e->hp < wolf_damage() * 2, "one swing lands once, even with fire in the air");
    return bad;
}
int test_main(int c, char **v) {
    if (c > 1 && !strcmp(v[1], "regress")) return regress();
    if (c > 2 && !strcmp(v[1], "action")) { action(v[2]); return 0; }
    if (c > 2 && !strcmp(v[1], "screens")) { screens(v[2]); return 0; }
    nodes = malloc(sizeof(Node) * MAXN); seen_ = malloc(sizeof(uint64_t) << HB); plan = malloc(sizeof(int) * 200000);
    if (c > 2 && !strcmp(v[1], "rooms")) { render_rooms(v[2]); return 0; }
    if (c > 1 && !strcmp(v[1], "duels")) { duels(); return 0; }
    if (c > 3 && !strcmp(v[1], "boss")) return !boss_trial(atoi(v[2]), atoi(v[3]));
    return play(c > 2 ? (unsigned)atoi(v[2]) : 1, c > 3 ? v[3] : NULL);
}
