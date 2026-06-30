# flex-led-matrix — working notes

Running log of findings & decisions (complements `BRIEF.md`).

## STATUS — PAUSED 2026-06-30
Cost investigation **complete and validated against a real JLC quote**. No design committed, no order placed.

## Bottom line
- Custom addressable RGB **flex** panel, baseline **8×32 (160×40 mm, 5 mm pitch)**, qty 100.
- **Real JLC quote: $2,286.88 ($22.86/board)** — matched our model to **3.4%**.
- **LEDs = 81% of cost**; everything else (flex fab + assembly + fixtures) is only **~$2.31/board**.
- **Consigning LEDs @ $0.023** → **~$10.5/board** (full 256 px), **~$1,050/100** — roughly halves the order.

## Validated cost model
- **Formula: board ≈ $2.31 + (pixels × $0.032)**  (at $0.023 consigned LED, 1:1 caps; ~$0.030/px at 1:2 caps).
- Real JLC itemization, qty 100: flex fab **$1.45/bd**; LED+cap **$18.53/bd**; SMT assembly **$2.03/bd**;
  PCB assembly fixture **$49.25 total** ($0.49/bd); setup+stencil+feeders ~$0.37/bd.
- Calibrated in `gen/generate.py` — reproduces the quote to the penny.

## Key learnings
- **Addressable beats HUB75** on pixels-per-dollar at qty 100 (dumb LEDs aren't cheaper at LCSC; HUB75
  adds driver ICs + needs an external controller). Don't chase HUB75 density.
- **LED sourcing at volume:** 25k+ LEDs aren't in JLC's instant-assembly bin → **pre-order or CONSIGN**.
  Catalog stock (LCSC/tsci) ≠ JLC assembly-ready stock.
- **LCSC "clones" aren't cheaper;** real cost-down is **bulk-direct / consignment** (user's price ~$0.023).
- **Flex fab & fixtures are cheap** — overhead is NOT the lever; **LED unit price is the only lever.**

## Two product tracks
1. **Strip-replacement panels — GREEN-LIT.** Many copies of ONE shape → JLC-assembled. Beats the user's
   **retail** strips ($0.05–0.10/LED) by **22–61%** at any board ≥128 px, and bundles the parallel-run
   alignment that strips can't. Needs **~100 boards/design** to amortize NRE; standardize on 1–2 footprints;
   **bigger boards = cheaper/LED** (512 px → $0.035, 1024 px → $0.033).
   *Next:* target layout — parallel-run count + pitch between runs + run length + LED density.
2. **Rigid art shapes (LED rings / sculpture) — bare fab + hand-solder.** Arbitrary outline is **free**
   (priced on bbox area, not shape). Dodge per-design assembly NRE (~$15–90 each) by hand-soldering.
   Use **5050/3535** packages (hand-solderable; 2020 is reflow-only). Many-different-shapes-few-each.
   *Next:* a specific shape to generate + price.

## Deferred / not done
- Production board: real routed Gerbers + production footprints (only a placement-only quote bundle exists).
- Panel-to-panel interconnect (data + power chaining).
- Power entry sizing (~15 A/panel at 5 V full white).
- Registration holes + stiffeners detail (use the `pcb-enclosure-fit` skill).

## Files / tools
- `BRIEF.md` — kickoff brief + locked decisions.
- `gen/generate.py` — calibrated cost model + BOM/CPL/fab-params/preview generator.
- `gen/sweep.py` — cost-sensitivity sweep · `gen/density.py` — $/budget → pixel-density solver.
- `gen/kicad_board.py` — placement-only KiCad board → Gerbers via kicad-cli.
- `out/` — `bom.csv`, `cpl.csv`, `jlc_gerbers.zip`, `fab-params.md`, `cost-rollup.md`, `preview.png`.

## To resume
Bring a concrete target — a strip run to replace, or an art shape — and the parametric generator turns it
into a board + a price from the calibrated model in one step.
