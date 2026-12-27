/* WEREWOLF synth: tracker-style music, wolf layer and layered effects. See audio.h.
   Float mixing at 22050 Hz mono in 32-sample blocks; envelopes, vibrato and filter coefficients
   update once per block and ramp across it. No allocation, no I/O, one static state.

   Music notation
     written line : "D5:6 A4:2 .:4"   note or rest '.', length in sixteenth ticks, restarts each section
     figure line  : "0:2 2:2 4:4"     chord tone of the bar's chord (0 root,1 third,2 fifth,3 octave..), restarts each bar
     chords       : one per bar, "Dm Bb F As"  (m minor, o diminished, s sus4)
     drums        : one bar, one char per tick: K low frame drum, T high frame drum, s tabor,
                    h shaker, B toll bell (chord root), C crash
*/
#include "audio.h"
#include <math.h>
#include <string.h>

#define SR 22050
#define BLK 32
#define TBL 1024
#define NCH 8
#define NDRUM 6
#define NSLOT 3
#define NSFX 6
#define NLAY 10
#define KSN 512
#define PI_F 3.14159265f

/* ------------------------------------------------------------------ tables */
enum { W_SINE, W_TRI, W_SAW, W_PULSE, W_ORGAN, W_CHOIR, W_BOW, W_HORN, W_BOX, W_KS, W_NOISE };
#define MIPS 4
static float t_sine[TBL], t_tri[TBL], t_saw[MIPS][TBL], t_organ[MIPS][TBL], t_choir[MIPS][TBL],
             t_bow[MIPS][TBL], t_horn[MIPS][TBL], t_box[TBL];
static float t_freq[128];

static void add_harm(float *t, int h, float a) {
    for (int i = 0; i < TBL; i++) t[i] += a * t_sine[(i * h) & (TBL - 1)];
}
static void normalise(float *t) {
    float m = 1e-9f;
    for (int i = 0; i < TBL; i++) if (fabsf(t[i]) > m) m = fabsf(t[i]);
    for (int i = 0; i < TBL; i++) t[i] /= m;
}
static float bump(float f, float c, float w) { float x = (f - c) / w; return 1.0f / (1.0f + x * x); }

static void build_tables(void) {
    for (int i = 0; i < TBL; i++) t_sine[i] = sinf(2 * PI_F * (float)i / TBL);
    for (int i = 0; i < 128; i++) t_freq[i] = 440.0f * powf(2.0f, (float)(i - 69) / 12.0f);
    memset(t_tri, 0, sizeof t_tri); memset(t_saw, 0, sizeof t_saw); memset(t_organ, 0, sizeof t_organ);
    memset(t_choir, 0, sizeof t_choir); memset(t_bow, 0, sizeof t_bow); memset(t_horn, 0, sizeof t_horn);
    memset(t_box, 0, sizeof t_box);
    for (int h = 1, s = 1; h <= 9; h += 2, s = -s) add_harm(t_tri, h, (float)s / (float)(h * h));
    normalise(t_tri);
    add_harm(t_box, 1, 1.0f); add_harm(t_box, 3, 0.22f); add_harm(t_box, 6, 0.09f); normalise(t_box);
    static const int top[MIPS] = { 40, 20, 10, 5 };               /* harmonics per register */
    static const float base[MIPS] = { 130.f, 260.f, 520.f, 1040.f };
    static const int org_h[6] = { 1, 2, 3, 4, 6, 8 };
    static const float org_a[6] = { 1.f, .6f, .35f, .3f, .14f, .1f };
    for (int m = 0; m < MIPS; m++) {
        for (int h = 1; h <= top[m]; h++) {
            float f = base[m] * (float)h;
            add_harm(t_saw[m], h, 1.0f / (float)h);
            add_harm(t_choir[m], h, (bump(f, 620, 130) + .55f * bump(f, 1050, 140) + .12f * bump(f, 2600, 250)
                                     + .25f * (h == 1)) / powf((float)h, 0.35f));
            add_harm(t_bow[m], h, (0.35f + bump(f, 420, 200) + .8f * bump(f, 1500, 500)) / (float)h);
            add_harm(t_horn[m], h, (bump(f, 450, 350) + .15f) / (float)h);
        }
        for (int i = 0; i < 6; i++) if (org_h[i] <= top[m]) add_harm(t_organ[m], org_h[i], org_a[i]);
        normalise(t_saw[m]); normalise(t_choir[m]); normalise(t_bow[m]); normalise(t_horn[m]); normalise(t_organ[m]);
    }
}

static inline float rd(const float *t, uint32_t ph) {
    uint32_t i = ph >> 22; float fr = (float)(ph & 0x3fffff) * (1.0f / 4194304.0f);
    return t[i] + (t[(i + 1) & (TBL - 1)] - t[i]) * fr;
}
static int mip_for(float f) { return f < 200 ? 0 : f < 400 ? 1 : f < 800 ? 2 : 3; }
static uint32_t phinc(float f) { return (uint32_t)(f * (4294967296.0f / SR)); }

static uint32_t rng = 0x2545f491u;
static inline float noise(void) {
    rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5;
    return (float)(int32_t)rng * (1.0f / 2147483648.0f);
}

/* ------------------------------------------------------------------ instruments */
typedef struct {
    uint8_t wave, base;            /* base: lowest root midi note for figure lines */
    float a, d, s, r;              /* seconds, seconds, level, seconds */
    float vol, detune, vib, duty, send;
} Inst;

enum { I_NONE, I_BOX, I_CHOIR, I_CHOIRPAD, I_TRIBASS, I_STRLEAD, I_STRPAD, I_BASS, I_LUTE, I_LUTEBASS,
       I_GURDY, I_GURDYDRONE, I_HORN, I_PULSE, I_PULSEARP, I_FENLEAD, I_PLUCKFEN, I_ORGAN, I_ORGANPAD,
       I_ORGANRUN, I_ORGANPED, I_SAWBASS, I_SOFTTRI, I_HARP, I_COUNT };

static const Inst INST[I_COUNT] = {
    [I_BOX]        = { W_BOX,   72, .004f, .9f, .0f,  .5f,  .42f, 0,   0,    0,   .55f },
    [I_CHOIR]      = { W_CHOIR, 60, .14f,  .5f, .8f,  .45f, .34f, 7,   .004f, 0,  .60f },
    [I_CHOIRPAD]   = { W_CHOIR, 53, .35f,  .8f, .8f,  .7f,  .13f, 9,   .003f, 0,  .60f },
    [I_TRIBASS]    = { W_TRI,   38, .012f, .5f, .6f,  .12f, .50f, 0,   0,    0,   .08f },
    [I_STRLEAD]    = { W_BOW,   62, .03f,  .3f, .8f,  .14f, .36f, 6,   .007f, 0,  .35f },
    [I_STRPAD]     = { W_BOW,   50, .22f,  .6f, .7f,  .35f, .12f, 8,   .004f, 0,  .40f },
    [I_BASS]       = { W_SAW,   36, .008f, .25f,.45f, .08f, .26f, 0,   0,    0,   .06f },
    [I_LUTE]       = { W_KS,    55, .001f, 2.f, 1.f,  .25f, .60f, 0,   0,    0,   .30f },
    [I_LUTEBASS]   = { W_KS,    40, .001f, 2.f, 1.f,  .25f, .75f, 0,   0,    0,   .15f },
    [I_GURDY]      = { W_BOW,   60, .06f,  .4f, .85f, .2f,  .27f, 11,  .006f, 0,  .40f },
    [I_GURDYDRONE] = { W_SAW,   45, .3f,   1.f, .9f,  .4f,  .07f, 6,   .002f, 0,  .25f },
    [I_HORN]       = { W_HORN,  57, .03f,  .25f,.7f,  .12f, .46f, 4,   .003f, 0,  .45f },
    [I_PULSE]      = { W_PULSE, 62, .006f, .2f, .65f, .08f, .22f, 0,   .005f, .25f, .25f },
    [I_PULSEARP]   = { W_PULSE, 62, .004f, .12f,.3f,  .06f, .13f, 0,   0,    .125f, .25f },
    [I_FENLEAD]    = { W_TRI,   60, .09f,  .5f, .75f, .35f, .34f, 19,  .009f, 0,  .55f },
    [I_PLUCKFEN]   = { W_KS,    52, .001f, 2.f, 1.f,  .2f,  .55f, 16,  0,    0,   .50f },
    [I_ORGAN]      = { W_ORGAN, 60, .025f, .2f, .9f,  .12f, .28f, 4,   .002f, 0,  .45f },
    [I_ORGANPAD]   = { W_ORGAN, 48, .06f,  .4f, .85f, .25f, .10f, 5,   0,    0,   .45f },
    [I_ORGANRUN]   = { W_ORGAN, 60, .006f, .15f,.55f, .06f, .14f, 0,   0,    0,   .35f },
    [I_ORGANPED]   = { W_ORGAN, 36, .02f,  .3f, .85f, .12f, .26f, 0,   0,    0,   .15f },
    [I_SAWBASS]    = { W_SAW,   38, .004f, .12f,.5f,  .05f, .26f, 8,   0,    0,   .05f },
    [I_SOFTTRI]    = { W_TRI,   57, .05f,  .4f, .7f,  .3f,  .22f, 5,   .004f, 0,  .45f },
    [I_HARP]       = { W_KS,    60, .001f, 2.f, 1.f,  .4f,  .42f, 0,   0,    0,   .50f },
};

/* ------------------------------------------------------------------ songs */
typedef struct { uint8_t bars; const char *chords; const char *ch[NCH]; const char *drum, *drum2; } Sect;
typedef struct { float bpm; uint8_t tpb, loop; const char *order; uint8_t inst[NCH]; float gain; Sect s[3]; } Song;

/* shared figures */
#define F_HOLD "0:16"
#define F_PAD1 "1:16"
#define F_PAD2 "2:16"

/* main theme (D): title states it, final drives it, ending resolves it in major */
#define THEME_A "D5:6 A4:2 D5:4 E5:4 | F5:8 D5:4 A#4:4 | C5:6 A4:2 F4:4 A4:4 | G4:12 E4:4 |" \
                "D5:6 A4:2 D5:4 F5:4 | G5:8 A#5:4 G5:4 | E5:6 D5:2 C#5:4 E5:4 | D5:12 .:4"
#define THEME_B "A#4:4 D5:4 G5:6 F5:2 | F5:4 E5:4 D5:8 | D5:4 F5:4 A#5:8 | A5:6 G5:2 F5:4 C5:4 |" \
                "D5:4 G5:4 A#5:4 G5:4 | A5:12 F5:4 | B4:4 D5:4 G5:8 | A5:4 G5:4 E5:4 C#5:4"
#define THEME_CA "Dm Bb F C Dm Gm A Dm"
#define THEME_CB "Gm Dm Bb F Gm Dm G A"

static const Song SONGS[MUS_COUNT] = {
[MUS_TITLE] = { 66, 16, 1, "AB",
    { I_BOX, I_CHOIR, I_TRIBASS, I_HARP, I_CHOIRPAD, I_CHOIRPAD, I_CHOIRPAD, I_NONE }, 1.0f, {
    { 8, THEME_CA, { THEME_A,
        ".:64 | F4:16 | G4:16 | E4:16 | F4:16",
        F_HOLD, "0:2 2:2 3:2 4:2 5:2 4:2 3:2 2:2", F_HOLD, F_PAD1, F_PAD2 }, 0, 0 },
    { 8, THEME_CB, { THEME_B,
        "D5:16 | A4:16 | F4:8 A#4:8 | C5:16 | A#4:16 | D5:8 A4:8 | D5:16 | C#5:16",
        F_HOLD, "0:2 2:2 3:2 4:2 5:2 4:2 3:2 2:2", F_HOLD, F_PAD1, F_PAD2 }, "K...............", 0 },
}},
[MUS_BARROW] = { 96, 16, 1, "AAB",
    { I_STRLEAD, I_SOFTTRI, I_BASS, I_LUTE, I_STRPAD, I_STRPAD, I_NONE, I_NONE }, 1.0f, {
    { 8, "Dm Dm C Dm Bb C Am Dm", {
        "D5:3 A4:1 D5:4 E5:4 F5:4 | E5:2 D5:2 A4:8 .:4 | C5:3 G4:1 C5:4 D5:4 E5:4 | D5:12 .:4 |"
        "F5:3 D5:1 F5:4 G5:4 F5:4 | E5:6 C5:2 G4:8 | A4:4 C5:4 E5:4 D5:2 C5:2 | D5:8 A4:4 .:4",
        "F4:8 A4:8 | .:8 F4:4 D4:4 | E4:8 G4:8 | .:8 A4:4 F4:4 | D4:8 A#4:8 | G4:8 E4:8 | E4:8 A4:8 | F4:12 .:4",
        "0:4 2:4 3:4 2:4", "0:2 2:2 3:2 2:2 4:2 2:2 3:2 2:2", F_PAD1, F_PAD2 },
        "K.......K...K...", "....h.......h..." },
    { 8, "F C G Dm F C Gm A", {
        "A5:6 G5:2 F5:4 C5:4 | G5:6 E5:2 C5:8 | B4:4 D5:4 G5:4 F5:2 E5:2 | F5:4 E5:4 D5:8 |"
        "A5:6 G5:2 F5:4 A5:4 | G5:8 E5:4 C5:4 | D5:4 G5:4 A#5:4 A5:2 G5:2 | A5:8 E5:4 C#5:4",
        "C5:8 A4:8 | E4:8 G4:8 | G4:8 B4:8 | A4:8 F4:8 | C5:8 A4:8 | C5:8 G4:8 | A#4:8 D5:8 | C#5:8 A4:8",
        "0:4 2:4 3:4 2:4", "0:2 2:2 3:2 2:2 4:2 2:2 3:2 2:2", F_PAD1, F_PAD2 },
        "K.....T.K...T...", "..h...h...h...h." },
}},
[MUS_VILLAGE] = { 80, 16, 1, "AAB",
    { I_GURDY, I_HARP, I_LUTEBASS, I_LUTE, I_GURDYDRONE, I_GURDYDRONE, I_NONE, I_NONE }, 1.0f, {
    { 8, "Am G F Em Am D Em Am", {
        "E5:6 D5:2 C5:4 A4:4 | B4:6 C5:2 D5:8 | C5:6 A4:2 F4:4 A4:4 | G4:8 B4:4 .:4 |"
        "E5:6 F#5:2 G5:4 E5:4 | F#5:8 D5:4 A4:4 | B4:4 G4:4 E5:4 D5:4 | A4:12 .:4",
        ".:8 4:8", "0:6 0:2 2:8", "0:2 2:2 3:2 4:2 3:2 2:2 3:2 2:2", F_HOLD, F_PAD2 }, 0, 0 },
    { 8, "C G Am Em F C Dm E", {
        "G5:6 E5:2 C5:4 E5:4 | D5:8 B4:4 G4:4 | C5:4 E5:4 A5:6 G5:2 | G5:4 E5:4 B4:8 |"
        "A5:6 G5:2 F5:4 C5:4 | E5:8 G5:4 E5:4 | F5:6 E5:2 D5:4 A4:4 | B4:8 G#4:4 .:4",
        "3:8 4:8", "0:6 0:2 2:8", "0:2 2:2 3:2 4:2 3:2 2:2 3:2 2:2", F_HOLD, F_PAD2 },
        "K.......T.......", 0 },
}},
[MUS_WOOD] = { 144, 16, 1, "AABB",
    { I_HORN, I_PULSEARP, I_SAWBASS, I_LUTE, I_STRPAD, I_STRPAD, I_HORN, I_NONE }, 1.0f, {
    { 8, "Dm Dm C Dm Dm F C Dm", {
        "D4:2 A4:2 D5:4 D5:2 D5:2 A4:4 | D5:2 E5:2 F5:4 E5:2 D5:2 A4:4 | C4:2 G4:2 C5:4 C5:2 C5:2 G4:4 | A4:2 D5:2 F5:4 D5:8 |"
        "D4:2 A4:2 D5:4 D5:2 D5:2 F5:4 | A5:6 G5:2 F5:4 C5:4 | E5:2 F5:2 G5:4 E5:2 D5:2 C5:4 | D5:6 A4:2 D5:8",
        "0:1 2:1 3:1 2:1 0:1 2:1 3:1 2:1 0:1 2:1 3:1 2:1 0:1 2:1 3:1 2:1",
        "0:2 0:2 3:2 0:2 2:2 0:2 3:2 2:2", ".:4 3:2 .:2 .:4 3:2 .:2", F_PAD1, F_PAD2 },
        "K..hK.s.K..hK.s.", "..h...h...h...h." },
    { 8, "A# C Dm Am A# C D# A", {
        "F5:4 D5:2 F5:2 A#5:6 A5:2 | G5:4 E5:2 G5:2 C6:8 | A5:2 A5:2 A5:4 F5:2 G5:2 A5:4 | E5:6 C5:2 A4:8 |"
        "D5:2 F5:2 A#5:4 A5:2 G5:2 F5:4 | E5:2 G5:2 C6:4 A#5:2 A5:2 G5:4 | G5:4 D#5:4 A#4:4 D#5:4 | E5:4 C#5:4 A4:4 .:4",
        "0:1 2:1 3:1 2:1 0:1 2:1 3:1 2:1 0:1 2:1 3:1 2:1 0:1 2:1 3:1 2:1",
        "0:2 0:2 3:2 0:2 2:2 0:2 3:2 2:2", "0:2 2:2 3:4 0:2 2:2 3:4", F_PAD1, F_PAD2,
        ".:8 3:2 3:2 4:4" },
        "K.shK.s.K.shK.sT", "h.h.h.h.h.h.h.h." },
}},
[MUS_FEN] = { 92, 12, 1, "AABB",
    { I_FENLEAD, I_PLUCKFEN, I_TRIBASS, I_PLUCKFEN, I_STRPAD, I_STRPAD, I_NONE, I_NONE }, 1.0f, {
    { 8, "Em F Em Dm Em F G Em", {
        "B4:8 E5:4 | F5:8 C5:4 | G5:6 F5:2 E5:4 | D5:12 | E5:4 G5:4 B5:4 | A5:8 F5:4 | G5:4 D5:4 B4:4 | E5:12",
        ".:6 4:1 .:3 3:1 .:1", "0:8 2:4", "0:2 2:2 3:2 4:2 3:2 2:2", "1:12", "2:12" },
        "K.......T...", "....h.....h." },
    { 8, "C Dm Em Em C Dm F Em", {
        "G4:4 C5:4 E5:4 | F5:8 D5:4 | E5:6 D5:2 B4:4 | G4:12 | C5:4 E5:4 G5:4 | A5:4 F5:4 D5:4 | C5:4 F5:4 A5:4 | B5:8 .:4",
        "3:1 .:3 4:1 .:3 5:1 .:3", "0:8 2:4", "0:2 2:2 4:2 3:2 5:2 2:2", "1:12", "2:12" },
        "K.....T.T...", "..h.h...h.h." },
}},
[MUS_CRYPT] = { 60, 16, 1, "AB",
    { I_CHOIR, I_ORGAN, I_ORGANPED, I_HARP, I_ORGANPAD, I_ORGANPAD, I_ORGANPAD, I_NONE }, 1.0f, {
    { 8, "Cm Cm G# G Cm Fm C# G", {
        "C5:8 D#5:8 | G4:8 C5:8 | C5:8 G#4:4 C5:4 | B4:12 .:4 | D#5:8 G5:8 | F5:8 G#5:4 F5:4 | F5:8 C#5:8 | D5:12 .:4",
        ".:64 | D#5:8 C5:8 | C5:8 F4:8 | C#5:8 G#4:8 | G4:8 B4:8", F_HOLD, 0, F_HOLD, F_PAD1, F_PAD2 },
        "B.......K.......", "..............K." },
    { 8, "G# D# Fm Cm G# A# G G", {
        "D#5:12 C5:4 | A#4:8 G4:8 | G#4:4 C5:4 F5:8 | D#5:12 .:4 | C5:4 D#5:4 G#5:8 | F5:8 D5:8 | G5:12 D5:4 | B4:12 .:4",
        "3:8 4:8", F_HOLD, ".:8 3:2 4:2 5:4", F_HOLD, F_PAD1, F_PAD2 },
        "B.......K.....K.", "............T..." },
}},
[MUS_ABBEY] = { 126, 16, 1, "AABA",
    { I_ORGAN, I_ORGANRUN, I_ORGANPED, I_CHOIRPAD, I_CHOIRPAD, I_ORGANPAD, I_NONE, I_NONE }, 1.0f, {
    { 8, "Gm D Gm Cm F A# Cm D", {
        "G5:6 D5:2 A#5:8 | A5:6 F#5:2 D5:8 | A#5:6 A5:2 G5:4 D5:4 | D#5:8 G5:4 C6:4 |"
        "A5:6 G5:2 F5:4 C5:4 | D5:4 F5:4 A#5:8 | C6:4 A#5:4 G5:4 D#5:4 | D5:4 F#5:4 A5:8",
        "0:1 1:1 2:1 3:1 2:1 1:1 2:1 3:1 4:1 3:1 2:1 3:1 2:1 1:1 0:1 2:1",
        "0:4 0:2 0:2 2:4 3:4", F_PAD1, F_PAD2, F_HOLD },
        "K...s..KK...s...", "h.h.h.h.h.h.h.h." },
    { 8, "D# A# Cm Gm D# F D D", {
        "D#5:4 G5:4 A#5:6 G5:2 | F5:8 D5:4 F5:4 | D#5:4 G5:4 C6:6 A#5:2 | A#5:8 G5:4 D5:4 |"
        "G5:4 A#5:4 D#6:8 | C6:6 A5:2 F5:8 | F#5:4 A5:4 D6:8 | C6:4 A5:4 F#5:4 D5:4",
        "3:1 2:1 1:1 2:1 3:1 2:1 1:1 2:1 4:1 2:1 1:1 2:1 5:1 4:1 3:1 2:1",
        "0:2 3:2 0:2 3:2 0:2 3:2 0:2 3:2", F_PAD1, F_PAD2, F_HOLD },
        "K..Ks...K.K.s...", "h.h.h.h.h.h.h.hh" },
}},
[MUS_BOSS] = { 150, 16, 1, "AABB",
    { I_PULSE, I_ORGANRUN, I_SAWBASS, I_PULSEARP, I_STRPAD, I_STRPAD, I_HORN, I_NONE }, 1.0f, {
    { 8, "Em Em F Em Em G F Em", {
        "E5:3 E5:3 G5:2 E5:4 B4:4 | E5:3 E5:3 G5:2 A5:4 B5:4 | A5:6 G5:2 F5:4 C5:4 | E5:8 B4:4 .:4 |"
        "E5:3 E5:3 G5:2 E5:4 G5:4 | B5:6 A5:2 G5:4 D5:4 | C6:6 A5:2 F5:4 A5:4 | B5:4 G5:4 E5:4 .:4",
        ".:3 3:1 .:2 3:1 .:1 .:4 3:2 .:2",
        "0:2 0:1 0:1 3:2 0:2 2:2 0:2 1:2 0:2", "0:1 0:1 2:1 0:1 0:1 2:1 0:1 0:1 3:1 0:1 0:1 2:1 0:1 3:1 2:1 0:1", F_PAD1, F_PAD2 },
        "K.hKs.h.K.KhshKK", 0 },
    { 8, "Am Am Em Em F G Am B", {
        "A5:2 C6:2 E5:4 A5:2 C6:2 E6:4 | D6:4 C6:4 A5:8 | G5:2 B5:2 E5:4 G5:2 B5:2 E6:4 | B5:8 G5:4 E5:4 |"
        "F5:4 A5:4 C6:8 | G5:4 B5:4 D6:8 | E6:4 C6:4 A5:4 E5:4 | B5:4 F#5:4 D#5:4 B4:4",
        "3:2 2:2 1:2 0:2 3:2 2:2 1:2 0:2",
        "0:2 3:2 0:2 3:2 0:2 3:2 0:2 2:2", "0:1 1:1 2:1 3:1 2:1 1:1 0:1 2:1 0:1 1:1 2:1 3:1 4:1 3:1 2:1 1:1", F_PAD1, F_PAD2,
        "0:6 0:2 2:8" },
        "K.hhs.hKK.hhs.hs", "C..............." },
}},
[MUS_FINAL] = { 168, 16, 1, "ABAC",
    { I_HORN, I_ORGANRUN, I_SAWBASS, I_PULSEARP, I_CHOIR, I_STRPAD, I_PULSE, I_NONE }, 1.0f, {
    { 8, THEME_CA, {
        "D5:3 A4:3 D5:2 E5:4 D5:2 E5:2 | F5:6 F5:2 D5:4 A#4:4 | C5:3 A4:3 F4:2 A4:4 C5:4 | G4:6 G4:2 C5:4 E5:4 |"
        "D5:3 A4:3 D5:2 F5:4 E5:2 F5:2 | G5:6 G5:2 A#5:4 G5:4 | E5:3 D5:3 C#5:2 E5:4 A5:4 | D5:4 D5:2 D5:2 D6:8",
        "0:1 2:1 3:1 4:1 5:1 4:1 3:1 2:1 0:1 2:1 3:1 4:1 5:1 4:1 3:1 2:1",
        "0:2 0:2 3:2 0:2 0:2 3:2 0:2 3:2", ".:2 3:1 .:1 .:2 4:1 .:1 .:2 3:1 .:1 .:2 5:1 .:1", "3:8 2:8", F_PAD1 },
        "K.hhs.hKK.K.s.hh", "C..............." },
    { 8, THEME_CB, { THEME_B,
        "0:1 2:1 3:1 4:1 5:1 4:1 3:1 2:1 0:1 2:1 3:1 4:1 5:1 4:1 3:1 2:1",
        "0:2 0:2 3:2 0:2 0:2 3:2 0:2 3:2", "0:3 2:3 3:2 0:3 2:3 3:2", "2:8 3:8", F_PAD1, "3:4 .:4 3:4 .:4" },
        "K.hKs.h.K.hKs.hs", "h.h.h.h.h.h.h.h." },
    { 8, "Dm D# Dm D# Gm A# As A", {
        "D5:2 D5:2 A5:4 D5:2 D5:2 A5:4 | D#5:2 D#5:2 A#5:4 G5:4 D#5:4 | F5:2 F5:2 A5:4 D6:4 A5:4 | A#5:6 G5:2 D#5:8 |"
        "D5:4 G5:4 A#5:4 D6:4 | F6:8 D6:4 A#5:4 | A5:4 D6:4 E6:8 | E6:4 C#6:4 A5:4 E5:4",
        "3:2 2:2 1:2 2:2 3:2 2:2 4:2 2:2",
        "0:1 0:1 3:1 0:1 0:1 0:1 3:1 0:1 0:1 0:1 3:1 0:1 0:1 3:1 2:1 3:1", "0:4 2:4 3:4 4:4", "3:16", F_PAD1, "0:6 0:2 0:8" },
        "KsKsKsKsKsKsKsss", "C.......C......." },
}},
[MUS_ENDING] = { 72, 16, 1, "AB",
    { I_BOX, I_SOFTTRI, I_TRIBASS, I_HARP, I_STRPAD, I_STRPAD, I_NONE, I_NONE }, 1.0f, {
    { 8, "D G D A D G A D", {
        "D5:6 A4:2 D5:4 E5:4 | G5:8 D5:4 B4:4 | D5:6 A4:2 F#4:4 A4:4 | A4:12 E4:4 |"
        "D5:6 A4:2 D5:4 F#5:4 | G5:8 B5:4 G5:4 | E5:6 D5:2 C#5:4 E5:4 | D5:12 .:4",
        "F#4:16 | G4:8 B4:8 | A4:16 | C#4:8 E4:8 | F#4:8 A4:8 | B4:16 | A4:8 G4:8 | F#4:16",
        F_HOLD, "0:2 2:2 3:2 4:2 5:4 4:2 2:2", F_PAD1, F_PAD2 }, 0, 0 },
    { 8, "G D Em Bm G D A D", {
        "B4:4 D5:4 G5:6 F#5:2 | F#5:4 E5:4 D5:8 | E5:4 G5:4 B5:8 | F#5:6 E5:2 D5:4 B4:4 |"
        "D5:4 G5:4 B5:4 G5:4 | A5:12 F#5:4 | E5:8 A5:4 C#5:4 | D5:16",
        "D4:8 G4:8 | A4:16 | G4:8 B4:8 | B4:8 F#4:8 | G4:8 B4:8 | D5:8 A4:8 | C#5:16 | F#4:16",
        F_HOLD, "0:2 2:2 3:2 4:2 5:4 4:2 2:2", F_PAD1, F_PAD2 }, 0, 0 },
}},
[MUS_GAMEOVER] = { 60, 16, 0, "A",
    { I_STRLEAD, I_CHOIRPAD, I_TRIBASS, I_HARP, I_CHOIRPAD, I_CHOIRPAD, I_NONE, I_NONE }, 1.0f, {
    { 3, "Gm A Dm", {
        "A#4:6 A4:2 G4:8 | A4:6 G4:2 C#4:8 | D4:14 .:2", "3:16",
        F_HOLD, "0:2 2:2 3:2 4:10", F_PAD1, F_PAD2 }, "B...............", 0 },
}},
};

/* per-track loudness trim, measured with tools/audio_preview.py (target -18 dBFS RMS) */
static const float TRIM[MUS_COUNT] = { 1, .62f, .79f, 1.05f, .59f, .66f, .76f, .75f, .68f, .53f, .67f, .78f };

/* ------------------------------------------------------------------ voices */
typedef struct {
    const Inst *in;
    uint32_t ph, ph2, inc, inc2;
    float env, amp, f, age;
    int stage;                     /* 0 off, 1 attack, 2 decay/sustain, 3 release */
    int mip;
    /* Karplus-Strong */
    float ks[KSN]; int kw, pluck; float kd, kl, out, off;
} Voice;

typedef struct { int type, t; float amp, f, env, dec, lp, hp; uint32_t ph[4]; } Drum;

typedef struct {
    int track;                     /* 0 = free */
    float gain, target;
    int ord, tick, seclen, done, bar;
    float wait, spt;
    const char *p[NCH]; int left[NCH], len[NCH];
    int root_pc, tone[3];
    Voice v[NCH];
    Drum d[NDRUM];
} Player;

/* ------------------------------------------------------------------ effects data */
typedef struct {
    uint8_t wave, filt;            /* filt: 0 none, 1 low, 2 high, 3 band */
    float delay, a, hold, rel;     /* seconds */
    float f0, f1, f2, mid;         /* pitch glides f0->f1 over mid*len then ->f2 */
    float amp, c0, c1, q;          /* filter cutoff sweep and resonance */
    float vr, vd, am;              /* vibrato rate/depth, tremolo (growl) rate */
} Layer;

#define TONE(w,dl,at,h,r,f0,f1,am)          { w,0,dl,at,h,r,f0,f1,f1,1,am,0,0,0,0,0,0 }
#define NZ(fl,dl,at,h,r,c0,c1,q,am)         { W_NOISE,fl,dl,at,h,r,0,0,0,1,am,c0,c1,q,0,0,0 }
#define PING(dl,f,am,r)                     { W_BOX,0,dl,.003f,.01f,r,f,f,f,1,am,0,0,0,0,0,0 }
#define BRASS(dl,h,f,am)                    { W_HORN,0,dl,.012f,h,.12f,f,f,f,1,am,0,0,0,5.5f,.004f,0 }

typedef struct { uint8_t pri; float send; Layer l[NLAY]; } Sfx;

static const Sfx SFX[SFX_COUNT] = {
[SFX_JUMP]   = { 2, .05f, { TONE(W_TRI,0,.004f,.02f,.09f,230,520,.40f), NZ(3,0,.005f,.01f,.07f,900,2600,1,.20f) }},
[SFX_LAND]   = { 1, .05f, { TONE(W_SINE,0,.002f,.01f,.08f,150,60,.50f), NZ(1,0,.002f,.005f,.06f,900,300,.7f,.35f) }},
[SFX_SLASH]  = { 3, .08f, { NZ(3,0,.015f,.02f,.09f,1200,6000,2.2f,.65f), TONE(W_SAW,0,.005f,.01f,.06f,900,250,.10f) }},
[SFX_HIT]    = { 4, .08f, { NZ(1,0,.001f,.01f,.06f,4500,900,.8f,.55f), TONE(W_PULSE,0,.001f,.015f,.07f,260,90,.35f),
                            TONE(W_SINE,0,.001f,.02f,.09f,140,55,.45f) }},
[SFX_KILL]   = { 5, .2f,  { NZ(3,0,.001f,.03f,.2f,3000,400,1.5f,.6f), TONE(W_SAW,0,.002f,.05f,.2f,420,60,.30f),
                            TONE(W_SINE,.04f,.002f,.03f,.18f,120,40,.55f) }},
[SFX_HURT]   = { 7, .1f,  { TONE(W_PULSE,0,.003f,.07f,.12f,430,170,.36f), TONE(W_PULSE,0,.003f,.07f,.12f,457,181,.20f),
                            NZ(1,0,.001f,.01f,.07f,2500,700,.7f,.45f) }},
[SFX_DIE]    = { 10,.5f,  { {W_SAW,1,0,.02f,.6f,.7f,330,220,55,.45f,.45f,1800,250,1.2f,7,.035f,0},
                            {W_TRI,0,.1f,.05f,.5f,.6f,247,165,41,.5f,.30f,0,0,0,6,.03f,0},
                            NZ(1,0,.002f,.05f,.4f,2000,150,.8f,.40f), TONE(W_SINE,.75f,.003f,.1f,.5f,90,34,.55f) }},
[SFX_SHIFT_WOLF] = { 9, .25f, { NZ(2,0,.001f,.006f,.04f,1800,1800,.8f,.70f), NZ(3,.07f,.001f,.005f,.05f,1100,800,4,.85f),
                            NZ(3,.15f,.001f,.005f,.05f,2200,1500,4,.60f), TONE(W_SINE,.07f,.001f,.01f,.08f,210,70,.45f),
                            {W_SAW,1,.12f,.22f,.3f,.28f,62,128,88,.6f,.62f,380,1300,2.5f,9,.03f,31},
                            {W_PULSE,3,.12f,.25f,.25f,.25f,93,190,120,.6f,.28f,600,1500,2,11,.05f,37},
                            NZ(3,.12f,.25f,.2f,.25f,300,1100,2,.30f) }},
[SFX_SHIFT_MAN] = { 9, .3f, { NZ(3,0,.12f,.05f,.3f,2500,500,2,.40f), {W_TRI,0,0,.05f,.2f,.3f,520,330,196,.4f,.32f,0,0,0,7,.02f,0},
                            {W_CHOIR,0,.08f,.1f,.15f,.3f,147,147,147,1,.28f,0,0,0,5,.01f,0}, NZ(3,.05f,.001f,.004f,.04f,900,900,4,.55f) }},
[SFX_CLAW]   = { 3, .08f, { NZ(3,0,.004f,.01f,.05f,2500,6500,3,.60f), NZ(3,.035f,.004f,.01f,.05f,3000,7000,3,.55f),
                            NZ(3,.07f,.004f,.01f,.06f,2200,5500,3,.50f), TONE(W_SINE,0,.002f,.02f,.08f,190,80,.30f) }},
[SFX_POUNCE] = { 4, .1f,  { NZ(3,0,.05f,.03f,.14f,500,3200,1.6f,.65f), {W_SAW,1,0,.02f,.08f,.12f,110,230,140,.6f,.35f,900,1600,1.5f,0,0,40},
                            TONE(W_SINE,0,.004f,.03f,.12f,110,300,.30f) }},
[SFX_HOWL]   = { 9, .7f,  { {W_TRI,0,0,.14f,.85f,.4f,300,640,390,.35f,.44f,0,0,0,5.6f,.018f,0},
                            {W_CHOIR,0,0,.2f,.8f,.4f,301,646,392,.35f,.30f,0,0,0,5.9f,.022f,0},
                            {W_SINE,0,.05f,.2f,.75f,.4f,600,1280,780,.35f,.08f,0,0,0,5.6f,.018f,0},
                            NZ(3,0,.2f,.6f,.5f,700,900,5,.07f) }},
[SFX_FRENZY] = { 8, .35f, { {W_SAW,1,0,.08f,.35f,.3f,55,165,110,.7f,.45f,500,2500,2.5f,0,0,27},
                            {W_PULSE,1,0,.3f,.15f,.3f,110,440,440,.8f,.22f,800,3500,1.5f,9,.04f,0},
                            TONE(W_SINE,0,.002f,.05f,.3f,100,40,.55f), TONE(W_SINE,.18f,.002f,.05f,.3f,100,40,.55f),
                            NZ(3,0,.35f,.1f,.25f,400,3500,1.5f,.35f) }},
[SFX_FIRE]   = { 3, .1f,  { NZ(1,0,.04f,.08f,.2f,600,3000,1.2f,.65f), NZ(2,.02f,.01f,.15f,.15f,3500,3500,.7f,.15f),
                            TONE(W_SAW,0,.01f,.03f,.12f,200,90,.14f) }},
[SFX_BURN]   = { 4, .15f, { NZ(1,0,.03f,.25f,.35f,1800,500,.8f,.45f), NZ(2,.05f,.001f,.004f,.02f,2500,2500,1,.50f),
                            NZ(2,.14f,.001f,.004f,.02f,3200,3200,1,.45f), NZ(2,.21f,.001f,.004f,.03f,2000,2000,1,.55f),
                            NZ(2,.37f,.001f,.004f,.02f,3000,3000,1,.40f), NZ(3,0,.1f,.2f,.3f,300,250,1.5f,.35f) }},
[SFX_BREAK]  = { 5, .2f,  { NZ(1,0,.001f,.03f,.25f,5000,600,.8f,.65f), NZ(3,.06f,.001f,.01f,.08f,1200,900,3,.55f),
                            NZ(3,.13f,.001f,.008f,.07f,800,600,3,.45f), TONE(W_SINE,0,.002f,.03f,.18f,130,45,.55f),
                            NZ(3,.21f,.001f,.008f,.07f,1700,1400,3,.30f) }},
[SFX_LEVER]  = { 3, .2f,  { NZ(3,0,.001f,.004f,.03f,1400,1400,4,.70f), TONE(W_PULSE,0,.001f,.01f,.04f,180,160,.22f),
                            NZ(3,.14f,.001f,.006f,.05f,800,800,4,.75f), TONE(W_SINE,.14f,.002f,.02f,.12f,120,80,.45f) }},
[SFX_GATE]   = { 6, .35f, { {W_SAW,3,0,.05f,.55f,.15f,48,62,55,.5f,.50f,500,700,2,0,0,19},
                            NZ(3,0,.05f,.55f,.15f,1600,1100,3,.22f), NZ(1,.72f,.001f,.02f,.25f,2500,300,.8f,.60f),
                            TONE(W_SINE,.72f,.002f,.04f,.35f,95,38,.60f), PING(.72f,277,.16f,.5f), PING(.72f,413,.10f,.4f) }},
[SFX_COIN]   = { 3, .2f,  { PING(0,1319,.34f,.09f), PING(.07f,1760,.38f,.3f), PING(.07f,3520,.08f,.15f),
                            NZ(2,0,.001f,.002f,.015f,6000,6000,.7f,.2f) }},
[SFX_HEART]  = { 4, .35f, { TONE(W_TRI,0,.01f,.05f,.12f,523,523,.34f), TONE(W_TRI,.08f,.01f,.05f,.12f,659,659,.34f),
                            TONE(W_TRI,.16f,.01f,.08f,.35f,880,880,.36f), PING(.16f,1760,.12f,.35f),
                            TONE(W_SINE,0,.01f,.08f,.3f,220,220,.25f) }},
[SFX_ITEM]   = { 8, .35f, { BRASS(0,.07f,587,.30f), BRASS(.11f,.07f,740,.30f), BRASS(.22f,.07f,880,.30f),
                            BRASS(.33f,.4f,1175,.30f), BRASS(.33f,.4f,740,.20f), TONE(W_TRI,.33f,.01f,.4f,.3f,147,147,.35f),
                            PING(.33f,2349,.10f,.6f), NZ(2,.33f,.002f,.02f,.4f,5000,5000,.7f,.10f) }},
[SFX_LEVELUP]= { 8, .4f,  { BRASS(0,.06f,440,.28f), BRASS(.09f,.06f,587,.28f), BRASS(.18f,.06f,740,.28f), BRASS(.27f,.14f,880,.30f),
                            BRASS(.48f,.08f,784,.28f), BRASS(.6f,.5f,1175,.30f), BRASS(.6f,.5f,880,.20f), BRASS(.6f,.5f,587,.20f),
                            TONE(W_TRI,.6f,.01f,.5f,.35f,147,147,.35f), NZ(2,.6f,.002f,.03f,.5f,4500,4500,.7f,.12f) }},
[SFX_SAVE]   = { 7, .6f,  { PING(0,587,.30f,.8f), PING(.16f,880,.28f,.8f), PING(.32f,1175,.26f,.8f), PING(.48f,1480,.22f,1.0f),
                            {W_CHOIR,0,0,.35f,.3f,.6f,294,294,294,1,.20f,0,0,0,5,.006f,0},
                            {W_CHOIR,0,.1f,.35f,.3f,.6f,440,440,440,1,.14f,0,0,0,5.4f,.006f,0} }},
[SFX_MENU]   = { 2, 0,    { TONE(W_TRI,0,.002f,.008f,.035f,660,660,.36f), NZ(3,0,.001f,.002f,.012f,2500,2500,3,.2f) }},
[SFX_SELECT] = { 3, .15f, { TONE(W_PULSE,0,.002f,.025f,.04f,587,587,.20f), TONE(W_PULSE,.06f,.002f,.04f,.12f,880,880,.22f),
                            TONE(W_SINE,.06f,.002f,.04f,.12f,440,440,.25f) }},
[SFX_DENY]   = { 3, .05f, { TONE(W_PULSE,0,.004f,.05f,.03f,147,147,.30f), TONE(W_PULSE,.11f,.004f,.08f,.06f,110,104,.32f),
                            NZ(1,0,.001f,.004f,.03f,700,700,.7f,.3f) }},
[SFX_TALK]   = { 1, 0,    { TONE(W_TRI,0,.004f,.012f,.025f,392,370,.20f) }},
[SFX_ARROW]  = { 3, .1f,  { TONE(W_PULSE,0,.001f,.008f,.08f,330,180,.22f), NZ(3,.02f,.02f,.06f,.14f,4500,2200,4,.50f) }},
[SFX_BLOCK]  = { 4, .25f, { NZ(2,0,.001f,.004f,.03f,3000,3000,.7f,.55f), PING(0,523,.30f,.14f), PING(0,1397,.28f,.18f),
                            PING(0,2217,.16f,.12f), TONE(W_SINE,0,.001f,.01f,.07f,170,90,.35f) }},
[SFX_ROAR]   = { 9, .45f, { {W_SAW,1,0,.1f,.7f,.5f,70,150,52,.3f,.60f,500,1600,2.2f,13,.05f,29},
                            {W_SAW,1,0,.12f,.65f,.5f,105,222,77,.3f,.34f,800,2000,2,11,.06f,34},
                            {W_PULSE,3,0,.1f,.6f,.5f,141,300,101,.3f,.22f,900,700,2,9,.07f,23},
                            NZ(3,0,.15f,.6f,.5f,500,900,1.3f,.50f), TONE(W_SINE,0,.05f,.5f,.6f,55,38,.45f) }},
[SFX_BELL]   = { 6, .6f,  { PING(0,147,.40f,2.4f), PING(0,294,.26f,1.9f), PING(0,349,.22f,1.5f), PING(0,441,.14f,1.1f),
                            PING(0,590,.12f,.8f), NZ(3,0,.001f,.006f,.05f,1800,1800,2,.35f) }},
[SFX_SPLASH] = { 3, .2f,  { NZ(1,0,.008f,.04f,.3f,4000,700,.9f,.60f), NZ(3,.06f,.02f,.04f,.2f,900,2400,3,.35f),
                            TONE(W_SINE,0,.003f,.02f,.1f,220,90,.35f), TONE(W_SINE,.16f,.004f,.01f,.05f,500,1100,.14f),
                            TONE(W_SINE,.24f,.004f,.01f,.05f,650,1400,.10f) }},
[SFX_BONE]   = { 3, .15f, { TONE(W_TRI,0,.001f,.008f,.05f,720,640,.35f), NZ(3,0,.001f,.004f,.02f,2500,2500,3,.45f),
                            TONE(W_TRI,.07f,.001f,.008f,.05f,940,860,.30f), TONE(W_TRI,.12f,.001f,.008f,.06f,580,520,.30f),
                            NZ(3,.12f,.001f,.004f,.02f,1800,1800,3,.40f) }},
[SFX_CAW]    = { 2, .35f, { {W_SAW,3,0,.02f,.08f,.08f,620,720,480,.4f,.60f,1500,1100,2.5f,0,0,62},
                            {W_SAW,3,.25f,.02f,.1f,.1f,580,680,430,.4f,.55f,1400,1000,2.5f,0,0,58},
                            NZ(3,0,.02f,.07f,.06f,1800,1500,2,.16f), NZ(3,.25f,.02f,.09f,.08f,1700,1400,2,.14f) }},
[SFX_BARK]   = { 4, .25f, { {W_SAW,3,0,.008f,.05f,.07f,230,330,160,.3f,.75f,900,600,1.8f,0,0,45},
                            NZ(3,0,.004f,.03f,.06f,1000,700,1.5f,.40f), TONE(W_SINE,0,.004f,.03f,.08f,150,90,.35f),
                            {W_SAW,3,.2f,.008f,.06f,.09f,220,310,140,.3f,.70f,850,550,1.8f,0,0,45},
                            NZ(3,.2f,.004f,.03f,.07f,900,600,1.5f,.35f) }},
[SFX_THUNDER]= { 6, .5f,  { NZ(2,0,.001f,.02f,.09f,1500,1500,.7f,.55f), NZ(1,.03f,.02f,.3f,1.4f,900,90,.8f,.90f),
                            NZ(1,.35f,.08f,.2f,1.0f,400,70,1,.60f), TONE(W_SINE,.03f,.03f,.3f,1.1f,58,30,.40f),
                            NZ(3,.12f,.004f,.05f,.3f,600,300,1.5f,.45f) }},
[SFX_WARP]   = { 7, .55f, { {W_TRI,0,0,.1f,.35f,.35f,196,784,1568,.6f,.26f,0,0,0,14,.05f,0},
                            {W_TRI,0,.08f,.1f,.3f,.35f,294,1175,2349,.6f,.16f,0,0,0,17,.05f,0},
                            NZ(3,0,.3f,.15f,.3f,300,5000,4,.35f), {W_CHOIR,0,0,.3f,.2f,.35f,98,196,196,.7f,.30f,0,0,0,6,.02f,0} }},
};

typedef struct {
    int id, pri, t; uint32_t age;
    uint32_t ph[NLAY]; float s1[NLAY], s2[NLAY], amp[NLAY];
    float tail, last;
} SfxVoice;

/* ------------------------------------------------------------------ state */
#define NCOMB 4
static const int comb_len[NCOMB] = { 1116, 1277, 1422, 1617 };
static struct {
    Player pl[NSLOT];
    int music, newest;
    SfxVoice sx[NSFX]; uint32_t age;
    float mvol, svol, mvol_cur, svol_cur;
    int wolf_want, wolf_on;
    float wolf_gain;
    uint32_t wph[3]; Drum wd[4];
    float comb[NCOMB][1700], comb_lp[NCOMB], ap1[556], ap2[341];
    int ci[NCOMB], a1, a2;
    float dc_x, dc_y;
    uint32_t solo;                 /* channel mask for offline tests; all ones in play */
    int left; float buf[BLK];      /* unconsumed part of the last block */
} S;

/* ------------------------------------------------------------------ notes */
static void note_on(Voice *v, const Inst *in, int midi) {
    float f = t_freq[midi & 127];
    v->in = in; v->f = f; v->mip = mip_for(f);
    v->inc = phinc(f);
    v->inc2 = phinc(f * (1.0f + in->detune * 0.000578f));
    v->stage = 1; v->age = 0;
    if (in->wave == W_KS) {
        float period = (float)SR / f, d = period - 0.5f;
        if (d > KSN - 3) d = KSN - 3;
        v->kd = d; v->pluck = 1;
        /* excitation: smoothed zero-mean noise, mixed over what is still ringing */
        int n = (int)d + 2; float lp = 0, mean = 0, tmp[KSN];
        for (int i = 0; i < n; i++) { lp += (noise() - lp) * 0.34f; tmp[i] = lp; mean += lp; }
        mean /= (float)n;
        for (int i = 0; i < n; i++) {
            int k = (v->kw - n + i) & (KSN - 1);
            int edge = n / 6 + 2;
            float w = i < edge ? (float)i / (float)edge : n - 1 - i < edge ? (float)(n - 1 - i) / (float)edge : 1.0f;
            v->ks[k] = v->ks[k] * 0.15f + (tmp[i] - mean) * w * 1.6f;
        }
    }
}

static int parse_note(const char **pp, int *midi, int *tone, int *len) {
    const char *p = *pp;
    while (*p == ' ' || *p == '|') p++;
    if (!*p) { *pp = p; return 0; }
    *midi = -1; *tone = -1;
    if (*p == '.') p++;
    else if (*p >= '0' && *p <= '9') *tone = *p++ - '0';
    else {
        static const int semi[7] = { 9, 11, 0, 2, 4, 5, 7 };
        int n = semi[*p++ - 'A'];
        if (*p == '#') { n++; p++; } else if (*p == 'b') { n--; p++; }
        *midi = 12 * (*p++ - '0' + 1) + n;
    }
    if (*p == ':') { int n = 0; p++; while (*p >= '0' && *p <= '9') n = n * 10 + *p++ - '0'; *len = n; }
    *pp = p;
    return 1;
}

static int is_figure(const char *s) {
    for (; *s; s++) {
        if (*s >= 'A' && *s <= 'G') return 0;
        if (*s >= '0' && *s <= '9') return 1;
        if (*s == ':') while (s[1] >= '0' && s[1] <= '9') s++;
    }
    return 0;
}

static void set_chord(Player *pl, const Sect *sc, int bar) {
    static const int semi[7] = { 9, 11, 0, 2, 4, 5, 7 };
    const char *p = sc->chords;
    for (int i = 0; i < bar; i++) { while (*p && *p != ' ') p++; while (*p == ' ') p++; }
    if (!*p) return;
    int pc = semi[*p++ - 'A'];
    if (*p == '#') { pc++; p++; } else if (*p == 'b') { pc += 11; p++; }
    pl->root_pc = pc % 12;
    pl->tone[0] = 0; pl->tone[1] = 4; pl->tone[2] = 7;
    if (*p == 'm') pl->tone[1] = 3;
    else if (*p == 'o') { pl->tone[1] = 3; pl->tone[2] = 6; }
    else if (*p == 's') pl->tone[1] = 5;
}

static int chord_note(const Player *pl, int base, int idx) {
    int root = base + ((pl->root_pc - base % 12 + 12) % 12);
    return root + pl->tone[idx % 3] + 12 * (idx / 3);
}

static void drum_hit(Drum *pool, int n, char c, float root_f) {
    int type = c == 'K' ? 1 : c == 'T' ? 2 : c == 's' ? 3 : c == 'h' ? 4 : c == 'B' ? 5 : c == 'C' ? 6 : 0;
    if (!type) return;
    Drum *d = &pool[0];
    /* quietest voice, so a ringing bell or crash survives a busy bar */
    for (int i = 0; i < n; i++) {
        if (!pool[i].type) { d = &pool[i]; break; }
        if (pool[i].env * pool[i].amp < d->env * d->amp) d = &pool[i];
    }
    static const float amp[7] = { 0, .75f, .42f, .26f, .11f, .34f, .16f };
    static const float tau[7] = { 0, .11f, .075f, .06f, .022f, 1.1f, .45f };
    d->type = type; d->t = 0; d->amp = amp[type]; d->env = 1;
    d->dec = expf(-(float)BLK / (tau[type] * SR));
    d->f = type == 5 ? root_f : type == 1 ? 58 : type == 2 ? 112 : 190;
    d->lp = d->hp = 0;
    d->ph[0] = d->ph[1] = d->ph[2] = d->ph[3] = 0;
}

static void render_drum(Drum *d, float *out, float gain) {
    if (!d->type) return;
    float a = d->amp * gain, e0 = d->env, e1 = e0 * d->dec, de = (e1 - e0) / BLK, e = e0;
    int t = d->t;
    for (int i = 0; i < BLK; i++, t++, e += de) {
        float s = 0, atk = t < 40 ? (float)t / 40.0f : 1.0f;
        switch (d->type) {
        case 1: case 2: {
            float n = noise(); d->lp += (n - d->lp) * 0.18f;
            float drop = t < 900 ? 1.0f + (float)(900 - t) / 900.0f : 1.0f;
            d->ph[0] += phinc(d->f * drop);
            s = rd(t_sine, d->ph[0]) + d->lp * (t < 500 ? 1.2f * (float)(500 - t) / 500.0f : 0);
            break; }
        case 3: {
            float n = noise(); d->lp += (n - d->lp) * 0.6f; d->hp += (d->lp - d->hp) * 0.15f;
            d->ph[0] += phinc(d->f);
            s = (d->lp - d->hp) * 1.4f + 0.5f * rd(t_tri, d->ph[0]);
            break; }
        case 4: case 6: {
            float n = noise(); d->hp += (n - d->hp) * (d->type == 4 ? 0.7f : 0.4f);
            s = n - d->hp;
            if (d->type == 6 && t < 200) atk = (float)t / 200.0f;
            break; }
        case 5: {
            static const float r[4] = { 1.0f, 2.0f, 2.378f, 2.997f }, w[4] = { .45f, .55f, .3f, .2f };
            for (int k = 0; k < 4; k++) { d->ph[k] += phinc(d->f * r[k]); s += w[k] * rd(t_sine, d->ph[k]); }
            break; }
        }
        out[i] += s * e * atk * a;
    }
    d->env = e1; d->t = t;
    if (e1 < 0.003f) d->type = 0;
}

/* ------------------------------------------------------------------ sequencer */
static void player_start(Player *pl, int track) {
    memset(pl, 0, sizeof *pl);
    pl->track = track;
    pl->spt = (float)SR * 60.0f / (SONGS[track].bpm * 4.0f);
    pl->tone[1] = 3; pl->tone[2] = 7;
}

static const Sect *cur_sect(const Player *pl) { return &SONGS[pl->track].s[SONGS[pl->track].order[pl->ord] - 'A']; }

static void player_tick(Player *pl) {
    const Song *sg = &SONGS[pl->track];
    const Sect *sc = cur_sect(pl);
    if (pl->tick >= sc->bars * sg->tpb) {
        pl->tick = 0; pl->ord++;
        if (!sg->order[pl->ord]) {
            if (!sg->loop) {
                pl->done = 1; pl->ord = 0;
                for (int c = 0; c < NCH; c++) if (pl->v[c].stage) pl->v[c].stage = 3;
                return;
            }
            pl->ord = 0;
        }
        sc = cur_sect(pl);
    }
    int tb = pl->tick % sg->tpb;
    if (tb == 0) { pl->bar = pl->tick / sg->tpb; set_chord(pl, sc, pl->bar); }
    for (int c = 0; c < NCH; c++) {
        const char *line = sc->ch[c];
        Voice *v = &pl->v[c];
        if (!line || !sg->inst[c]) { if (pl->tick == 0 && v->stage) v->stage = 3; pl->left[c] = 0; continue; }
        int fig = is_figure(line);
        if (pl->tick == 0 || (fig && tb == 0)) { pl->p[c] = line; pl->left[c] = 0; pl->len[c] = 4; }
        if (pl->left[c] <= 0) {
            int midi, tone;
            if (parse_note(&pl->p[c], &midi, &tone, &pl->len[c])) {
                const Inst *in = &INST[sg->inst[c]];
                if (tone >= 0) midi = chord_note(pl, in->base, tone);
                if (midi >= 0) note_on(v, in, midi); else if (v->stage) v->stage = 3;
                pl->left[c] = pl->len[c];
            } else { if (v->stage) v->stage = 3; pl->left[c] = 1; }
        }
        pl->left[c]--;
    }
    float bell_f = t_freq[48 + pl->root_pc];
    if (sc->drum && sc->drum[tb]) drum_hit(pl->d, NDRUM, sc->drum[tb], bell_f);
    if (sc->drum2 && sc->drum2[tb]) drum_hit(pl->d, NDRUM, sc->drum2[tb], bell_f);
    pl->tick++;
}

/* wolf layer follows the newest player's clock: starts and stops on a beat */
static void wolf_tick(const Player *pl) {
    int tb = (pl->tick - 1) % SONGS[pl->track].tpb;
    if (tb % 4 == 0) S.wolf_on = S.wolf_want;
    if (S.wolf_on) {
        static const char pat[] = "K..TK.T.K..TK.TT";
        drum_hit(S.wd, 4, pat[tb & 15], 110);
    }
}

/* ------------------------------------------------------------------ voice render */
static void render_voice(Voice *v, float *out, float *send, float gain) {
    if (!v->stage) return;
    const Inst *in = v->in;
    float env = v->env;
    const float dt = (float)BLK / SR;
    if (v->stage == 1) { env += dt / (in->a > dt ? in->a : dt); if (env >= 1) { env = 1; v->stage = 2; } }
    else if (v->stage == 2) env += (in->s - env) * (dt / (in->d > dt ? in->d : dt));
    else env -= env * (dt * 4.0f / (in->r > dt * 4 ? in->r : dt * 4));
    float a1 = env * in->vol * gain, a0 = v->amp, da = (a1 - a0) / BLK, a = a0;
    v->env = env; v->amp = a1; v->age += dt;

    uint32_t inc = v->inc, inc2 = v->inc2;
    if (in->vib > 0) {             /* vibrato blooms after the attack */
        float depth = v->age < .15f ? 0 : v->age > .5f ? 1 : (v->age - .15f) / .35f;
        float m = 1.0f + in->vib * depth * rd(t_sine, phinc(5.2f) * (uint32_t)(v->age * SR));
        inc = (uint32_t)((float)inc * m); inc2 = (uint32_t)((float)inc2 * m);
    }
    float tmp[BLK];
    uint32_t p = v->ph, q = v->ph2;
    const float *t = 0;
    switch (in->wave) {
    case W_TRI: t = t_tri; break;
    case W_BOX: t = t_box; break;
    case W_SINE: t = t_sine; break;
    case W_SAW: case W_PULSE: t = t_saw[v->mip]; break;
    case W_ORGAN: t = t_organ[v->mip]; break;
    case W_CHOIR: t = t_choir[v->mip]; break;
    case W_BOW: t = t_bow[v->mip]; break;
    case W_HORN: t = t_horn[v->mip]; break;
    }
    if (in->wave == W_KS) {
        int w = v->kw; float kl = v->kl, kd = v->kd;
        float damp = in->detune > 0 ? 0.990f : 0.996f;
        for (int i = 0; i < BLK; i++) {
            float rp = (float)w - kd; int ri = (int)(rp + KSN) - KSN; float fr = rp - (float)ri;
            float x = v->ks[ri & (KSN - 1)] + (v->ks[(ri + 1) & (KSN - 1)] - v->ks[ri & (KSN - 1)]) * fr;
            float y = (x + kl) * 0.5f * damp; kl = x;
            v->ks[w] = y; w = (w + 1) & (KSN - 1);
            if (v->pluck) { v->off = v->out - x; v->pluck = 0; }
            v->off *= 0.93f;               /* glide from the old string to the new: no step */
            v->out = tmp[i] = x + v->off;
        }
        v->kw = w; v->kl = kl;
    } else if (in->wave == W_PULSE) {
        uint32_t off = (uint32_t)(in->duty * 4294967295.0f);
        for (int i = 0; i < BLK; i++, p += inc) tmp[i] = (rd(t, p) - rd(t, p + off)) * 0.8f;
    } else if (in->detune > 0) {
        for (int i = 0; i < BLK; i++, p += inc, q += inc2) tmp[i] = (rd(t, p) + rd(t, q)) * 0.55f;
    } else {
        for (int i = 0; i < BLK; i++, p += inc) tmp[i] = rd(t, p);
    }
    v->ph = p; v->ph2 = q;
    float sd = in->send;
    for (int i = 0; i < BLK; i++, a += da) { float s = tmp[i] * a; out[i] += s; send[i] += s * sd; }
    if (v->stage == 3 && env < 0.002f) { v->stage = 0; v->env = 0; }
}

/* ------------------------------------------------------------------ effects render */
static void render_sfx(SfxVoice *x, float *out, float *send, float gain) {
    float acc[BLK]; memset(acc, 0, sizeof acc);
    if (x->id) {
        const Sfx *fx = &SFX[x->id];
        int alive = 0;
        float now = (float)x->t / SR;
        for (int k = 0; k < NLAY; k++) {
            const Layer *l = &fx->l[k];
            if (l->amp <= 0) continue;
            float len = l->a + l->hold + l->rel, t = now - l->delay;
            if (t >= len) continue;
            alive = 1;
            if (t + (float)BLK / SR <= 0) continue;
            int skip = t < 0 ? (int)(-t * SR) : 0;
            float te = t + (float)BLK / SR, e;
            if (te < l->a) e = te / l->a;
            else if (te < l->a + l->hold) e = 1;
            else { float r = 1 - (te - l->a - l->hold) / l->rel; e = r > 0 ? r * r : 0; }
            float a1 = e * l->amp * gain, a = x->amp[k], da = (a1 - a) / (float)(BLK - skip);
            x->amp[k] = a1;
            float u = t > 0 ? t / len : 0;
            float f = u < l->mid ? l->f0 + (l->f1 - l->f0) * (u / l->mid)
                                 : l->f1 + (l->f2 - l->f1) * ((u - l->mid) / (1.0001f - l->mid));
            if (l->vr > 0) f *= 1 + l->vd * rd(t_sine, (uint32_t)((t > 0 ? t : 0) * l->vr * 4294967296.0));
            if (l->am > 0) {       /* rough growl: tremolo and jitter */
                float m = rd(t_sine, (uint32_t)((uint64_t)((t > 0 ? t : 0) * l->am * 4294967296.0)));
                a1 *= 0.65f + 0.35f * m; da = (a1 - a) / (float)(BLK - skip); x->amp[k] = a1;
            }
            float tmp[BLK];
            uint32_t p = x->ph[k], inc = phinc(f);
            const float *tab = 0;
            switch (l->wave) {
            case W_SINE: tab = t_sine; break;
            case W_TRI: tab = t_tri; break;
            case W_BOX: tab = t_box; break;
            case W_SAW: case W_PULSE: tab = t_saw[mip_for(f)]; break;
            case W_CHOIR: tab = t_choir[mip_for(f)]; break;
            case W_HORN: tab = t_horn[mip_for(f)]; break;
            default: break;
            }
            if (l->wave == W_NOISE) for (int i = skip; i < BLK; i++) tmp[i] = noise();
            else if (l->wave == W_PULSE) for (int i = skip; i < BLK; i++, p += inc) tmp[i] = (rd(tab, p) - rd(tab, p + 0x40000000u)) * 0.8f;
            else for (int i = skip; i < BLK; i++, p += inc) tmp[i] = rd(tab, p);
            x->ph[k] = p;
            if (l->filt) {
                float c = l->c0 + (l->c1 - l->c0) * u;
                if (c > 8000) c = 8000;
                float w = PI_F * c / SR, g = w * (1 + w * w * 0.3333f + w * w * w * w * 0.1333f);
                float kq = 1.0f / (l->q > 0.5f ? l->q : 0.5f);
                float h1 = 1.0f / (1.0f + g * (g + kq)), h2 = g * h1, h3 = g * h2;
                float s1 = x->s1[k], s2 = x->s2[k];
                for (int i = skip; i < BLK; i++) {
                    float v0 = tmp[i], v3 = v0 - s2, v1 = h1 * s1 + h2 * v3, v2 = s2 + h2 * s1 + h3 * v3;
                    s1 = 2 * v1 - s1; s2 = 2 * v2 - s2;
                    tmp[i] = l->filt == 1 ? v2 : l->filt == 2 ? v0 - kq * v1 - v2 : v1;
                }
                x->s1[k] = s1; x->s2[k] = s2;
            }
            for (int i = skip; i < BLK; i++, a += da) acc[i] += tmp[i] * a;
        }
        x->t += BLK;
        if (!alive) x->id = 0;
    }
    float sd = x->id ? SFX[x->id].send : 0;
    for (int i = 0; i < BLK; i++) {
        x->tail *= 0.97f;          /* declick after a voice is stolen */
        float s = acc[i] + x->tail;
        out[i] += s; send[i] += s * sd;
        x->last = acc[i] + x->tail;
    }
}

static void sfx_start(int id) {
    const Sfx *fx = &SFX[id];
    SfxVoice *pick = 0;
    for (int i = 0; i < NSFX; i++) if (S.sx[i].id == id) { pick = &S.sx[i]; break; }
    if (!pick) for (int i = 0; i < NSFX; i++) if (!S.sx[i].id) { pick = &S.sx[i]; break; }
    if (!pick) {
        for (int i = 0; i < NSFX; i++) {
            SfxVoice *x = &S.sx[i];
            if (x->pri <= fx->pri && (!pick || x->pri < pick->pri || (x->pri == pick->pri && x->age < pick->age))) pick = x;
        }
        if (!pick) return;
    }
    float last = pick->id ? pick->last : 0;
    memset(pick, 0, sizeof *pick);
    pick->id = id; pick->pri = fx->pri; pick->age = ++S.age; pick->tail = last;
}

/* ------------------------------------------------------------------ mix */
static void render_block(float *out) {
    float mus[BLK], msend[BLK], fx[BLK], send[BLK];
    memset(mus, 0, sizeof mus); memset(msend, 0, sizeof msend);
    memset(fx, 0, sizeof fx); memset(send, 0, sizeof send);

    for (int n = 0; n < NSLOT; n++) {
        Player *pl = &S.pl[n];
        if (!pl->track) continue;
        if (!pl->done) {
            pl->wait -= BLK;
            while (pl->wait <= 0 && !pl->done) {
                player_tick(pl);
                pl->wait += pl->spt;
                if (n == S.newest && !pl->done) wolf_tick(pl);
            }
        }
        const float step = (float)BLK / (0.5f * SR);
        if (pl->gain < pl->target) { pl->gain += step; if (pl->gain > pl->target) pl->gain = pl->target; }
        else if (pl->gain > pl->target) { pl->gain -= step; if (pl->gain < 0) pl->gain = 0; }
        float g = pl->gain * (2 - pl->gain) * SONGS[pl->track].gain * TRIM[pl->track];
        for (int c = 0; c < NCH; c++) if (S.solo & (1u << c)) render_voice(&pl->v[c], mus, msend, g);
        if (S.solo & (1u << NCH)) {
            float tmp[BLK]; memset(tmp, 0, sizeof tmp);
            for (int i = 0; i < NDRUM; i++) render_drum(&pl->d[i], tmp, g);
            for (int i = 0; i < BLK; i++) { mus[i] += tmp[i]; msend[i] += tmp[i] * 0.18f; }
        }
        if (pl->target <= 0 && pl->gain <= 0) pl->track = 0;
    }

    /* wolf layer: drone on the bar's root and fifth, plus the low drum */
    {
        const Player *pl = &S.pl[S.newest];
        float want = (S.wolf_on && pl->track && !pl->done) ? 1.0f : 0.0f;
        float g0 = S.wolf_gain, g1 = g0 + (want - g0) * 0.02f;
        if (!pl->track || pl->done) S.wolf_on = 0;
        S.wolf_gain = g1;
        if (g1 > 0.001f) {
            int root = 36 + pl->root_pc; if (root > 43) root -= 12;
            uint32_t i0 = phinc(t_freq[root]), i1 = phinc(t_freq[root] * 1.006f), i2 = phinc(t_freq[root + 7]);
            float a = g0 * pl->gain, da = (g1 * pl->gain - a) / BLK;
            for (int i = 0; i < BLK; i++, a += da) {
                S.wph[0] += i0; S.wph[1] += i1; S.wph[2] += i2;
                float s = (rd(t_saw[2], S.wph[0]) + rd(t_saw[2], S.wph[1])) * 0.075f + rd(t_tri, S.wph[2]) * 0.07f;
                mus[i] += s * a; msend[i] += s * a * 0.1f;
            }
        }
        for (int i = 0; i < 4; i++) render_drum(&S.wd[i], mus, 0.72f);
    }

    for (int i = 0; i < NSFX; i++) render_sfx(&S.sx[i], fx, send, 1.0f);

    float mg0 = S.mvol_cur, mg1 = mg0 + (S.mvol - mg0) * 0.15f, sg0 = S.svol_cur, sg1 = sg0 + (S.svol - sg0) * 0.15f;
    S.mvol_cur = mg1; S.svol_cur = sg1;
    float wet_in[BLK], wet[BLK];
    for (int i = 0; i < BLK; i++) {
        float t = (float)i / BLK, mg = mg0 + (mg1 - mg0) * t, sg = sg0 + (sg1 - sg0) * t;
        out[i] = mus[i] * mg * 0.62f + fx[i] * sg;
        wet_in[i] = (msend[i] * mg * 0.62f + send[i] * sg) * 0.16f + 1e-15f;
        wet[i] = 0;
    }
    for (int c = 0; c < NCOMB; c++) {
        float *b = S.comb[c], lp = S.comb_lp[c]; int k = S.ci[c], n = comb_len[c];
        for (int i = 0; i < BLK; i++) {
            float y = b[k];
            lp += (y - lp) * 0.55f;
            b[k] = wet_in[i] + lp * 0.80f;
            if (++k == n) k = 0;
            wet[i] += y;
        }
        S.ci[c] = k; S.comb_lp[c] = lp;
    }
    for (int i = 0; i < BLK; i++) {
        float x = wet[i], y = S.ap1[S.a1];
        S.ap1[S.a1] = x + y * 0.5f; x = y - x * 0.5f; if (++S.a1 == 556) S.a1 = 0;
        y = S.ap2[S.a2];
        S.ap2[S.a2] = x + y * 0.5f; x = y - x * 0.5f; if (++S.a2 == 341) S.a2 = 0;
        float s = out[i] + x * 0.9f;
        /* DC blocker then soft knee: linear to 0.6, asymptote just under full scale */
        float h = s - S.dc_x + 0.996f * S.dc_y; S.dc_x = s; S.dc_y = h;
        float m = fabsf(h);
        if (m > 0.6f) { float k = (m - 0.6f) / 0.38f; m = 0.6f + 0.38f * k / (1 + k); h = h < 0 ? -m : m; }
        out[i] = h;
    }
}

/* ------------------------------------------------------------------ API */
void audio_init(void) {
    memset(&S, 0, sizeof S);
    rng = 0x2545f491u;
    build_tables();
    S.mvol = S.mvol_cur = 1; S.svol = S.svol_cur = 1;
    S.solo = ~0u;
}

static void music(int m) {
    if (m >= MUS_COUNT || m == S.music) return;
    S.music = m;
    for (int i = 0; i < NSLOT; i++) S.pl[i].target = 0;
    if (!m) return;
    for (int i = 0; i < NSLOT; i++)        /* still fading out: bring it back, don't restart */
        if (S.pl[i].track == m && !S.pl[i].done) { S.pl[i].target = 1; S.newest = i; return; }
    int best = 0;
    for (int i = 0; i < NSLOT; i++) {
        if (!S.pl[i].track) { best = i; break; }
        if (S.pl[i].gain < S.pl[best].gain) best = i;
    }
    player_start(&S.pl[best], m);
    S.pl[best].target = 1;
    S.newest = best;
}

void audio_command(uint8_t kind, uint8_t value) {
    float g = (value > 10 ? 10 : value) / 10.0f;
    switch (kind) {
    case 0: music(value); break;
    case 1: if (value > SFX_NONE && value < SFX_COUNT) sfx_start(value); break;
    case 2: S.mvol = g * sqrtf(g); break;
    case 3: S.svol = g * sqrtf(g); break;
    case 4: S.wolf_want = value != 0; break;
    }
}

void audio_render(int16_t *out, int samples) {
    while (samples > 0) {
        if (!S.left) { render_block(S.buf); S.left = BLK; }
        int n = samples < S.left ? samples : S.left;
        const float *s = S.buf + (BLK - S.left);
        for (int i = 0; i < n; i++) out[i] = (int16_t)(s[i] * 32767.0f);
        out += n; samples -= n; S.left -= n;
    }
}
