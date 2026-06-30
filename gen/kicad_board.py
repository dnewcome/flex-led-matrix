#!/usr/bin/env python3
"""
Emit a minimal-but-valid KiCad 9 .kicad_pcb for the baseline panel — footprints
PLACED on the serpentine grid (no routing; routing doesn't change a JLC quote).
Then kicad-cli exports Gerbers + drill + CPL for upload.

Parts are real (WS2812B-2020 C965555, 100nF 0402 C1525); footprints are simple
stand-ins with correct pad COUNT/placement so the assembly quote (per-joint, per-part)
and the fab quote (outline 160x40, 2-layer) are accurate.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from generate import PARAMS, build

OUT = os.path.join(os.path.dirname(__file__), "..", "out")

HEADER = '''(kicad_pcb
  (version 20241229)
  (generator "flexledmatrix")
  (generator_version "9.0")
  (general (thickness 0.2))
  (paper "A4")
  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (44 "Edge.Cuts" user)
  )
  (setup (pad_to_mask_clearance 0.0))
  (net 0 "")
'''

def pad(n, dx, dy, sx, sy):
    return (f'    (pad "{n}" smd rect (at {dx:.3f} {dy:.3f}) (size {sx} {sy}) '
            f'(layers "F.Cu" "F.Paste" "F.Mask"))')

def fp(lib, ref, x, y, rot, pads):
    body = "\n".join(pads)
    return (f'  (footprint "{lib}" (layer "F.Cu") (at {x:.3f} {y:.3f} {rot})\n'
            f'    (attr smd)\n'
            f'    (fp_text reference "{ref}" (at 0 0) (layer "F.SilkS") '
            f'(effects (font (size 0.4 0.4) (thickness 0.06))))\n'
            f'{body}\n  )')

def led(ref, x, y, rot):
    pads = [pad(1, -0.85, 0.5, 0.7, 0.5), pad(2, -0.85, -0.5, 0.7, 0.5),
            pad(3, 0.85, -0.5, 0.7, 0.5), pad(4, 0.85, 0.5, 0.7, 0.5)]
    return fp("led:WS2812B-2020", ref, x, y, rot, pads)

def cap(ref, x, y, rot):
    pads = [pad(1, -0.48, 0, 0.5, 0.5), pad(2, 0.48, 0, 0.5, 0.5)]
    return fp("cap:C0402", ref, x, y, rot, pads)

def conn(ref, x, y, rot):
    pads = [pad(1, -1.0, 0, 0.6, 1.5), pad(2, 0.0, 0, 0.6, 1.5), pad(3, 1.0, 0, 0.6, 1.5)]
    return fp("conn:CONN-1x3", ref, x, y, rot, pads)

def npth(ref, x, y):
    return (f'  (footprint "mh:NPTH2mm" (layer "F.Cu") (at {x:.3f} {y:.3f})\n'
            f'    (attr exclude_from_pos_files exclude_from_bom)\n'
            f'    (pad "" np_thru_hole circle (at 0 0) (size 2.2 2.2) (drill 2.0) '
            f'(layers "*.Cu" "*.Mask"))\n  )')

def edge(W, H):
    L = []
    pts = [(0, 0), (W, 0), (W, H), (0, H), (0, 0)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L.append(f'  (gr_line (start {x1} {y1}) (end {x2} {y2}) '
                 f'(stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))')
    return "\n".join(L)

def main():
    p = PARAMS
    b = build(p)
    W, H = b["board_w"], b["board_h"]
    parts = []
    for des, x, y, layer, rot in b["cpl"]:
        if des.startswith("D"):
            parts.append(led(des, x, y, rot))
        elif des.startswith("C"):
            parts.append(cap(des, x, y, rot))
        elif des.startswith("J"):
            parts.append(conn(des, x, y, rot))
    # registration holes (interior gaps near opposite corners)
    parts.append(npth("H1", p["pitch_mm"], p["pitch_mm"]))
    parts.append(npth("H2", W - p["pitch_mm"], H - p["pitch_mm"]))

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "flex_led_matrix.kicad_pcb")
    with open(path, "w") as f:
        f.write(HEADER)
        f.write("\n".join(parts))
        f.write("\n")
        f.write(edge(W, H))
        f.write("\n)\n")
    print(f"wrote {path}: {len(parts)} footprints, board {W:.0f}x{H:.0f} mm")

if __name__ == "__main__":
    main()
