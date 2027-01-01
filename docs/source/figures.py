"""Картинки инструкции из сеток out/parts.pkl.

Запуск: python figures.py s8 - рисует одну картинку. Рядом с PNG пишет json с проекцией, по нему подписи в PDF
попадают точно в деталь. Все сразу рисует build.py.
"""
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image

OUT = Path(__file__).resolve().parent / "out"

COLORS = {
    "base": (.95, .55, .15), "platform": (.30, .72, .76), "yoke": (.55, .80, .30), "camera": (.50, .51, .54),
    "vtx": (.30, .30, .33), "button": (1, .80, .05), "coax": (.13, .13, .14), "antenna": (.16, .16, .17),
    "ant_cable": (.16, .16, .17), "rod": (.94, .84, .58), "fan": (.36, .44, .62), "servo": (.46, .37, .68),
    "shaft": (.80, .80, .83), "cable": (.85, .45, .15), "horn": (.24, .24, .27), "tie_": (.88, .16, .16), "s_": (.82, .82, .86),
    "wire_T": (.60, .60, .62), "wire_R": (.97, .97, .97), "wire_G": (.12, .12, .12), "wire_V": (.88, .12, .12),
    "lead0": (.45, .25, .12), "lead1": (.86, .12, .10), "lead2": (.96, .60, .10),        # минус, плюс, сигнал
}

HORN = ["horn", "s_horn0", "s_horn1", "s_horn2"]
YOKE = ["yoke", "s_yoke0", "s_yoke1"]
WIRES, LONG = ([f"{k}_{name}" for name in "TRGV"] for k in ("wire", "long"))
VTX = ["vtx", "button", "s_vtx0", "s_vtx1"]
CAM = ["camera", "s_cam0", "s_cam1", "coax"]
ANT = ["rod", "antenna", "ant_cable", "tie_ant0", "tie_ant1"]
TOP = ["platform", *HORN, *YOKE, *VTX, *CAM, *ANT]
CENTER = ["platform", *HORN, *YOKE, *CAM[:3], *(f"center_{k}" for k in (*VTX, "coax", *ANT, *WIRES))]      # антенна по центру
SERVO = ["servo", "shaft", "s_tab0", "s_tab1"]
BASE_SCREWS = [f"s_base{i}" for i in range(4)]
STAND = ["base", "servo", "shaft", "cable", "s_tab0", "s_tab1", *BASE_SCREWS]
LEAD = ["lead0", "lead1", "lead2"]


def new(names, *shift):
    """То, что ставится на этом шаге: полный цвет, можно отодвинуть от своего места."""
    return [(name, shift or (0, 0, 0), True) for name in names]


def old(*groups):
    """То, что уже стоит: бледным."""
    return [(name, (0, 0, 0), False) for group in groups for name in group]


def in_a_row(direction, step, *angles):
    """Поворотник несколько раз в ряд на картинке, у каждого своё положение сервы в градусах."""
    x, y = -direction[1], direction[0]                                # вправо по картинке
    k = step / math.hypot(x, y)
    items = []
    for i, angle in enumerate(angles):
        at = (i - (len(angles) - 1) / 2) * k
        items += new(TOP + WIRES, x * at, y * at, 0, angle) + new(STAND, x * at, y * at, 0)
    return items


# имя: (детали, направление на камеру, размер картинки)
FIGURES = {
    "cover": (new(TOP) + new(STAND) + new(LONG) + new(["tie_base"]), (95, 120, 72), (1600, 1330)),
    "pan": (in_a_row((70, 130, 62), 78, -45, 0, 45), (70, 130, 62), (1600, 800)),
    "s1": (new(["horn"]), (0, 0, 1), (1600, 760)),
    "s2": (new(["platform"]) + new(["horn"], 0, 0, 14) + new(HORN[1:], 0, 0, 27), (-48, 92, 92), (1600, 1120)),
    "s3": (old(["platform"], HORN) + new(["yoke"], 0, 0, 15) + new(["s_yoke0", "s_yoke1"], 0, 0, -15),
           (52, 110, -34), (1600, 1000)),
    "s4a": (old(["platform"], HORN, YOKE) + new(["vtx", "button", *WIRES], 0, 0, 27), (58, 108, 62), (1080, 1240)),
    "s4b": (old(["platform"], HORN, YOKE, ["vtx", "button"], WIRES) + new(["s_vtx0", "s_vtx1"], 0, -17, 0),
            (-62, -122, 66), (1080, 1240)),
    "s5": (old(["platform"], HORN, YOKE, VTX, WIRES) + new(["camera", "coax"]) + new(["s_cam1"], 12, 0, 0)
           + new(["s_cam0"], -12, 0, 0), (-66, 105, 62), (1600, 1040)),
    "s6": (old(["platform"], HORN, YOKE, VTX, WIRES, CAM) + new(ANT), (88, -108, 50), (1200, 1300)),
    "s7": (new(["base"]) + new(["servo", "shaft", "cable"], 27, 0, 0) + new(["s_tab0", "s_tab1"], 0, 0, 14)
           + new(BASE_SCREWS, 0, 0, 13), (62, -108, 78), (1600, 1040)),
    "s7b": (new(["base"]) + new(SERVO) + new(LEAD), (20, 95, -70), (1000, 1060)),
    "s8": (old(STAND) + new(TOP, 0, 0, 19) + new(WIRES, 0, 0, 19) + new(["s_shaft"], 0, 0, 64), (86, 118, 48), (1240, 1330)),
    "s9": (old(TOP, STAND) + new(LONG) + new(["tie_base"]), (92, -108, 34), (1200, 1240)),
    "center": (new(CENTER), (108, -68, 44), (1200, 1400)),
    "fan": (old(["platform"], HORN, YOKE, VTX[:2], WIRES, CAM, ANT) + new(["fan"], 0, -16, 0)
            + new(["s_fan0", "s_fan1"], 0, -30, 0), (74, -112, 46), (1200, 1200)),
}
# здесь кадр строится только по этим деталям, остальное можно обрезать краем картинки
FOCUS = {"s4b": ("platform", "vtx", "s_vtx"), "s9": ("platform", "yoke", "base", "s_base", "long", "tie_base")}


def color(name):
    name = name.removeprefix("center_").replace("long_", "wire_")
    return COLORS[max((k for k in COLORS if name.startswith(k)), key=len)]


def place(points, move, axis_y):
    """Сдвинуть деталь, а если в move есть четвёртое число, сначала повернуть её на столько градусов вокруг вала сервы."""
    if len(move) == 4:
        c, s = math.cos(math.radians(move[3])), math.sin(math.radians(move[3]))
        x, y = points[:, 0], points[:, 1] - axis_y
        points = np.c_[c * x - s * y, s * x + c * y + axis_y, points[:, 2]]
    return points + np.array(move[:3], np.float32)


def frame(name, items, meshes, u, v, size, axis_y):
    """Середина и половина высоты кадра в мм, чтобы детали заняли картинку с полем 6 %."""
    points = []
    for part, shift, _ in items:
        if name in FOCUS and not part.startswith(FOCUS[name]):
            continue
        pts = place(meshes[part][0], shift, axis_y)
        points.append(np.c_[pts @ u, pts @ v])
    points = np.vstack(points)
    (x0, y0), (x1, y1) = points.min(0), points.max(0)
    half = max((y1 - y0) / 2, (x1 - x0) / 2 * size[1] / size[0]) * 1.06
    return u * (x0 + x1) / 2 + v * (y0 + y1) / 2, half


def draw(name):
    with open(OUT / "parts.pkl", "rb") as f:
        meshes, at = pickle.load(f)
    items, direction, size = FIGURES[name]
    w = np.array(direction, float) / np.linalg.norm(direction)    # на камеру; u вправо, v вверх по картинке
    up = np.array((0, 1, 0) if abs(w[2]) > 0.99 else (0, 0, 1), float)
    u = np.cross(up, w)
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    focus, half = frame(name, items, meshes, u, v, size, at["y0"])

    plot = pv.Plotter(off_screen=True, window_size=size)
    plot.set_background("white")
    for part, shift, fresh in items:
        points, faces = meshes[part]
        body = pv.PolyData(place(points, shift, at["y0"]), np.hstack([np.full((len(faces), 1), 3, np.int32), faces]))
        c = np.array(color(part))
        plot.add_mesh(body, color=tuple(c if fresh else c * 0.34 + 0.66), ambient=0.36, specular=0.08, smooth_shading=False)
    plot.camera_position = [tuple(focus + w * 400), tuple(focus), tuple(up)]
    plot.enable_parallel_projection()
    plot.camera.parallel_scale = half
    plot.camera.clipping_range = (1, 900)
    plot.enable_anti_aliasing("ssaa")
    Image.fromarray(plot.screenshot(return_img=True)).save(OUT / f"{name}.png", optimize=True)
    plot.close()
    view = {"u": u.tolist(), "v": v.tolist(), "focus": focus.tolist(), "half": half, "size": size}
    (OUT / f"{name}.json").write_text(json.dumps(view), encoding="utf-8")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        draw(arg)
