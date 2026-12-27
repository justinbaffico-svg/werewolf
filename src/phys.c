/* Movement rules for both of Rafe's bodies. Pure functions, so the tests can search the world with them. */
#include "game.h"
#define EPS 0.01f

static int box_solid(const Grid *g, float x0, float y0, float x1, float y1) {
    for (int j = (int)floorf(y0 / TS); j <= (int)floorf(y1 / TS); j++)
        for (int i = (int)floorf(x0 / TS); i <= (int)floorf(x1 / TS); i++)
            if (is_solid(TILE(g, i, j))) return 1;
    return 0;
}
int body_fits(const Grid *g, float x, float y, int wolf) {
    float w = (float)body_hw(wolf), h = (float)body_h(wolf);
    return !box_solid(g, x - w + EPS, y - h + EPS, x + w - EPS, y - EPS);
}
static int near_wall(const Grid *g, const Body *b, int d) {
    float w = (float)body_hw(b->wolf) + 1.5f;
    return is_solid(TILE(g, (int)floorf((b->x + (float)d * w) / TS), (int)floorf((b->y - 4) / TS))) &&
           is_solid(TILE(g, (int)floorf((b->x + (float)d * w) / TS), (int)floorf((b->y - 12) / TS)));
}
static int reshape(Body *b, const Grid *g, int wolf) {
    static const int off[] = {0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5};
    for (int i = 0; i < 11; i++)
        if (body_fits(g, b->x + (float)off[i], b->y, wolf)) {
            b->x += (float)off[i];
            b->wolf = (u8)wolf;
            return 1;
        }
    return 0;
}
int phys_step(Body *b, const Grid *g, unsigned btn, unsigned abil) {
    int ev = 0;
    unsigned pr = btn & ~(unsigned)b->held;
    b->held = (u16)btn;
    int dir = !!(btn & B_RIGHT) - !!(btn & B_LEFT);
    char mid = TILE(g, (int)floorf(b->x / TS), (int)floorf((b->y - 7) / TS));
    int wet = mid == '~';
    if (wet && !b->water) ev |= EV_SPLASH;
    b->water = (u8)wet;

    if ((pr & B_SHIFT) && (abil & A_WOLF)) ev |= reshape(b, g, !b->wolf) ? EV_SHIFT : EV_DENY;
    if ((pr & B_POUNCE) && (abil & A_POUNCE) && !b->pcd && !b->apounce && !b->pounce) {
        if (dir) b->face = (int8_t)dir;
        if (b->wolf || reshape(b, g, 1)) {
            if (b->wall && !b->ground) b->face = (int8_t)-b->wall;
            b->pounce = 14; b->pcd = 28; b->apounce = 1; b->jumping = 0;
            ev |= EV_POUNCE;
        }
    }
    if (b->pcd) b->pcd--;
    if (b->wjlock) {
        b->wjlock--;
        if (dir == -b->wjdir) dir = 0;
    }
    if (pr & B_JUMP) b->jbuf = 8;
    else if (b->jbuf) b->jbuf--;
    if (b->drop) b->drop--;
    if ((pr & B_DOWN) && b->ground) b->drop = 7;

    float top = b->wolf ? 2.6f : 1.75f;
    if (wet) top *= .62f;
    if (b->pounce) {
        b->pounce--;
        b->vx = (float)b->face * 5.3f;
        b->vy = 0;
        if (!b->pounce) b->vx = (float)b->face * top;
    } else {
        float a = b->ground ? .42f : .3f;
        if (dir) {
            b->face = (int8_t)dir;
            b->vx += (float)dir * a;
            if (b->vx * (float)dir < 0) b->vx += (float)dir * a;
            if (b->vx > top) b->vx = b->vx - a * 2 > top ? b->vx - a * 2 : top;
            if (b->vx < -top) b->vx = b->vx + a * 2 < -top ? b->vx + a * 2 : -top;
        } else {
            float f = b->ground ? .4f : .12f;
            b->vx = b->vx > f ? b->vx - f : b->vx < -f ? b->vx + f : 0;
        }
        /* claws hold a wall while falling into it */
        b->wall = 0;
        if (b->wolf && (abil & A_CLAW) && !b->ground && dir && near_wall(g, b, dir)) b->wall = (int8_t)dir;
        if (b->jbuf) {
            if (b->ground || b->coyote) {
                b->vy = b->wolf ? -5.5f : -5.4f;
                b->jbuf = b->coyote = 0; b->jumping = 1; b->ground = 0;
                ev |= EV_JUMP;
            } else if (b->wall || (b->wolf && (abil & A_CLAW) && (near_wall(g, b, 1) || near_wall(g, b, -1)))) {
                int w = b->wall ? b->wall : near_wall(g, b, 1) ? 1 : -1;
                b->vy = -5.1f; b->vx = (float)-w * 2.5f;
                b->wjdir = (int8_t)-w; b->wjlock = 9; b->jbuf = 0; b->jumping = 1; b->jumps = b->apounce = 0;
                b->face = (int8_t)-w;
                ev |= EV_WJUMP;
            } else if (wet) {
                b->vy = -3.5f; b->jbuf = 0; b->jumping = 0;
                ev |= EV_JUMP;
            } else if ((abil & A_LEAP) && !b->jumps && (pr & B_JUMP)) {
                b->vy = -4.7f; b->jumps = 1; b->jbuf = 0; b->jumping = 1;
                ev |= EV_DJUMP;
            }
        }
        if (b->jumping && !(btn & B_JUMP) && b->vy < -2.f) b->vy = -2.f, b->jumping = 0;
        b->vy += wet ? .1f : .26f;
        float fall = wet ? 1.3f : 5.3f;
        if (b->wall && b->vy > 0) { fall = .9f; b->jumps = b->apounce = 0; }
        if (b->vy > fall) b->vy = b->vy - .3f > fall && wet ? b->vy - .3f : fall;
    }

    float w = (float)body_hw(b->wolf), h = (float)body_h(b->wolf);
    /* sideways */
    float nx = b->x + b->vx;
    if (b->vx != 0) {
        int s = b->vx > 0 ? 1 : -1;
        float edge = nx + (float)s * w;
        int col = (int)floorf((edge - (s > 0 ? EPS : -EPS)) / TS), hit = 0;
        for (int j = (int)floorf((b->y - h + EPS) / TS); j <= (int)floorf((b->y - EPS) / TS); j++) {
            char c = TILE(g, col, j);
            if (is_solid(c)) { hit = 1; if (c == 'W' && b->pounce) ev |= EV_TIMBER; }
        }
        if (hit) {
            nx = s > 0 ? (float)(col * TS) - w : (float)((col + 1) * TS) + w;
            b->vx = 0;
            if (b->pounce && !(ev & EV_TIMBER)) b->pounce = 0;
        }
    }
    b->x = nx;
    /* up and down */
    float ny = b->y + b->vy;
    int was = b->ground;
    int c0 = (int)floorf((b->x - w + EPS) / TS), c1 = (int)floorf((b->x + w - EPS) / TS);
    b->ground = 0;
    if (b->vy >= 0) {
        int row = (int)floorf((ny - EPS) / TS);
        for (int i = c0; i <= c1; i++) {
            char c = TILE(g, i, row);
            if (is_solid(c) || (c == '-' && !b->drop && b->y <= (float)(row * TS) + EPS)) { b->ground = 1; break; }
        }
        if (b->pounce && !b->ground && was) { /* skim: stay level */ }
        if (b->ground) {
            ny = (float)(row * TS);
            if (!was && b->vy > 1.f) ev |= EV_LAND;
            b->vy = 0; b->jumps = b->jumping = 0;
            if (!b->pounce) b->apounce = 0;
        }
    } else {
        int row = (int)floorf((ny - h + EPS) / TS), hit = 0;
        for (int i = c0; i <= c1; i++) hit |= is_solid(TILE(g, i, row));
        if (hit) { /* slip round a corner instead of bumping it */
            for (int k = 1; k <= 5 && hit; k++)
                for (int s = -1; s <= 1; s += 2)
                    if (hit && !box_solid(g, b->x + (float)(s * k) - w + EPS, ny - h + EPS, b->x + (float)(s * k) + w - EPS, b->y - EPS)) b->x += (float)(s * k), hit = 0;
            if (hit) { ny = (float)((row + 1) * TS) + h; b->vy = 0; }
        }
    }
    b->y = ny;
    if (b->ground) b->coyote = 7;
    else if (b->coyote) b->coyote--;
    /* spikes: only the points hurt */
    int fx = (int)floorf(b->x / TS);
    if (TILE(g, fx, (int)floorf((b->y - 1) / TS)) == '^' && fmodf(b->y - 1, TS) > 5) ev |= EV_SPIKE;
    return ev;
}

static int room_at(int cx, int cy) {
    for (int i = 0; i < room_count; i++)
        if (cx >= rooms[i].cx && cy >= rooms[i].cy && cx < rooms[i].cx + rooms[i].w && cy < rooms[i].cy + rooms[i].h) return i;
    return -1;
}
int body_cross(Body *b, int r) {
    const Room *a = &rooms[r];
    float W = (float)(a->w * CELL_W * TS), H = (float)(a->h * CELL_H * TS), cy = b->y - 8;
    if (b->x >= 0 && b->x < W && cy >= 0 && cy < H) return r;
    float wx = b->x + (float)(a->cx * CELL_W * TS), wy = cy + (float)(a->cy * CELL_H * TS);
    int n = room_at((int)floorf(wx / (CELL_W * TS)), (int)floorf(wy / (CELL_H * TS)));
    if (n < 0) {
        b->x = b->x < 6 ? 6 : b->x > W - 6 ? W - 6 : b->x;
        if (cy < 0) b->y = 8, b->vy = b->vy < 0 ? 0 : b->vy;
        if (cy >= H) b->y = H - 40;
        return r;
    }
    b->x = wx - (float)(rooms[n].cx * CELL_W * TS);
    b->y = wy + 8 - (float)(rooms[n].cy * CELL_H * TS);
    if (cy < 0 && b->vy > -4.9f) b->vy = -4.9f, b->jumping = 0, b->pounce = 0; /* carry up onto the landing */
    if (b->x < 4) b->x = 4;
    float nw = (float)(rooms[n].w * CELL_W * TS);
    if (b->x > nw - 4) b->x = nw - 4;
    return n;
}
void grid_load(Grid *g, int r, const u8 *fl) {
    const Room *a = &rooms[r];
    g->w = a->w * CELL_W;
    g->h = a->h * CELL_H;
    memcpy(g->t, a->tiles, (size_t)(g->w * g->h));
    for (int i = 0; i < a->nbar; i++) {
        const Barrier *q = &a->bars[i];
        if (!(fl[q->flag >> 3] >> (q->flag & 7) & 1)) continue;
        /* an opened barrier takes on whatever is beside it */
        for (int y = q->y; y < q->y + q->h; y++)
            for (int x = q->x; x < q->x + q->w; x++) {
                char c = ' ';
                for (int j = 0; j < g->w * g->h; j++) if (g->t[j] == '.') { c = '.'; break; }
                g->t[y * g->w + x] = c;
            }
    }
}
