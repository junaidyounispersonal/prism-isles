"""
Coral Harbor (world 1) blockout generator.

Run from the repository root:
    python3 tools/levelgen/coral_harbor.py

Writes levels/coral_harbor/: geometry, collision, geo layout and level script.
The layout follows the World 1 design doc: beach (west), harbor promenade and
pier (centre), fishing boat, terraced town (north), lighthouse cliff (east),
rock arch and sunken cargo ship (south, in the bay).

Coordinates are SM64 units. Sea level is y = 0, the sea floor is y = -1400.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from meshkit import Mesh, write_model, write_collision  # noqa: E402

LEVEL = "coral_harbor"
OUT = os.path.join("levels", LEVEL)
FLOOR = -1400
SEA = 0
BOUND = 8000

# Palette (classic, saturated, readable)
SAND = (236, 214, 150)
WET_SAND = (196, 170, 110)
SEABED = (120, 150, 140)
STONE = (190, 180, 165)
CLIFF = (150, 130, 105)
GRASS = (110, 180, 80)
PLASTER = (245, 240, 228)
TERRACOTTA = (200, 90, 55)
PLANK = (150, 105, 60)
DARK_PLANK = (100, 70, 40)
HULL = (60, 95, 160)
SAIL = (240, 240, 250)
RED_STRIPE = (210, 50, 50)
LH_WHITE = (250, 250, 250)
LAMP = (255, 230, 120)
ROCK = (140, 125, 115)
WRECK = (90, 75, 60)
WATER = (40, 150, 200)

m = Mesh()

# ---------------------------------------------------------------------------
# Sea floor and bounds
# ---------------------------------------------------------------------------
m.quad((-BOUND, FLOOR, BOUND), (BOUND, FLOOR, BOUND), (BOUND, FLOOR, -BOUND), (-BOUND, FLOOR, -BOUND), SEABED)
# invisible boundary walls (collision only), facing inward
H = 5000
m.quad((-BOUND, FLOOR, -BOUND), (BOUND, FLOOR, -BOUND), (BOUND, H, -BOUND), (-BOUND, H, -BOUND), SEABED, visible=False)  # north wall facing +z
m.quad((BOUND, FLOOR, BOUND), (-BOUND, FLOOR, BOUND), (-BOUND, H, BOUND), (BOUND, H, BOUND), SEABED, visible=False)    # south wall facing -z
m.quad((-BOUND, FLOOR, BOUND), (-BOUND, FLOOR, -BOUND), (-BOUND, H, -BOUND), (-BOUND, H, BOUND), SEABED, visible=False)  # west wall facing +x
m.quad((BOUND, FLOOR, -BOUND), (BOUND, FLOOR, BOUND), (BOUND, H, BOUND), (BOUND, H, -BOUND), SEABED, visible=False)    # east wall facing -x

# Distant hills on the north and west edges so the world doesn't end in open sea
m.box(-BOUND, BOUND, FLOOR, 2600, -BOUND, -7000, GRASS, top=GRASS, sides="s")
m.box(-BOUND, -7000, FLOOR, 1200, -7000, 3800, CLIFF, top=GRASS, sides="e")

# ---------------------------------------------------------------------------
# Beach (west) - start area
# ---------------------------------------------------------------------------
m.box(-7000, -3000, FLOOR, 200, -2500, 1500, WET_SAND, top=SAND, sides="se")
m.ramp(-7000, -3000, 1500, 3800, FLOOR, 200, -500, "z+", WET_SAND, top=SAND, surface="SURFACE_DEFAULT")
# dune and palm-like rock pile for the hidden-star secret and coins
m.box(-6600, -5900, 200, 520, -2200, -1500, SAND)
m.box(-6400, -6100, 520, 760, -2000, -1700, ROCK)

# ---------------------------------------------------------------------------
# Harbor promenade, quay and fish market
# ---------------------------------------------------------------------------
m.box(-3000, 2400, FLOOR, 200, -2500, -1500, STONE, top=STONE, sides="s")
m.box(2400, 3000, FLOOR, 200, -2500, 0, STONE, top=STONE, sides="sw")
# market stalls (awnings are platforms)
for x in (-2400, -1800):
    m.box(x, x + 400, 200, 420, -2300, -2000, PLANK)
    m.box(x - 40, x + 440, 420, 460, -2340, -1960, RED_STRIPE, top=SAIL)

# ---------------------------------------------------------------------------
# Terraced town (north)
# ---------------------------------------------------------------------------
T1, T2, T3 = 450, 900, 1400
m.box(-3500, 2400, FLOOR, T1, -4000, -2500, STONE, top=GRASS, sides="sw")
m.box(-3500, 2400, FLOOR, T2, -5300, -4000, STONE, top=GRASS, sides="sw")
# T3 has a cannon pit at (-1500, -6100): built from four boxes around a hole
PIT_X0, PIT_X1, PIT_Z0, PIT_Z1 = -1650, -1350, -6250, -5950
m.box(-3500, 2400, FLOOR, T3, -7000, -6250, STONE, top=GRASS, sides="w")
m.box(-3500, 2400, FLOOR, T3, -5950, -5300, STONE, top=GRASS, sides="sw")
m.box(-3500, PIT_X0, FLOOR, T3, -6250, -5950, STONE, top=GRASS, sides="w")
m.box(PIT_X1, 2400, FLOOR, T3, -6250, -5950, STONE, top=GRASS, sides="")
m.box(PIT_X0, PIT_X1, FLOOR, T3 - 160, PIT_Z0, PIT_Z1, DARK_PLANK, sides="")
# pit inner walls, all facing into the pit
PB = T3 - 160
m.quad((PIT_X0, PB, PIT_Z0), (PIT_X1, PB, PIT_Z0), (PIT_X1, T3, PIT_Z0), (PIT_X0, T3, PIT_Z0), STONE)  # north wall, faces +z
m.quad((PIT_X1, PB, PIT_Z1), (PIT_X0, PB, PIT_Z1), (PIT_X0, T3, PIT_Z1), (PIT_X1, T3, PIT_Z1), STONE)  # south wall, faces -z
m.quad((PIT_X0, PB, PIT_Z1), (PIT_X0, PB, PIT_Z0), (PIT_X0, T3, PIT_Z0), (PIT_X0, T3, PIT_Z1), STONE)  # west wall, faces +x
m.quad((PIT_X1, PB, PIT_Z0), (PIT_X1, PB, PIT_Z1), (PIT_X1, T3, PIT_Z1), (PIT_X1, T3, PIT_Z0), STONE)  # east wall, faces -x

# east side of the town meets the cliff with a retaining wall
m.box(2400, 3000, FLOOR, T3, -7000, -2500, CLIFF, top=GRASS, sides="sw")

# stairs (solid ramps) between levels
m.ramp(-600, 600, -2500, -1900, 150, 200, T1, "z-", STONE)          # promenade -> T1
m.ramp(1500, 2300, -4000, -3000, T1 - 20, T1, T2, "z-", STONE)      # T1 -> T2
m.ramp(-3400, -2600, -5300, -4300, T2 - 20, T2, T3, "z-", STONE)    # T2 -> T3

# houses: (x0, z0, w, d, h, roof) on each terrace
houses = [
    # Roof heights are tuned so each row's rooftops sit level with the terrace
    # above it: players hop from T2 onto T1 roofs and from T3 onto T2 roofs.
    # T1 (town square in the middle, x -800..800)
    (-3300, -3900, 550, 600, 440, "gable", T1),
    (-2500, -3900, 550, 600, 470, "flat", T1),
    (-1700, -3900, 600, 600, 430, "gable", T1),
    (1000, -3900, 450, 600, 460, "flat", T1),
    # T2
    (-2400, -5200, 600, 650, 480, "gable", T2),
    (-1500, -5200, 550, 650, 520, "flat", T2),
    (-700, -5200, 600, 650, 470, "gable", T2),
    (200, -5200, 550, 650, 500, "flat", T2),
    (1100, -5200, 600, 650, 460, "gable", T2),
    # T3 (reached with the crate steps below)
    (-3200, -6900, 650, 600, 500, "gable", T3),
    (-800, -6900, 600, 600, 450, "flat", T3),
    (200, -6900, 700, 600, 600, "gable", T3),
    (1300, -6900, 600, 600, 500, "flat", T3),
]
roof_tops = []
for (x0, z0, w, d, h, roof, base) in houses:
    x1, z1 = x0 + w, z0 + d
    top = base + h
    m.box(x0, x1, base, top, z0, z1, PLASTER, top=TERRACOTTA if roof == "flat" else PLASTER, sides="nsew")
    if roof == "gable":
        m.gable_roof(x0, x1, z0, z1, top, 200, TERRACOTTA, PLASTER)
        roof_tops.append(((x0 + x1) / 2, top + 200, (z0 + z1) / 2))
    else:
        # parapet trim
        roof_tops.append(((x0 + x1) / 2, top, (z0 + z1) / 2))

# crate steps up to the high town rooftops
for (x, z) in [(-2450, -6600), (-150, -6600), (1000, -6600)]:
    m.box(x, x + 300, T3, T3 + 250, z, z + 300, PLANK, sides="nsew")

# town square fountain
m.cylinder(0, -3250, 260, T1, T1 + 120, 10, STONE, top=(80, 170, 220))
m.cylinder(0, -3250, 60, T1 + 120, T1 + 420, 6, STONE)

# ---------------------------------------------------------------------------
# Pier and fishing boat
# ---------------------------------------------------------------------------
m.box(-200, 200, 140, 200, -1500, 2800, DARK_PLANK, top=PLANK, bottom=True)
m.box(-500, 500, 140, 200, 2800, 3600, DARK_PLANK, top=PLANK, bottom=True)
for z in range(-1100, 3600, 800):
    for x in (-180, 120):
        m.box(x, x + 60, FLOOR, 140, z, z + 60, DARK_PLANK, sides="nsew")
# boat: hull, deck, cabin, mast, crow's nest
BX0, BX1, BZ0, BZ1 = 380, 1080, 600, 3000
m.box(BX0, BX1, -250, 380, BZ0, BZ1, HULL, top=PLANK, sides="nsew")
m.box(BX0 + 40, BX1 - 40, 380, 450, BZ0 - 20, BZ0 + 200, HULL)       # raised bow
m.box(520, 940, 380, 720, 2250, 2750, PLASTER, top=TERRACOTTA)       # cabin
m.ramp(200, 380, 1250, 1500, 140, 200, 380, "x+", PLANK)             # gangplank
MAST_X, MAST_Z = 730, 1300
m.box(MAST_X - 25, MAST_X + 25, 380, 2000, MAST_Z - 25, MAST_Z + 25, DARK_PLANK, sides="nsew", collide=False)
m.cylinder(MAST_X, MAST_Z, 220, 1760, 1820, 8, PLANK, surface="SURFACE_NOT_SLIPPERY")
# sail (visual, both sides)
m.quad((MAST_X, 700, MAST_Z + 30), (MAST_X, 700, MAST_Z + 700), (MAST_X, 1650, MAST_Z + 700), (MAST_X, 1650, MAST_Z + 30), SAIL, collide=False)
m.quad((MAST_X, 700, MAST_Z + 700), (MAST_X, 700, MAST_Z + 30), (MAST_X, 1650, MAST_Z + 30), (MAST_X, 1650, MAST_Z + 700), SAIL, collide=False)

# ---------------------------------------------------------------------------
# Lighthouse cliff (east)
# ---------------------------------------------------------------------------
CLIFF_TOP = 1200
m.box(3000, 6400, FLOOR, CLIFF_TOP, -7000, -500, CLIFF, top=GRASS, sides="sew")
m.ramp(3000, 6400, -500, 0, FLOOR, 200, 700, "x+", CLIFF, top=STONE)         # path 1 along the south face
m.box(6400, 7000, FLOOR, 700, -500, 0, CLIFF, top=STONE, sides="nse")         # landing 1
m.ramp(6400, 7000, -3500, -500, FLOOR, 700, CLIFF_TOP, "z-", CLIFF, top=STONE)  # path 2 up the east face
m.box(6400, 7000, FLOOR, CLIFF_TOP, -7000, -3500, CLIFF, top=GRASS, sides="e")
# lighthouse tower with an outside spiral walkway
LX, LZ, LR = 4800, -3500, 450
LTOP = 3600
m.cylinder(LX, LZ, LR, CLIFF_TOP, LTOP, 16, LH_WHITE, top=STONE, surface="SURFACE_NOT_SLIPPERY")
for y0 in (1800, 2600):   # red bands, visual only, slightly outside the wall
    m.cylinder(LX, LZ, LR + 4, y0, y0 + 250, 16, RED_STRIPE, cap_top=False, collide=False)
m.spiral(LX, LZ, LR, LR + 330, CLIFF_TOP, LTOP, 2.0, 24, 70, STONE, DARK_PLANK)
m.cylinder(LX, LZ, 230, LTOP, LTOP + 320, 8, LAMP, cap_top=False)
m.cone(LX, LZ, 300, LTOP + 320, LTOP + 560, 8, RED_STRIPE)

# ---------------------------------------------------------------------------
# Rock arch (south-west of the bay)
# ---------------------------------------------------------------------------
m.box(-2600, -2000, FLOOR, 1300, 4600, 5200, ROCK, sides="nsew")
m.box(-1200, -600, FLOOR, 1300, 4600, 5200, ROCK, sides="nsew")
m.box(-2700, -500, 1300, 1700, 4550, 5250, ROCK, top=GRASS, bottom=True, sides="nsew")
# small reef rocks for swimming routes
for (x, z, w, h) in [(-4200, 4200, 500, -900), (-600, 6400, 700, -1000), (1800, 6000, 500, -800), (4300, 2200, 600, -950)]:
    m.box(x, x + w, FLOOR, h, z, z + w, (230, 120, 140), top=(250, 150, 170), sides="nsew")

# ---------------------------------------------------------------------------
# Sunken cargo ship (south-east, on the sea floor)
# ---------------------------------------------------------------------------
SX0, SX1, SZ0, SZ1 = 2200, 3800, 3600, 5600
SY0, SY1 = FLOOR, -650
m.box(SX0, SX1, SY0, SY0 + 100, SZ0, SZ1, WRECK, sides="")                         # floor of the hold
m.box(SX0, SX0 + 100, SY0, SY1, SZ0, SZ1, WRECK, sides="nsew")                     # west wall
m.box(SX1 - 100, SX1, SY0, SY1, SZ0, SZ1, WRECK, sides="nsew")                     # east wall
m.box(SX0, SX1, SY0, SY1, SZ1 - 100, SZ1, WRECK, sides="nsew")                     # south wall
# north wall with a hole to swim through
m.box(SX0, 2800, SY0, SY1, SZ0, SZ0 + 100, WRECK, sides="nsew")
m.box(3200, SX1, SY0, SY1, SZ0, SZ0 + 100, WRECK, sides="nsew")
m.box(2800, 3200, -900, SY1, SZ0, SZ0 + 100, WRECK, sides="nsew")
# broken deck: covers the back half only
m.box(SX0, SX1, SY1, SY1 + 60, 4700, SZ1, DARK_PLANK, bottom=True, sides="nsew")
# cargo crates inside
m.box(2400, 2700, SY0 + 100, SY0 + 400, 5100, 5400, PLANK, sides="nsew")
m.box(3300, 3600, SY0 + 100, SY0 + 300, 5100, 5400, PLANK, sides="nsew")

# ---------------------------------------------------------------------------
# Water surface (visual) - collision water box handles swimming
# ---------------------------------------------------------------------------
m.water_plane(-BOUND, BOUND, -BOUND, BOUND, SEA, WATER, 150)

os.makedirs(os.path.join(OUT, "area_1"), exist_ok=True)
externs, dls = write_model(m, LEVEL, os.path.join(OUT, "model.inc.c"))
nverts, ntris = write_collision(m, f"{LEVEL}_area_1_collision", os.path.join(OUT, "area_1", "collision.inc.c"),
                                [(0, -BOUND, -BOUND, BOUND, BOUND, SEA)])

# ---------------------------------------------------------------------------
# Objects
# ---------------------------------------------------------------------------
objs = []


def obj(model, x, y, z, ry, bparam, bhv, comment=None):
    if comment:
        objs.append(f"\t\t/* {comment} */")
    objs.append(f"\t\tOBJECT({model}, {int(x)}, {int(y)}, {int(z)}, 0, {int(ry)}, 0, {bparam}, {bhv}),")


START = (-5200, 200, -500)

# warps: painting entry spins Mario down onto the beach
obj("MODEL_NONE", START[0], START[1] + 1000, START[2], 90, "(0x0A << 16)", "bhvSpinAirborneWarp", "entry warp")

# --- Stars -----------------------------------------------------------------
# 1: Top of the Lighthouse
obj("MODEL_STAR", LX + LR + 180, LTOP + 150, LZ, 0, "(0 << 24)", "bhvStar", "Star 1: Top of the Lighthouse")
# 2: Crow's Nest of the fishing boat (Koopa race replaces this later)
obj("MODEL_STAR", MAST_X, 2050, MAST_Z, 0, "(1 << 24)", "bhvStar", "Star 2: Up the Mast")
obj("MODEL_NONE", MAST_X, 380, MAST_Z, 0, "(145 << 16)", "bhvPoleGrabbing", "climbable mast (1450 units)")
# 3: Cargo hold of the sunken ship
obj("MODEL_STAR", 3000, SY0 + 300, 5200, 0, "(2 << 24)", "bhvStar", "Star 3: Sunken Cargo Hold")
# Beneath the pier: a 1-up reward for exploring (SM64 courses hold 6 act stars + the 100-coin star)
obj("MODEL_1UP", 0, -1100, 2000, 0, "0x00000000", "bhv1Up", "1-up beneath the pier")
# 4: Eight red coins on the rooftops -> star over the town square
obj("MODEL_NONE", 0, T1 + 650, -3250, 0, "(3 << 24)", "bhvHiddenRedCoinStar", "Star 4: Red coins on the rooftops")
for (x, y, z) in roof_tops[:8]:
    obj("MODEL_RED_COIN", x, y + 120, z, 0, "0x00000000", "bhvRedCoin")
# 5: Cannon to the rock arch
obj("MODEL_STAR", -1600, 1900, 4900, 0, "(4 << 24)", "bhvStar", "Star 5: Atop the Rock Arch")
obj("MODEL_DL_CANNON_LID", (PIT_X0 + PIT_X1) / 2, T3 - 160, (PIT_Z0 + PIT_Z1) / 2, 180, "0x00000000", "bhvCannonClosed", "cannon")
obj("MODEL_BOBOMB_BUDDY", -1100, T3, -5700, 180, "0x00000000", "bhvBobombBuddyOpensCannon")
# 6: Five secrets reveal a star on the beach
obj("MODEL_NONE", -5600, 600, 600, 0, "(5 << 24)", "bhvHiddenStar", "Star 6: Harbor secrets")
for (x, y, z) in [(-6250, 800, -1850),        # top of the dune rocks
                  (730, 740, 2500),           # boat cabin roof
                  (6700, 760, -250),          # cliff landing
                  (-1600, -1300, 4900),       # under the arch, sea floor
                  (-2875, T3 + 700, -6600)]:  # behind the high town
    obj("MODEL_NONE", x, y, z, 0, "0x00000000", "bhvHiddenStarTrigger")

# --- Enemies ---------------------------------------------------------------
for (x, z) in [(-4600, 300), (-5800, -1200), (-3800, -1800)]:
    obj("MODEL_GOOMBA", x, 200, z, 0, "0x00000000", "bhvGoomba")
for (x, y, z) in [(-2300, T1, -2800), (1600, T1, -2800), (-1000, T2, -4300)]:
    obj("MODEL_BLACK_BOBOMB", x, y, z, 0, "0x00000000", "bhvBobomb")
obj("MODEL_CHUCKYA", 400, T1, -2900, 0, "0x00000000", "bhvChuckya")
obj("MODEL_PIRANHA_PLANT", 500, T2, -4400, 0, "0x00000000", "bhvPiranhaPlant")
for (x, y, z) in [(6700, 1300, -1800), (5200, 2400, -2600)]:
    obj("MODEL_FLYGUY", x, y, z, 0, "0x00000000", "bhvFlyGuy")
for (x, z) in [(2000, 4000), (2600, 3300), (4100, 5000)]:
    obj("MODEL_CLAM_SHELL", x, FLOOR, z, 0, "0x00000000", "bhvClamShell")
obj("MODEL_SUSHI", 1500, -700, 4800, 0, "0x00000000", "bhvSushiShark")

# --- Coins and items -------------------------------------------------------
coin_lines = [
    (-4800, 200, 0, 0), (-6000, 200, 600, 90), (-3600, 0, 2300, 0),     # beach
    (-1000, 200, -1900, 90), (1400, 200, -1900, 90),                   # promenade
    (0, 200, 0, 0), (0, 200, 1600, 0),                                 # pier
    (4600, 450, -250, 90), (6700, 950, -2000, 0),                      # cliff paths
    (-2000, T2, -4200, 90), (900, T3, -5600, 90),                      # town
]
for (x, y, z, ry) in coin_lines:
    obj("MODEL_NONE", x, y, z, ry, "0x00000000", "bhvCoinFormation")
coin_rings = [
    (0, T1 + 200, -3250),             # fountain
    (-1600, 400, 4900),               # under the arch
    (3000, -1100, 4300),              # shipwreck
    (0, -800, 800),                   # under the pier
    (5800, 1400, -2000),              # cliff top near the lighthouse
]
for (x, y, z) in coin_rings:
    obj("MODEL_NONE", x, y, z, 0, f"(0x{0x12:02X} << 16)", "bhvCoinFormation")
# blue coins on the high-town rooftops and crate steps, revealed by the switch on T3
obj("MODEL_BLUE_COIN_SWITCH", 300, T3, -5700, 0, "0x00000000", "bhvBlueCoinSwitch")
for (x, y, z) in roof_tops[8:] + [(-2300, T3 + 250, -6450), (0, T3 + 250, -6450), (1150, T3 + 250, -6450)]:
    obj("MODEL_BLUE_COIN", x, y + 120, z, 0, "0x00000000", "bhvHiddenBlueCoin")
for (x, z) in [(-2600, -1750), (-2000, -1750), (1800, -1700)]:
    obj("MODEL_BREAKABLE_BOX", x, 200, z, 0, "0x00000000", "bhvBreakableBox")
obj("MODEL_1UP", MAST_X, 1900, MAST_Z, 0, "0x00000000", "bhv1Up")

OBJECTS = "\n".join(objs)

# ---------------------------------------------------------------------------
# Script, geo, headers
# ---------------------------------------------------------------------------
script = f"""#include <ultra64.h>
#include "sm64.h"
#include "behavior_data.h"
#include "model_ids.h"
#include "seq_ids.h"
#include "dialog_ids.h"
#include "segment_symbols.h"
#include "level_commands.h"

#include "game/level_update.h"

#include "levels/scripts.h"

#include "actors/common1.h"

#include "make_const_nonconst.h"
#include "levels/{LEVEL}/header.h"

// Generated by tools/levelgen/coral_harbor.py. Edit the generator, not this file.

const LevelScript level_{LEVEL}_entry[] = {{
\tINIT_LEVEL(),
\tLOAD_YAY0(0x07, _{LEVEL}_segment_7SegmentRomStart, _{LEVEL}_segment_7SegmentRomEnd),
\tLOAD_YAY0(0x05, _group4_yay0SegmentRomStart, _group4_yay0SegmentRomEnd),
\tLOAD_RAW(0x0C, _group4_geoSegmentRomStart, _group4_geoSegmentRomEnd),
\tLOAD_YAY0(0x06, _group14_yay0SegmentRomStart, _group14_yay0SegmentRomEnd),
\tLOAD_RAW(0x0D, _group14_geoSegmentRomStart, _group14_geoSegmentRomEnd),
\tLOAD_YAY0(0x08, _common0_yay0SegmentRomStart, _common0_yay0SegmentRomEnd),
\tLOAD_RAW(0x0F, _common0_geoSegmentRomStart, _common0_geoSegmentRomEnd),
\tALLOC_LEVEL_POOL(),
\tMARIO(MODEL_MARIO, 0x00000001, bhvMario),
\tJUMP_LINK(script_func_global_1),
\tJUMP_LINK(script_func_global_5),
\tJUMP_LINK(script_func_global_15),

\tAREA(1, {LEVEL}_area_1),
\t\tWARP_NODE(0x0A, LEVEL_CORAL_HARBOR, 0x01, 0x0A, WARP_NO_CHECKPOINT),
\t\tWARP_NODE(0xF0, LEVEL_CASTLE, 0x01, 0x32, WARP_NO_CHECKPOINT),
\t\tWARP_NODE(0xF1, LEVEL_CASTLE, 0x01, 0x64, WARP_NO_CHECKPOINT),
{OBJECTS}
\t\tTERRAIN({LEVEL}_area_1_collision),
\t\tMACRO_OBJECTS({LEVEL}_area_1_macro_objs),
\t\tSET_BACKGROUND_MUSIC(0x00, SEQ_LEVEL_WATER),
\t\tTERRAIN_TYPE(TERRAIN_GRASS),
\tEND_AREA(),

\tFREE_LEVEL_POOL(),
\tMARIO_POS(0x01, 90, {START[0]}, {START[1]}, {START[2]}),
\tCALL(0, lvl_init_or_update),
\tCALL_LOOP(1, lvl_init_or_update),
\tCLEAR_LEVEL(),
\tSLEEP_BEFORE_EXIT(1),
\tEXIT(),
}};
"""

# sky colour as RGBA5551
r, g, b = 120, 200, 255
SKY = ((r >> 3) << 11) | ((g >> 3) << 6) | ((b >> 3) << 1) | 1

area_geo = f"""// Generated by tools/levelgen/coral_harbor.py.
#include "src/game/envfx_snow.h"

const GeoLayout {LEVEL}_area_1_geo[] = {{
\tGEO_NODE_START(),
\tGEO_OPEN_NODE(),
\t\tGEO_DISPLAY_LIST(LAYER_OPAQUE, {LEVEL}_dl_opaque),
\t\tGEO_DISPLAY_LIST(LAYER_TRANSPARENT, {LEVEL}_dl_water),
\tGEO_CLOSE_NODE(),
\tGEO_RETURN(),
}};

const GeoLayout {LEVEL}_area_1[] = {{
\tGEO_NODE_SCREEN_AREA(10, SCREEN_WIDTH/2, SCREEN_HEIGHT/2, SCREEN_WIDTH/2, SCREEN_HEIGHT/2),
\tGEO_OPEN_NODE(),
\t\tGEO_ZBUFFER(0),
\t\tGEO_OPEN_NODE(),
\t\t\tGEO_NODE_ORTHO(100.0000),
\t\t\tGEO_OPEN_NODE(),
\t\t\t\tGEO_BACKGROUND_COLOR(0x{SKY:04X}),
\t\t\tGEO_CLOSE_NODE(),
\t\tGEO_CLOSE_NODE(),
\t\tGEO_ZBUFFER(1),
\t\tGEO_OPEN_NODE(),
\t\t\tGEO_CAMERA_FRUSTUM_WITH_FUNC(45.0000, 100, 30000, geo_camera_fov),
\t\t\tGEO_OPEN_NODE(),
\t\t\t\tGEO_CAMERA(CAMERA_MODE_FREE_ROAM, 0, 2000, 6000, 0, 0, 0, geo_camera_main),
\t\t\t\tGEO_OPEN_NODE(),
\t\t\t\t\tGEO_BRANCH(1, {LEVEL}_area_1_geo),
\t\t\t\t\tGEO_RENDER_OBJ(),
\t\t\t\t\tGEO_ASM(ENVFX_MODE_NONE, geo_envfx_main),
\t\t\t\tGEO_CLOSE_NODE(),
\t\t\tGEO_CLOSE_NODE(),
\t\tGEO_CLOSE_NODE(),
\tGEO_CLOSE_NODE(),
\tGEO_END(),
}};
"""

files = {
    "script.c": script,
    "area_1/geo.inc.c": area_geo,
    "area_1/macro.inc.c": f"const MacroObject {LEVEL}_area_1_macro_objs[] = {{\n\tMACRO_OBJECT_END(),\n}};\n",
    "geo.inc.c": f'#include "levels/{LEVEL}/area_1/geo.inc.c"\n',
    "leveldata.inc.c": (f'#include "levels/{LEVEL}/model.inc.c"\n'
                        f'#include "levels/{LEVEL}/area_1/collision.inc.c"\n'
                        f'#include "levels/{LEVEL}/area_1/macro.inc.c"\n'),
    "header.inc.h": "\n".join(
        [f"extern const GeoLayout {LEVEL}_area_1_geo[];",
         f"extern const GeoLayout {LEVEL}_area_1[];",
         f"extern const Collision {LEVEL}_area_1_collision[];",
         f"extern const MacroObject {LEVEL}_area_1_macro_objs[];"] + externs) + "\n",
    "header.h": f"""#ifndef CORAL_HARBOR_HEADER_H
#define CORAL_HARBOR_HEADER_H

#include "types.h"
#include "game/moving_texture.h"

extern const LevelScript level_{LEVEL}_entry[];

#include "levels/{LEVEL}/header.inc.h"

#endif
""",
    "geo.c": f"""#include <ultra64.h>
#include "sm64.h"
#include "geo_commands.h"

#include "game/level_geo.h"
#include "game/geo_misc.h"
#include "game/camera.h"
#include "game/moving_texture.h"
#include "game/screen_transition.h"
#include "game/paintings.h"

#include "make_const_nonconst.h"

#include "levels/{LEVEL}/header.h"

#include "levels/{LEVEL}/geo.inc.c"
""",
    "leveldata.c": f"""#include <ultra64.h>
#include "sm64.h"
#include "surface_terrains.h"
#include "moving_texture_macros.h"
#include "level_misc_macros.h"
#include "macro_preset_names.h"
#include "special_preset_names.h"
#include "textures.h"
#include "dialog_ids.h"

#include "make_const_nonconst.h"

#include "levels/{LEVEL}/leveldata.inc.c"
""",
}
for name, text in files.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(text)

vis = {k: len(v) for k, v in m.vis.items()}
print(f"visual tris: {vis}, collision: {ntris} tris / {nverts} verts, objects: {sum(1 for o in objs if 'OBJECT(' in o)}")
