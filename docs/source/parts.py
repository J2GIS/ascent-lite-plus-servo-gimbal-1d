"""Детали для картинок инструкции: всё из модели и то, чего в ней нет: длинные провода, винты к шасси, вентилятор.

Запуск: python parts.py - пишет в out/parts.pkl сетки деталей в координатах сборки и точки, к которым цепляются подписи.
"""
import pickle
import sys
from pathlib import Path

import numpy as np
from build123d import Axis, Box, Cylinder, Edge, Plane, Pos, Rot, Wire, fillet

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent.parent / "build123d-src"))

import pan_mount as m  # noqa: E402
import params as p  # noqa: E402
import reference_parts as ref  # noqa: E402
from devices import device  # noqa: E402

T = m.T
Z0 = m.platform_z(p.SRV, p.HORN)                                  # низ платформы в сборке
Y0 = m.shaft_y(p.SRV)
UP = Pos(0, Y0, Z0)                                               # из координат платформы в координаты сборки
FAN, FAN_T, FAN_HOLE = 25.0, 7.0, 3.0                             # вентилятор 25 x 25 по чертежу Sofasco sD2507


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
    top = p.FLOOR + p.HORN.t + p.HORN.ring_h
    parts = {"s_shaft": UP * Pos(0, 0, top) * ref.screw(s.d, s.len, s.head_d, s.head_h, "s")}
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        at = Pos(x * p.BASE_HOLES_X / 2, p.BASE_YC + y * p.BASE_HOLES_Y / 2, p.BASE_T)
        parts[f"s_base{i}"] = at * ref.screw(3, 8, 5.5, 2.4, "s")
    return parts


def base_tie(w=7.0, dy=2.5, t=1.1):
    """Стяжка проводов на основании: лента шириной dy, внутри свободно w по ширине."""
    z0, z1 = 1.2, p.BASE_T + 1.5
    outer = Box(w + 2 * t, dy, z1 - z0 + 2 * t, align=m.MIDDLE)
    band = fillet(outer.edges().filter_by(Axis.Y), 1.0) - Box(w, dy + 1, z1 - z0, align=m.MIDDLE)
    return Pos(0, m.TIE_Y, (z0 + z1) / 2) * band + Pos(0, m.TIE_Y, p.BASE_T + 2.6) * Box(4.4, 3.9, 2.6, align=m.MIN_Z)


def long_wires():
    """Провода питания целиком: из окна платформы петлёй к стяжке на основании."""
    y, foot, floor, parts = p.VTX_Y + 1.0, m.MID - p.VTX.side / 2, p.BASE_T - Z0, {}
    for i, name in enumerate(ref.WIRES):
        pad, u = 2.2 * i - 5.7, 1.3 * i - 1.95                        # у VTX и в пучке
        way = [(pad, y, foot + 0.4), (pad, y, foot - 3), (pad + (u - pad) * 0.6, y - 0.2, 1.5), (u, y - 1.3, -2.5), (u, -17.5, -6.5),
               (u, -25, -9), (u, -30, -15), (u, -27.5, -22), (u, -21, -26), (u, m.TIE_Y + 1.9, floor + 3.6),
               (u, m.TIE_Y - 0.4, floor + 0.75), (u, m.TIE_Y - 6, floor + 0.75), (u, m.TIE_Y - 13, floor + 0.75)]
        parts[f"long_{name}"] = UP * ref.tube(ref.spline(way), 1.1, name, None)
    return parts


def servo_lead(r=2.9):
    """Провод сервы: три жилы из её торца, поворот вниз и сквозь прорезь основания."""
    y, z = p.SEAT_YC - p.SRV.body_l / 2, p.SEAT_Z - p.SRV.tab_bottom + p.SRV.cable_z
    parts = {}
    for i, x in enumerate((-1.27, 0, 1.27)):
        turn = Edge.make_circle(r, Plane(origin=(x, y, z - r), x_dir=(0, 1, 0), z_dir=(1, 0, 0)), 90, 180)
        path = Wire([turn, Edge.make_line((x, y - r, z - r), (x, y - r, -13))])
        parts[f"lead{i}"] = ref.tube(path, 1.24, "lead", None)
    return parts


def fan():
    """Вентилятор 25 x 25 x 7 на задних краях щёк и винты M2x14, которыми он прикручен вместе с VTX. Дует вперёд."""
    body = fillet(Box(FAN, FAN, FAN_T, align=m.MIDDLE).edges().filter_by(Axis.Z), 2.5) - Cylinder(11.9, FAN_T, align=m.MIDDLE)
    for x in (-m.HP, m.HP):
        for y in (-m.HP, m.HP):
            body -= Pos(x, y) * Cylinder(FAN_HOLE / 2, FAN_T, align=m.MIDDLE)
    body += Cylinder(6.5, FAN_T - 1, align=m.MIDDLE)
    for i in range(4):
        body += Pos(0, 0, FAN_T / 2 - 0.6) * Rot(0, 0, 90 * i) * Pos(9.1, 0) * Box(6, 1.4, 1.2, align=m.MIDDLE)
    for i in range(7):
        body += Rot(0, 0, i * 360 / 7) * Pos(8.8, 0, -0.6) * Rot(38, 0, 0) * Box(5.2, 0.7, 5, align=m.MIDDLE)
    parts = {"fan": UP * Pos(0, m.BACK - FAN_T / 2, m.MID) * Rot(-90, 0, 0) * body}
    for i, (x, z) in enumerate(m.VTX_SCREWS["side"]):
        parts[f"s_fan{i}"] = UP * Pos(x * m.HP, m.BACK - FAN_T, m.MID + z * m.HP) * Rot(90, 0, 0) * ref.screw(2, 14, 3.8, 1.4, "s")
    return parts


def anchors(meshes):
    """Точки и размеры для подписей. Без оговорок - в координатах платформы, см. U() в pages.py."""
    def far(name, axis, way, low=-99):
        """Крайняя точка детали в сторону way по оси axis, выше low: туда ставится точка подписи."""
        return tuple(map(float, max((q for q in meshes[name][0] if q[2] > low), key=lambda q: q[axis] * way)))

    return {
        "T": T, "z0": Z0, "y0": Y0,
        "holes": [(arm.angle, r) for arm, r, _ in ref.horn_screws(p.HORN)],
        "vtx_z": m.MID, "hp": m.HP, "seat": m.SEAT, "back": m.BACK, "top": m.TOP, "vtx_y": p.VTX_Y,
        "cam_y": m.CAM_Y, "tilt_z": p.TILT_Z, "rod_x": m.SIDE_X, "ant_z": {way: T + z for way, z in p.ANT_Z.items()},
        "ties": p.ANT_TIES, "ant_y": m.SEAT + (p.ROD_D + p.ANT.d) / 2, "above": p.ANT.len,
        "slot_x": p.YOKE_SCREW_X, "slot_y": p.YOKE_SLOT_Y,
        # остальное в координатах сборки
        "tie_base": m.TIE_Y, "lead": p.SEAT_YC - p.SRV.body_l / 2 - 2.9,
        "coax": far("coax", 0, -1), "cable": far("ant_cable", 0, 1), "loop": far("long_V", 1, -1, p.BASE_T + 8),
        "center_coax": far("center_coax", 0, -1), "center_wire": far("center_wire_V", 0, 1),
    }


def mesh(shape):
    points, faces = shape.tessellate(0.04, 0.2)
    return np.array([[v.X, v.Y, v.Z] for v in points], np.float32), np.array(faces, np.int32)


def main():
    side = m.rotating()
    parts = {k: UP * s for k, s in side.items()} | m.static()
    same = {"platform", "horn", "yoke", "camera"} | {k for k in side if k.startswith(("s_horn", "s_yoke", "s_cam"))}
    parts |= {f"center_{k}": UP * s for k, s in m.rotating("center", side["platform"]).items() if k not in same}
    parts |= {"horn": UP * horn_with_holes(), "tie_base": base_tie()} | screws() | long_wires() | servo_lead() | fan()
    meshes = {k: mesh(s) for k, s in parts.items()}
    OUT.mkdir(exist_ok=True)
    with open(OUT / "parts.pkl", "wb") as f:
        pickle.dump((meshes, anchors(meshes)), f)
    print("деталей для картинок:", len(parts))


if __name__ == "__main__":
    main()
