#!/usr/bin/env python3
"""
flex-led-matrix — parametric generator for an addressable RGB flex panel.

Emits a JLCPCB-submittable pricing package for one panel design:
  out/bom.csv          JLC BOM   (Comment, Designator, Footprint, LCSC Part #)
  out/cpl.csv          JLC CPL   (Designator, Mid X, Mid Y, Layer, Rotation)  [mm]
  out/fab-params.md    the values to type into JLC's PCB instant-quote form
  out/cost-rollup.md   an auditable qty-100 cost estimate (JLC Economic PCBA model)
  out/preview.svg      a layout sanity-check (pixels, caps, holes, stiffeners)

Everything is parametric: change PARAMS, re-run, re-price. The point is to find
the cost-sensitive knobs, not to draw a finished board (routing is deferred —
the panel is a regular serpentine grid, so placement is deterministic).
"""

import csv, os, math

# ───────────────────────── PARAMETERS (sweep these) ─────────────────────────
PARAMS = dict(
    rows=8, cols=32,            # 8x32 = 256 pixels
    pitch_mm=5.0,               # pixel center-to-center; edge margin = pitch/2 (seam continuity)
    qty=100,                    # boards in the order

    # LED: integrated RGB smart pixel (decision locked in BRIEF.md)
    led_lcsc="C965555",         # WS2812B-2020, Worldsemi
    led_comment="WS2812B-2020",
    led_footprint="LED-WS2812B-2020",
    led_pads=4,
    led_unit_usd=0.0709,        # CALIBRATED to JLC quote 2026-06-29 (JLC-sourced; no vol discount)
    led_extended=True,          # feeder fee applies once

    # Decoupling cap: ratio = pixels per cap (1 = one cap each; 2/4 = shared)
    cap_lcsc="C1525",           # 100nF 0402 X7R, JLC Basic
    cap_comment="100nF 0402",
    cap_footprint="C0402",
    cap_pads=2,
    cap_unit_usd=0.0015,        # CALIBRATED to JLC quote
    cap_extended=True,          # got a feeder loading fee in the real quote
    cap_ratio=1,                # pixels per decoupling cap

    # Edge connectors: data-in + data-out (power handled by solder/bus pads — see notes)
    conn_lcsc="C2829380",       # placeholder: 3-pin 1.0mm wire-to-board; swap when chosen
    conn_comment="CONN-3P",
    conn_footprint="CONN-1x3-P1.0",
    conn_pads=3,
    conn_unit_usd=0.05,
    conn_extended=True,
    conn_count=0,   # interconnect (data+power chaining) deferred — omit from quote BOM (was placeholder C2829380)

    # Flex fab estimate (real number comes from the instant quote; this is for expectation only)
    flex_usd_per_board=1.45,    # CALIBRATED: real JLC flex fab $144.54/100 (board+ENIG+eng)

    # Registration (mechanical indexing onto a rigid backer — the reason for custom panels)
    reg_holes=2,                # 1 round datum + 1 slot
    reg_hole_dia_mm=2.0,
    stiffeners=2,               # FR4 stiffener under each reg hole; keep < 4 to dodge JLC surcharge

    # ── JLC Standard PCBA cost model — CALIBRATED to real quote 2026-06-29 ──
    jlc_setup_usd=25.56,        # real Standard PCBA setup
    jlc_stencil_usd=8.21,
    jlc_joint_usd=0.00132,      # real: $203.11 SMT / (1536 joints x 100 boards)
    jlc_feeder_usd=1.53,        # real: $3.06 / 2 items
    jlc_fixtures=2,             # real: $49.25 PCB assembly fixture (~2 x $24.63)
    jlc_fixture_usd=24.63,
    jlc_post_stiffener_per_pcs=0.0,     # no separate line in real quote (packaging $0.51 negligible)
)


def geometry(p):
    """Board outline + serpentine pixel coordinates. Pixels centered pitch/2 from each edge."""
    pitch, rows, cols = p["pitch_mm"], p["rows"], p["cols"]
    board_w = cols * pitch
    board_h = rows * pitch
    pix = []  # (designator_index, x, y) in serpentine (data-chain) order
    idx = 0
    for r in range(rows):
        col_iter = range(cols) if r % 2 == 0 else range(cols - 1, -1, -1)
        for c in col_iter:
            x = pitch / 2 + c * pitch
            y = pitch / 2 + r * pitch
            pix.append((idx, x, y))
            idx += 1
    return board_w, board_h, pix


def build(p):
    board_w, board_h, pix = geometry(p)
    n_led = len(pix)
    n_cap = math.ceil(n_led / p["cap_ratio"])

    # ---- CPL rows (Designator, Mid X, Mid Y, Layer, Rotation) ----
    cpl = []
    for i, x, y in pix:
        cpl.append((f"D{i+1}", x, y, "Top", 0))
    # one cap placed just below every cap_ratio-th pixel
    cap_no = 0
    for i, x, y in pix:
        if i % p["cap_ratio"] == 0:
            cap_no += 1
            cpl.append((f"C{cap_no}", x, y - 1.2, "Top", 0))
    # connectors on the two short edges, mid-height
    conn_pos = [(0.0, board_h / 2), (board_w, board_h / 2)]
    for k in range(p["conn_count"]):
        cx, cy = conn_pos[k % len(conn_pos)]
        cpl.append((f"J{k+1}", cx, cy, "Top", 90 if k == 0 else 270))

    # ---- BOM rows (grouped) ----
    def desigs(prefix, n): return " ".join(f"{prefix}{i+1}" for i in range(n))
    bom = [
        (p["led_comment"],  desigs("D", n_led), p["led_footprint"],  p["led_lcsc"]),
        (p["cap_comment"],  desigs("C", n_cap), p["cap_footprint"],  p["cap_lcsc"]),
    ]
    if p["conn_count"] > 0:   # interconnect is a deferred design decision; 0 = omit for clean quote
        bom.append((p["conn_comment"], desigs("J", p["conn_count"]), p["conn_footprint"], p["conn_lcsc"]))

    # ---- joints ----
    joints = n_led * p["led_pads"] + n_cap * p["cap_pads"] + p["conn_count"] * p["conn_pads"]

    return dict(board_w=board_w, board_h=board_h, pix=pix, n_led=n_led, n_cap=n_cap,
                cpl=cpl, bom=bom, joints=joints)


def cost(p, b):
    qty = p["qty"]
    # one-time (NRE)
    extended = (1 if p["led_extended"] else 0) + (1 if p["cap_extended"] else 0) + \
               (p["conn_count"] > 0 and p["conn_extended"])
    feeders = extended * p["jlc_feeder_usd"]
    fixtures = p["jlc_fixtures"] * p["jlc_fixture_usd"]
    nre = p["jlc_setup_usd"] + p["jlc_stencil_usd"] + feeders + fixtures

    # per-board recurring
    parts = (b["n_led"] * p["led_unit_usd"] + b["n_cap"] * p["cap_unit_usd"] +
             p["conn_count"] * p["conn_unit_usd"])
    assembly = b["joints"] * p["jlc_joint_usd"]
    post_stiff = p["jlc_post_stiffener_per_pcs"]
    flex = p["flex_usd_per_board"]
    per_board_recurring = parts + assembly + post_stiff + flex

    total = nre + per_board_recurring * qty
    per_board = total / qty
    return dict(nre=nre, feeders=feeders, fixtures=fixtures, parts=parts, assembly=assembly,
                flex=flex, post_stiff=post_stiff, per_board_recurring=per_board_recurring,
                total=total, per_board=per_board,
                led_share=b["n_led"] * p["led_unit_usd"] / per_board_recurring)


def write_csvs(outdir, b):
    with open(os.path.join(outdir, "bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        w.writerows(b["bom"])
    with open(os.path.join(outdir, "cpl.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for d, x, y, layer, rot in b["cpl"]:
            w.writerow([d, f"{x:.4f}mm", f"{y:.4f}mm", layer, rot])


def write_fab_params(outdir, p, b):
    with open(os.path.join(outdir, "fab-params.md"), "w") as f:
        f.write(f"""# JLCPCB PCB instant-quote inputs — baseline panel

Type these into https://cart.jlcpcb.com/quote (Flexible PCB). No Gerber needed for the price.

| Field | Value |
|---|---|
| Base material | **Flex** (polyimide) |
| Dimensions | **{b['board_w']:.1f} x {b['board_h']:.1f} mm** |
| Layers | 2 |
| Quantity | {p['qty']} |
| Coverlay | both sides (yellow) |
| Stiffener | FR4, {p['stiffeners']}x small pads under registration holes (keep < 4 to avoid surcharge) |
| Surface finish | ENIG (keep ENIG area < 30% to avoid surcharge) |
| Copper weight | 1 oz (revisit — power rails may want 2 oz; see cost-rollup) |
| Min hole | {p['reg_hole_dia_mm']:.1f} mm (registration NPTH) |

Pixels: {p['rows']} x {p['cols']} = {b['n_led']}, pitch {p['pitch_mm']} mm, edge margin {p['pitch_mm']/2} mm.
For SMT assembly cost, also upload `bom.csv` + `cpl.csv` (PCBA add-on).
""")


def write_cost(outdir, p, b, c):
    with open(os.path.join(outdir, "cost-rollup.md"), "w") as f:
        f.write(f"""# Baseline cost rollup — qty {p['qty']} (JLC Economic PCBA model)

**Authoritative number comes from JLC's quote tool** (upload bom/cpl, type fab params).
This is the expectation-setting estimate from published JLC rates.

Panel: {p['rows']}x{p['cols']} = {b['n_led']} px, {b['board_w']:.0f}x{b['board_h']:.0f} mm, pitch {p['pitch_mm']} mm.
Joints/panel: {b['joints']}  ({b['n_led']}x{p['led_pads']} LED + {b['n_cap']}x{p['cap_pads']} cap + {p['conn_count']}x{p['conn_pads']} conn)

## One-time (NRE)
| Item | $ |
|---|---|
| Setup + stencil | {p['jlc_setup_usd']+p['jlc_stencil_usd']:.2f} |
| Feeders (extended parts) | {c['feeders']:.2f} |
| FPC fixtures ({p['jlc_fixtures']} x ${p['jlc_fixture_usd']}) | {c['fixtures']:.2f} |
| **NRE total** | **{c['nre']:.2f}** |

## Per board (recurring)
| Item | $/board |
|---|---|
| LEDs ({b['n_led']} x ${p['led_unit_usd']}) | {b['n_led']*p['led_unit_usd']:.2f} |
| Caps ({b['n_cap']} x ${p['cap_unit_usd']}) | {b['n_cap']*p['cap_unit_usd']:.2f} |
| Connectors | {p['conn_count']*p['conn_unit_usd']:.2f} |
| Assembly ({b['joints']} joints x ${p['jlc_joint_usd']}) | {c['assembly']:.2f} |
| Flex fab (est) | {c['flex']:.2f} |
| Post-SMT stiffener | {c['post_stiff']:.3f} |
| **Per-board recurring** | **{c['per_board_recurring']:.2f}** |

## Total
| | |
|---|---|
| NRE + {p['qty']} x recurring | **${c['total']:.0f}** |
| **Per board (amortized)** | **${c['per_board']:.2f}** |
| LED share of per-board | **{c['led_share']*100:.0f}%** |

### Cost levers (most → least impact)
1. **LED unit price dominates (~{c['led_share']*100:.0f}%).** A cheaper compatible part (clone ~$0.02-0.03)
   saves ~${b['n_led']*(p['led_unit_usd']-0.025):.0f}/board. This is the lever.
2. **Flex fab area** — pitch/package set board area; smaller = cheaper fab (but LED count fixed at {b['n_led']}).
3. **Cap sharing** (cap_ratio 2-4) saves only ~${b['n_cap']*p['cap_unit_usd']*0.75:.2f}/board — noise. Keep 1:1 for robustness.
""")


def write_preview(outdir, p, b):
    W, H = b["board_w"], b["board_h"]
    s = 4  # px per mm
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*s}" height="{H*s}" '
           f'viewBox="0 0 {W} {H}">',
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="#111" stroke="#0af" stroke-width="0.3"/>']
    for i, x, y in b["pix"]:
        out.append(f'<rect x="{x-1}" y="{y-1}" width="2" height="2" fill="#3c3"/>')
    # registration holes near opposite corners (interior gaps)
    for (hx, hy) in [(p["pitch_mm"], p["pitch_mm"]), (W - p["pitch_mm"], H - p["pitch_mm"])]:
        out.append(f'<circle cx="{hx}" cy="{hy}" r="{p["reg_hole_dia_mm"]/2}" fill="#f55"/>')
    out.append("</svg>")
    with open(os.path.join(outdir, "preview.svg"), "w") as f:
        f.write("\n".join(out))


def main():
    p = PARAMS
    outdir = os.path.join(os.path.dirname(__file__), "..", "out")
    os.makedirs(outdir, exist_ok=True)
    b = build(p)
    c = cost(p, b)
    write_csvs(outdir, b)
    write_fab_params(outdir, p, b)
    write_cost(outdir, p, b, c)
    write_preview(outdir, p, b)
    print(f"Panel: {p['rows']}x{p['cols']} = {b['n_led']} px | {b['board_w']:.0f}x{b['board_h']:.0f} mm "
          f"| {b['joints']} joints/board")
    print(f"BOM lines: {len(b['bom'])} | CPL rows: {len(b['cpl'])}")
    print(f"NRE ${c['nre']:.0f} | per-board ${c['per_board']:.2f} | "
          f"qty {p['qty']} total ${c['total']:.0f} | LEDs = {c['led_share']*100:.0f}% of board")
    print("wrote: out/bom.csv out/cpl.csv out/fab-params.md out/cost-rollup.md out/preview.svg")


if __name__ == "__main__":
    main()
