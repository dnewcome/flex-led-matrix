# flex-led-matrix

**A parametric, addressable RGB LED panel on flexible PCB — designed to be fabbed in bulk at JLCPCB, with a cost model validated against a real quote to within 3.4%.**

The goal: replace fiddly LED *strips* with flat, 2D, **grid-registered** flexible tiles that line up perfectly — and know exactly what they cost *before* committing a cent.

![hero render](out/renders/hero.png)

The baseline panel is **8×32 = 256 pixels**, **160 × 40 mm**, 5 mm pitch, 2-layer flex, WS2812B-2020-class integrated pixels. Every dimension is a parameter (`gen/generate.py`) — change rows/cols/pitch/LED and re-price instantly.

### The actual board

The PCBA is generated in code with [**tscircuit**](https://tscircuit.com) from the real JLCPCB parts (WS2812B-2020 `C965555` + 100 nF 0402 `C1525`). These are 3D views straight from the manufacturers' CAD models — `tscircuit/index.tsx` → `tsci export -f glb`:

| ![PCBA top](out/renders/pcba_top.png) | ![PCBA angle](out/renders/pcba_angle.png) |
|---|---|

---

# The economics (the whole point)

Custom LED hardware lives or dies on cost, so this project is really a **cost model with a board attached**. Here's the full breakdown.

## 1. The one-line cost model

> **board ≈ $2.31 + (pixels × $0.032)**
> *(qty 100, LEDs consigned @ $0.023, 1:1 decoupling caps; ~$0.030/px at 1:2 caps)*

- **$2.31/board** is *fixed* — flex fab + assembly setup + fixtures. It barely moves.
- **$0.032/pixel** is *marginal* — the LED + its 4 solder joints + a shared cap.

That's it. Once you accept those two constants, every design decision is arithmetic.

## 2. Validated against a real JLCPCB quote

The model was checked against an **itemized JLCPCB quote for 100 boards** — it matched the total to **3.4%**:

| Line item | Qty-100 total | Per board |
|---|---:|---:|
| Flex PCB fab (board + ENIG + eng.) | $144.54 | $1.45 |
| Components — **LEDs + caps** | **$1,852.64** | **$18.53** |
| SMT assembly (labor, ~1,536 joints/bd) | $203.11 | $2.03 |
| PCB assembly fixture (FPC carrier) | $49.25 | $0.49 |
| Setup + stencil + feeders | $36.83 | $0.37 |
| **Total** | **$2,286.88** | **$22.86** |

Two things this killed dead as cost levers:
- **Flex fab is cheap** — $1.45/board, not the $6 we'd guessed (4× off).
- **The FPC fixture is trivial** — $49.25 *total*, not the ~$189 we feared.

## 3. Where the money actually goes

**LEDs + caps are 81% of the board.** Everything else — fab, assembly, fixtures, setup — is a flat **~$2.31/board** that you cannot meaningfully optimize. So there is exactly **one** cost lever worth pulling: **the LED unit price.**

## 4. The only real lever: LED sourcing

At 100 boards you need **25,600 LEDs**, which is far more than JLCPCB keeps in its instant-assembly bin for *any* addressable LED. So at volume the LEDs are **pre-ordered** or, better, **consigned** (you buy them in bulk and ship them in). That's not a tax — it's the *opportunity*, because JLC's own sourcing price carries a fat markup:

| LED source | $/LED | → 256-px board | Order / 100 |
|---|---:|---:|---:|
| JLCPCB-sourced (as quoted) | $0.071 | $22.86 | $2,287 |
| Consigned, modest bulk | $0.040 | $14.96 | $1,496 |
| Consigned, good bulk | $0.030 | $12.40 | $1,240 |
| **Consigned @ your price** | **$0.023** | **~$10.5** | **~$1,050** |

**Consigning ≈ halves the order.** ($0.023 is a real, sourced quantity price — sub-$0.02 is not realistic for a small buyer.)

> ⚠️ **Catalog stock ≠ assembly-ready stock.** An LED can show 360k "in stock" on LCSC yet be **0** in JLC's SMT bin. Always check the JLCPCB part page's *In Stock* field, not the catalog.

## 5. Architecture: addressable vs HUB75

The instinct is "HUB75 is cheaper per pixel, use that for density." **At qty-100 custom, that's false:**

| @ $10/board, 160×40 flex | Max pixels |
|---|---:|
| **Addressable** (integrated WS2812-class) | **~110** |
| HUB75 (dumb LEDs + shared drivers) | ~64 |

Addressable wins density-per-dollar by **~1.7×** here, because:
- A bare RGB LED on LCSC (~$0.025–0.06) is **no cheaper** than an integrated WS2812 clone — the sub-$0.005 LEDs that make COTS HUB75 panels cheap require million-unit scale you don't have.
- HUB75 *adds* column drivers + row scan + a controller that buy **zero** pixels, and wants 4-layer flex.

The COTS HUB75 price advantage is a **mass-production** effect, not an architecture one. So: **own the addressable strip-replacement niche; don't fight HUB75 on high-density walls.**

## 6. What a budget buys (cost ↔ density)

Because fixed cost amortizes over pixels, *bigger boards are cheaper per pixel*. At realistic LED prices:

| LED $/ea | 256-px board | px @ $10 | px @ $12 |
|---:|---:|---:|---:|
| $0.030 | $12.40 | 195 | 245 |
| $0.040 | $14.96 | 155 | 196 |
| $0.050 | $17.52 | 129 | 163 |

## 7. vs LED strips — the actual use case

A strip is just WS2812Bs on flex, so the fair comparison is **$/LED**, and the panel's hidden bonus is that **alignment is built in** (strips are 1-D and floppy; you fight to align parallel runs):

| Panel pixels/board | Panel $/LED | vs strips |
|---:|---:|---|
| 64 | $0.067 | above both — don't make tiny panels |
| 128 | $0.048 | **beats retail**, above bulk |
| 256 | $0.039 | **beats retail**, above bulk |
| 512 | $0.035 | **= bulk strip**, ≪ retail |
| 1024 | $0.033 | **= bulk strip**, ≪ retail |

*Reference: bulk strip ~$0.02–0.035/LED · retail strip ~$0.05–0.10/LED.*

**Verdict:** if you buy strips at **retail** (most people do), the panel is **22–61% cheaper** at any board ≥128 px **and** solves alignment. Against rock-bottom bulk strips it reaches parity at ≥512 px. Either way you stop paying for channels and alignment labor. ✅ **Green-lit** as a strip replacement — provided you order ~100 boards/design (to amortize the ~$86 setup) and standardize on a couple of footprints.

## 8. Many shapes vs many copies (rigid art)

For one-off art (LED rings, sculptural boards) the regime flips:

- **Arbitrary PCB shape is free** — JLC prices on bounding-box area + layers + qty, *not* shape complexity. Rings, spirals, cutouts cost the same as a rectangle. (Multi-design panel fee is trivial: +$4.20 for 5+ designs.)
- **The split that matters is bare-fab vs assembled:**

| | Bare PCB (hand-solder) | JLC-assembled |
|---|---|---|
| Per-**design** overhead | ~$0 | **~$15–90 NRE each** (doesn't amortize across designs) |
| Best for | **many different shapes, few each** | **many copies of one shape** |

So: **many copies of one shape → JLC assembly** (the strip-replacement panel). **Many different shapes, few each → bare fab + hand-solder** (use 5050/3535 packages; 2020 is reflow-only).

## 9. Cost levers, ranked

1. **LED unit price** (~80% of cost) — consign bulk-direct. *Everything* else is rounding error.
2. **Board size** — bigger boards amortize the $2.31 fixed cost toward the $0.030/px floor.
3. **Order quantity** — amortizes the ~$86 NRE; improves LED tier.
4. ~~Cap sharing~~ (1:2 vs 1:1) — saves ~$0.50/board. Noise. Keep 1:1 unless you're chasing pennies.
5. ~~Flex fab / fixtures / pitch~~ — **not levers.** Don't bother.

---

# How it works

Everything is **code-driven and parametric** — the same scripts emit the cost estimate, the JLCPCB upload bundle, *and* these renders.

```
gen/generate.py      calibrated cost model → BOM.csv, CPL.csv, fab-params, cost-rollup, preview
gen/sweep.py         cost-sensitivity sweep across LED price / pitch / layers
gen/density.py       inverse solver: $budget + board size → max pixel density (addressable vs HUB75)
gen/kicad_board.py   emits a KiCad board (placement) → Gerbers/drill/CPL via kicad-cli
gen/render_model.py  builds the curved, lit GLB (trimesh) for the hero render
gen/blender_panel.py photoreal render (headless Blender, GPU; --studio for the PCBA, --emit for glow)
tscircuit/index.tsx  the PCBA in code (real JLCPCB parts) → 3D models → `tsci export -f glb`
out/                 generated artifacts: bom.csv, cpl.csv, jlc_gerbers.zip, renders/, …
```

Re-price any configuration:

```bash
python3 gen/generate.py     # edit PARAMS at the top first
python3 gen/sweep.py        # see the sensitivity table
python3 gen/density.py      # see $/budget → pixels
```

Regenerate the renders:

```bash
# stylized hero (curved, lit)
python3 gen/render_model.py
LC_ALL=C LANG=C blender -b -P gen/blender_panel.py -- out/renders/panel.glb out/renders/hero.png --emit 18
# real PCBA from tscircuit
(cd tscircuit && npx tsci export -f glb index.tsx -o ../out/renders/pcba.glb)
LC_ALL=C LANG=C blender -b -P gen/blender_panel.py -- out/renders/pcba.glb out/renders/pcba_top.png --studio --az 30 --el 34
```

---

# Status

- ✅ **Cost model built & validated** against a real JLCPCB quote (3.4%).
- ✅ **Two product directions** identified: strip-replacement panels (assembled, volume) and rigid art shapes (bare-fab + hand-solder).
- ✅ **Quote bundle** generated (`out/jlc_gerbers.zip`, `bom.csv`, `cpl.csv`).
- ⏭️ **Not yet done:** production routing + real footprints, panel-to-panel data/power interconnect, power-entry sizing (~15 A/panel at 5 V), registration-hole stiffener detail.

See [`BRIEF.md`](BRIEF.md) for the kickoff brief and [`NOTES.md`](NOTES.md) for the full decision log.

*Renders are illustrative (geometry is parametric, materials are presentation-grade — not a manufacturing drawing).*
