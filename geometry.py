"""Build the engine geometry from sizing.json (all radii in mm).

Writes per-part STL files, one combined OBJ with material groups, and a
dimension table. Concept geometry for review: surfaces of revolution plus
simplified blade plates. Lengths of the non-combustor sections are assumed.
"""
import json, math, numpy as np, struct, os

Z = json.load(open("sizing.json"))
g = Z["geometry"]; comb = Z["combustor"]
mm = 1000.0
# ---- axial layout (mm). Combustor length comes from sizing, others are assumed ----
L_inlet, L_comp, L_diff = 60.0, 50.0, 30.0
L_comb = comb["length_m"] * mm
L_turb, L_nozz = 40.0, 40.0
x_comp0 = L_inlet
x_diff0 = x_comp0 + L_comp
x_comb0 = x_diff0 + L_diff
x_turb0 = x_comb0 + L_comb
x_nozz0 = x_turb0 + L_turb
x_end = x_nozz0 + L_nozz

rt2, rh2 = g["2"]["rt"] * mm, g["2"]["rh"] * mm
rtC, rhC = g["C"]["rt"] * mm, g["C"]["rh"] * mm
rt3, rh3 = g["3"]["rt"] * mm, g["3"]["rh"] * mm
rt4, rh4 = g["4"]["rt"] * mm, g["4"]["rh"] * mm
rtc_comb, rhc_comb = comb["rt_m"] * mm, comb["rh_m"] * mm
rexit = g["e"]["D_exit"] * mm / 2

def ease(a, b, t):
    """Smooth transition from a to b, t in [0,1]."""
    s = 0.5 - 0.5 * math.cos(math.pi * t)
    return a + (b - a) * s

def profile_outer():
    """(x, r) outer casing line from inlet to nozzle exit."""
    pts = []
    for t in np.linspace(0, 1, 13): pts.append((ease(0, x_comp0, t), rt2))              # inlet
    for t in np.linspace(0, 1, 16): pts.append((ease(x_comp0, x_diff0, t), ease(rt2, rtC, t)))  # compressor
    for t in np.linspace(0, 1, 16): pts.append((ease(x_diff0, x_comb0, t), ease(rtC, rtc_comb, t)))  # diffuser
    for t in np.linspace(0, 1, 30): pts.append((ease(x_comb0, x_turb0, t), ease(rtc_comb, rt3, t)))  # combustor
    for t in np.linspace(0, 1, 16): pts.append((ease(x_turb0, x_nozz0, t), ease(rt3, rt4, t)))  # turbine
    for t in np.linspace(0, 1, 16): pts.append((ease(x_nozz0, x_end, t), ease(rt4, rexit, t)))  # nozzle
    return np.array(pts)

def profile_hub():
    pts = []
    for t in np.linspace(0, 1, 13): pts.append((ease(0, x_comp0, t), rh2))
    for t in np.linspace(0, 1, 16): pts.append((ease(x_comp0, x_diff0, t), ease(rh2, rhC, t)))
    for t in np.linspace(0, 1, 16): pts.append((ease(x_diff0, x_comb0, t), ease(rhC, rhc_comb, t)))
    for t in np.linspace(0, 1, 30): pts.append((ease(x_comb0, x_turb0, t), ease(rhc_comb, rh3, t)))
    for t in np.linspace(0, 1, 16): pts.append((ease(x_turb0, x_nozz0, t), ease(rh3, rh4, t)))
    for t in np.linspace(0, 1, 16): pts.append((ease(x_nozz0, x_end, t), ease(rh4, 0.0, t)))  # tail cone
    return np.array(pts)

def revolve(prof, n=72, flip=False):
    """Triangles of a surface of revolution about the x axis."""
    tris = []
    th = np.linspace(0, 2 * math.pi, n + 1)
    for i in range(len(prof) - 1):
        x0, r0 = prof[i]; x1, r1 = prof[i + 1]
        for j in range(n):
            a0, a1 = th[j], th[j + 1]
            p00 = (x0, r0 * math.cos(a0), r0 * math.sin(a0))
            p01 = (x0, r0 * math.cos(a1), r0 * math.sin(a1))
            p10 = (x1, r1 * math.cos(a0), r1 * math.sin(a0))
            p11 = (x1, r1 * math.cos(a1), r1 * math.sin(a1))
            t1 = (p00, p10, p11); t2 = (p00, p11, p01)
            if flip: t1 = t1[::-1]; t2 = t2[::-1]
            tris += [t1, t2]
    return tris

def blade_row(x, rt, rh, count, chord, thick=0.6, phase=0.0):
    """Simple blade plates: each blade is a thin radial plate."""
    tris = []
    for k in range(count):
        a = phase + 2 * math.pi * k / count
        w = (chord / 2) / max(rt, 1)            # angular half-width at the tip
        da = thick / 2 / max(rt, 1)
        def pt(r, ang): return (x, r * math.cos(ang), r * math.sin(ang))
        for r0, r1 in [(rh, rt)]:
            A = pt(r0, a - w); B = pt(r0, a + w); C = pt(r1, a + w); D = pt(r1, a - w)
            tris += [(A, B, C), (A, C, D)]
            # thickness faces
            A2 = pt(r0, a - w - da); B2 = pt(r0, a + w + da); C2 = pt(r1, a + w + da); D2 = pt(r1, a - w - da)
            tris += [(A2, B2, C2), (A2, C2, D2)]
    return tris

def write_stl(path, tris, name="part"):
    with open(path, "w") as f:
        f.write(f"solid {name}\n")
        for t in tris:
            a, b, c = [np.array(p) for p in t]
            nrm = np.cross(b - a, c - a); L = np.linalg.norm(nrm)
            nrm = nrm / L if L > 0 else np.array([0, 0, 0])
            f.write(f"  facet normal {nrm[0]:.6e} {nrm[1]:.6e} {nrm[2]:.6e}\n    outer loop\n")
            for p in (a, b, c): f.write(f"      vertex {p[0]:.6e} {p[1]:.6e} {p[2]:.6e}\n")
            f.write("    endloop\n  endfacet\n")
        f.write(f"endsolid {name}\n")

def write_obj(path, groups, mtl):
    """groups: list of (name, material, triangles)."""
    idx = 1
    with open(path, "w") as f:
        f.write(f"mtllib {mtl}\n")
        for name, mat, tris in groups:
            f.write(f"g {name}\nusemtl {mat}\n")
            for t in tris:
                for p in t: f.write(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
                f.write(f"f {idx} {idx+1} {idx+2}\n"); idx += 3

parts = {}
parts["casing_outer"] = revolve(profile_outer(), flip=False)
parts["hub"] = revolve(profile_hub(), flip=True)
# blade rows (counts are assumed: 16 compressor blades per row, 24 turbine blades per row)
comp_rows = [x_comp0 + 8 + 10 * i for i in range(5)]
turb_rows = [x_turb0 + 8 + 10 * i for i in range(3)]
blades = []
for xr in comp_rows:
    t = (xr - x_comp0) / L_comp
    rt = ease(rt2, rtC, min(max(t, 0), 1)); rh = ease(rh2, rhC, min(max(t, 0), 1))
    blades += blade_row(xr, rt, rh, 16, chord=0.8 * (rt - rh))
for xr in turb_rows:
    t = (xr - x_turb0) / L_turb
    rt = ease(rt3, rt4, min(max(t, 0), 1)); rh = ease(rh3, rh4, min(max(t, 0), 1))
    blades += blade_row(xr, rt, rh, 24, chord=0.8 * (rt - rh))
parts["blades"] = blades

os.makedirs("cad", exist_ok=True)
for name, tris in parts.items():
    write_stl(f"cad/{name}.stl", tris, name)
groups = [("casing", "casing_mat", parts["casing_outer"]), ("hub", "hub_mat", parts["hub"]), ("blades", "blade_mat", parts["blades"])]
write_obj("cad/engine_assembly.obj", groups, "engine_assembly.mtl")
open("cad/engine_assembly.mtl", "w").write(
"newmtl casing_mat\nKd 0.55 0.60 0.66\nnewmtl hub_mat\nKd 0.80 0.80 0.82\nnewmtl blade_mat\nKd 0.90 0.45 0.10\n")

allpts = np.array([p for name in parts for t in parts[name] for p in t])
bbox = dict(x_min=allpts[:, 0].min(), x_max=allpts[:, 0].max(), y_min=allpts[:, 1].min(), y_max=allpts[:, 1].max(), z_min=allpts[:, 2].min(), z_max=allpts[:, 2].max())
layout = dict(inlet=(0, x_comp0), compressor=(x_comp0, x_diff0), diffuser=(x_diff0, x_comb0), combustor=(x_comb0, x_turb0), turbine=(x_turb0, x_nozz0), nozzle=(x_nozz0, x_end))
json.dump(dict(bbox=bbox, layout=layout, radii=dict(rt2=rt2, rh2=rh2, rtC=rtC, rhC=rhC, rtc_comb=rtc_comb, rhc_comb=rhc_comb, rt3=rt3, rh3=rh3, rt4=rt4, rh4=rh4, rexit=rexit),
               comp_rows=comp_rows, turb_rows=turb_rows, triangles={k: len(v) for k, v in parts.items()}), open("geometry.json", "w"), indent=1, default=float)
if __name__ == "__main__":
    print("layout (mm):", {k: (round(a,1), round(b,1)) for k,(a,b) in layout.items()})
    print("bounding box (mm): length %.1f, width %.1f, height %.1f" % (bbox["x_max"]-bbox["x_min"], bbox["y_max"]-bbox["y_min"], bbox["z_max"]-bbox["z_min"]))
    print("max diameter (mm): %.1f" % (2*max(rtc_comb, rt2)))
    print("triangles:", {k: len(v) for k, v in parts.items()})
    print("files:", sorted(os.listdir("cad")))
