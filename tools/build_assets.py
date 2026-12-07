#!/usr/bin/env python3
"""
build_assets.py  --  .bbmodel (Modded Entity, ไม่มีกระดูก)  ->  GeckoLib assets
  * จัดกลุ่มลูกบาศก์ 98 ชิ้นเป็นกระดูก (body/neck/head/jaw/ขา 4/หาง 3)
  * เขียน  american_crocodile.geo.json
  * เขียน  american_crocodile.animation.json  (idle, walk, swim, float, bite)
  * แยกเท็กซ์เจอร์ png
  * สร้าง preview.png ไว้ตรวจท่าทาง

ถ้าในเกมแขน/ขาหมุนกลับด้าน ให้สลับค่าด้านล่าง (FLIP_*) แล้วรันใหม่
"""
import json, math, base64, sys, os
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R

HERE = Path(__file__).parent
SRC  = HERE / "source_model.bbmodel"
OUT  = HERE / "out"                      # preview.png
ASSETS = HERE.parent / "src/main/resources/assets/american_crocodile"
for sub in ("geo", "animations", "textures/entity"): (ASSETS / sub).mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

MODEL_ID = "american_crocodile"
SHIFT = np.array([0.6, 0.0, 6.0])      # ขยับโมเดลให้จุดกำเนิด entity อยู่กลางลำตัว
# ---- สลับถ้าทิศทางหมุนในเกมผิด (ปกติไม่ต้องแก้) ----
FLIP_ROT_X = True    # Blockbench->Bedrock: x หมุนกลับเครื่องหมาย
FLIP_ROT_Y = True
FLIP_POS_X = True

d = json.load(open(SRC))
E = d["elements"]

def corners(e):
    fr = np.array(e["from"]); to = np.array(e["to"])
    o  = np.array(e.get("origin", [0, 0, 0])); r = e.get("rotation") or [0, 0, 0]
    pts = np.array([[x, y, z] for x in (fr[0], to[0]) for y in (fr[1], to[1]) for z in (fr[2], to[2])])
    return R.from_euler("xyz", r, degrees=True).apply(pts - o) + o

C = [corners(e) for e in E]

# ------------------------------------------------------------------ จัดกลุ่ม
assign = {}
def put(ids, bone):
    for i in ids: assign[i] = bone

put([14,15,16,35,37,39,43,62,82,83,84,85,86], "body")
put([56,57,58,77,78], "neck")
put([34,36,38], "front_left_leg");  put([87,88,89], "front_right_leg")
put([40,41,42], "hind_left_leg");   put([90,91,92], "hind_right_leg")
put([17,94,18,24,93,61,95], "tail1")
put([19,96,44,97], "tail2")
put([20,45,21,22,23,50], "tail3")
for i, c in enumerate(C):
    if i in assign: continue
    assert c[:, 2].mean() < -21.5, f"cube {i} ไม่มีกลุ่ม"
    jaw = c[:, 1].min() <= 1.6 and c[:, 1].mean() < 2.6
    assign[i] = "jaw" if jaw else "head"
assert len(assign) == len(E)

BONES = {  # name: (parent, pivot ใน editor-space ก่อนขยับ)
 "root":            (None,    (-0.6, 0.0, -5.5)),
 "body":            ("root",  (-0.6, 3.0, -5.5)),
 "neck":            ("body",  (-0.6, 3.5, -17.5)),
 "head":            ("neck",  (-0.6, 3.5, -24.5)),
 "jaw":             ("head",  (-0.6, 1.8, -23.5)),
 "front_left_leg":  ("body",  (-4.2, 1.6, -14.2)),
 "front_right_leg": ("body",  ( 3.0, 1.6, -14.2)),
 "hind_left_leg":   ("body",  (-5.0, 3.5,   3.5)),
 "hind_right_leg":  ("body",  ( 3.8, 3.5,   3.5)),
 "tail1":           ("body",  (-0.6, 3.0,   6.5)),
 "tail2":           ("tail1", (-0.6, 3.0,  19.5)),
 "tail3":           ("tail2", (-0.6, 3.0,  31.6)),
}

# ------------------------------------------------------------------ geo.json
def r3(v): return [round(float(x), 4) for x in v]
def sx(v): return -v if FLIP_POS_X else v

geo_bones = []
for name, (parent, piv) in BONES.items():
    b = {"name": name}
    if parent: b["parent"] = parent
    p = np.array(piv) + SHIFT
    b["pivot"] = r3([sx(p[0]), p[1], p[2]])
    cubes = []
    for i, e in enumerate(E):
        if assign[i] != name: continue
        fr = np.array(e["from"]) + SHIFT; to = np.array(e["to"]) + SHIFT
        size = to - fr
        cube = {"origin": r3([-(fr[0] + size[0]) if FLIP_POS_X else fr[0], fr[1], fr[2]]),
                "size": r3(size), "uv": [int(e.get("uv_offset", [0, 0])[0]), int(e.get("uv_offset", [0, 0])[1])]}
        rot = e.get("rotation") or [0, 0, 0]
        if any(abs(x) > 1e-6 for x in rot):
            o = np.array(e.get("origin", [0, 0, 0])) + SHIFT
            cube["pivot"] = r3([sx(o[0]), o[1], o[2]])
            cube["rotation"] = r3([-rot[0] if FLIP_ROT_X else rot[0],
                                   -rot[1] if FLIP_ROT_Y else rot[1], rot[2]])
        if e.get("mirror_uv"): cube["mirror"] = True
        cubes.append(cube)
    if cubes: b["cubes"] = cubes
    geo_bones.append(b)

geo = {"format_version": "1.12.0", "minecraft:geometry": [{
    "description": {"identifier": f"geometry.{MODEL_ID}",
                    "texture_width": d["resolution"]["width"], "texture_height": d["resolution"]["height"],
                    "visible_bounds_width": 10, "visible_bounds_height": 4, "visible_bounds_offset": [0, 1, 0]},
    "bones": geo_bones}]}
json.dump(geo, open(ASSETS / "geo" / f"{MODEL_ID}.geo.json", "w"), indent=1)

# ------------------------------------------------------------------ texture
tex = d["textures"][0]["source"].split(",", 1)[1]
(ASSETS / "textures/entity" / f"{MODEL_ID}.png").write_bytes(base64.b64decode(tex))

# ------------------------------------------------------------------ animations
# เขียนเป็น "editor-space" (มุมมองเดียวกับใน Blockbench) แล้วแปลงตอนเขียนไฟล์
def S(t, f, T, n=12):
    """sample ฟังก์ชัน f(phase) เป็นคีย์เฟรม n ช่วงต่อรอบ"""
    return {round(T * k / n, 4): f(2 * math.pi * k / n) for k in range(n + 1)}

def mix(*chans):
    out = {}
    for c in chans:
        for t, v in c.items(): out.setdefault(t, [0, 0, 0])
    for t in out:
        out[t] = [sum(c[t][i] if c is not None else 0 for c in chans) for i in range(3)]
    return out

ANIMS = {}   # name -> (length, loop, {bone: {rot: {t:[..]}, pos: {t:[..]}}})

def gait(T=1.0):
    A_F, A_H, LIFT = 24, 20, 12
    bones = {}
    legs = {"front_left_leg": (0, -1, A_F), "hind_right_leg": (0, +1, A_H),
            "front_right_leg": (math.pi, +1, A_F), "hind_left_leg": (math.pi, -1, A_H)}
    for n, (ph, side, A) in legs.items():
        # side=-1 -> ขาซ้าย : ก้าวไปหน้า = ry ติดลบ
        ry = S(0, lambda p, ph=ph, side=side, A=A: [0, side * A * math.sin(p + ph), 0], T)
        rz = S(0, lambda p, ph=ph, side=side: [0, 0, side * LIFT * max(0.0, math.cos(p + ph))], T)
        bones[n] = {"rot": mix(ry, rz)}
    bones["body"] = {"rot": S(0, lambda p: [0, -3 * math.sin(p), 1.2 * math.sin(2 * p)], T),
                     "pos": S(0, lambda p: [0, 0.25 * math.sin(2 * p), 0], T)}
    bones["neck"] = {"rot": S(0, lambda p: [0, 3 * math.sin(p), 0], T)}
    bones["head"] = {"rot": S(0, lambda p: [0, 2 * math.sin(p - .4), 0], T)}
    bones["tail1"] = {"rot": S(0, lambda p: [0, 8 * math.sin(p - 0.6), 0], T)}
    bones["tail2"] = {"rot": S(0, lambda p: [0, 10 * math.sin(p - 1.2), 0], T)}
    bones["tail3"] = {"rot": S(0, lambda p: [0, 12 * math.sin(p - 1.8), 0], T)}
    return bones
ANIMS["walk"] = (1.0, True, gait(1.0))

def swim(T=1.2):
    bones = {}
    for n, side in (("front_left_leg", -1), ("hind_left_leg", -1), ("front_right_leg", 1), ("hind_right_leg", 1)):
        # พับขาไปข้างหลัง (ซ้าย = ry บวก)
        bones[n] = {"rot": S(0, lambda p, side=side: [0, -side * (38 + 5 * math.sin(p)), -side * 6], T)}
    bones["body"] = {"rot": S(0, lambda p: [0, 5 * math.sin(p + .3), 0], T)}
    bones["neck"] = {"rot": S(0, lambda p: [0, -4 * math.sin(p), 0], T)}
    bones["head"] = {"rot": S(0, lambda p: [0, -4 * math.sin(p - .5), 0], T)}
    bones["tail1"] = {"rot": S(0, lambda p: [0, 18 * math.sin(p - .8), 0], T)}
    bones["tail2"] = {"rot": S(0, lambda p: [0, 26 * math.sin(p - 1.6), 0], T)}
    bones["tail3"] = {"rot": S(0, lambda p: [0, 32 * math.sin(p - 2.4), 0], T)}
    return bones
ANIMS["swim"] = (1.2, True, swim(1.2))

def floatidle(T=3.0):
    bones = {}
    for n, side, ph in (("front_left_leg", -1, 0), ("hind_left_leg", -1, 1.5),
                        ("front_right_leg", 1, 3.0), ("hind_right_leg", 1, 4.5)):
        bones[n] = {"rot": S(0, lambda p, side=side, ph=ph: [0, -side * (26 + 8 * math.sin(p + ph)), 0], T)}
    bones["body"] = {"pos": S(0, lambda p: [0, 0.3 * math.sin(p), 0], T),
                     "rot": S(0, lambda p: [0.8 * math.sin(p + 1), 0, 0.8 * math.sin(p)], T)}
    bones["tail1"] = {"rot": S(0, lambda p: [0, 5 * math.sin(p - .5), 0], T)}
    bones["tail2"] = {"rot": S(0, lambda p: [0, 7 * math.sin(p - 1.0), 0], T)}
    bones["tail3"] = {"rot": S(0, lambda p: [0, 9 * math.sin(p - 1.5), 0], T)}
    return bones
ANIMS["float"] = (3.0, True, floatidle(3.0))

def idle(T=4.0):
    bones = {}
    bones["body"] = {"pos": S(0, lambda p: [0, 0.18 * (0.5 + 0.5 * math.sin(p)), 0], T)}
    bones["neck"] = {"rot": S(0, lambda p: [0.8 * math.sin(p), 0, 0], T)}
    bones["head"] = {"rot": S(0, lambda p: [1.2 * math.sin(p - .5), 1.5 * math.sin(p / 2), 0], T)}
    bones["jaw"]  = {"rot": {0.0: [0, 0, 0], 1.6: [0, 0, 0], 2.0: [-3, 0, 0], 2.4: [-3, 0, 0], 2.8: [0, 0, 0], 4.0: [0, 0, 0]}}
    bones["tail1"] = {"rot": S(0, lambda p: [0, 2.5 * math.sin(p / 2), 0], T)}
    bones["tail2"] = {"rot": S(0, lambda p: [0, 4 * math.sin(p / 2 - .8), 0], T)}
    bones["tail3"] = {"rot": S(0, lambda p: [0, 5 * math.sin(p / 2 - 1.6), 0], T)}
    return bones
ANIMS["idle"] = (4.0, True, idle(4.0))

# ขย้ำ: ยื่นคอ -> ฮุบ (ขากรรไกรเปิด 40 องศา) -> งับ -> ถอยกลับ
ANIMS["bite"] = (0.7, False, {
    "body": {"pos": {0.0: [0, 0, 0], 0.2: [0, 0.4, 1.0], 0.35: [0, 0, -2.5], 0.7: [0, 0, 0]},
             "rot": {0.0: [0, 0, 0], 0.2: [-4, 0, 0], 0.35: [5, 0, 0], 0.7: [0, 0, 0]}},
    "neck": {"rot": {0.0: [0, 0, 0], 0.2: [8, 0, 0], 0.35: [-6, 0, 0], 0.7: [0, 0, 0]},
             "pos": {0.0: [0, 0, 0], 0.2: [0, 0.4, 0], 0.35: [0, 0, 0], 0.7: [0, 0, 0]}},
    "head": {"rot": {0.0: [0, 0, 0], 0.2: [18, 0, 0], 0.35: [-8, 0, 0], 0.7: [0, 0, 0]}},
    "jaw":  {"rot": {0.0: [0, 0, 0], 0.2: [-42, 0, 0], 0.32: [-42, 0, 0], 0.4: [1, 0, 0], 0.7: [0, 0, 0]}},
    "tail1": {"rot": {0.0: [0, 0, 0], 0.35: [0, 10, 0], 0.7: [0, 0, 0]}},
    "tail2": {"rot": {0.0: [0, 0, 0], 0.35: [0, 14, 0], 0.7: [0, 0, 0]}},
    "tail3": {"rot": {0.0: [0, 0, 0], 0.35: [0, 18, 0], 0.7: [0, 0, 0]}},
})

def fr_rot(v): return [-v[0] if FLIP_ROT_X else v[0], -v[1] if FLIP_ROT_Y else v[1], v[2]]
def fr_pos(v): return [-v[0] if FLIP_POS_X else v[0], v[1], v[2]]

anim_json = {"format_version": "1.8.0", "animations": {}}
for name, (length, loop, bones) in ANIMS.items():
    ab = {}
    for b, ch in bones.items():
        o = {}
        if "rot" in ch: o["rotation"] = {f"{t:g}": r3(fr_rot(v)) for t, v in sorted(ch["rot"].items())}
        if "pos" in ch: o["position"] = {f"{t:g}": r3(fr_pos(v)) for t, v in sorted(ch["pos"].items())}
        ab[b] = o
    anim_json["animations"][f"animation.{MODEL_ID}.{name}"] = {
        "loop": loop, "animation_length": length, "bones": ab}
json.dump(anim_json, open(ASSETS / "animations" / f"{MODEL_ID}.animation.json", "w"), indent=1)

# ------------------------------------------------------------------ preview (FK ใน editor-space)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

def interp(track, t, length, loop):
    ks = sorted(track.items())
    if loop: t = t % length
    if t <= ks[0][0]: return np.array(ks[0][1], float)
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t <= t1:
            a = (t - t0) / (t1 - t0) if t1 > t0 else 0
            return np.array(v0, float) * (1 - a) + np.array(v1, float) * a
    return np.array(ks[-1][1], float)

def pose_at(anim, t):
    length, loop, bones = ANIMS[anim] if anim else (1, False, {})
    pose = {}
    for b, ch in bones.items():
        pose[b] = (interp(ch["rot"], t, length, loop) if "rot" in ch else np.zeros(3),
                   interp(ch["pos"], t, length, loop) if "pos" in ch else np.zeros(3))
    return pose

def bone_world(name, pose):
    parent, piv = BONES[name]
    rot, pos = pose.get(name, (np.zeros(3), np.zeros(3)))
    piv = np.array(piv, float)
    M = np.eye(4)
    M[:3, :3] = R.from_euler("xyz", rot, degrees=True).as_matrix()
    M[:3, 3] = piv + pos - M[:3, :3] @ piv
    return (bone_world(parent, pose) @ M) if parent else M

def render(anim, t, ax_side, ax_top, title):
    pose = pose_at(anim, t)
    cm = plt.get_cmap("tab20"); names = list(BONES)
    for i, c in enumerate(C):
        M = bone_world(assign[i], pose)
        p = (M[:3, :3] @ c.T).T + M[:3, 3]
        col = cm(names.index(assign[i]) % 20)
        for ax, (u, v) in ((ax_side, (2, 1)), (ax_top, (2, 0))):
            ax.add_patch(plt.Polygon([[p[:, u].min(), p[:, v].min()], [p[:, u].max(), p[:, v].min()],
                                      [p[:, u].max(), p[:, v].max()], [p[:, u].min(), p[:, v].max()]],
                                     alpha=.4, color=col, lw=0))
    ax_side.set_title(title)
    for ax, ylim in ((ax_side, (-2, 12)), (ax_top, (-14, 12))):
        ax.set_xlim(-40, 56); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.tick_params(labelsize=6)

shots = [(None, 0, "rest"), ("walk", 0.0, "walk t=0"), ("walk", 0.25, "walk t=.25"),
         ("swim", 0.3, "swim t=.3"), ("bite", 0.2, "bite t=.2 (open)"), ("bite", 0.35, "bite t=.35 (lunge)")]
fig, axs = plt.subplots(len(shots), 2, figsize=(16, 3.2 * len(shots)))
for (a, t, title), (s, tp) in zip(shots, axs):
    render(a, t, s, tp, title)
plt.tight_layout(); plt.savefig(OUT / "preview.png", dpi=50)
print("bones:", {b: sum(1 for v in assign.values() if v == b) for b in BONES})
print("assets ->", ASSETS)
