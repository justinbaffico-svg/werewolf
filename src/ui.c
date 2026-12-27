/* Screens: title, story panels, dialogue, map, shop, pause; and everything written on them. */
#include "game.h"
#include "world.gen.h"

typedef struct { short id, port; const char *who, *text; } Line;
static const Line lines[] = {
#define RAFE SPR_port_rafe, "Rafe"
#define MERRIN SPR_port_merrin, "Merrin"
#define GODRIC SPR_port_godric, "Godric"
#define TAM SPR_port_tam, "Tam"
#define YSOLDE SPR_port_ysolde, "Ysolde"
#define GUY SPR_port_guy, "Sir Guy"
#define ABBOT SPR_port_abbot, "Abbot Aldous"
#define NONE -1, ""
#define NPCA -1, "Villager"
#define NPCB -1, "Villager"
    /* places */
    {0, MERRIN, "Rafe Holloway. I washed you for burial myself. Sit down before you frighten the hens."},
    {0, RAFE, "Someone took my clothes from the chapel stone. The belt too. Without the belt I cannot choose the hour."},
    {0, MERRIN, "You chose it well enough tonight. But a thing has been killing folk while you lay in the clay. So it was never you."},
    {0, MERRIN, "Sir Guy hunts in the Hollow Wood, east of here. He was paid to bury you. Ask him who paid."},
    {1, RAFE, "Dogs. Tallow. Boiled leather. He knows I am coming."},
    {2, RAFE, "The reeds have gone quiet. Something old is lying in the black water, and it is not afraid of me."},
    {3, RAFE, "Singing. Under the floor. Those are the brothers the abbey said had gone on pilgrimage."},
    {4, RAFE, "The moon has turned. I can smell my own belt on the wind."},
    {5, RAFE, "His bed has not been slept in for a month. There is grey hair on the pillow."},
    /* folk, by how far the tale has gone */
    {10, MERRIN, "The wood lies east. Mind the thorns, only fire shifts them. The charcoal burners always kept a brand lit."},
    {11, MERRIN, "Ysolde? She went into the fen the night they took you. Burn the thorns by the west gate and go down."},
    {12, MERRIN, "Shuck is dead, then. Poor old dog. The Abbot's cellars open off the sluice, up a chimney no man could climb."},
    {13, MERRIN, "That voice of yours would crack a church. Try it on the chapel steps, up past the rooftops."},
    {14, MERRIN, "Five confessions, in five frightened hands. Now all Wintermere will know. Go and finish it, Rafe."},
    {15, GODRIC, "Dead men pay the same as living ones. Let me see that billhook."},
    {16, TAM, "Have you seen my sheep? She is called Bishop. She has a very disappointed face."},
    {17, TAM, "Everyone says there is a wolf about. Nobody ever says what the wolf thinks."},
    {18, NPCA, "They nailed the shutters on the west side. It came from the east."},
    {19, NPCB, "The Abbot blesses our doors each full moon. It is always the blessed doors that are broken in the morning."},
    {20, YSOLDE, "Rafe. Oh, Rafe. I took the clothes. The Abbot swore it would make you only a man."},
    {20, RAFE, "And the belt?"},
    {20, YSOLDE, "He kept the belt. He put it on in front of me, and he laughed, and then he had too many teeth to laugh with."},
    {20, YSOLDE, "Climb the mill. The old millers left something there for people who need to be somewhere else quickly."},
    {21, YSOLDE, "I have written down what I did. If you find the others who will confess, the village will have to listen."},
    {22, MERRIN, "Take this for the road. If you fall, it breaks, and you get up again. Once."},
    /* bosses */
    {50, GUY, "I put you in the ground, Holloway. I tamped it down myself."},
    {50, RAFE, "You dug it shallow."},
    {50, GUY, "The ground was hard and the Abbot pays by the head. Hounds! He is only a man until he is not."},
    {51, RAFE, "Easy, old one. I am not here for your water."},
    {51, NONE, "The Shuck does not know the word easy."},
    {52, NONE, "Forty voices, one throat. DE PROFUNDIS. The bell inside them begins to swing."},
    {53, ABBOT, "The woodward. I had hoped you would stay buried. It was a decent service."},
    {53, RAFE, "You are wearing my belt."},
    {53, ABBOT, "You used it to chase hares! Forty years I prayed for strength. Your wife brought it to me folded in a shirt."},
    {53, ABBOT, "Kneel, Rafe. Or change. It makes no difference to what I will eat."},
    {60, GUY, "The Abbot. It was the Abbot's silver. He said there would be only one wolf when it was over. He did not say which."},
    {60, RAFE, "Go home, Guy. Leave the dogs."},
    {61, RAFE, "Sleep now. Nobody will throw stones at you here."},
    {62, NONE, "The last voice stops. In the quiet, Rafe finds his own is much larger than he left it."},
    /* signs: {J}ump {A}ttack {S}hift {X} special {P}ounce {M}ap */
    {100, -1, "Scratched on a cross", "Billhook, good as new, one owner, deceased. {A} to swing it. Three swings in time hit hardest."},
    {101, -1, "Old marker", "The dead here do not lie still. Hold {J} to jump higher. {M} opens the map."},
    {102, -1, "Old marker", "Press DOWN to drop through a ledge. Up the cleft stands the Moonstone. Below lies the King's Barrow."},
    {103, -1, "Old marker", "On four legs you fit where a man cannot, and you leap further. {S} changes your skin. Light a wayside cross with UP to rest and save."},
    {104, -1, "Nailed board", "ROAD TO THE FEN SHUT. Thorns by order. Anyone with fire to spare is asked to mind his own business."},
    {105, -1, "Well cover", "Barred from below since the brothers went away."},
    {106, -1, "Chapel wall", "The stone above is cracked. A great noise would finish it."},
    {107, -1, "Carved in the oak", "The burners' camp is up over the canopy. They have fire."},
    {108, -1, "Huntsman's mark", "Rotten timber ahead. {P} to go straight through it."},
    {109, -1, "Drowned post", "The Black Pool lies west and down. A ledge too high for one leap. Try the mill first, south and east."},
    {110, -1, "Mason's mark", "No ladder was ever built here. Claws would do: jump at the wall and hold toward it, then jump again."},
    {111, -1, "Cellarer's note", "The gate is worked from the Skull Gallery, west side of the drop."},
    {112, -1, "Bell-ringer's note", "Trapdoor shut. Lever is in the Scriptorium, past the Triforium."},
};
static const struct { const char *name, *desc; } items[IT_COUNT] = {
    {"Billhook", "{A} to swing. Three in a row lands a heavy cut."},
    {"The Wolf", "{S} changes your skin. The wolf runs faster, leaps further, fits small tunnels and feeds on what it kills."},
    {"Firebrand", "{X} as a man throws fire. It burns thorns out of the way. Costs a little moonlight."},
    {"Pounce", "{P} to dash through foes, shots and rotten timber. You cannot be hurt in the middle of it."},
    {"Moonleap", "{J} again in the air to leap off nothing at all, in either skin."},
    {"Claw-climb", "As the wolf, hold toward a wall to cling to it. {J} climbs."},
    {"The Howl", "{X} as the wolf stuns foes and shatters cracked stone. With a FULL moon it starts a Frenzy instead."},
    {"Wolf's Heart", "Your health grows."},
    {"Moon Shard", "You can hold more moonlight."},
    {"A Confession", "One of five, in a shaking hand. Together they would clear your name."},
    {"Saint's Knucklebone", "The billhook bites a quarter deeper."},
    {"Raven's Eye", "You find twice the silver."},
    {"Wolfsbane Pouch", "All wounds are a fifth lighter."},
    {"Tallow Saint", "Kills made as a man also heal you."},
    {"Heavy Purse", "Sixty silver, no questions."},
    {"Merrin's Draught", "Breaks when you fall, and stands you up again."}};
static const char *const hints[] = {"", "FULL MOON: howl to go into a Frenzy", "Merrin's draught breaks. You get up again.", "Somewhere, iron grinds open.", "Rested and saved. Open the map here to travel.", "The belt was never meant for him. Tear it off."};
static const struct { int img; const char *text; } story[4][7] = {
    {{IMG_intro1, "WINTERMERE, 1297. Once a month Rafe Holloway folds his clothes beneath the chapel stone and runs till morning. He has never hurt a soul."},
     {IMG_intro2, "On the Hunter's Moon somebody took the clothes, and with them the wolf-belt that lets him choose his shape."},
     {IMG_intro3, "They found him at dawn. There had been a killing. Nobody asked a second question."},
     {IMG_intro4, "They dug the grave on a cold night, and they dug it shallow."}, {-1, 0}},
    {{IMG_gameover, ""}, {-1, 0}},
    {{IMG_end_a, "The belt burns badly. It smells of forty years of envy. Rafe watches until there is nothing left to wear."},
     {IMG_end_a, "He goes home a man, and only a man. On clear nights he stands at the door a long time. The village says it was the wolf. Nobody asks which."}, {-1, 0}},
    {{IMG_end_a, "Rafe lifts the belt out of the ashes. Merrin reads five confessions aloud on the green, and does not hurry."},
     {IMG_end_b, "Now, one night a month, every door in Wintermere is left open. There is a dish of mutton on the chapel step."},
     {IMG_end_b, "Tam says the wolf brought back his sheep. The sheep has never looked more disappointed."}, {-1, 0}}};

#define C_BONE rgb(232, 220, 190)
#define C_DIM rgb(140, 136, 140)
#define C_RED rgb(200, 48, 40)
#define C_GOLD rgb(240, 180, 84)

#ifdef __linux__
extern void device_sound(u8 kind, u8 value);
#define SOUND device_sound
#else
#define SOUND audio_command
#endif
void snd(int kind, int v) { SOUND((u8)kind, (u8)v); }

static const char *key(char k) {
    static const char *const n[4][7] = {{"B", "Y", "X", "A", "R", "SELECT", "START"}, {"Z", "X", "V", "C", "F", "M", "ENTER"},
                                        {"JUMP", "ATTACK", "the MOON button", "the FLAME button", "POUNCE", "MAP", "PAUSE"}, {"A / Cross", "X / Square", "Y / Triangle", "B / Circle", "RB / R1", "VIEW", "MENU"}};
    const char *o = "JASXPMT", *p = strchr(o, k);
    return n[G.platform & 3][p ? p - o : 0];
}
static const char *expand(const char *s) {
    static char out[400];
    int n = 0;
    while (*s && n < 370) {
        if (*s == '{' && s[1] && s[2] == '}') { for (const char *k = key(s[1]); *k; k++) out[n++] = *k; s += 3; }
        else out[n++] = *s++;
    }
    out[n] = 0;
    return out;
}
static char *num(char *b, int v) { char t[12]; int n = 0; if (!v) t[n++] = '0'; while (v) t[n++] = (char)('0' + v % 10), v /= 10; char *o = b; while (n) *b++ = t[--n]; *b = 0; return o; }
static int yes(void) { return !!(G.press & (B_JUMP | B_START | (G.platform == 0 ? B_SPEC : 0))); }
static int no(void) { return !!(G.press & (B_MAP | B_SHIFT | (G.platform ? B_SPEC : 0))); }
void go(Screen s) { G.screen = s; G.t = 0; G.menu = 0; }
void sfx(int id) { snd(1, id); }
void music(int id) { snd(0, id); }

/* ---- saving ---- */
void save_now(void) { G.s.magic = SAVE_MAGIC; G.s.version = SAVE_VERSION; G.s.size = sizeof(Save); G.saved_dirty = 1; G.has_save = 1; }
static void opts(void) { snd(2, G.s.opt[OPT_MUS]); snd(3, G.s.opt[OPT_SFX]); }
void game_new(void) {
    u8 o[8];
    memcpy(o, G.s.opt, 8);
    memset(&G.s, 0, sizeof G.s);
    memcpy(G.s.opt, o, 8);
    G.s.opt[OPT_DONE] = 0;
    G.s.room = RM_b1; G.s.sx = 9 * TS + 8; G.s.sy = 14 * TS;
    story_start(0);
}
void game_continue(void) {
    player_new();
    G.calm = 70; G.wolf_snd = 0; G.pend = 0;
    G.p.x = G.s.sx; G.p.y = G.s.sy;
    if (G.s.room >= room_count) G.s.room = 0;
    snd(4, 0);
    room_enter(G.s.room, 0);
    G.next_room = -1; G.fade = -14;
    go(S_PLAY);
}
void give_item(int it, int flag) {
    if (flag >= 0) flag_set(flag);
    if (it <= IT_HOWL) G.s.abil |= (u16)(1 << it);
    else if (it == IT_HEART) G.s.hearts++, G.hp = max_hp();
    else if (it == IT_SHARD) G.s.shards++, G.moon = max_moon();
    else if (it == IT_CONF) G.s.confess++;
    else if (it == IT_PURSE) G.s.coins += 60;
    else if (it == IT_VIAL) G.s.vials++;
    else G.s.relics |= (u16)(1 << it);
    G.got = it;
    sfx(SFX_ITEM);
    burst(P_SOUL, G.p.x, G.p.y - 14, 26, 2.4f);
    save_now();
    go(S_GOT);
    if (it == IT_WOLF && !G.p.wolf) { G.p.wolf = 1; snd(4, 1); sfx(SFX_HOWL); }
}

/* ---- talk ---- */
static int line_at(int id, int n) {
    for (int i = 0; i < (int)(sizeof lines / sizeof *lines); i++) if (lines[i].id == id && n-- == 0) return i;
    return -1;
}
void talk(int id) {
    if (line_at(id, 0) < 0) { G.after = 0; return; }
    G.talk_n = id; G.talk_i = 0; G.talk_c = 0;
    go(S_TALK);
}
void talk_npc(int n) {
    int a = G.s.abil;
    if (n == NPC_MERRIN) {
        if (!G.s.vials) { G.s.vials = 1; sfx(SFX_HEART); talk(22); }
        else talk(G.s.confess >= 5 ? 14 : a & A_HOWL ? 13 : a & A_CLAW ? 12 : a & A_POUNCE ? 11 : 10);
    } else if (n == NPC_GODRIC) { G.after = 2; talk(15); }
    else if (n == NPC_TAM) talk(a & A_BRAND ? 17 : 16);
    else if (n == NPC_YSOLDE) talk(a & A_LEAP ? 21 : 20);
    else talk(n == NPC_VILA ? 18 : 19);
}
static void talk_end(void) {
    int a = G.after;
    G.after = 0;
    go(S_PLAY);
    if (a == 1) { G.boss_on = 1; music(MUS_BOSS); sfx(SFX_ROAR); G.boss_t = 0; }
    if (a == 2) go(S_SHOP);
}
void story_start(int id) {
    G.story = id; G.story_i = 0;
    G.wolf_snd = 0; snd(4, 0);
    music(id == 0 ? MUS_TITLE : id == 1 ? MUS_GAMEOVER : MUS_ENDING);
    go(S_STORY);
}

/* ---- stepping ---- */
static int updown(int n) {
    int d = !!(G.press & B_DOWN) - !!(G.press & B_UP);
    if (d) { G.menu = (G.menu + d + n) % n; sfx(SFX_MENU); }
    return d;
}
static int cost(int i) { return i == 0 ? (G.s.billhook >= 3 ? 0 : 50 + 70 * G.s.billhook) : i == 1 ? (G.s.claws >= 3 ? 0 : 60 + 80 * G.s.claws) : i == 2 ? (G.s.vials >= 3 ? 0 : 25) : 0; }
static int shrine_room[24], shrine_n;
static void shrines(void) {
    shrine_n = 0;
    for (int r = 0; r < room_count; r++)
        for (int i = 0; i < rooms[r].nspawn; i++)
            if (rooms[r].spawns[i].kind == K_SHRINE && flag_get(rooms[r].spawns[i].flag)) shrine_room[shrine_n++] = r;
}
static int at_shrine(void) { return G.near_ >= 0 && G.e[G.near_].kind == K_SHRINE; }
static void adjust(int opt, int d) {
    int v = G.s.opt[opt] + d;
    int hi = opt == OPT_MUS || opt == OPT_SFX ? 10 : 1;
    G.s.opt[opt] = (u8)(v < 0 ? (hi == 1 ? 1 : 0) : v > hi ? (hi == 1 ? 0 : hi) : v);
    opts(); sfx(SFX_MENU); G.saved_dirty = G.has_save;
}
void ui_step(void) {
    int lr = !!(G.press & B_RIGHT) - !!(G.press & B_LEFT);
    G.t++;
    switch (G.screen) {
    case S_TITLE:
        if (G.menu2) { /* options / confirm */
            if (G.menu2 == 2) { if (yes()) { if (G.menu) { game_new(); G.menu2 = 0; } else G.menu2 = 0, G.menu = 1; sfx(SFX_SELECT); } else if (no()) G.menu2 = 0; else updown(2); break; }
        }
        updown(G.has_save ? 3 : 2);
        { int m = G.menu + !G.has_save;
          if (m == 2 && (lr || yes())) { adjust(OPT_GENTLE, 1); break; }
          if (yes() && G.t > 10) { sfx(SFX_SELECT); if (m == 0) game_continue(); else if (m == 1) { if (G.has_save) G.menu2 = 2, G.menu = 0; else game_new(); } } }
        break;
    case S_STORY:
        if (G.t > 24 && (yes() || (G.press & B_ATK))) {
            const char *s = story[G.story][G.story_i].text;
            if (G.t < (int)strlen(s) * 2) { G.t = 10000; break; }
            G.t = 0;
            if (G.story == 1 || story[G.story][++G.story_i].img < 0) {
                if (G.story == 0) { game_continue(); G.p.y -= 4; G.p.vy = -4.6f; burst(P_DUST, G.p.x, G.p.y, 24, 2.4f); save_now(); }
                else if (G.story == 1) game_continue();
                else go(S_CREDITS);
            }
        }
        if (G.story == 0 && (G.press & B_MAP)) { G.story_i = 3; G.t = 10000; }
        break;
    case S_TALK: {
        int i = line_at(G.talk_n, G.talk_i), len = (int)strlen(expand(lines[i].text));
        if (G.talk_c < len) { G.talk_c++; if (G.talk_c % 4 == 0) sfx(SFX_TALK); if ((yes() || (G.press & B_ATK)) && G.t > 6) G.talk_c = len; }
        else if (yes() || (G.press & (B_ATK | B_UP))) { G.talk_c = 0; if (line_at(G.talk_n, ++G.talk_i) < 0) talk_end(); }
        break;
    }
    case S_GOT: if (G.t > 45 && (yes() || (G.press & B_ATK))) go(S_PLAY); break;
    case S_DEAD: if (G.t == 1) music(MUS_GAMEOVER); if (G.t > 50 && (yes() || (G.press & B_ATK))) { sfx(SFX_SELECT); game_continue(); } break;
    case S_PAUSE:
        updown(7);
        if (G.press & B_START && G.t > 4) { go(S_PLAY); break; }
        if (no()) { go(S_PLAY); break; }
        if (yes() && (G.menu == 2 || G.menu == 3)) { int o = G.menu == 2 ? OPT_MUS : OPT_SFX; adjust(o, G.s.opt[o] >= 10 ? -10 : 1); break; }
        if (G.menu >= 1 && G.menu <= 5 && G.menu != 1) { static const u8 o[] = {0, 0, OPT_MUS, OPT_SFX, OPT_GENTLE, OPT_SHAKE}; if (lr) adjust(o[G.menu], lr); else if (yes() && G.menu > 3) adjust(o[G.menu], 1); break; }
        if (yes()) { sfx(SFX_SELECT); if (G.menu == 0) go(S_PLAY); else if (G.menu == 1) go(S_MAP); else { save_now(); music(MUS_TITLE); G.menu2 = 0; snd(4, 0); go(S_TITLE); } }
        break;
    case S_MAP:
        if (G.t == 1) { shrines(); G.menu2 = 0; for (int i = 0; i < shrine_n; i++) if (shrine_room[i] == G.room) G.menu2 = i; }
        if (at_shrine() && shrine_n > 1) {
            if (lr) G.menu2 = (G.menu2 + lr + shrine_n) % shrine_n, sfx(SFX_MENU);
            if (yes() && shrine_room[G.menu2] != G.room) {
                const Room *r = &rooms[shrine_room[G.menu2]];
                for (int i = 0; i < r->nspawn; i++) if (r->spawns[i].kind == K_SHRINE) { G.s.room = (u16)shrine_room[G.menu2]; G.s.sx = r->spawns[i].x; G.s.sy = r->spawns[i].y; }
                int hp = G.hp, mo = G.moon;
                sfx(SFX_WARP); save_now(); game_continue(); G.hp = hp; G.moon = mo;
                break;
            }
        }
        if (G.t > 6 && (no() || (yes() && !at_shrine()) || (G.press & (B_START | B_ATK)))) go(S_PLAY);
        break;
    case S_SHOP:
        updown(4);
        if (no() || (yes() && G.menu == 3)) { go(S_PLAY); break; }
        if (yes()) {
            int c = cost(G.menu);
            if (!c || G.s.coins < (u32)c) { sfx(SFX_DENY); break; }
            G.s.coins -= (u32)c;
            if (G.menu == 0) G.s.billhook++; else if (G.menu == 1) G.s.claws++; else G.s.vials++;
            sfx(SFX_ITEM); save_now();
        }
        break;
    case S_CREDITS: if (G.t > 200 && yes()) { music(MUS_TITLE); G.menu2 = 0; go(S_TITLE); } break;
    default:;
    }
}

/* A tap on the picture, in game pixels. Points the menu at that row; returns 1 if the tap should also confirm. */
int ui_tap(int x, int y) {
    int y0, dy = 13, n;
    switch (G.screen) {
    case S_STORY: case S_TALK: case S_GOT: case S_DEAD: case S_CREDITS: return 1;
    case S_MAP: return !at_shrine();
    case S_TITLE: y0 = G.menu2 == 2 ? 177 : 164; n = G.menu2 == 2 || !G.has_save ? 2 : 3; break;
    case S_PAUSE: y0 = 52; n = 7; break;
    case S_SHOP: y0 = 76; dy = 14; n = 4; break;
    default: return 0;
    }
    int r = (y - y0 + 3) / dy;
    if (y < y0 - 3 || r >= n || x < VW / 2 - 105 || x > VW / 2 + 110) return 0;
    G.menu = r;
    return 1;
}

/* ---- drawing ---- */
void hud_draw(void) {
    int w = 40 + max_hp() / 4, hp = G.hp * (w - 2) / max_hp(), mw = 30 + max_moon() / 3;
    if (w > 118) w = 118, hp = G.hp * 116 / max_hp();
    static float ghost;
    if (ghost > (float)hp) ghost -= .6f; else ghost = (float)hp;
    rect(25, 8, w + 2, 8, rgb(8, 8, 14)); rect(26, 9, w, 6, rgb(52, 16, 22));
    rect(27, 10, (int)ghost, 4, rgb(232, 200, 160));
    rect(27, 10, hp, 4, rgb(186, 32, 34)); rect(27, 10, hp, 1, rgb(240, 104, 82));
    int m = G.moon * (mw - 2) / max_moon(), full = G.moon >= max_moon() || G.frenzy;
    rect(25, 18, mw + 2, 5, rgb(8, 8, 14)); rect(26, 19, mw, 3, rgb(26, 32, 54));
    rect(27, 19, m, 3, G.frenzy ? rgb(240, 70, 40) : full && G.tick / 8 % 2 ? rgb(255, 255, 236) : rgb(140, 178, 224));
    /* the medallion shows which skin he is in */
    for (int y = -9; y <= 9; y++) for (int x = -9; x <= 9; x++) { int d = x * x + y * y; if (d < 88) pset(14 + x, 15 + y, d > 66 ? rgb(180, 164, 134) : d > 58 ? rgb(16, 16, 26) : G.p.wolf ? rgb(74, 20, 24) : rgb(32, 40, 62)); }
    if (G.p.wolf) { for (int s = -1; s <= 1; s += 2) { for (int k = 0; k < 4; k++) rect(14 + s * (4 - k / 2) - (s < 0), 9 + k, 2, 1, rgb(200, 210, 220)); rect(14 + s * 3 - 1, 14, 2, 1, rgb(255, 200, 80)); } rect(11, 12, 7, 5, rgb(120, 132, 154)); rect(12, 17, 5, 3, rgb(170, 180, 194)); rect(12, 14, 2, 1, rgb(255, 200, 80)); rect(15, 14, 2, 1, rgb(255, 200, 80)); rect(13, 19, 3, 1, rgb(20, 14, 20)); }
    else { rect(11, 9, 7, 3, rgb(82, 48, 36)); rect(11, 12, 7, 6, rgb(214, 166, 126)); rect(12, 14, 1, 1, rgb(20, 14, 20)); rect(16, 14, 1, 1, rgb(20, 14, 20)); rect(11, 17, 7, 3, rgb(82, 48, 36)); }
    for (int i = 0; i < G.s.vials; i++) { rect(27 + i * 7, 26, 4, 5, rgb(150, 34, 40)); rect(28 + i * 7, 25, 2, 1, rgb(230, 220, 190)); pset(28 + i * 7, 27, rgb(255, 170, 150)); }
    char b[24];
    if (G.coin_show) { spr_s(SPR_item_coin, 0, VW - 14, 13, 0, 0, 0); num(b, (int)G.s.coins); text(VW - 24 - text_w(b, 1), 10, b, C_GOLD, 1); }
    if (G.lvl_t) { char q[24] = "LEVEL "; num(q + 6, G.s.level + 1); text_c((int)G.p.x - camx, (int)G.p.y - 50 - camy - (110 - G.lvl_t) / 6, q, C_GOLD, 1); }
    if (G.boss_on && G.boss >= 0) {
        Ent *e = &G.e[G.boss];
        int bw = VW - 80, f = bw * (e->hp > 0 ? e->hp : 0) / e->maxhp;
        text(40, VH - 25, boss_names[e->type == BOSS_ABBOT && e->a ? 4 : e->type], C_BONE, 1);
        rect(39, VH - 15, bw + 2, 7, rgb(8, 8, 14)); rect(40, VH - 14, bw, 5, rgb(48, 14, 20)); rect(40, VH - 14, f, 5, rgb(168, 26, 30)); rect(40, VH - 14, f, 1, rgb(236, 104, 78));
    } else if (G.area_t && G.screen == S_PLAY) {
        int a = G.area_t > 140 ? (170 - G.area_t) * 8 : G.area_t < 40 ? G.area_t * 6 : 240;
        int y = 54, tw = text_w(rooms[G.room].name, 2);
        blend(VW / 2 - tw / 2 - 14, y - 7, tw + 28, 28, rgb(6, 6, 12), a * 5 / 8);
        if (a > 90) { text_c(VW / 2, y, rooms[G.room].name, C_BONE, 2); rect(VW / 2 - tw / 2, y + 19, tw, 1, C_RED); }
    }
    if (G.hint_t && !G.boss_on) { const char *h = hints[G.hint]; int tw = text_w(h, 1); blend(VW / 2 - tw / 2 - 6, VH - 24, tw + 12, 14, rgb(6, 6, 12), 190); text_c(VW / 2, VH - 21, h, C_BONE, 1); }
    if (G.near_ >= 0 && G.screen == S_PLAY) {
        Ent *e = &G.e[G.near_];
        const char *s = e->kind == K_NPC ? "UP: talk" : e->kind == K_SIGN ? "UP: read" : e->kind == K_LEVER ? "UP: pull" : "UP: rest";
        int x = (int)e->x - camx, y = (int)e->y - 62 - camy, tw = text_w(s, 1);
        blend(x - tw / 2 - 4, y - 3, tw + 8, 13, rgb(6, 6, 12), 200); text_c(x, y, s, C_GOLD, 1);
    }
}
static void row(int x, int y, int sel, const char *s, const char *v, u32 c) {
    if (sel) { rect(x - 9, y + 2, 4, 3, C_RED); pset(x - 5, y + 3, C_RED); }
    text(x, y, s, sel ? C_BONE : c, 1);
    if (v) text(x + 112, y, v, sel ? C_GOLD : c, 1);
}
static void map_draw(void) {
    static const u8 col[6][3] = {{74, 84, 112}, {150, 106, 62}, {52, 92, 70}, {52, 104, 112}, {104, 90, 112}, {144, 128, 120}};
    int cw = 13, ch = 11, ox = VW / 2 - 21 * cw / 2, oy = 34 - 2 * ch;
    blend(0, 0, VW, VH, rgb(7, 7, 13), 236);
    text_c(VW / 2, 8, "WINTERMERE", C_BONE, 2);
    for (int r = 0; r < room_count; r++) {
        const Room *m = &rooms[r];
        for (int j = 0; j < m->h; j++)
            for (int i = 0; i < m->w; i++) {
                int k = (m->cy + j) * WORLD_W + m->cx + i, x = ox + (m->cx + i) * cw, y = oy + (m->cy + j) * ch;
                if (!(G.s.seen[k >> 3] >> (k & 7) & 1)) continue;
                const u8 *c = col[m->biome];
                rect(x, y, cw, ch, rgb(c[0], c[1], c[2]));
                u32 e = rgb(224, 214, 186);
                const char *t = m->tiles;
                int W = m->w * CELL_W, H = m->h * CELL_H;
                if (!i) { rect(x, y, 1, ch, e); if (!is_solid(t[(j * 15 + 11) * W])) rect(x, y + 4, 1, 4, rgb(c[0], c[1], c[2])); }
                if (i == m->w - 1) { rect(x + cw - 1, y, 1, ch, e); if (!is_solid(t[(j * 15 + 11) * W + W - 1])) rect(x + cw - 1, y + 4, 1, 4, rgb(c[0], c[1], c[2])); }
                if (!j) { rect(x, y, cw, 1, e); if (!is_solid(t[i * 20 + 9])) rect(x + 4, y, 5, 1, rgb(c[0], c[1], c[2])); }
                if (j == m->h - 1) { rect(x, y + ch - 1, cw, 1, e); if (!is_solid(t[(H - 1) * W + i * 20 + 9])) rect(x + 4, y + ch - 1, 5, 1, rgb(c[0], c[1], c[2])); }
            }
        for (int i = 0; i < m->nspawn; i++) {
            const Spawn *s = &m->spawns[i];
            int cx = m->cx + s->x / 320, cy = m->cy + (s->y - 1) / 240, k = cy * WORLD_W + cx, x = ox + cx * cw + cw / 2, y = oy + cy * ch + ch / 2;
            if (!(G.s.seen[k >> 3] >> (k & 7) & 1)) continue;
            if (s->kind == K_SHRINE) { rect(x - 1, y - 3, 2, 6, C_GOLD); rect(x - 3, y - 1, 6, 2, C_GOLD); }
            if (s->kind == K_ITEM && !flag_get(s->flag) && (s->cond < 0 || flag_get(s->cond))) rect(x - 1, y - 1, 3, 3, rgb(120, 210, 230));
            if (s->kind == K_BOSS && !flag_get(s->flag)) rect(x - 2, y - 1, 5, 3, C_RED);
        }
    }
    int px = ox + rooms[G.room].cx * cw + (int)(G.p.x * (float)cw / 320.f), py = oy + rooms[G.room].cy * ch + (int)((G.p.y - 8) * (float)ch / 240.f);
    if (G.tick / 10 % 3) { rect(px - 2, py - 2, 5, 5, rgb(10, 8, 14)); rect(px - 1, py - 1, 3, 3, rgb(255, 255, 240)); }
    char b[64];
    int trav = at_shrine() && shrine_n > 1 && G.t > 1;
    if (trav) {
        const Room *m = &rooms[shrine_room[G.menu2]];
        for (int i = 0; i < m->nspawn; i++) if (m->spawns[i].kind == K_SHRINE) { int x = ox + m->cx * cw + m->spawns[i].x * cw / 320, y = oy + m->cy * ch + m->spawns[i].y * ch / 240 - 5; u32 c = G.tick / 8 % 2 ? C_RED : C_BONE; rect(x - 6, y - 6, 13, 1, c); rect(x - 6, y + 6, 13, 1, c); rect(x - 6, y - 6, 1, 13, c); rect(x + 6, y - 6, 1, 13, c); }
        text_c(VW / 2, VH - 34, m->name, C_GOLD, 1);
        text_c(VW / 2, VH - 22, "LEFT / RIGHT: choose    confirm: travel", C_DIM, 1);
    } else {
        text_c(VW / 2, VH - 34, rooms[G.room].name, C_GOLD, 1);
        text_c(VW / 2, VH - 22, "gold: cross   blue: left behind   red: danger", C_DIM, 1);
    }
    memcpy(b, "Confessions ", 12); num(b + 12, G.s.confess); strcat(b, "/5"); text(10, VH - 11, b, C_BONE, 1);
    memcpy(b, "Hearts ", 7); num(b + 7, G.s.hearts); strcat(b, "/6"); text_c(VW / 2, VH - 11, b, C_BONE, 1);
    memcpy(b, "Shards ", 7); num(b + 7, G.s.shards); strcat(b, "/4"); text(VW - 10 - text_w(b, 1), VH - 11, b, C_BONE, 1);
}
static void title_draw(void) {
    int sx = (432 - VW) / 2;
    image_draw(IMG_TITLE, -sx, 0);
    int full = G.s.opt[OPT_DONE] ? 5 : 4;
    camx = camy = 0;
    float my = 84 + sinf((float)G.tick * .008f) * 2;
    for (int r = 0; r < 3; r++) glow((float)VW / 2, my, 96.f + (float)r * 22, full == 5 ? 190 : 100, full == 5 ? 40 : 124, full == 5 ? 30 : 166, 30);
    spr_big(SPR_moon, full, VW / 2, (int)my, 2);
    for (int y = 130; y < VH; y += 2) blend(0, y, VW, 2, rgb(110, 128, 160), (int)(20 + 14 * sinf((float)y * .08f + (float)G.tick * .014f)));
    { int hx = VW - (VW > 380 ? 116 : 62); spr_s(G.tick % 420 < 90 ? SPR_wolf_howl : SPR_wolf_idle, G.tick / (G.tick % 420 < 90 ? 6 : 10), hx, 206, 1, FX_SHADE, rgb(8, 10, 22)); }
    image_draw(IMG_LOGO, VW / 2 - img_info[IMG_LOGO].w / 2, 42);
    blend(VW / 2 - 62, 42 + img_info[IMG_LOGO].h - 1, 124, 14, rgb(8, 8, 16), 200);
    text_c(VW / 2, 42 + img_info[IMG_LOGO].h + 2, "THE WINTERMERE CURSE", C_BONE, 1);
    int y = 164, x = VW / 2 - 66;
    panel(x - 18, y - 9, 168, 54);
    if (G.menu2 == 2) {
        text(x - 6, y - 1, "Bury the old story?", C_RED, 1);
        row(x, y + 13, G.menu == 0, "Keep it", 0, C_DIM); row(x, y + 26, G.menu == 1, "Begin again", 0, C_DIM);
    } else {
        int m = 0;
        if (G.has_save) row(x, y + 13 * m, G.menu == m, "Continue", 0, C_DIM), m++;
        row(x, y + 13 * m, G.menu == m, "New game", 0, C_DIM); m++;
        row(x, y + 13 * m, G.menu == m, "Difficulty", G.s.opt[OPT_GENTLE] ? "Gentle" : "Cursed", C_DIM);
    }
    text_c(VW / 2, VH - 14, "An old tale, freely told. Justin Baffico, 2026", rgb(120, 122, 136), 1);
}
void ui_draw(void) {
    char b[16];
    switch (G.screen) {
    case S_TITLE: title_draw(); break;
    case S_STORY: {
        rect(0, 0, VW, VH, rgb(9, 8, 13));
        int i = G.story_i;
        if (story[G.story][i].img < 0) break;
        image_draw(story[G.story][i].img, VW / 2 - 160, 0);
        blend(0, VH - 54, VW, 54, rgb(9, 8, 13), 236); rect(0, VH - 54, VW, 1, C_RED);
        text_wrap(VW / 2 - 148, VH - 47, 296, story[G.story][i].text, C_BONE, G.t / 2, 1);
        if (G.t < 20) blend(0, 0, VW, VH, rgb(9, 8, 13), 256 - G.t * 12);
        else if (G.t > (int)strlen(story[G.story][i].text) * 2 && G.tick / 20 % 2) rect(VW / 2 + 146, VH - 9, 5, 3, C_RED);
        break;
    }
    case S_TALK: {
        int i = line_at(G.talk_n, G.talk_i);
        if (i < 0) break;
        const Line *l = &lines[i];
        int w = VW - 20 > 340 ? 340 : VW - 20, x = VW / 2 - w / 2, y = G.p.y - (float)camy > 150 ? 12 : VH - 72, tx = x + 10;
        y = 12;
        panel(x, y, w, 60);
        if (l->port >= 0) { spr_s(l->port, 0, x + 6, y + 6, 0, 0, 0); tx = x + 62; }
        text(tx, y + 7, l->who, C_GOLD, 1);
        text_wrap(tx, y + 19, x + w - tx - 10, expand(l->text), C_BONE, G.talk_c, 1);
        if (G.talk_c >= (int)strlen(expand(l->text)) && G.tick / 16 % 2) rect(x + w - 12, y + 51, 5, 3, C_RED);
        break;
    }
    case S_GOT: {
        blend(0, 0, VW, VH, rgb(6, 6, 12), G.t < 20 ? G.t * 8 : 160);
        if (G.t < 12) break;
        int w = 250, x = VW / 2 - 125, y = 70;
        panel(x, y, w, 88);
        text_c(VW / 2, y + 12, items[G.got].name, C_GOLD, 2);
        rect(x + 40, y + 31, w - 80, 1, C_RED);
        text_wrap(x + 16, y + 38, w - 32, expand(items[G.got].desc), C_BONE, 999, 1);
        if (G.t > 45 && G.tick / 16 % 2) rect(x + w - 14, y + 78, 5, 3, C_RED);
        break;
    }
    case S_DEAD:
        rect(0, 0, VW, VH, rgb(9, 8, 13));
        image_draw(IMG_gameover, VW / 2 - 160, 0);
        blend(0, VH - 54, VW, 54, rgb(9, 8, 13), 236); rect(0, VH - 54, VW, 1, C_RED);
        text_c(VW / 2, VH - 42, "THEY NAILED UP THE PELT", C_RED, 2);
        text_c(VW / 2, VH - 19, "But the moon comes back. So does he.", C_BONE, 1);
        if (G.t < 30) blend(0, 0, VW, VH, rgb(9, 8, 13), 256 - G.t * 8);
        break;
    case S_PAUSE: {
        blend(0, 0, VW, VH, rgb(6, 6, 12), 150);
        int x = VW / 2 - 78, y = 28;
        panel(x - 22, y, 200, 184);
        text_c(VW / 2, y + 8, "THE ROAD WAITS", C_BONE, 1);
        static const char *const n[] = {"Resume", "Map", "Music", "Sounds", "Difficulty", "Screen shake", "Save and quit"};
        for (int i = 0; i < 7; i++) row(x, y + 24 + i * 13, G.menu == i, n[i], i == 2 ? num(b, G.s.opt[OPT_MUS]) : i == 3 ? num(b, G.s.opt[OPT_SFX]) : i == 4 ? (G.s.opt[OPT_GENTLE] ? "Gentle" : "Cursed") : i == 5 ? (G.s.opt[OPT_SHAKE] ? "Off" : "On") : 0, C_DIM);
        rect(x - 10, y + 119, 176, 1, C_RED);
        char q[64] = "Level "; num(q + 6, G.s.level + 1); strcat(q, "   Silver "); num(q + strlen(q), (int)G.s.coins); strcat(q, "   Slain "); num(q + strlen(q), (int)G.s.kills);
        text(x - 8, y + 126, q, C_BONE, 1);
        int k = 0;
        static const short ic[] = {SPR_item_billhook, SPR_item_wolf, SPR_item_brand, SPR_item_pounce, SPR_item_leap, SPR_item_claw, SPR_item_howl};
        for (int i = 0; i < 7; i++) if (G.s.abil >> i & 1) spr_s(ic[i], 0, x + 2 + 24 * k++, y + 147, 0, 0, 0);
        q[0] = 0;
        for (int i = IT_BONE; i <= IT_SAINT; i++) if (G.s.relics >> i & 1) { if (q[0]) strcat(q, ", "); strncat(q, i == IT_BONE ? "Knucklebone" : i == IT_RAVEN ? "Raven" : i == IT_BANE ? "Bane" : "Saint", 16); }
        text(x - 8, y + 165, q[0] ? q : "No relics yet", C_DIM, 1);
        break;
    }
    case S_MAP: map_draw(); break;
    case S_SHOP: {
        int x = VW / 2 - 78, y = 48;
        panel(x - 22, y, 212, 116);
        text(x - 8, y + 9, "GODRIC'S FORGE", C_GOLD, 1); num(b, (int)G.s.coins); text(x + 160 - text_w(b, 1), y + 9, b, C_GOLD, 1); spr_s(SPR_item_coin, 0, x + 168, y + 12, 0, 0, 0);
        static const char *const n[] = {"Whet the billhook", "File the claws", "Merrin's draught", "Leave"};
        for (int i = 0; i < 4; i++) { int c = cost(i); row(x, y + 28 + i * 14, G.menu == i, n[i], i == 3 ? 0 : c ? num(b, c) : "enough", c && G.s.coins >= (u32)c ? rgb(180, 172, 160) : C_DIM); }
        static const char *const d[] = {"+5 to every cut you make as a man.", "\"For the dog,\" says Godric. +5 as the wolf.", "Breaks when you fall. You get up.", "Mind how you go."};
        text(x - 8, y + 96, d[G.menu], C_BONE, 1);
        break;
    }
    case S_CREDITS: {
        rect(0, 0, VW, VH, rgb(9, 8, 13));
        spr_s(SPR_moon, 4, VW / 2, 52, 0, 0, 0);
        text_c(VW / 2, 104, G.story == 3 ? "THE DOORS STAND OPEN" : "ONLY A MAN", C_BONE, 2);
        char q[80] = "Time "; int mins = (int)(G.s.ticks / 3600); num(q + 5, mins); strcat(q, " min   Slain "); num(q + strlen(q), (int)G.s.kills); strcat(q, "   Buried "); num(q + strlen(q), (int)G.s.deaths);
        text_c(VW / 2, 130, q, C_GOLD, 1);
        text_c(VW / 2, 154, "Made by Justin Baffico with Claude Code", C_BONE, 1);
        text_c(VW / 2, 168, "After the lay of Bisclavret, written down about 1170", C_DIM, 1);
        text_c(VW / 2, 182, G.story == 3 ? "Thank you for playing." : "Five confessions would tell a kinder story.", C_DIM, 1);
        if (G.t > 200 && G.tick / 20 % 2) rect(VW / 2 - 2, 206, 5, 3, C_RED);
        break;
    }
    default:;
    }
}
