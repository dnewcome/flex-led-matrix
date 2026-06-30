#!/usr/bin/env python3
"""Cost-sensitivity sweep: re-price the panel under single-knob changes.
Flex fab is modeled per-cm^2 (calibrated to the baseline $6 / 64 cm^2) so pitch
changes move fab cost realistically. Rigid/qty variants override explicitly.
All non-quoted figures are estimates; confirm fab via JLC instant quote."""
import generate as g

BASE = g.PARAMS
FLEX_PER_CM2 = 6.0 / 64.0   # baseline: $6 over 16.0x4.0 cm

def run(name, **over):
    p = dict(BASE); p.update(over)
    b = g.build(p)
    if "flex_usd_per_board" not in over:       # area-scaled flex unless overridden
        area = (b["board_w"]/10) * (b["board_h"]/10)
        p["flex_usd_per_board"] = FLEX_PER_CM2 * area
    c = g.cost(p, b)
    return name, b, c, p

VARIANTS = [
    run("baseline  (WS2812B-2020, 5mm, flex, q100)"),
    run("clone LED @ $0.025",                 led_unit_usd=0.025),
    run("4mm pitch (smaller board)",          pitch_mm=4.0),
    run("rigid FR4 (no flex, no FPC fixtures)", flex_usd_per_board=1.5, jlc_fixtures=0),
    run("clone + 4mm + rigid",                led_unit_usd=0.025, pitch_mm=4.0,
                                              flex_usd_per_board=1.5, jlc_fixtures=0),
    run("qty 500 (amortize NRE, LED tier)",   qty=500, led_unit_usd=0.045),
    run("AGGRESSIVE addressable floor",        led_unit_usd=0.020, pitch_mm=4.0,
                                              flex_usd_per_board=1.2, jlc_fixtures=0,
                                              cap_ratio=4, qty=500),
]

# absolute silicon+assembly floor for THIS architecture (256 integrated pixels)
import generate as _g
_b = _g.build(dict(BASE, cap_ratio=4))
led_floor = 256 * 0.018                       # cheapest realistic clone ~$0.018
asm_floor = _b["joints"] * BASE["jlc_joint_usd"]
print()
print(f"Hard floor (256 integrated pixels, can't go below):")
print(f"  LEDs @ $0.018 = ${led_floor:.2f}/board   +   assembly {_b['joints']} joints = ${asm_floor:.2f}/board")
print(f"  => ${led_floor + asm_floor:.2f}/board before ANY PCB/fab/NRE")

print(f"{'variant':<42}{'$/board':>9}{'order $':>10}{'LED%':>7}{'board mm':>12}")
print("-" * 80)
for name, b, c, p in VARIANTS:
    dims = f"{b['board_w']:.0f}x{b['board_h']:.0f}"
    print(f"{name:<42}{c['per_board']:>9.2f}{c['total']:>10.0f}"
          f"{c['led_share']*100:>6.0f}%{dims:>12}")
