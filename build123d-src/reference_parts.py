"""Макеты покупных деталей: камера, VTX, коаксиал, антенна, серва, качалка, винты.

Размеры берутся из папки sizes. Отдельными файлами макеты лежат в базе 3d-design-skills, здесь они только для сборки и
проверок.
"""
import io
import math
import re
from pathlib import Path

from build123d import (Align, Axis, Box, Circle, Color, Cylinder, Edge, Face, Plane,
                       Polygon, Pos, Rot, Solid, Vector, Wire, export_step, extrude, fillet)

import params as p

ROOT = Path(__file__).resolve().parent.parent
PRINT, ASSEMBLY = ROOT / "print", ROOT / "assembly"         # что печатать; что смотреть в сборе
TEST = PRINT / "test"                                       # пробники паза
MIN_Y = (Align.CENTER, Align.MIN, Align.CENTER)
MIN_Z = (Align.CENTER, Align.CENTER, Align.MIN)
MAX_Z = (Align.CENTER, Align.CENTER, Align.MAX)

DARK, GREY, METAL, BLACK, WHITE = (Color(0.20, 0.20, 0.22), Color(0.45, 0.46, 0.48), Color(0.75, 0.75, 0.78),
                                   Color(0.08, 0.08, 0.08), Color(0.95, 0.95, 0.92))


def tag(item):
    """Короткое имя устройства для файлов и подписей: horn.mg90d_cross -> mg90d_cross."""
    return item.key.split(".")[1]


def named(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


def content(data):
    """Содержимое STEP без того, что меняется само: даты, сквозных номеров вставленных деталей и порядка цветов."""
    data = re.sub(rb"\s+", b"", data)
    data = re.sub(rb"FILE_NAME\(.*?\);", b"", data, count=1)
    data = re.sub(rb"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+'", b"", data)
    shapes, _, colors = data.partition(b"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION")
    return shapes, sorted(re.findall(rb"COLOUR\w*\([^;#]*\)", colors))


def save(shape, path):
    """Записать STEP. Если деталь не изменилась, файл остаётся прежним: сразу видно, что печатать заново не надо."""
    fresh = io.BytesIO()
    export_step(shape, fresh)
    path.parent.mkdir(exist_ok=True)
    same = path.exists() and content(path.read_bytes()) == content(fresh.getvalue())
    if not same:
        path.write_bytes(fresh.getvalue())
    print(f"{path.name}: {'без изменений' if same else 'записан'}")


def cyl_y(d, y0, y1):
    """Цилиндр вдоль Y от y0 до y1."""
    return Pos(0, y0, 0) * Rot(-90, 0, 0) * Cylinder(d / 2, y1 - y0, align=MIN_Z)


def camera():
    """Начало координат - ось боковых винтов. +Y по взгляду камеры, +Z вверх, X вбок."""
    rear = -p.CAM.hole_from_rear
    front = rear + p.CAM.d
    plate_d = p.CAM.plate_front - p.CAM.conn_d
    body = Pos(0, rear + p.CAM.conn_d, 0) * Box(p.CAM.w, plate_d, p.CAM.h, align=MIN_Y)
    body = fillet(body.edges().filter_by(Axis.Y), p.CAM.corner_r)
    body += Pos(0, rear, 0) * Box(p.CAM.conn_w, p.CAM.conn_d, p.CAM.h - 2, align=MIN_Y)
    body += Pos(0, rear + p.CAM.conn_d, 0) * Box(
        p.CAM.w, p.CAM.boss_front - p.CAM.conn_d, p.CAM.boss_h, align=MIN_Y)
    head_y = front - p.CAM.lens_head_l
    neck_y = rear + p.CAM.boss_front + 1.0
    body += cyl_y(p.CAM.neck_d, rear + p.CAM.conn_d, neck_y)
    body += cyl_y(p.CAM.thread_d, neck_y, head_y)
    body += cyl_y(p.CAM.lens_d, head_y, front)
    hole = Rot(0, 90, 0) * Cylinder(p.CAM.hole_d / 2, p.CAM.hole_depth, align=MIN_Z)
    body -= Pos(p.CAM.w / 2 - p.CAM.hole_depth, 0, 0) * hole
    body -= Pos(-p.CAM.w / 2, 0, 0) * hole
    return named(body, "Camera_Ascent_Lite_Plus", GREY)


def vtx():
    """Начало координат - центр дна. +Z к рёбрам охлаждения, +Y к коаксиалу, +X к площадкам VGRT."""
    h = p.VTX.side / 2
    body = Box(p.VTX.side, p.VTX.side, p.VTX.t, align=MIN_Z)
    body = fillet(body.edges().filter_by(Axis.Z), 1.2)
    for i in range(-3, 4):                                   # рёбра охлаждения
        body -= Pos(0, i * 2.6, p.VTX.t) * Box(p.VTX.side, 1.0, 1.2, align=MAX_Z)
    body -= Pos(0, h, p.VTX.coax_z) * Box(7.5, 3.0, 1.6)     # щель коаксиала
    body -= Pos(0, h, p.VTX.usb_z) * Box(5.0, 3.0, 1.8)      # USB
    for i in range(4):                                       # площадки V G R T
        body -= Pos(h, 5.7 - i * 2.2, 1.0) * Box(2.0, 1.2, 2.0)
    body -= Pos(h, -4.7, 5.7) * Box(1.0, 2.4, 1.2)           # кнопка привязки Link
    for x in (-1, 1):
        for y in (-1, 1):
            body -= Pos(x * p.VTX.hole_pitch / 2, y * p.VTX.hole_pitch / 2, 0) * Cylinder(0.8, 4, align=MIN_Z)
    if p.VTX.head_h:                                         # винты, стягивающие корпус, если их головки выступают
        for s in (-1, 1):
            body += Pos(s * p.VTX.hole_pitch / 2, s * p.VTX.hole_pitch / 2, 0) * Cylinder(
                p.VTX.head_d / 2, p.VTX.head_h, align=MAX_Z)
    body += Pos(0, -h, p.VTX.ant_z) * Box(3.0, 1.6, 2.0)     # разъём антенны
    return named(body, "VTX_Ascent_Lite_Plus", DARK)


def antenna():
    """Начало координат - нижний конец трубки, +Z вверх."""
    thin = p.ANT.d * 0.66
    body = Cylinder(thin / 2, p.ANT.len, align=MIN_Z)
    body += Pos(0, 0, 4.8) * Cylinder(p.ANT.d / 2, 12.8, align=MIN_Z)
    return named(body, "Antenna_tube", BLACK)


def antenna_cable(port, end):
    """Кабель антенны: из борта VTX вбок, вокруг края стенки и снизу в трубку.

    Кривая подобрана как самая короткая при изгибе не круче 5 мм. Возвращает деталь, длину и наименьший радиус изгиба.
    """
    a, b = Vector(*port), Vector(*end)
    path = Edge.make_bezier(a, a + Vector(7.2, 0, 0), a + Vector(8.9, -12.5, -1.9), b + Vector(3.7, 1.1, -9.1),
                            b - Vector(0, 0, 3.9), b)
    pts = [path @ (i / 120) for i in range(121)]
    steps = [q - r for r, q in zip(pts, pts[1:])]
    bend = min(u.length / max(math.radians(u.get_angle(v)), 1e-9) for u, v in zip(steps, steps[1:]))
    ring = Wire.make_circle(p.ANT.cable_d / 2, Plane(origin=a, z_dir=(1, 0, 0)))
    return named(Solid.sweep(Face(ring), path), "Antenna_cable", BLACK), path.length, bend


def servo(srv=p.SRV):
    """Начало координат - ось вала на уровне низа ушей. +Z вверх по валу, корпус уходит в -X."""
    z0 = -srv.tab_bottom
    cx = srv.shaft_off - srv.body_l / 2
    body = Pos(cx, 0, z0) * Box(srv.body_l, srv.body_w, srv.body_top, align=MIN_Z)
    tabs = Pos(cx, 0, 0) * Box(srv.tab_l, srv.body_w, srv.tab_t, align=MIN_Z)
    for s in (-1, 1):
        tabs -= Pos(cx + s * srv.hole_pitch / 2, 0, 0) * Cylinder(srv.hole_d / 2, srv.tab_t, align=MIN_Z)
    body += tabs
    tower_h = srv.tower_top - srv.body_top
    top = z0 + srv.body_top
    body += Pos(0, 0, top) * Cylinder(srv.tower_d / 2, tower_h, align=MIN_Z)
    body += Pos(srv.bump_d / 2 - srv.bump_reach, 0, top) * Cylinder(srv.bump_d / 2, tower_h, align=MIN_Z)
    if hasattr(srv, "pin_h"):                                # штырёк на малой башенке, есть у EMAX
        body += Pos(-srv.pin_off, 0, z0 + srv.tower_top) * Cylinder(srv.pin_d / 2, srv.pin_h, align=MIN_Z)
    shaft = Pos(0, 0, z0 + srv.tower_top) * Cylinder(
        srv.spline_d / 2, srv.spline_top - srv.tower_top, align=MIN_Z)
    cable = Pos(srv.shaft_off, 0, z0 + srv.cable_z) * Box(
        2.5, 3.8, 1.4, align=(Align.MIN, Align.CENTER, Align.CENTER))
    name = srv.key.split(".")[1].upper()
    return (named(body, f"Servo_{name}", Color(0.35, 0.20, 0.55)), named(shaft, "Servo_shaft", METAL),
            named(cable, "Servo_cable_exit", Color(0.85, 0.40, 0.10)))


class Arm:
    """Плечо качалки: угол от +X, вылет, ширина у втулки и у кончика, первое отверстие, шаг и сколько их."""

    def __init__(self, angle, tip, w_hub, w_tip, r_hub, hole1=0, step=0, count=0):
        self.angle, self.tip, self.w_hub, self.w_tip, self.r_hub = angle, tip, w_hub, w_tip, r_hub
        self.r_tip = tip - w_tip / 2                                 # где начинается скругление
        self.holes = [hole1 + i * step for i in range(int(count))]

    def width(self, r):
        return self.w_tip + (self.w_hub - self.w_tip) * (self.r_tip - r) / (self.r_tip - self.r_hub)

    def outline(self, gap=0.0, end=0.0):
        """Контур плеча вдоль +X с зазором gap на сторону и запасом end за кончиком."""
        w, a, last = self.w_tip / 2 + gap, self.width(0) / 2 + gap, self.tip + end
        body = Polygon((0, -a), (self.r_tip, -w), (last - w, -w), (last - w, w), (self.r_tip, w), (0, a), align=None)
        return Rot(0, 0, self.angle) * (body + Pos(last - w, 0) * Circle(w))


REAR = 270                                                   # плечо крестовой, которое смотрит назад, к VTX


def horn_arms(hrn):
    """Плечи двухплечей или крестовой качалки."""
    r = hrn.hub_d / 2
    if hasattr(hrn, "long_r"):
        side = [Arm(q, hrn.side_len / 2, hrn.side_w, hrn.side_w, r, hrn.side_hole1_r, hrn.side_hole_step, hrn.side_holes)
                for q in (90, REAR)]
        return [Arm(180, hrn.long_r, hrn.long_w_hub, hrn.w_tip, r, hrn.long_hole1_r, hrn.hole_step, hrn.long_holes),
                Arm(0, hrn.short_r, hrn.short_w_hub, hrn.w_tip, r, hrn.short_hole1_r, hrn.hole_step, hrn.short_holes), *side]
    holes = [getattr(hrn, k, 0) for k in ("hole1_r", "hole_step", "holes")]         # у EMAX вместо отверстий прорезь
    return [Arm(q, hrn.len / 2, hrn.w_hub, hrn.w_tip, r, *holes) for q in (0, 180)]


def horn_screws(hrn):
    """Винты качалки, закручиваются сверху: (плечо, расстояние от оси, длина).

    На концах длинных плеч, в последних отверстиях, M2x6: снизу он торчит на 2 мм, но башенка сервы туда не достаёт.
    Ближе к оси, над башенкой, M2x4: у MG90D он кончается вровень с низом платформы. У крестовой это переднее ушко, заднее
    висит в окне для проводов. У двухплечей третьи отверстия. Где над сервой тесно, порт обходится без них, см. PORTS.
    """
    arms = horn_arms(hrn)
    if hasattr(hrn, "long_r"):
        ends, inner = [(a, a.holes[-1], 6) for a in arms[:2]], [(a, a.holes[1], 4) for a in arms[2:] if a.angle != REAR]
    else:
        spot = lambda arm, i, slot: arm.holes[i] if arm.holes else slot             # у EMAX прорезь, место любое
        ends, inner = [(a, spot(a, -1, 12.2), 6) for a in arms], [(a, spot(a, 2, 8.3), 4) for a in arms]
    return ends + inner if p.INNER_SCREWS else ends


def horn(hrn=p.HORN, bore=p.SRV.spline_d):
    """Качалка: начало координат - верх плеч на оси вала, гнездо вала снизу."""
    body = None
    for arm in horn_arms(hrn):
        part = extrude(arm.outline(), -hrn.t)
        body = part if body is None else body + part
    body += Cylinder(hrn.hub_d / 2, hrn.hub_h, align=MAX_Z)
    body -= Pos(0, 0, -hrn.hub_h) * Cylinder(bore / 2, 3.2, align=MIN_Z)
    body -= Cylinder(1.3, hrn.hub_h, align=MAX_Z)
    body += Cylinder(hrn.ring_d / 2, hrn.ring_h, align=MIN_Z) - Cylinder(2.2, hrn.ring_h, align=MIN_Z)
    if hasattr(hrn, "slot_w"):                               # прорезь вдоль плеча, есть у EMAX
        for s in (-1, 1):
            body -= Pos(s * (hrn.slot_r0 + hrn.slot_r1) / 2, 0, 0) * Box(
                hrn.slot_r1 - hrn.slot_r0, hrn.slot_w, hrn.t, align=MAX_Z)
    for arm, r, _ in horn_screws(hrn):
        body -= Rot(0, 0, arm.angle) * Pos(r, 0, 0) * Cylinder(1.05, hrn.t, align=MAX_Z)
    label = "Horn_cross" if hasattr(hrn, "long_r") else "Horn_double_arm"
    return named(body, label, WHITE if "белая" in hrn.title else BLACK)


def screw(d, length, head_d, head_h, label):
    """Винт: головка вверх (+Z), опорная плоскость головки z=0, стержень вниз."""
    body = Cylinder(head_d / 2, head_h, align=MIN_Z) + Cylinder(d / 2, length, align=MAX_Z)
    return named(body, label, METAL)


def coax_points(cam, port, length, n=160):
    """Ось коаксиала: от разъёма камеры вбок вдоль её задней стенки, полуокружность и назад в борт VTX.

    Кабель уходит в ту сторону, где port, лишняя длина уходит в вылет петли.
    Возвращает точки, радиус и наименьшую возможную длину такого пути.
    """
    (_, y0, z0), (xp, yp, zp) = cam, port
    side, r, f0 = math.copysign(1, xp), (y0 - yp) / 2, 2.0
    base = abs(xp) + 2 * f0 + math.pi * r
    extra = max((math.sqrt(max(length ** 2 - (zp - z0) ** 2, 0)) - base) / 2, 0)
    out, back = abs(xp) + f0 + extra, f0 + extra
    turn, pts = math.pi * r, []
    for i in range(n + 1):
        s = (out + turn + back) * i / n
        t = min(max((i / n - 0.15) / 0.7, 0), 1)
        z = z0 + (zp - z0) * (3 * t * t - 2 * t ** 3)
        if s <= out:
            x, y = s, y0
        elif s <= out + turn:
            u = (s - out) / r
            x, y = out + r * math.sin(u), y0 - r + r * math.cos(u)
        else:
            x, y = 2 * out + turn - s, yp
        pts.append(Vector(side * x, y, z))
    return pts, r, math.hypot(base, zp - z0)


def tube(pts, d, label, color, step=4):
    """Трубка диаметром d вдоль точек."""
    knots = pts[::step] + ([] if (len(pts) - 1) % step == 0 else [pts[-1]])
    path = Edge.make_spline(knots, tangents=[pts[1] - pts[0], pts[-1] - pts[-2]])
    ring = Wire.make_circle(d / 2, Plane(origin=pts[0], z_dir=pts[1] - pts[0]))
    return named(Solid.sweep(Face(ring), path), label, color), path.length

