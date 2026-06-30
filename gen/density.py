#!/usr/bin/env python3
"""
Inverted question: fixed 160x40mm FLEX panel, qty 100, $10/board budget.
How many pixels (density) can each architecture buy?

  A) Addressable: integrated smart pixel (WS2812B-2020 clone). Cost scales with
     pixel count; daisy-chain routes on 2 layers at any density.
  B) HUB75 / passive matrix: dumb RGB LED + SHARED shift-register/constant-current
     column drivers + row scan. Driver cost amortizes over pixels, BUT the LED is
     NOT cheaper than a smart-pixel clone at LCSC qty, and the row/col matrix needs
     4-layer flex once pitch gets dense.

All component prices are LCSC/JLC qty-100 reality, NOT COTS-panel bulk. Figures are
estimates to compare ARCHITECTURES; confirm absolutes via JLC quote. Flex fab (F) is
the swing factor, shown across a range.
"""
import math

BOARD_W, BOARD_H = 160.0, 40.0          # mm (fixed)
QTY = 100
BUDGET = 10.0
JC = 0.0016                              # $/solder joint (JLC Economic)
FIXT = 8 * 23.57                         # FPC carrier fixtures NRE (both architectures)

def nre_per_board(extended_parts):
    return (8.0 + 1.5 + 3.0 * extended_parts + FIXT) / QTY

def grid_for_pitch(p):
    cols = int(BOARD_W // p)
    rows = int(BOARD_H // p)
    return rows, cols, rows * cols

# ── Architecture A: addressable integrated pixel ──────────────────────────────
A = dict(led=0.025, led_joints=4, cap_unit=0.0012, cap_joints=2, cap_ratio=2,
         min_pitch=2.5, extended=2, conn=0.10, layers=2)

def cost_addressable(n, F):
    per_px = A["led"] + A["led_joints"]*JC + (1/A["cap_ratio"])*(A["cap_unit"] + A["cap_joints"]*JC)
    return F + nre_per_board(A["extended"]) + A["conn"] + n*per_px

# ── Architecture B: HUB75 passive matrix ──────────────────────────────────────
B = dict(led=0.025, led_joints=4,           # dumb RGB ~ same price as a smart clone (!)
         drv_ch=16, drv_cost=0.25, drv_joints=16,   # 16-ch constant-current col driver
         row_fixed=0.70, row_joints=12,             # decoder + source drivers
         conn=0.25, conn_joints=16,                 # HUB75 2x8 ribbon
         drv_caps=0.05, min_pitch=2.0, extended=4)

def cost_hub75(rows, cols, F2):
    n = rows*cols
    pitch = BOARD_W/cols
    F = F2 if pitch >= 3.0 else F2*1.6           # dense matrix -> 4-layer flex penalty
    n_drv = math.ceil(3*cols / B["drv_ch"])      # column drivers (all colors of active row)
    drivers = n_drv*B["drv_cost"] + n_drv*B["drv_joints"]*JC
    row = B["row_fixed"] + B["row_joints"]*JC
    conn = B["conn"] + B["conn_joints"]*JC
    leds = n*(B["led"] + B["led_joints"]*JC)
    return F + nre_per_board(B["extended"]) + drivers + row + conn + B["drv_caps"] + leds, F, n_drv

def densest(arch, F):
    """Walk pitch fine→coarse; return the densest grid whose cost ≤ BUDGET."""
    best = None
    p = 2.0
    while p <= 20.0:
        rows, cols, n = grid_for_pitch(p)
        if arch == "A":
            if p >= A["min_pitch"]:
                c = cost_addressable(n, F)
                if c <= BUDGET and (best is None or n > best[2]):
                    best = (p, (rows, cols), n, c, A["layers"])
        else:
            if p >= B["min_pitch"]:
                c, Fused, ndrv = cost_hub75(rows, cols, F)
                layers = 2 if p >= 3.0 else 4
                if c <= BUDGET and (best is None or n > best[2]):
                    best = (p, (rows, cols), n, c, layers, ndrv)
        p += 0.25
    return best

def report(F):
    print(f"\n===== Flex fab F = ${F:.1f}/board (2-layer) =====")
    a = densest("A", F)
    b = densest("B", F)
    if a:
        p,(r,c),n,cost,lay = a
        print(f"  A) Addressable : {r}x{c:>3} = {n:>4} px  @ {p:.2f}mm pitch  "
              f"({lay}-layer)  cost ${cost:.2f}")
    else:
        print("  A) Addressable : (no grid fits $10)")
    if b:
        p,(r,c),n,cost,lay,ndrv = b
        print(f"  B) HUB75       : {r}x{c:>3} = {n:>4} px  @ {p:.2f}mm pitch  "
              f"({lay}-layer, {ndrv} col-drivers)  cost ${cost:.2f}")
    else:
        print("  B) HUB75       : (no grid fits $10)")

if __name__ == "__main__":
    print(f"Fixed: {BOARD_W:.0f}x{BOARD_H:.0f}mm flex, qty {QTY}, budget ${BUDGET:.0f}/board")
    print(f"LED price (both): ${A['led']:.3f}  | NRE incl. ${FIXT:.0f} FPC fixtures")
    for F in (3.0, 4.0, 6.0):
        report(F)
    # LED-price sensitivity at F=4 (the swing input besides fab)
    print("\n===== LED-price sensitivity (F=$4) =====")
    for led in (0.015, 0.025, 0.040):
        A["led"] = led; B["led"] = led
        a = densest("A", 4.0); b = densest("B", 4.0)
        ap = f"{a[2]:>4} px @ {a[0]:.2f}mm" if a else "  (none fits)"
        bp = f"{b[2]:>4} px @ {b[0]:.2f}mm" if b else "  (none fits)"
        print(f"  LED ${led:.3f}:  A addressable {ap}   |   B hub75 {bp}")

    # FPC fixture-NRE sensitivity (the assumption under challenge), F=4, LED $0.025
    A["led"] = 0.025; B["led"] = 0.025
    print("\n===== FPC fixture-NRE sensitivity (F=$4, LED $0.025) =====")
    for fx in (8, 4, 0):
        FIXT = fx * 23.57
        a = densest("A", 4.0); b = densest("B", 4.0)
        ap = f"{a[2]:>4} px @ {a[0]:.2f}mm" if a else "(none)"
        bp = f"{b[2]:>4} px @ {b[0]:.2f}mm" if b else "(none)"
        print(f"  {fx} fixtures (${fx*23.57:>3.0f} NRE):  A addressable {ap}   |   B hub75 {bp}")
