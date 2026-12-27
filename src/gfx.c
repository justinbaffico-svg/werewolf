/* Software renderer: indexed sprites and tiles into one 32-bit frame, then a light pass. */
#define ASSET_TABLES
#include "game.h"

static const u8 blob[] __attribute__((aligned(4))) = {
#embed "assets.bin"
};
u32 fb[VW_MAX * VH];
int camx, camy, VW = 320;
static u32 spal[SPR_COUNT][256], ipal[IMG_COUNT][256];

#ifdef __wasm__
u32 rgb(int r, int g, int b) { return 0xff000000u | (u32)b << 16 | (u32)g << 8 | (u32)r; }
#define RED(c) ((c) & 255)
#define BLU(c) ((c) >> 16 & 255)
#else
u32 rgb(int r, int g, int b) { return 0xff000000u | (u32)r << 16 | (u32)g << 8 | (u32)b; }
#define RED(c) ((c) >> 16 & 255)
#define BLU(c) ((c) & 255)
#endif
#define GRN(c) ((c) >> 8 & 255)

void gfx_init(void) {
    for (int i = 0; i < SPR_COUNT; i++)
        for (int k = 0; k < spr_info[i].ncol; k++) {
            const u8 *p = blob + spr_info[i].pal + k * 3;
            spal[i][k + 1] = rgb(p[0], p[1], p[2]);
        }
    for (int i = 0; i < IMG_COUNT; i++)
        for (int k = 0; k < img_info[i].ncol; k++) {
            const u8 *p = blob + img_info[i].pal + k * 3;
            ipal[i][k + 1] = rgb(p[0], p[1], p[2]);
        }
}
static inline u32 mix(u32 a, u32 b, int t) { /* t 0-256 toward b */
    u32 rb = a & 0xff00ff, g = a & 0xff00;
    rb += (((b & 0xff00ff) - rb) * (u32)t) >> 8;
    g += (((b & 0xff00) - g) * (u32)t) >> 8;
    return 0xff000000u | (rb & 0xff00ff) | (g & 0xff00);
}
void spr_s(int id, int frame, int x, int y, int flip, int fx, u32 tint) {
    const SprInfo *s = &spr_info[id];
    if (frame < 0 || !s->n) frame = 0;
    const FrameInfo *f = &frame_info[s->first + frame % s->n];
    int w = f->w, h = f->h;
    if (!w) return;
    int dx = flip ? x - f->x - w + 1 : x + f->x, dy = y + f->y;
    if (dx >= VW || dy >= VH || dx + w <= 0 || dy + h <= 0) return;
    const u8 *src = blob + f->data;
    const u32 *pal = spal[id];
    int x0 = dx < 0 ? -dx : 0, x1 = dx + w > VW ? VW - dx : w, y0 = dy < 0 ? -dy : 0, y1 = dy + h > VH ? VH - dy : h;
    for (int j = y0; j < y1; j++) {
        const u8 *r = src + j * w + (flip ? w - 1 : 0);
        u32 *d = fb + (dy + j) * VW + dx;
        int st = flip ? -1 : 1;
        if (!fx) {
            for (int i = x0; i < x1; i++) { u8 c = r[i * st]; if (c) d[i] = pal[c]; }
        } else
            for (int i = x0; i < x1; i++) {
                u8 c = r[i * st];
                if (!c) continue;
                switch (fx) {
                case FX_FLASH: d[i] = tint ? tint : rgb(255, 255, 246); break;
                case FX_TINT: d[i] = mix(pal[c], tint, 96); break;
                case FX_GHOST: d[i] = mix(d[i], tint, 110); break;
                default: d[i] = mix(pal[c], tint, 170);
                }
            }
    }
}
void spr(int id, int frame, float x, float y, int flip, int fx, u32 tint) {
    spr_s(id, frame, (int)floorf(x) - camx, (int)floorf(y) - camy, flip, fx, tint);
}
void spr_big(int id, int frame, int x, int y, int k) { /* enlarged, for the title moon */
    const FrameInfo *f = &frame_info[spr_info[id].first + frame % spr_info[id].n];
    for (int j = 0; j < f->h * k; j++)
        for (int i = 0; i < f->w * k; i++) {
            u8 c = blob[f->data + (u32)(j / k * f->w + i / k)];
            if (c) pset(x + f->x * k + i, y + f->y * k + j, spal[id][c]);
        }
}
void tile_draw(int biome, int col, int row, int x, int y) {
    if (x <= -TS || y <= -TS || x >= VW || y >= VH) return;
    const u8 *src = blob + img_info[IMG_TILES0 + biome].data + (row * TS * 256 + col * TS);
    const u32 *pal = ipal[IMG_TILES0 + biome];
    int x0 = x < 0 ? -x : 0, x1 = x + TS > VW ? VW - x : TS, y0 = y < 0 ? -y : 0, y1 = y + TS > VH ? VH - y : TS;
    for (int j = y0; j < y1; j++) {
        const u8 *r = src + j * 256;
        u32 *d = fb + (y + j) * VW + x;
        for (int i = x0; i < x1; i++) if (r[i]) d[i] = pal[r[i]];
    }
}
void bg_draw(int id, float scroll, int dy, int opaque) {
    const ImgInfo *m = &img_info[id];
    const u8 *src = blob + m->data;
    const u32 *pal = ipal[id];
    int s = ((int)floorf(scroll) % m->w + m->w) % m->w;
    for (int y = 0; y < VH; y++) {
        int sy = y + dy;
        if (sy < 0) { if (!opaque) continue; sy = 0; }
        if (sy >= m->h) sy = m->h - 1;
        const u8 *r = src + sy * m->w;
        u32 *d = fb + y * VW;
        int sx = s;
        for (int x = 0; x < VW;) {
            int n = m->w - sx;
            if (n > VW - x) n = VW - x;
            const u8 *q = r + sx;
            if (opaque) for (int i = 0; i < n; i++) d[x + i] = pal[q[i]];
            else for (int i = 0; i < n; i++) if (q[i]) d[x + i] = pal[q[i]];
            x += n;
            sx = 0;
        }
    }
}
void image_draw(int id, int x, int y) {
    const ImgInfo *m = &img_info[id];
    const u8 *src = blob + m->data;
    for (int j = 0; j < m->h; j++) {
        if (y + j < 0 || y + j >= VH) continue;
        for (int i = 0; i < m->w; i++) {
            u8 c = src[j * m->w + i];
            if (c && x + i >= 0 && x + i < VW) fb[(y + j) * VW + x + i] = ipal[id][c];
        }
    }
}
void pset(int x, int y, u32 c) { if (x >= 0 && y >= 0 && x < VW && y < VH) fb[y * VW + x] = c; }
void rect(int x, int y, int w, int h, u32 c) { blend(x, y, w, h, c, 256); }
void blend(int x, int y, int w, int h, u32 c, int a) {
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x + w > VW) w = VW - x;
    if (y + h > VH) h = VH - y;
    for (int j = 0; j < h; j++) {
        u32 *d = fb + (y + j) * VW + x;
        if (a >= 256) for (int i = 0; i < w; i++) d[i] = c;
        else for (int i = 0; i < w; i++) d[i] = mix(d[i], c, a);
    }
}
static const u8 bay[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5};
void glow(float x, float y, float r, int cr, int cg, int cb, int a) { /* additive dithered halo, world coordinates */
    int cx = (int)x - camx, cy = (int)y - camy, R = (int)r;
    float k = 1.f / (r * r);
    for (int j = cy - R < 0 ? 0 : cy - R; j < cy + R && j < VH; j++)
        for (int i = cx - R < 0 ? 0 : cx - R; i < cx + R && i < VW; i++) {
            float q = 1.f - (float)((i - cx) * (i - cx) + (j - cy) * (j - cy)) * k;
            if (q <= 0) continue;
            int s = ((int)(q * q * (float)a) + (bay[(i & 3) + (j & 3) * 4] - 8)) & ~15;
            if (s <= 0) continue;
            u32 *d = fb + j * VW + i;
            int rr = RED(*d) + (cr * s >> 8), gg = GRN(*d) + (cg * s >> 8), bb = BLU(*d) + (cb * s >> 8);
            *d = rgb(rr > 255 ? 255 : rr, gg > 255 ? 255 : gg, bb > 255 ? 255 : bb);
        }
}
/* light map: 8 px grid, bilinear */
enum { LW = VW_MAX / 8 + 3, LH = VH / 8 + 2 };
static short lm[LH][LW];
static struct { float x, y, r; } lights[48];
static int nlights;
void light(float x, float y, float r) {
    x -= (float)camx; y -= (float)camy;
    if (nlights < 48 && x > -r && y > -r && x < (float)VW + r && y < (float)VH + r) lights[nlights].x = x, lights[nlights].y = y, lights[nlights++].r = r;
}
void light_apply(float amb) {
    if (amb >= .995f) { nlights = 0; return; }
    int gw = VW / 8 + 2;
    for (int j = 0; j < LH; j++)
        for (int i = 0; i < gw; i++) {
            float v = amb;
            for (int k = 0; k < nlights; k++) {
                float dx = (float)(i * 8) - lights[k].x, dy = (float)(j * 8) - lights[k].y, q = 1.f - (dx * dx + dy * dy) / (lights[k].r * lights[k].r);
                if (q > 0) v += q * (1.15f - amb);
            }
            lm[j][i] = (short)(v > 1 ? 256 : v * 256);
        }
    nlights = 0;
    for (int y = 0; y < VH; y++) {
        int j = y >> 3, fy = y & 7;
        u32 *d = fb + y * VW;
        for (int i = 0; i * 8 < VW; i++) {
            int a = lm[j][i] * (8 - fy) + lm[j + 1][i] * fy, b = lm[j][i + 1] * (8 - fy) + lm[j + 1][i + 1] * fy;
            int st = (b - a) >> 3, n = VW - i * 8 < 8 ? VW - i * 8 : 8;
            for (int k = 0; k < n; k++, a += st) {
                u32 l = (u32)(a >> 3), c = d[i * 8 + k];
                if (l >= 256) continue;
                d[i * 8 + k] = 0xff000000u | (((c & 0xff00ff) * l >> 8) & 0xff00ff) | (((c & 0xff00) * l >> 8) & 0xff00);
            }
        }
    }
}

/* classic 5x7 column font, drawn proportionally */
static const u8 font[95][5] = {
{0,0,0,0,0},{0,0,0x5F,0,0},{0,7,0,7,0},{0x14,0x7F,0x14,0x7F,0x14},{0x24,0x2A,0x7F,0x2A,0x12},{0x23,0x13,8,0x64,0x62},{0x36,0x49,0x56,0x20,0x50},{0,8,7,3,0},
{0,0x1C,0x22,0x41,0},{0,0x41,0x22,0x1C,0},{0x2A,0x1C,0x7F,0x1C,0x2A},{8,8,0x3E,8,8},{0,0x80,0x70,0x30,0},{8,8,8,8,8},{0,0,0x60,0x60,0},{0x20,0x10,8,4,2},
{0x3E,0x51,0x49,0x45,0x3E},{0,0x42,0x7F,0x40,0},{0x72,0x49,0x49,0x49,0x46},{0x21,0x41,0x49,0x4D,0x33},{0x18,0x14,0x12,0x7F,0x10},{0x27,0x45,0x45,0x45,0x39},{0x3C,0x4A,0x49,0x49,0x31},{0x41,0x21,0x11,9,7},
{0x36,0x49,0x49,0x49,0x36},{0x46,0x49,0x49,0x29,0x1E},{0,0,0x14,0,0},{0,0x40,0x34,0,0},{0,8,0x14,0x22,0x41},{0x14,0x14,0x14,0x14,0x14},{0,0x41,0x22,0x14,8},{2,1,0x59,9,6},
{0x3E,0x41,0x5D,0x59,0x4E},{0x7C,0x12,0x11,0x12,0x7C},{0x7F,0x49,0x49,0x49,0x36},{0x3E,0x41,0x41,0x41,0x22},{0x7F,0x41,0x41,0x41,0x3E},{0x7F,0x49,0x49,0x49,0x41},{0x7F,9,9,9,1},{0x3E,0x41,0x41,0x51,0x73},
{0x7F,8,8,8,0x7F},{0,0x41,0x7F,0x41,0},{0x20,0x40,0x41,0x3F,1},{0x7F,8,0x14,0x22,0x41},{0x7F,0x40,0x40,0x40,0x40},{0x7F,2,0x1C,2,0x7F},{0x7F,4,8,0x10,0x7F},{0x3E,0x41,0x41,0x41,0x3E},
{0x7F,9,9,9,6},{0x3E,0x41,0x51,0x21,0x5E},{0x7F,9,0x19,0x29,0x46},{0x26,0x49,0x49,0x49,0x32},{3,1,0x7F,1,3},{0x3F,0x40,0x40,0x40,0x3F},{0x1F,0x20,0x40,0x20,0x1F},{0x3F,0x40,0x38,0x40,0x3F},
{0x63,0x14,8,0x14,0x63},{3,4,0x78,4,3},{0x61,0x59,0x49,0x4D,0x43},{0,0x7F,0x41,0x41,0x41},{2,4,8,0x10,0x20},{0,0x41,0x41,0x41,0x7F},{4,2,1,2,4},{0x40,0x40,0x40,0x40,0x40},
{0,3,7,8,0},{0x20,0x54,0x54,0x78,0x40},{0x7F,0x28,0x44,0x44,0x38},{0x38,0x44,0x44,0x44,0x28},{0x38,0x44,0x44,0x28,0x7F},{0x38,0x54,0x54,0x54,0x18},{0,8,0x7E,9,2},{0x18,0xA4,0xA4,0x9C,0x78},
{0x7F,8,4,4,0x78},{0,0x44,0x7D,0x40,0},{0x20,0x40,0x40,0x3D,0},{0x7F,0x10,0x28,0x44,0},{0,0x41,0x7F,0x40,0},{0x7C,4,0x78,4,0x78},{0x7C,8,4,4,0x78},{0x38,0x44,0x44,0x44,0x38},
{0xFC,0x18,0x24,0x24,0x18},{0x18,0x24,0x24,0x18,0xFC},{0x7C,8,4,4,8},{0x48,0x54,0x54,0x54,0x24},{4,4,0x3F,0x44,0x24},{0x3C,0x40,0x40,0x20,0x7C},{0x1C,0x20,0x40,0x20,0x1C},{0x3C,0x40,0x30,0x40,0x3C},
{0x44,0x28,0x10,0x28,0x44},{0x4C,0x90,0x90,0x90,0x7C},{0x44,0x64,0x54,0x4C,0x44},{0,8,0x36,0x41,0},{0,0,0x77,0,0},{0,0x41,0x36,8,0},{2,1,2,4,2}};
static int glyph(int c, int *a) { /* first used column in *a, returns width */
    if (c < 32 || c > 126) c = '?';
    const u8 *f = font[c - 32];
    if (c == ' ') { *a = 0; return 3; }
    int i = 0, j = 4;
    while (i < 4 && !f[i]) i++;
    while (j > i && !f[j]) j--;
    *a = i;
    return j - i + 1;
}
int text_w(const char *s, int k) {
    int w = 0, a;
    for (; *s; s++) w += (glyph((u8)*s, &a) + 1) * k;
    return w - k;
}
void text(int x, int y, const char *s, u32 c, int k) {
    u32 sh = rgb(6, 6, 13);
    for (; *s; s++) {
        int a, w = glyph((u8)*s, &a);
        const u8 *f = font[(*s < 32 || *s > 126 ? '?' : *s) - 32];
        for (int pass = 0; pass < 2; pass++)
            for (int i = 0; i < w; i++)
                for (int j = 0; j < 8; j++)
                    if (f[a + i] >> j & 1) {
                        if (!pass) rect(x + i * k + 1, y + j * k + 1, k, k, sh);
                        else rect(x + i * k, y + j * k, k, k, k > 1 ? mix(c, rgb(70, 50, 74), j * 22) : c);
                    }
        x += (w + 1) * k;
    }
}
void text_c(int cx, int y, const char *s, u32 c, int k) { text(cx - text_w(s, k) / 2, y, s, c, k); }
int text_wrap(int x, int y, int w, const char *s, u32 c, int limit, int draw) { /* returns line count */
    char line[96];
    int lines = 0, shown = 0;
    while (*s) {
        int n = 0, last = 0;
        while (s[n] && s[n] != '\n' && n < 94) {
            line[n] = s[n];
            line[n + 1] = 0;
            if (text_w(line, 1) > w) break;
            n++;
            if (!s[n] || s[n] == ' ' || s[n] == '\n') last = n;
        }
        if (!last) last = n ? n : 1;
        memcpy(line, s, (size_t)last);
        line[last] = 0;
        if (draw && shown < limit) {
            if (shown + last > limit) line[limit - shown] = 0;
            text(x, y + lines * 11, line, c, 1);
        }
        shown += last;
        lines++;
        s += last;
        while (*s == ' ' || *s == '\n') { int nl = *s == '\n'; s++; if (nl) break; }
    }
    return lines;
}
void panel(int x, int y, int w, int h) { /* ink box with a worn bone border */
    blend(x, y, w, h, rgb(8, 8, 16), 226);
    u32 a = rgb(196, 182, 152), b = rgb(94, 78, 76);
    rect(x + 2, y + 1, w - 4, 1, a);
    rect(x + 2, y + h - 2, w - 4, 1, b);
    rect(x + 1, y + 2, 1, h - 4, a);
    rect(x + w - 2, y + 2, 1, h - 4, b);
    for (int i = 0; i < 4; i++) {
        int px = i & 1 ? x + w - 4 : x + 1, py = i & 2 ? y + h - 4 : y + 1;
        rect(px, py, 3, 3, rgb(127, 19, 26));
        pset(px + 1, py + 1, a);
    }
}
