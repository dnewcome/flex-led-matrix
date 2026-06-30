# flex-led-matrix — kickoff brief

## Problem
Build a large flexible display from **tileable** RGB LED panels by designing the panel
as my *own* flex PCBA fabricated in bulk at JLCPCB — with a parametric design so I can
explore cost / manufacturability across configurations. Panels must index into a grid
with **perfect inter-panel alignment via registration holes on the flex PCB** (this is
the whole reason for custom panels instead of off-the-shelf strips).

## Done looks like
A baseline **8×32 integrated-RGB addressable flex panel** with a *verified JLCPCB cost
estimate at qty 100* (flex fab **+** assembly), before tweaking parameters.

## Architecture decisions (locked)
- **Addressable smart-pixel**, not HUB75 (no per-board MCU / serial mux needed).
- **Integrated, RGB-only** pixel (WS2812B / SK6812-class) — chosen over external-IC
  RGBCCT (WS2805) and over HUB75 to keep component count and cost down.
- **Baseline-first:** verify a fixed-design cost, then sweep.

## Baseline assumptions (all parametric knobs — flip any)
- **Part:** WS2812B-2020 (integrated, RGB, 5V) — cheapest compact baseline; swap to a
  cheaper clone, SK6812, or 12V WS2815 in the sweep.
- **Pitch:** ~4 mm → ~32 × 128 mm active area for 8×32.
- **Stackup:** 2-layer flex.
- **Per board:** 256 LEDs + per-pixel decoupling caps + power/data connectors.
- **Registration:** grid-indexing holes on the board (see constraints below).

## In scope for v1 (first slice)
1. Parametric baseline board: pixel array + serpentine data + power rails.
2. **Registration/alignment holes** in the board outline, on a grid referenced to the
   pixel pitch, with stiffeners where holes/connectors take mechanical load.
3. Board area + BOM → **JLCPCB qty-100 fab + assembly cost**.

## Not now (deferred until baseline cost is known)
- Inter-panel **electrical** chaining logic (data/power hand-off topology, software).
- Host controller + firmware/software.
- 12V/24V power-distribution optimization and full multi-panel power budget.
- Enclosure / backer-frame mechanical design (beyond the hole pattern the panel needs).

## Tiling constraints this creates (load-bearing for the outline)
- **Seam continuity:** for pixels to stay on a uniform grid across abutting panels, the
  edge margin must be **pitch/2** on each tiling edge (board active width = Ncols × pitch,
  pixels centered ½-pitch from each edge). Gets the panel-to-panel spacing right.
- **Registration holes:** positioned on a grid that's an integer relationship to pixel
  pitch so the hole pattern is consistent panel-to-panel; tight position tolerance;
  likely **NPTH dowel holes** referencing a rigid backer (flex alone won't hold alignment).
- **Stiffeners:** bare flex tears at loaded holes — registration holes (and connectors)
  likely need **FR4/polyimide stiffeners**, which is a JLCPCB flex cost adder that must
  be in the baseline so the number is honest.

## Open question (riskiest unknown)
Does rolling my own flex PCBA at qty 100 actually beat buying COTS flexible panels on
cost — *once registration holes + stiffeners are included*? Sub-risks: flex assembly
**yield** on 256 fine-pitch parts, and **power** (256 × WS2812B full-white ≈ 15 A / 77 W
per panel at 5V → real power connectors + copper, and the main argument for a 12V sweep).

## First slice
Define the parametric baseline → compute board area + BOM (incl. registration holes +
stiffeners) → pull the JLCPCB qty-100 fab+assembly figure. Execute with the
**pcb-layout** skill (code-driven, JLCPCB-stocked parts, parametric).
