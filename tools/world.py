"""The world of Wintermere: every room, written as carve/fill commands and compiled to src/world.gen.h.

Units are 16 px tiles. A map cell is 20x15 tiles. Side exits are 3 tiles high (rows 9-11 of a cell),
up/down exits are 4 wide (columns 8-11). Neighbouring rooms must open onto each other; the build checks it.
y of anything that stands is the row of the floor tile it stands on.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BARROW, VILLAGE, WOOD, FEN, CRYPT, ABBEY = range(6)
MUS = ["MUS_BARROW", "MUS_VILLAGE", "MUS_WOOD", "MUS_FEN", "MUS_CRYPT", "MUS_ABBEY"]
rooms, flags = [], {}


def flag(name):
    return flags.setdefault(name, len(flags))


class Room:
    def __init__(s, id, name, biome, cx, cy, w=1, h=1, moon=0, dark=None, indoor=None, music=None, hall=True):
        s.id, s.name, s.biome, s.cx, s.cy, s.cw, s.ch, s.moon = id, name, biome, cx, cy, w, h, moon
        s.W, s.H = w * 20, h * 15
        s.dark = {BARROW: .84, VILLAGE: .92, WOOD: .82, FEN: .84, CRYPT: .7, ABBEY: .84}[biome] if dark is None else dark
        s.bg = "." if (biome == CRYPT if indoor is None else indoor) else " "
        s.music = music or MUS[biome]
        s.t = [["#"] * s.W for _ in range(s.H)]
        s.spawns, s.bars, s.nflag = [], [], 0
        rooms.append(s)
        if hall:
            s.c(1, 2, s.W - 2, s.H - 5)

    def _f(s, x, y, w, h, ch):
        for j in range(y, y + h):
            for i in range(x, x + w):
                assert 0 <= i < s.W and 0 <= j < s.H, (s.id, i, j)
                s.t[j][i] = ch
        return s

    def c(s, x, y, w, h, bg=None): return s._f(x, y, w, h, bg or s.bg)
    def f(s, x, y, w, h=None): return s._f(x, y, w, s.H - y if h is None else h, "#")
    def p(s, x, y, w): return s._f(x, y, w, 1, "-")
    def spikes(s, x, y, w): return s._f(x, y, w, 1, "^")
    def water(s, x, y, w, h): return s._f(x, y, w, h, "~")
    def L(s, r=0): return s.c(0, r * 15 + 9, 1, 3)
    def R(s, r=0): return s.c(s.W - 1, r * 15 + 9, 1, 3)
    def U(s, c=0): return s.c(c * 20 + 8, 0, 4, 2)
    def D(s, c=0): return s.c(c * 20 + 8, s.H - 3, 4, 2).p(c * 20 + 8, s.H - 1, 4)

    def bar(s, kind, x, y, w, h, fl=None):
        """Barrier: T thorns, C cracked stone, W timber, G gate (opened by flag fl)."""
        s.nflag += 1
        s.bars.append((kind, x, y, w, h, flag(fl or f"{s.id}_{kind}{s.nflag}")))
        return s._f(x, y, w, h, kind)

    def put(s, kind, x, y, arg="0", fl=-1, cond=-1):
        s.spawns.append((kind, int(x * 16 + 8), int(y * 16), arg, flag(fl) if isinstance(fl, str) else fl, flag(cond) if isinstance(cond, str) else cond))
        return s

    def prop(s, name, x, y): return s.put("K_PROP", x, y, "SPR_prop_" + name)
    def propf(s, name, x, y): return s.put("K_PROPF", x, y, "SPR_prop_" + name)  # mirrored
    def foe(s, kind, *at):
        for x, y in at:
            s.put("K_FOE", x, y, "F_" + kind)
        return s
    def item(s, it, x, y, cond=-1): return s.put("K_ITEM", x, y, "IT_" + it, f"{s.id}_{it}", cond)
    def shrine(s, x, y): return s.put("K_SHRINE", x, y, "0", f"{s.id}_shrine")
    def lever(s, x, y, fl): return s.put("K_LEVER", x, y, "0", fl)
    def npc(s, who, x, y): return s.put("K_NPC", x, y, "NPC_" + who)
    def sign(s, n, x, y): return s.put("K_SIGN", x, y, str(n))
    def talk(s, n, x): return s.put("K_TALK", x, 12, str(n), f"talk{n}")
    def boss(s, who, x, y): return s.put("K_BOSS", x, y, "BOSS_" + who, "boss_" + who)
    def pots(s, *at):
        for x, y in at:
            s.put("K_POT", x, y)
        return s


def prop(name): return "SPR_prop_" + name


# ============================================================ I. THE BARROWS
r = Room("b1", "A Shallow Grave", BARROW, 0, 10, 2, moon=4).R()
r.f(1, 8, 2).f(3, 10, 2).c(8, 12, 3, 2).f(15, 11, 7).f(17, 10, 4).f(30, 11, 5)
r.prop("cross_a", 5, 12).prop("cross_b", 13, 12).prop("yew", 26, 12).prop("cross_a", 32, 11).prop("grave_open", 9, 14)
r.item("BILL", 19, 10).sign(0, 24, 12).pots((34, 11), (36, 12))

r = Room("b2", "Potter's Field", BARROW, 2, 10, 2, moon=4).L().R()
r.f(8, 11, 6).f(10, 10, 3).p(16, 9, 4).p(21, 7, 4).f(26, 10, 6).c(33, 12, 3, 1)
r.prop("cross_b", 4, 12).prop("cross_a", 11, 10).prop("lychgate", 18, 12).prop("cross_b", 29, 10).prop("yew", 23, 12)
r.foe("REVENANT", (15, 12), (28, 10), (37, 12)).foe("CROW", (22, 7)).pots((9, 11), (24, 7), (38, 12)).sign(1, 6, 12)

r = Room("b3", "The Cleft", BARROW, 4, 9, 1, 2, moon=4).L(1).R(0).R(1).D(0)
r.f(1, 2, 3, 15).f(14, 12, 6, 14).p(9, 24, 3).p(5, 21, 4).p(10, 18, 4).p(4, 16, 4).p(9, 13, 5)
r.prop("cross_b", 16, 12).foe("CROW", (6, 21), (12, 18)).foe("REVENANT", (16, 12)).sign(2, 5, 27).pots((2, 27))

r = Room("b4", "Moonstone Hill", BARROW, 5, 9, 2, moon=4).L()
r.f(8, 11, 31).f(14, 10, 25).f(18, 9, 21).f(22, 8, 17).f(26, 7, 13).p(14, 3, 4)
r.prop("standing_stone", 32, 7).prop("cross_a", 11, 11).prop("yew", 21, 9).item("WOLF", 30, 7).item("HEART", 15.5, 3).foe("REVENANT", (12, 11), (19, 9))

r = Room("b5", "Barrow Mound", BARROW, 5, 10, 2, moon=4).R().c(0, 11, 1, 1)
r.f(6, 2, 9, 9).c(18, 12, 5, 2).spikes(18, 13, 5).f(25, 11, 4).p(26, 8, 3)
r.shrine(33, 12).prop("cross_a", 24, 12).prop("cross_b", 36, 12).foe("REVENANT", (16, 12), (27, 11)).foe("CROW", (27, 8)).pots((38, 12)).sign(3, 3, 12)

r = Room("b6", "The King's Barrow", BARROW, 4, 11, 2, indoor=True, dark=.78, music="MUS_CRYPT").U(0)
r.p(5, 9, 4).p(12, 6, 3).p(7, 3, 6).f(17, 2, 3, 7).bar("W", 17, 9, 2, 3).f(28, 10, 8)
r.prop("candles", 4, 12).prop("candles", 29, 10).prop("candles", 23, 12).prop("tomb", 32, 10).prop("skullpile", 37, 12).item("BONE", 32, 10).foe("REVENANT", (12, 12), (24, 12), (30, 10)).pots((3, 12), (22, 12), (23, 12), (37, 12))

# ============================================================ II. WINTERMERE
r = Room("v1", "Wintermere Gate", VILLAGE, 7, 10, moon=4).L().R().D(0).bar("T", 8, 12, 4, 1)
r.prop("gibbet", 4, 12).prop("lantern", 15, 12).prop("cart", 16, 12).foe("PEASANT", (14, 12)).sign(4, 6, 12)

r = Room("v2", "Wintermere Green", VILLAGE, 8, 10, 3, moon=4, dark=.92).L().R().U(1).D(1).bar("G", 28, 12, 4, 1, "well_gate")
r.p(20, 10, 3).p(22, 6, 5).p(27, 3, 6)
r.prop("house_a", 14, 12).prop("house_b", 40, 12).prop("cart", 21, 12).prop("lantern", 5, 12).prop("lantern", 34, 12).prop("lantern", 53, 12).prop("house_a", 54, 12)
r.shrine(7, 12).npc("MERRIN", 17, 12).npc("VILA", 11, 12).npc("TAM", 35, 12).npc("GODRIC", 44, 12).npc("VILB", 50, 12).talk(0, 9).sign(5, 25, 12)

r = Room("v3", "East Road", VILLAGE, 11, 10, moon=4).L().R()
r.f(7, 11, 5).prop("gibbet", 13, 12).prop("sign", 4, 12).foe("PEASANT", (9, 11), (16, 12)).foe("HOUND", (13, 12)).pots((17, 12))

r = Room("v4", "Rooftops", VILLAGE, 8, 9, 3, moon=4).D(1).R()
r.c(1, 12, 27, 3).f(1, 12, 8).f(12, 11, 7).f(22, 12, 6).c(32, 12, 25, 1).f(34, 11, 8).f(46, 12, 13).p(9, 8, 3).p(3, 5, 4).p(42, 8, 3)
r.f(9, 14, 13).spikes(9, 13, 3).spikes(19, 13, 3).f(42, 13, 4)
r.item("SHARD", 4.5, 5).item("CONF", 2, 12).foe("CROW", (10, 8), (36, 11), (43, 8)).foe("BOWMAN", (15, 11), (39, 11)).foe("PEASANT", (50, 12)).pots((5, 5), (52, 12), (17, 11))

r = Room("v5", "Chapel Steps", VILLAGE, 11, 8, 1, 2, moon=4).L(1).R(0)
r.f(1, 14, 18, 2).bar("C", 8, 14, 4, 2).p(3, 23, 4).p(12, 20, 5).p(5, 18, 4).p(14, 11, 0 or 1)
r.prop("statue", 15, 27).prop("statue", 4, 14).foe("GARGOYLE", (15, 20)).pots((17, 27)).sign(6, 6, 27)
r.f(12, 12, 8, 2)

# ============================================================ III. THE HOLLOW WOOD
r = Room("w1", "The Hollow Wood", WOOD, 12, 10, 2, moon=4).L().R().D(1)
r.f(7, 11, 6).f(9, 10, 3).p(15, 9, 4).p(20, 7, 4).f(33, 10, 5)
r.prop("oak_a", 5, 12).prop("oak_b", 24, 12).prop("stump", 16, 12).prop("charm", 21, 2).foe("HOUND", (14, 12), (25, 12)).foe("BOWMAN", (35, 10)).foe("CROW", (21, 7)).pots((17, 9), (38, 12))

r = Room("w2", "Split Oak", WOOD, 14, 9, 1, 2, moon=4).L(1).R(0).R(1).bar("T", 16, 24, 2, 3)
r.f(16, 12, 4, 12).p(10, 24, 4).p(4, 21, 5).p(11, 18, 4).p(4, 15, 5).p(10, 12, 6)
r.prop("oak_a", 7, 27).foe("CROW", (12, 18), (6, 15)).foe("HOUND", (12, 27)).pots((2, 27), (12, 12)).sign(7, 5, 27)

r = Room("w3", "The Canopy", WOOD, 15, 9, 2, moon=4).L().R()
r.c(6, 12, 27, 2).spikes(6, 13, 27).p(6, 11, 3).p(11, 9, 4).p(17, 10, 4).p(23, 8, 4).p(29, 10, 4).p(17, 5, 4).f(1, 2, 5, 3).p(10, 4, 3)
r.prop("charm", 14, 2).prop("charm", 27, 2).foe("BOWMAN", (24.5, 8)).foe("CROW", (12, 9), (30, 10), (18, 5)).item("CONF", 11, 4).foe("HOUND", (34, 12)).pots((19, 5))

r = Room("w4", "The Roots", WOOD, 15, 10, 2, indoor=True, dark=.86).L().R()
r.f(8, 2, 5, 9).f(18, 11, 6).f(20, 10, 4).f(28, 2, 6, 9).c(28, 5, 5, 3).p(24, 7, 4)
r.prop("lantern", 6, 12).prop("candles", 27, 12).prop("candles", 36, 12).item("HEART", 31, 8).foe("LEECH", (10, 12), (15, 12), (30, 12)).foe("REVENANT", (21, 10), (26, 12)).pots((29, 8), (37, 12))

r = Room("w5", "The Fallen King", WOOD, 17, 9, 1, 2, moon=4).L(0).L(1).R(0).R(1).bar("T", 16, 24, 2, 3)
r.f(1, 12, 5, 2).f(14, 12, 5, 2).f(16, 14, 3, 10).f(1, 14, 2, 10).p(6, 12, 8).p(8, 15, 5).p(4, 18, 4).p(11, 21, 4).p(5, 24, 5)
r.prop("oak_b", 10, 27).foe("BOWMAN", (12, 21)).foe("HOUND", (12, 27)).foe("CROW", (6, 18)).pots((3, 27))

r = Room("w6", "Charcoal Camp", WOOD, 18, 9, 2, moon=4, dark=.8).L()
r.f(10, 11, 6).f(24, 10, 14).f(27, 9, 11).p(17, 8, 5)
r.prop("lantern", 26, 10).prop("stump", 7, 12).prop("cart", 31, 9).prop("charm", 20, 2).item("BRAND", 34, 9).p(7, 5, 4).item("RAVEN", 8.5, 5).foe("BOWMAN", (13, 11), (29, 9)).foe("HOUND", (19, 12)).foe("PEASANT", (22, 12)).pots((36, 9), (37, 9))

r = Room("w7", "Huntsman's Track", WOOD, 18, 10, 2, moon=4).L().R()
r.f(9, 10, 5).c(16, 12, 6, 2).spikes(16, 13, 6).p(18, 9, 3).f(24, 11, 4)
r.shrine(34, 12).prop("gibbet", 11, 10).prop("charm", 25, 2).prop("oak_a", 30, 12).foe("HOUND", (7, 12), (14, 12)).foe("BOWMAN", (25, 11)).pots((37, 12)).talk(1, 36)

r = Room("w8", "The Antler Hall", WOOD, 20, 10, 2, moon=4, dark=.84).L().D(0)
r.p(5, 9, 4).p(31, 9, 4).p(17, 7, 6).prop("oak_a", 14, 12).prop("oak_b", 27, 12).prop("charm", 19, 2).prop("gibbet", 36, 12)
r.boss("GUY", 29, 12).item("POUNCE", 20, 12, cond="boss_GUY")

r = Room("w10", "Badger Run", WOOD, 17, 11, 4, indoor=True, dark=.86).U(3).L()
r.p(65, 9, 4).p(70, 6, 4).p(66, 3, 7).f(54, 2, 3, 7).bar("W", 54, 9, 2, 3).c(42, 12, 9, 2).spikes(42, 13, 9).f(42, 2, 9, 4).f(32, 2, 3, 7).bar("W", 32, 9, 2, 3)
r.f(14, 2, 12, 9).f(8, 10, 3).prop("lantern", 73, 12).prop("candles", 50 + 2, 12).prop("lantern", 38, 12).prop("candles", 28, 12).prop("candles", 4, 12).foe("REVENANT", (60, 12), (38, 12)).foe("LEECH", (29, 12), (20, 12)).foe("HOUND", (12, 12)).foe("CRAWLER", (5, 12)).pots((76, 12), (77, 12), (36, 12), (28, 12)).sign(8, 59, 12)

r = Room("w11", "The Old Run", WOOD, 13, 11, 4, indoor=True, dark=.86).R().U(0)
r.p(12, 9, 4).p(5, 6, 4).p(9, 3, 5).f(20, 2, 3, 7).bar("W", 20, 9, 2, 3).f(30, 11, 5).f(40, 10, 6).c(52, 12, 8, 2).spikes(52, 13, 8).f(66, 2, 6, 9).p(31, 7, 4).p(37, 4, 4)
r.prop("lantern", 6, 12).prop("lantern", 27, 12).prop("candles", 43, 10).prop("lantern", 63, 12).prop("candles", 75, 12).item("SHARD", 38.5, 4).foe("CRAWLER", (33, 11), (48, 12)).foe("BOWMAN", (43, 10)).foe("LEECH", (62, 12), (26, 12)).foe("REVENANT", (12, 12)).pots((2, 12), (3, 12), (47, 12))

# ============================================================ IV. THE DROWNED FEN
r = Room("f1", "The Sluice", FEN, 7, 11, 1, 2, moon=3).U(0).L(1).R(1).bar("W", 2, 24, 2, 3)
r.f(1, 16, 4, 8).p(12, 9, 5).p(3, 12, 6).p(10, 6, 0 or 5).p(6, 3, 5).p(12, 15, 5).p(6, 18, 5).p(12, 21, 5).p(7, 24, 4)
r.prop("reeds", 8, 27).prop("reeds", 15, 27).foe("WISP", (9, 14)).foe("BOGLING", (13, 27)).pots((4, 12))

r = Room("f2", "Rotten Boardwalk", FEN, 5, 12, 2, moon=3).L().R()
r.water(6, 12, 8, 2).water(20, 12, 12, 2).p(8, 11, 4).p(22, 10, 3).p(28, 11, 3).f(16, 11, 3)
r.prop("deadtree", 4, 12).prop("reeds", 15, 12).prop("reeds", 34, 12).prop("boat", 25, 13).foe("BOGLING", (10, 14), (24, 14), (30, 14)).foe("WISP", (18, 7)).foe("LEECH", (36, 12)).pots((17, 11)).p(24, 5, 4).item("HEART", 25.5, 5)

r = Room("f3", "The Drowned Wood", FEN, 3, 12, 2, moon=3).L().R()
r.water(4, 12, 24, 2).p(5, 10, 3).p(11, 9, 3).p(17, 10, 3).p(23, 9, 3).p(14, 6, 3)
r.shrine(34, 12).prop("deadtree", 30, 12).prop("reeds", 3, 12).prop("reeds", 37, 12).foe("BOGLING", (9, 14), (20, 14)).foe("WISP", (13, 6), (26, 6)).pots((15, 6)).sign(9, 31, 12)

r = Room("f4", "Eel Shaft", FEN, 2, 12, 1, 2, moon=3).L(0).L(1).R(0).R(1).bar("G", 2, 24, 1, 3, "boss_SHUCK")
r.f(1, 7, 4, 17).c(1, 9, 1, 3).c(1, 4, 5, 3).c(1, 7, 1, 2).f(1, 12, 4, 2).f(15, 12, 5, 2).f(17, 14, 3, 10).p(9, 15, 5).p(6, 18, 4).p(11, 21, 5).p(6, 24, 4)
r.foe("WISP", (10, 9)).foe("LEECH", (14, 27)).foe("BOGLING", (10, 27)).prop("reeds", 16, 12).pots((8, 27))

r = Room("f5", "The Reed Maze", FEN, 3, 13, 2, moon=3).L().R().D(0)
r.f(5, 11, 3).water(14, 12, 10, 2).f(14, 2, 4, 6).p(17, 10, 4).f(26, 2, 6, 9).c(27, 6, 5, 2).p(22, 8, 4).p(33, 8, 0 or 3)
r.item("SAINT", 28, 8).prop("reeds", 12, 12).prop("deadtree", 36, 12).foe("LEECH", (6, 11), (28, 12)).foe("BOGLING", (18, 14)).foe("WISP", (22, 6)).pots((34, 12), (12, 12))

r = Room("f6", "The Silent Mill", FEN, 5, 13, 2, moon=3, dark=.8).L()
r.f(30, 11, 9).p(20, 9, 4).p(26, 6, 4).p(19, 4, 4).p(31, 3, 7)
r.prop("mill", 33, 11).prop("wheel", 30.44, 9.375).prop("reeds", 5, 12).shrine(9, 12).npc("YSOLDE", 15, 12).item("LEAP", 35, 3).foe("WISP", (23, 5)).pots((38, 11), (32, 3))

r = Room("f7", "Reed Cathedral", FEN, 0, 12, 2, moon=3).R().D(0)
r.water(14, 12, 18, 2).p(16, 9, 4).p(23, 7, 4).p(30, 10, 3).f(1, 10, 5).p(1, 6, 4).p(8, 4, 4)
r.item("SHARD", 9.5, 4).prop("deadtree", 13, 12).prop("reeds", 35, 12).prop("reeds", 6, 12).foe("BOGLING", (18, 14), (27, 14)).foe("WISP", (12, 7), (25, 5), (31, 7)).pots((2, 10), (3, 6)).talk(2, 12)

r = Room("f9", "The Black Pool", FEN, 0, 13, 2, moon=3, dark=.76).U(0).R()
r.p(4, 9, 4).p(12, 6, 4).p(8, 3, 4).p(25, 9, 5).p(33, 7, 4).prop("deadtree", 20, 12).prop("reeds", 3, 12).prop("reeds", 34, 12)
r.boss("SHUCK", 28, 12).item("CLAW", 20, 12, cond="boss_SHUCK")

r = Room("f8", "Peat Hollow", FEN, 3, 14, 2, indoor=True, dark=.78).U(0)
r.p(7, 9, 6).p(3, 6, 4).p(7, 3, 6).f(20, 2, 5, 9).f(28, 5, 11).c(28, 2, 0 or 1, 1).water(14, 12, 5, 1)
r.prop("candles", 5, 12).prop("candles", 30, 5).prop("lantern", 26, 12).item("CONF", 35, 5).prop("skullpile", 32, 5).foe("LEECH", (22, 12), (32, 5)).foe("BOGLING", (16, 13)).pots((37, 5), (36, 5), (26, 12))

# ============================================================ V. THE CHARNEL
r = Room("c1", "Bone Chimney", CRYPT, 8, 11, 1, 2).L(1).R(0)
r.f(1, 2, 6, 22).f(12, 12, 8, 12).prop("skullpile", 4, 27).prop("candles", 16, 27).prop("candles", 15, 12).foe("CRAWLER", (15, 27)).sign(10, 6, 27)

r = Room("c2", "The Ossuary", CRYPT, 9, 11, 2).L().R().U(0)
r.p(13, 9, 4).p(5, 6, 4).p(8, 3, 6).f(24, 10, 6).lever(17, 12, "well_gate")
r.prop("tomb", 27, 10).prop("candles", 4, 12).prop("chandelier", 20, 2).prop("skullpile", 33, 12).foe("MONK", (27, 10)).foe("REVENANT", (22, 12)).foe("CRAWLER", (35, 12)).pots((2, 12), (37, 12), (6, 6))

r = Room("c3", "The Long Drop", CRYPT, 11, 11, 1, 3).L(0).L(1).L(2).R(1).R(2)
r.f(1, 12, 5, 3).p(9, 14, 5).p(14, 17, 5).p(8, 20, 5).f(1, 27, 4, 3).f(15, 27, 4, 3).p(8, 26, 4).p(5, 30, 3).p(11, 32, 4).p(5, 35, 4).p(12, 38, 4)
r.prop("chandelier", 10, 2).prop("candles", 3, 27).foe("GARGOYLE", (16, 17)).foe("CRAWLER", (10, 42)).foe("WISP", (10, 23), (11, 35)).pots((16, 42), (17, 27))

r = Room("c4", "Monks' Rest", CRYPT, 12, 12, 2).L().R().bar("G", 36, 9, 1, 3, "crypt_gate")
r.f(8, 10, 5).f(18, 9, 6).p(27, 8, 4).prop("tomb", 10, 10).prop("tomb", 21, 9).prop("candles", 15, 12).prop("chandelier", 29, 2).foe("MONK", (21, 9), (32, 12)).foe("REVENANT", (15, 12), (26, 12)).pots((28, 8), (30, 8), (34, 12)).sign(11, 33, 12)

r = Room("c5", "Skull Gallery", CRYPT, 9, 12, 2).R()
r.f(28, 2, 4, 9).c(14, 12, 10, 2).spikes(14, 13, 10).p(18, 10, 3).f(6, 10, 4).lever(3, 12, "crypt_gate")
r.prop("skullpile", 8, 10).prop("candles", 12, 12).prop("chandelier", 19, 2).foe("CRAWLER", (30, 12), (25, 12)).foe("MONK", (8, 10)).foe("CENSER", (5, 12)).pots((1, 12), (2, 12))

r = Room("c6", "The Drowned Vault", CRYPT, 9, 13, 2).R()
r.water(16, 12, 14, 2).f(20, 2, 4, 5).f(3, 9, 6).p(12, 9, 3).p(26, 9, 3).prop("tomb", 6, 9).prop("candles", 34, 12)
r.item("HEART", 5, 9).item("BANE", 2, 12).foe("BOGLING", (18, 14), (26, 14)).foe("MONK", (12, 9)).foe("LEECH", (36, 12)).pots((8, 9), (32, 12))

r = Room("c7", "The Procession", CRYPT, 12, 13, 2).L().R().bar("C", 34, 9, 2, 3)
r.f(10, 11, 8).f(12, 10, 4).p(20, 8, 5).p(27, 5, 4).item("CONF", 28.5, 5).prop("candles", 5, 12).prop("statue", 14, 10).prop("skullpile", 24, 12).foe("CENSER", (15, 10), (28, 12)).foe("CRAWLER", (8, 12)).pots((31, 12), (32, 12))

r = Room("c8", "Chapter Crypt", CRYPT, 14, 12, 2, dark=.76).L().D(1)
r.f(12, 11, 6).shrine(20, 12).prop("altar", 15, 11).prop("candles", 12, 12).prop("candles", 24, 12).prop("chandelier", 20, 2).foe("MONK", (8, 12)).pots((36, 12), (37, 12)).talk(3, 24)

r = Room("c9", "The Charnel Choir", CRYPT, 14, 13, 2, dark=.76).L().U(1)
r.p(24, 9, 0 or 3).p(35, 9, 4).p(26, 6, 3).p(28, 3, 5).p(4, 9, 4).p(12, 7, 5).prop("chandelier", 8, 2).prop("chandelier", 32, 2)
r.boss("CHOIR", 20, 12).item("HOWL", 20, 12, cond="boss_CHOIR")

# ============================================================ VI. THE ABBEY
r = Room("a1", "Abbey Causeway", ABBEY, 12, 8, 2, moon=5).L().R()
r.c(9, 12, 6, 2).spikes(9, 13, 6).f(18, 10, 5).c(26, 12, 7, 2).spikes(26, 13, 7).p(28, 9, 3).prop("statue", 20, 10).prop("gibbet", 6, 12).foe("KNIGHT", (22, 10), (33, 12)).foe("GARGOYLE", (29, 9), (16, 12)).pots((38, 12)).talk(4, 4)

r = Room("a2", "The Gatehouse", ABBEY, 14, 7, 1, 2, moon=5, indoor=True).L(1).R(0)
r.f(14, 12, 6, 15).p(9, 23, 0 or 4).p(2, 20, 4).f(1, 14, 5, 2).p(9, 16, 4).prop("candles", 3, 27).prop("window", 7, 12).foe("KNIGHT", (8, 27)).foe("GARGOYLE", (3, 14)).pots((12, 27), (2, 14))

r = Room("a3", "The Nave", ABBEY, 15, 7, 3, indoor=True, dark=.86).L().R().U(1)
r.p(24, 9, 4).p(33, 6, 4).p(27, 3, 6).p(44, 8, 5).p(50, 4, 4).f(14, 11, 4)
for x in (12, 22, 38, 48):
    r.prop("pillar", x, 12)
for x in (17, 30, 43, 54):
    r.prop("window", x, 9)
r.shrine(5, 12).prop("pew", 20, 12).prop("pew", 25, 12).prop("pew", 33, 12).prop("altar", 53, 12).prop("chandelier", 30, 2).item("SHARD", 51.5, 4)
r.foe("CENSER", (28, 12), (46, 12)).foe("KNIGHT", (36, 12), (51, 12)).foe("GARGOYLE", (46, 8)).pots((15, 11), (57, 12))

r = Room("a4", "The Bell Stair", ABBEY, 18, 5, 1, 3, moon=5, indoor=True).L(0).L(1).L(2).R(0)
r.f(1, 14, 18, 1).bar("G", 8, 14, 4, 1, "bell_gate").p(8, 17, 4).p(3, 20, 4).p(12, 23, 5).f(1, 27, 6, 2).p(10, 29, 4).p(4, 33, 4).p(12, 36, 4).p(6, 39, 4)
r.f(1, 12, 6, 2).f(13, 12, 6, 2).prop("window", 10, 26).prop("window", 10, 40).prop("candles", 3, 27).foe("GARGOYLE", (14, 23), (13, 36)).foe("KNIGHT", (12, 42)).pots((17, 42)).sign(12, 13, 42)

r = Room("a5", "The Triforium", ABBEY, 15, 6, 3, indoor=True).L().R().D(1)
r.c(12, 12, 8, 2).spikes(12, 13, 8).p(14, 9, 3).c(36, 12, 9, 2).spikes(36, 13, 9).f(48, 10, 4).p(32, 8, 0 or 3)
for x in (6, 24, 34, 46):
    r.prop("pillar", x, 12)
for x in (9, 27, 50):
    r.prop("window", x, 9)
r.foe("KNIGHT", (24, 12), (54, 12)).foe("GARGOYLE", (15, 9), (40, 4)).foe("CENSER", (50, 10)).pots((3, 12), (33, 12)).p(39, 5, 4).item("HEART", 40.5, 5)

r = Room("a6", "The Scriptorium", ABBEY, 13, 6, 2, indoor=True, dark=.8).R()
r.f(26, 2, 4, 9).f(12, 10, 8).p(6, 7, 5).p(12, 4, 4).lever(3, 12, "bell_gate").item("CONF", 13.5, 4).prop("candles", 16, 10).prop("window", 8, 9).prop("altar", 18, 10).foe("CENSER", (15, 10)).foe("KNIGHT", (8, 12)).foe("MONK", (22, 12)).pots((1, 12), (24, 12), (7, 7))

r = Room("a7", "Cloister of Thorns", ABBEY, 15, 5, 3, moon=5).R()
r.bar("T", 50, 9, 2, 3).f(50, 2, 2, 7).c(36, 12, 10, 2).spikes(36, 13, 10).p(40, 9, 3).f(26, 10, 6).f(16, 2, 3, 7).bar("W", 16, 9, 2, 3).item("HEART", 5, 12).item("PURSE", 9, 12)
r.prop("statue", 29, 10).prop("statue", 7, 12).foe("KNIGHT", (28, 10), (22, 12)).foe("GARGOYLE", (41, 9)).foe("CENSER", (12, 12)).pots((2, 12), (3, 12))

r = Room("a8", "Abbot's Lodging", ABBEY, 19, 5, indoor=True, dark=.8).L().U(0)
r.p(12, 9, 4).p(4, 6, 4).p(8, 3, 6).shrine(5, 12).prop("altar", 15, 12).prop("candles", 12, 12).prop("window", 17, 9).talk(5, 7).pots((18, 12))

r = Room("a9", "The Bell Tower", ABBEY, 19, 3, 1, 2, moon=5, indoor=True).U(0).D(0)
r.p(2, 24, 4).p(14, 21, 4).p(8, 18, 4).p(2, 15, 4).p(14, 12, 4).p(8, 9, 4).p(3, 6, 4).p(8, 3, 6).prop("window", 4, 12).prop("window", 16, 18).foe("GARGOYLE", (15, 21), (3, 15)).foe("CROW", (9, 9), (15, 12))

r = Room("a10", "The Belfry", ABBEY, 19, 2, 2, moon=5, dark=.86, music="MUS_ABBEY").D(0)
r.p(3, 9, 4).p(32, 9, 4).p(16, 7, 7).prop("bell", 19, 2).prop("statue", 4, 12).prop("statue", 35, 12).boss("ABBOT", 27, 12)

# ============================================================ checks and output
cell = {}
for i, r in enumerate(rooms):
    for y in range(r.ch):
        for x in range(r.cw):
            k = (r.cx + x, r.cy + y)
            assert k not in cell, f"{r.id} overlaps {rooms[cell[k]].id} at {k}"
            assert 0 <= k[0] < 24 and 0 <= k[1] < 16
            cell[k] = i
OPEN = set(" .-~")
errs = []
# under open sky two neighbouring rooms join along their whole shared edge, not just the path
for r in rooms:
    k = [(r.cx + r.cw, r.cy + j) for j in range(r.ch)]
    for j, key in enumerate(k):
        n = rooms[cell[key]] if key in cell else None
        if not n or r.bg != " " or n.bg != " ":
            continue
        for q in range(15):
            y, yn = j * 15 + q, (key[1] - n.cy) * 15 + q
            if y >= 2 and yn >= 2 and r.t[y][-2] == " " and n.t[yn][1] == " " and any(r.t[j * 15 + e][-1] != "#" for e in (9, 10, 11)):
                r.t[y][-1] = n.t[yn][0] = " "
for r in rooms:
    for y in range(r.H):
        for x, dx, dy in ((0, -1, 0), (r.W - 1, 1, 0)):
            if r.t[y][x] in OPEN:
                k = (r.cx + (r.cw if dx > 0 else -1), r.cy + y // 15)
                n = rooms[cell[k]] if k in cell else None
                yy = y + (r.cy - n.cy) * 15 if n else 0
                if not n or n.t[yy][n.W - 1 if dx < 0 else 0] not in OPEN:
                    errs.append(f"{r.id} ({x},{y}) opens onto {n.id if n else 'nothing'}")
    for x in range(r.W):
        for y, dy in ((0, -1), (r.H - 1, 1)):
            if r.t[y][x] in OPEN:
                k = (r.cx + x // 20, r.cy + (r.ch if dy > 0 else -1))
                n = rooms[cell[k]] if k in cell else None
                xx = x + (r.cx - n.cx) * 20 if n else 0
                if not n or n.t[n.H - 1 if dy < 0 else 0][xx] not in OPEN:
                    errs.append(f"{r.id} ({x},{y}) opens onto {n.id if n else 'nothing'}")
    for k, px, py, arg, fl, cond in r.spawns:
        x, y = px // 16, py // 16
        if not (0 <= x < r.W and 0 < y <= r.H):
            errs.append(f"{r.id} {k} {arg} out of room")
        elif r.t[y - 1][x] in "#^" and k != "K_PROP":
            errs.append(f"{r.id} {k} {arg} at {x},{y} is inside rock")
        elif k in ("K_ITEM", "K_SHRINE", "K_LEVER", "K_NPC", "K_SIGN") and r.t[y][x] not in "#-GC" and arg not in ("IT_BRAND",):
            errs.append(f"{r.id} {k} {arg} at {x},{y} floats")
if errs:
    print("\n".join(errs))
    sys.exit(1)
if "--ascii" in sys.argv:
    want = sys.argv[sys.argv.index("--ascii") + 1:]
    for r in rooms:
        if not want or r.id in want:
            g = [row[:] for row in r.t]
            for k, px, py, arg, fl, cond in r.spawns:
                if k not in ("K_PROP", "K_PROPF"):
                    g[py // 16 - 1][px // 16] = dict(K_FOE="e", K_ITEM="*", K_SHRINE="S", K_LEVER="!", K_NPC="n", K_BOSS="B", K_SIGN="?", K_TALK=":", K_POT="u")[k]
            print(f"\n{r.id} {r.name} [{r.cx},{r.cy}]\n" + "\n".join("".join(q) for q in g))
assert len(flags) <= 320, len(flags)
with open(f"{ROOT}/src/world.gen.h", "w") as f:
    f.write("/* generated by tools/world.py */\n")
    for n, v in flags.items():
        f.write(f"#define FL_{n} {v}\n")
    f.write(f"#define FLAG_COUNT {len(flags)}\n#ifdef WORLD_TABLES\n")
    for r in rooms:
        f.write(f"static const Spawn sp_{r.id}[] = {{" + ",".join("{%s,%d,%d,%s,%d,%d}" % s for s in r.spawns) + "};\n")
        f.write(f"static const Barrier ba_{r.id}[] = {{" + (",".join("{'%s',%d,%d,%d,%d,%d}" % b for b in r.bars) or "{0}") + "};\n")
    f.write("const Room rooms[] = {\n")
    for r in rooms:
        rows = "\n  ".join('"' + "".join(q) + '"' for q in r.t)
        f.write(f'{{"{r.name}",{r.biome},{r.cx},{r.cy},{r.cw},{r.ch},{r.music},{r.moon},{r.dark}f,\n  {rows},\n  sp_{r.id},{len(r.spawns)},ba_{r.id},{len(r.bars)}}},\n')
    f.write(f"}};\nconst int room_count = {len(rooms)};\n#endif\n")
    f.write("enum { " + ", ".join(f"RM_{r.id}" for r in rooms) + " };\n")
print(f"{len(rooms)} rooms, {len(cell)} cells, {len(flags)} flags")
