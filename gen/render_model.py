#!/usr/bin/env python3
"""
Build a presentation GLB of the flex LED panel: a gently-curved (flexible!) substrate
with 256 emissive pixels lit in a vivid addressable gradient. Geometry is generated
directly as meshes (curve + per-pixel emissive material), then exported as a Y-up GLB
for the product-design Blender pipeline.
"""
import os, colorsys
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

ROWS, COLS, PITCH = 8, 32, 5.0
W, H = COLS * PITCH, ROWS * PITCH      # 160 x 40 mm
R = 240.0                              # bend radius (gentle convex curve = "flex")
SUB_T = 0.9                            # substrate thickness (mm, visually exaggerated)
LED, LED_H = 2.4, 0.9                  # pixel footprint / height

OUT = os.path.join(os.path.dirname(__file__), "..", "out", "renders")


def bend(x, y, z):
    """Map a flat board point (x in [0,W], y in [0,H], z=height above surface) onto a
    cylinder of radius R whose axis is parallel to Y — convex toward +Z at the center."""
    th = (x - W / 2.0) / R
    rad = R + z
    return np.array([rad * np.sin(th), y - H / 2.0, rad * np.cos(th) - R])


def build_slab(nu=120, nv=28):
    us, vs = np.linspace(0, W, nu), np.linspace(0, H, nv)
    verts, faces = [], []

    def grid(z):
        base = len(verts)
        for x in us:
            for y in vs:
                verts.append(bend(x, y, z))
        return base

    tb, bb = grid(0.0), grid(-SUB_T)
    ix = lambda base, i, j: base + i * nv + j
    def quad(a, b, c, d): faces.extend([[a, b, c], [a, c, d]])

    for i in range(nu - 1):
        for j in range(nv - 1):
            quad(ix(tb, i, j), ix(tb, i, j + 1), ix(tb, i + 1, j + 1), ix(tb, i + 1, j))      # top
            quad(ix(bb, i, j), ix(bb, i + 1, j), ix(bb, i + 1, j + 1), ix(bb, i, j + 1))      # bottom
    for i in range(nu - 1):                                                                   # long sides
        quad(ix(tb, i, 0), ix(tb, i + 1, 0), ix(bb, i + 1, 0), ix(bb, i, 0))
        quad(ix(tb, i, nv - 1), ix(bb, i, nv - 1), ix(bb, i + 1, nv - 1), ix(tb, i + 1, nv - 1))
    for j in range(nv - 1):                                                                   # short ends
        quad(ix(tb, 0, j), ix(bb, 0, j), ix(bb, 0, j + 1), ix(tb, 0, j + 1))
        quad(ix(tb, nu - 1, j), ix(tb, nu - 1, j + 1), ix(bb, nu - 1, j + 1), ix(bb, nu - 1, j))
    return trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)


def pixel_color(r, c):
    hue = ((c / COLS) + (r / ROWS) * 0.30) % 1.0      # diagonal rainbow sweep
    return colorsys.hsv_to_rgb(hue, 0.92, 1.0)


def main():
    os.makedirs(OUT, exist_ok=True)
    scene = trimesh.Scene()

    sub = build_slab()
    sub.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(
        name="substrate", baseColorFactor=(0.045, 0.05, 0.06, 1.0),
        metallicFactor=0.15, roughnessFactor=0.5, doubleSided=True))
    scene.add_geometry(sub, geom_name="substrate")

    for r in range(ROWS):
        for c in range(COLS):
            x, y = PITCH / 2 + c * PITCH, PITCH / 2 + r * PITCH
            th = (x - W / 2.0) / R
            box = trimesh.creation.box(extents=[LED, LED, LED_H])
            box.apply_transform(trimesh.transformations.rotation_matrix(th, [0, 1, 0]))
            n = np.array([np.sin(th), 0.0, np.cos(th)])
            box.apply_translation(bend(x, y, 0) + n * (LED_H / 2))
            cr, cg, cb = pixel_color(r, c)
            box.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(
                name=f"led_{r}_{c}", baseColorFactor=(cr * 0.3, cg * 0.3, cb * 0.3, 1.0),
                emissiveFactor=(cr, cg, cb), metallicFactor=0.0, roughnessFactor=0.4,
                doubleSided=True))
            scene.add_geometry(box, geom_name=f"led_{r}_{c}")

    scene.apply_transform(trimesh.transformations.rotation_matrix(-1.5708, [1, 0, 0]))  # Z-up -> Y-up
    path = os.path.join(OUT, "panel.glb")
    scene.export(path)
    print(f"wrote {path} | geoms={len(scene.geometry)} | extents={np.round(scene.extents,1)}")


if __name__ == "__main__":
    main()
