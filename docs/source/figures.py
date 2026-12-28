"""Картинки инструкции из сеток out/parts.pkl.

Запуск: python figures.py s8 - рисует одну картинку. Рядом с PNG пишет json с проекцией, по нему подписи в PDF
попадают точно в деталь. Все сразу рисует build.py.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image

OUT = Path(__file__).resolve().parent / "out"

COLORS = {
    "base": (.95, .55, .15), "platform": (.30, .72, .76), "yoke": (.55, .80, .30), "camera": (.50, .51, .54),
    "vtx": (.30, .30, .33), "coax": (.13, .13, .14), "antenna": (.16, .16, .17), "ant_cable": (.16, .16, .17),
    "servo": (.46, .37, .68), "shaft": (.80, .80, .83), "cable": (.85, .45, .15), "horn": (.24, .24, .27),
    "tie_": (.88, .16, .16), "s_": (.82, .82, .86),
    "wire": ((.60, .60, .62), (.97, .97, .97), (.12, .12, .12), (.88, .12, .12)),       # T, R, G, V
    "lead": ((.45, .25, .12), (.86, .12, .10), (.96, .60, .10)),                         # минус, плюс, сигнал
}

HORN = ["horn", "s_horn0", "s_horn1", "s_horn2", "s_horn3"]
YOKE = ["yoke", "s_yoke0", "s_yoke1"]
VTX = ["vtx", "s_vtx0", "s_vtx1"]
CAM = ["camera", "s_cam0", "s_cam1", "coax"]
ANT = ["antenna", "ant_cable", "tie_ant0", "tie_ant1"]
TOP = ["platform", *HORN, *YOKE, *VTX, *CAM, *ANT, "tie_wire"]
SERVO = ["servo", "shaft", "s_tab0", "s_tab1"]
BASE_SCREWS = [f"s_base{i}" for i in range(4)]
STAND = ["base", "servo", "shaft", "cable", "s_tab0", "s_tab1", *BASE_SCREWS]
FREE, TIED = ([f"wire_{k}{i}" for i in range(4)] for k in ("free", "tied"))
LEAD = ["lead0", "lead1", "lead2"]


def new(names, *shift):
    """То, что ставится на этом шаге: полный цвет, можно отодвинуть от своего места."""
    return [(name, shift or (0, 0, 0), True) for name in names]


def old(*groups):
    """То, что уже стоит: бледным."""
    return [(name, (0, 0, 0), False) for group in groups for name in group]


# имя: (детали, направление на камеру, размер картинки)
FIGURES = {
    "cover": (new(TOP) + new(STAND) + new(TIED) + new(["tie_base"]), (95, 120, 72), (1600, 1330)),
    "s1": (new(["horn"]), (0, 0, 1), (1600, 760)),
    "s2": (new(["platform"]) + new(["horn"], 0, 0, 14) + new(HORN[1:], 0, 0, 27), (48, 92, 92), (1600, 1120)),
    "s3": (old(["platform"], HORN) + new(["yoke"], 0, 0, 15) + new(["s_yoke0", "s_yoke1"], 0, 0, -15),
           (52, 110, -34), (1600, 1000)),
    "s4a": (old(["platform"], HORN, YOKE) + new(["vtx"], 0, 0, 27), (58, 108, 62), (1080, 1240)),
    "s4b": (old(["platform"], HORN, YOKE, ["vtx"]) + new(["s_vtx0", "s_vtx1"], 0, -17, 0), (-62, -122, 66), (1080, 1240)),
    "s5": (old(["platform"], HORN, YOKE, VTX) + new(FREE) + new(["tie_wire"]), (-50, -100, -66), (1600, 1000)),
    "s6": (old(["platform"], HORN, YOKE, VTX) + new(["camera", "coax"]) + new(["s_cam1"], 12, 0, 0)
           + new(["s_cam0"], -12, 0, 0), (-66, 105, 62), (1600, 1040)),
    "s7": (old(["platform"], HORN, YOKE, VTX, CAM) + new(ANT), (88, -108, 66), (1600, 1100)),
    "s8": (new(["base"]) + new(["servo", "shaft", "cable"], 27, 0, 0) + new(["s_tab0", "s_tab1"], 0, 0, 14)
           + new(BASE_SCREWS, 0, 0, 13), (62, -108, 78), (1600, 1040)),
    "s8b": (new(["base"]) + new(SERVO) + new(LEAD), (20, 95, -70), (1000, 1060)),
    "s9": (old(STAND) + new(TOP, 0, 0, 19) + new(["s_shaft"], 0, 0, 64), (86, 118, 48), (1240, 1330)),
    "s10": (old(TOP, STAND) + new(TIED) + new(["tie_base", "tie_wire"]), (-92, -112, 40), (1600, 1100)),
}
# здесь кадр строится только по этим деталям, остальное можно обрезать краем картинки
FOCUS = {"s4b": ("platform", "vtx", "s_vtx"), "s5": ("platform", "tie_wire")}


def color(name):
    key = max((k for k in COLORS if name.startswith(k)), key=len)
    value = COLORS[key]
    return value[int(name[-1])] if isinstance(value[0], tuple) else value


def frame(name, items, meshes, bottom, u, v, size):
    """Середина и половина высоты кадра в мм, чтобы детали заняли картинку с полем 6 %."""
    points = []
    for part, shift, _ in items:
        if name in FOCUS and not part.startswith(FOCUS[name]):
            continue
        pts = meshes[part][0] + np.array(shift)
        if name == "s5":                                          # вид снизу: верх стенки не нужен
            pts = pts[pts[:, 2] < bottom + 15]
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
    focus, half = frame(name, items, meshes, at["z0"], u, v, size)

    plot = pv.Plotter(off_screen=True, window_size=size)
    plot.set_background("white")
    for part, shift, fresh in items:
        points, faces = meshes[part]
        body = pv.PolyData(points + np.array(shift, np.float32), np.hstack([np.full((len(faces), 1), 3, np.int32), faces]))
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
