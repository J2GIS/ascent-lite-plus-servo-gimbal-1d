"""Детали для картинок инструкции: всё из модели и то, чего в ней нет: стяжки, провода, винты к шасси.

Запуск: python parts.py - пишет в out/parts.pkl сетки деталей в координатах сборки и точки, к которым цепляются подписи.
"""
import pickle
import sys
from pathlib import Path

import numpy as np
from build123d import (Align, Axis, Box, Circle, Cylinder, Edge, Face, Plane, Pos, Rectangle, Rot, Solid, Vector, Wire,
                       extrude, fillet, make_hull, offset)

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "model"))

import pan_mount as m  # noqa: E402
import params as p  # noqa: E402
import reference_parts as ref  # noqa: E402
from devices import device  # noqa: E402

T = m.T
Z0 = m.platform_z(p.SRV, p.HORN)                                  # низ платформы в сборке
Y0 = m.shaft_y(p.SRV)
UP = Pos(0, Y0, Z0)                                               # из координат платформы в координаты сборки
MIDDLE = (Align.CENTER,) * 3

Y_SLOT, Y_BACK = m.WALL_BACK - 1.6, m.WALL_BACK - p.RIB_D         # прорези под стяжки в рёбрах и задний край рёбер
Y_TIE = Y_BACK + 3.1                                              # стяжка проводов под рёбрами
Y_TIE_BASE = p.SEAT_YC - p.SEAT_L / 2 - p.POST_T - 3.2            # стяжка на основании


def horn_with_holes():
    """Качалка со всеми штатными отверстиями: в сборке показаны только рассверленные."""
    top = Pos(0, 0, p.FLOOR + p.HORN.t)
    body = top * ref.horn(p.HORN, p.SRV.spline_d)
    for arm in ref.horn_arms(p.HORN):
        for r in arm.holes:
            body -= top * Rot(0, 0, arm.angle) * Pos(r, 0, 0) * Cylinder(p.HORN.hole_d / 2, p.HORN.t + 1, align=ref.MAX_Z)
    return body


def screws():
    """Винт вала и четыре винта к шасси."""
    s = device("screw.mg90d_shaft")
    parts = {"s_shaft": UP * Pos(0, 0, p.FLOOR + p.HORN.t + p.HORN.ring_h) * ref.screw(s.d, s.len, s.head_d, s.head_h, "s")}
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        at = Pos(x * p.BASE_HOLES_X / 2, p.BASE_YC + y * p.BASE_HOLES_Y / 2, p.BASE_T)
        parts[f"s_base{i}"] = at * ref.screw(3, 8, 5.5, 2.4, "s")
    return parts


def loop(cx, cy, z0, z1, w, dy=2.5, t=1.1):
    """Лента стяжки в плоскости XZ, внутри свободно w x (z1 - z0)."""
    outer = Box(w + 2 * t, dy, z1 - z0 + 2 * t, align=MIDDLE)
    outer = fillet(outer.edges().filter_by(Axis.Y), 1.0)
    return Pos(cx, cy, (z0 + z1) / 2) * (outer - Box(w, dy + 1, z1 - z0, align=MIDDLE))


def ties():
    """Стяжки: две держат антенну у ребра, одна провода на платформе, одна провода на основании."""
    x0, x1 = p.RIB_X
    ax, ay, _ = m.ANT_END
    rib = Pos((x0 + x1) / 2, (Y_SLOT + Y_BACK) / 2) * Rectangle(x1 - x0, Y_SLOT - Y_BACK)
    hull = make_hull(rib.edges() + (Pos(ax, ay) * Circle(p.ANT.d / 2)).edges())
    lock = Pos(ax + p.ANT.d / 2 + 2.6, ay - 0.6, -0.7) * Box(3.4, 4.4, 3.9, align=m.MIN_Z)
    parts = {}
    for i, z in enumerate(p.ANT_TIES):
        band = extrude(offset(hull, 1.2) - offset(hull, 0.1), 2.5) + lock
        parts[f"tie_ant{i}"] = UP * Pos(0, 0, T + z + 0.35) * band
    parts["tie_wire"] = UP * (loop(0, Y_TIE, -1.45, 1.85, 10.3)
                              + Pos(7.3, Y_TIE, -1.6) * Box(3.4, 3.9, 4.4, align=m.MIN_Z))
    parts["tie_base"] = (loop(0, Y_TIE_BASE, 1.2, p.BASE_T + 1.5, 7.0)
                         + Pos(0, Y_TIE_BASE, p.BASE_T + 2.6) * Box(4.4, 3.9, 2.6, align=m.MIN_Z))
    return parts


def wire(points, d=1.25):
    pts = [Vector(*q) for q in points]
    path = Edge.make_spline(pts, tangents=[pts[1] - pts[0], pts[-1] - pts[-2]])
    ring = Wire.make_circle(d / 2, Plane(origin=points[0], z_dir=pts[1] - pts[0]))
    return Solid.sweep(Face(ring), path)


def power_wires():
    """Четыре провода VTX: свободные (wire_free) и притянутые к основанию (wire_tied). Площадки от коаксиала: T, R, G, V."""
    y = p.WALL_FRONT + 1.0
    floor = p.BASE_T - Z0                                         # верх плиты основания в координатах платформы
    parts = {}
    for i in range(4):
        x, u = -(5.7 - 2.2 * i), -1.95 + 1.3 * i                  # у площадки и под рёбрами
        head = [(x, y, T + 3.2), (x, y - 0.2, T - 0.5), (0.75 * x + 0.25 * u, y - 1.1, 0.2),
                (0.3 * x + 0.7 * u, -14.2, -0.72), (u, Y_TIE, -0.72)]
        free = [(u, Y_TIE - 5, -1.4), (u, Y_TIE - 11, -5.5), (u, Y_TIE - 15, -13)]
        tied = [(u, Y_TIE - 5, -1.6), (u, Y_TIE - 12.5, -5.5), (u, Y_TIE - 16, -13), (u, Y_TIE - 12, -21),
                (u, Y_TIE - 4, -25.5), (u, Y_TIE_BASE + 1.9, floor + 3.6), (u, Y_TIE_BASE - 0.4, floor + 0.75),
                (u, Y_TIE_BASE - 6, floor + 0.75), (u, Y_TIE_BASE - 13, floor + 0.75)]
        parts[f"wire_free{i}"] = UP * wire(head + free)
        parts[f"wire_tied{i}"] = UP * wire(head + tied)
    return parts


def servo_lead(r=2.9):
    """Провод сервы: три жилы из её торца, поворот вниз и сквозь прорезь основания."""
    y, z = p.SEAT_YC - p.SRV.body_l / 2, p.SEAT_Z - p.SRV.tab_bottom + p.SRV.cable_z
    parts = {}
    for i, x in enumerate((-1.27, 0, 1.27)):
        turn = Edge.make_circle(r, Plane(origin=(x, y, z - r), x_dir=(0, 1, 0), z_dir=(1, 0, 0)), 90, 180)
        path = Wire([turn, Edge.make_line((x, y - r, z - r), (x, y - r, -13))])
        ring = Wire.make_circle(0.62, Plane(origin=(x, y, z), z_dir=(0, -1, 0)))
        parts[f"lead{i}"] = Solid.sweep(Face(ring), path)
    return parts


def anchors():
    """Точки и размеры для подписей. Без оговорок - в координатах платформы, см. U() в pages.py."""
    return {
        "T": T, "z0": Z0, "y0": Y0,
        "holes": [(arm.angle, r) for arm, r, _ in ref.horn_screws(p.HORN)],
        "vtx_z": T + p.VTX_MID_Z, "hp": p.VTX.hole_pitch / 2, "wall_back": m.WALL_BACK,
        "cam_y": m.CAM_Y, "tilt_z": p.TILT_Z, "ant": m.ANT_END, "tie": Y_TIE,
        "slot_x": p.YOKE_SCREW_X, "slot_y": p.YOKE_SLOT_Y,
        "tie_base": Y_TIE_BASE, "lead": p.SEAT_YC - p.SRV.body_l / 2 - 2.9,      # эти два в координатах основания
    }


def mesh(shape):
    points, faces = shape.tessellate(0.04, 0.2)
    return np.array([[v.X, v.Y, v.Z] for v in points], np.float32), np.array(faces, np.int32)


def main():
    parts = {k: UP * s for k, s in m.rotating().items()} | m.static()
    parts |= {"horn": UP * horn_with_holes()} | screws() | ties() | power_wires() | servo_lead()
    OUT.mkdir(exist_ok=True)
    with open(OUT / "parts.pkl", "wb") as f:
        pickle.dump(({k: mesh(s) for k, s in parts.items()}, anchors()), f)
    print("деталей для картинок:", len(parts))


if __name__ == "__main__":
    main()
