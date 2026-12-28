"""Поворотник камеры (1 ось): основание, платформа с VTX, вилка камеры и сборка.

Запуск: python pan_mount.py        - строит детали, проверяет их и выгружает STEP: детали в print, сборку в assembly
        python pan_mount.py sg90   - то же для другого порта из PORTS в params.py. Файлы остальных портов не трогает
Координаты сборки: ось поворота - Z через (0, 0), низ основания z = 0, камера смотрит в +Y.
"""
import sys

from build123d import (Align, Axis, Box, Color, Compound, Cone, Cylinder, Location, Plane, Polygon, Pos,
                       RectangleRounded, Rot, SlotOverall, chamfer, extrude, fillet)

import params as p
import reference_parts as ref
from reference_parts import ASSEMBLY, MIN_Z, PRINT, named, save, tag

CORNER = (Align.MIN, Align.MIN, Align.MIN)
CORNER_Z = (Align.CENTER, Align.MIN, Align.MIN)
ORANGE, TEAL, GREEN = Color(0.95, 0.50, 0.10), Color(0.10, 0.60, 0.65), Color(0.45, 0.75, 0.20)

T = p.PLT_T
CAM_Y = p.CAM_REAR_Y + p.CAM.hole_from_rear  # ось наклона камеры
WALL_BACK = p.WALL_FRONT - p.WALL_T          # задняя грань стенки, отсюда закручивают винты VTX
ANT_END = (p.RIB_X[1] - p.ANT_GROOVE + p.ANT.d / 2, p.ANT_Y, T + p.ANT_Z)      # нижний конец трубки антенны
TIE_Y = p.SEAT_YC - p.SEAT_L / 2 - p.POST_T - 3.2                              # стяжка проводов на основании
VTX_LOC = Location(Plane((0, p.WALL_FRONT, T + p.VTX_MID_Z), x_dir=(0, 0, -1), z_dir=(0, 1, 0)))   # дном к стенке


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=CORNER)


def hole_x(d, x0, x1, y, z):
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0, align=MIN_Z)


def shaft_y(srv):
    """Где окажется вал, если серва прикручена по середине овальных отверстий основания."""
    return p.SEAT_YC - srv.body_l / 2 + srv.shaft_off


def platform_z(srv, horn, floor=p.FLOOR):
    """Высота низа платформы в сборке. floor - толщина дна, на котором лежат плечи качалки."""
    return p.SEAT_Z - srv.tab_bottom + srv.tower_top + horn.above_tower - horn.t - floor


# ---------------------------------------------------------------- печатные детали

def rc_car_plate():
    """Плита под машинку: четыре M3 к шасси, сзади прорези под стяжку проводов, канавка под неё снизу."""
    plate = Pos(0, p.BASE_YC, 0) * Box(p.BASE_X, p.BASE_Y, p.BASE_T, align=MIN_Z)
    plate = fillet(plate.edges().filter_by(Axis.Z), 4.5)
    for x in (-1, 1):
        for y in (-1, 1):
            plate -= Pos(x * p.BASE_HOLES_X / 2, p.BASE_YC + y * p.BASE_HOLES_Y / 2, 0) * Cylinder(
                p.M3_CLEAR / 2, p.BASE_T, align=MIN_Z)
    for s in (-1, 1):
        plate -= Pos(s * 4.0, TIE_Y, 0) * Box(1.8, 3.4, p.BASE_T, align=MIN_Z)
    return plate - Pos(0, TIE_Y, 0) * Box(8.0 + 1.8, 3.4, 1.4, align=MIN_Z)


# Новое устройство: своя функция плиты толщиной BASE_T, низ z = 0, и строка здесь. Держатель сервы у всех общий
PLATES = {"rc_car": rc_car_plate}


def base(plate="rc_car"):
    """Основание: плита под устройство, на ней две стойки под уши и стенка. Серва вдвигается со стороны +X."""
    hw = p.POST_HALF_W
    y_in0, y_in1 = p.SEAT_YC - p.SEAT_L / 2, p.SEAT_YC + p.SEAT_L / 2
    x_wall = -p.SEAT_WALL_X

    frame = box(x_wall - p.SIDE_WALL_T, hw, y_in0 - p.POST_T, y_in1 + p.POST_T, 0, p.SEAT_Z)
    frame = fillet(frame.edges().filter_by(Axis.Z), 1.5)
    body = PLATES[plate]() + frame
    body -= box(x_wall, hw + 1, y_in0, y_in1, p.BASE_T, p.SEAT_Z + 1)
    body -= box(x_wall, -x_wall, y_in0, y_in1, -1, p.BASE_T + 1)      # окно: серва может уйти до z = 0

    # карман под выход провода сервы: потолок под 45 градусов, чтобы печатать без поддержек. Вбок открыт весь,
    # а под проводом прорезан сквозь плиту, снизу края прорези скошены
    d, w, z1 = p.CABLE_D, p.CABLE_X, 10.5
    pocket = Polygon((y_in0, p.BASE_T), (y_in0, z1 + d), (y_in0 - d, z1), (y_in0 - d, p.BASE_T), align=None)
    body -= Pos(-w, 0, 0) * extrude(Plane.YZ * pocket, hw + 6)
    slot = lambda k, r: Pos(0, y_in0) * RectangleRounded(2 * (w + k), 2 * (d + k), r)
    body -= extrude(slot(0, 1), p.BASE_T) + extrude(slot(0.8, 1.8), 0.8, taper=45)

    for s in (-1, 1):                                                 # саморезы ушей, овал под разброс клонов
        y = p.SEAT_YC + s * p.SEAT_SCREWS / 2
        oval = SlotOverall(p.M2_TAP + p.SEAT_SCREWS_ADJ, p.M2_TAP)
        body -= Pos(0, y, p.SEAT_Z - 7.5) * extrude(Rot(0, 0, 90) * oval, 8.5)
    return named(body, f"Pan_base_{plate}", ORANGE)


def grips(horn=p.HORN):
    """Рёбрышки паза: по два у каждого кончика, а у двухплечей ещё четыре вокруг втулки."""
    a, spots, arms = p.GRIP_D / 2, [], ref.horn_arms(horn)
    for i, arm in enumerate(arms):
        if arm.angle == ref.REAR:                                     # это ушко крестовой висит в окне для проводов
            continue
        r = arm.r_tip - p.GRIP_BACK
        y = arm.width(r) / 2 - (p.GRIP if i < 2 else p.GRIP / 2) + a
        spots += [Rot(0, 0, arm.angle) * Pos(r, s * y, 0) for s in (-1, 1)]
    if len(arms) == 2:
        spots += [Rot(0, 0, q) * Pos(horn.hub_d / 2 - p.GRIP / 2 + a, 0, 0) for q in (60, 120, 240, 300)]
    post = Pos(0, 0, p.FLOOR) * Cylinder(a, p.CHANNEL_D - p.GRIP_Z, align=MIN_Z)
    return [at * post for at in spots]


def horn_seat(horn=p.HORN):
    """Вырез под качалку сверху: паз до дна FLOOR, проход втулки сквозь дно, отверстия под M2 и место для их головок.

    Паз повторяет плечи с зазором HORN_GAP, люфт выбирают рёбрышки grips(). Плита лежит на столе ровным низом,
    поэтому контур паза печатается обычными стенками, без мостов и без расплющенного первого слоя.
    Общий для платформы и пробника (horn_test.py), поэтому пробник проверяет именно эту посадку.
    """
    def slot(z, gap=p.HORN_GAP):
        parts = [extrude(arm.outline(gap, p.HORN_END + gap - p.HORN_GAP), T + 1 - z) for arm in ref.horn_arms(horn)]
        return Pos(0, 0, z) * sum(parts[1:], parts[0])

    r, a = max(horn.hub_d, horn.ring_d) / 2 + p.HUB_GAP, p.M2_TAP / 2
    cut = slot(p.FLOOR) + slot(T - p.LAYER, p.HORN_GAP + p.HORN_LEAD)
    cut += Cylinder(r, T + 1, align=MIN_Z) + Cone(r + 0.4, r, 0.4, align=MIN_Z)
    for arm, x, _ in ref.horn_screws(horn):
        at = Rot(0, 0, arm.angle) * Pos(x, 0, 0)
        cut += at * extrude(SlotOverall(2 * a + p.HORN_SCREW_ADJ, 2 * a), p.FLOOR + 0.5)
        cut += at * Pos(0, 0, p.FLOOR + horn.t - 0.4) * Cylinder(p.HORN_HEAD_D / 2, T, align=MIN_Z)
    for post in grips(horn):
        cut -= post
    return cut


def horn_clash(horn_part, plate, horn=p.HORN):
    """Объём, на который качалка не помещается в паз. Рёбрышки не считаются, они и должны сминаться."""
    for post in grips(horn):
        plate = plate - post
    return volume(horn_part, plate)


def horn_reach(horn):
    """Докуда от оси доходит паз под длинные плечи."""
    return max(arm.tip for arm in ref.horn_arms(horn) if arm.angle % 180 == 0) + p.HORN_END


def vtx_holes():
    """Центры крепёжных отверстий VTX 20x20 в стенке: (x, z)."""
    h, mid = p.VTX.hole_pitch / 2, T + p.VTX_MID_Z
    return [(x, mid + z) for x in (-h, h) for z in (-h, h)]


def heads_at_back(plate):
    """Выборки под головки винтов VTX открыты на спинку, где антенна, а спереди стенка гладкая. Меряет готовую деталь."""
    r = (p.VTX_HEAD_D + p.M2_CLEAR) / 4                               # между отверстием и краем выборки
    solid = lambda x, y, z: volume(plate, Pos(x, y, z) * Box(0.2, 0.2, 0.2)) > 1e-4
    return all(not solid(x, WALL_BACK + 0.2, z + s * r) and solid(x, p.WALL_FRONT - 0.2, z + s * r)
               for x, z in vtx_holes() for s in (-1, 1))


def platform(horn=p.HORN):
    """Платформа: паз под качалку сверху, стенка за VTX с рёбрами на спинке. Низ плиты z = 0, он же ложится на стол."""
    y0 = WALL_BACK
    half = [(p.WALL_X, y0), (p.PLT_X, -4.5), (p.PLT_X, 11.5), (14.5, 18.2)]
    outline = Polygon(*half, *((-x, y) for x, y in reversed(half)), align=None)
    body = extrude(fillet(outline.vertices(), 1.5), T)

    wall_top = T + p.VTX_MID_Z + p.VTX.hole_pitch / 2 + 3.5
    wall = box(-p.WALL_X, p.WALL_X, y0, p.WALL_FRONT, 0, wall_top)
    wall = fillet(wall.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 3)
    corners = wall.edges().filter_by(Axis.Z).group_by(Axis.Y)[0]
    body += fillet(corners, 0.8)                                      # больше нельзя: рядом выборки под головки винтов

    # окно в плите под VTX: сквозь него проходят штекер и провода питания, а снизу достают до кнопки привязки. Заднее
    # ушко крестовой качалки висит в окне, если мешает штекеру, его подрезают по краю
    front, half, (x0, y1) = -5.4, p.WIRE_WINDOW / 2, p.LINK_NOTCH
    window = Pos(0, (p.WALL_FRONT + front) / 2) * RectangleRounded(2 * half, front - p.WALL_FRONT, 1.5)
    notch = Pos((x0 + half) / 2, y1 - 2.2) * RectangleRounded(half - x0, 4.4, 1.2)
    body -= extrude(window + notch, T)

    # окна между рёбрами и по сторонам от них: охлаждение дна VTX. Верх боковых под 45 градусов, у среднего короткий мост
    (r0, r1), w, h = p.RIB_X, 9.6, 8.8
    c = h - (w - r1)
    for window in (((-r0, -h), (r0, -h), (r0, h), (-r0, h)), ((r1, -h), (w, -c), (w, c), (r1, h)),
                   ((-r1, -h), (-w, -c), (-w, c), (-r1, h))):
        body -= Pos(0, p.WALL_FRONT - p.WALL_T / 2, T + p.VTX_MID_Z) * extrude(
            Plane.XZ * Polygon(*window, align=None), p.WALL_T, both=True)

    for x, z in vtx_holes():                                          # винты VTX идут от спинки вперёд, головки сзади
        at = Pos(x, y0, z) * Rot(-90, 0, 0)
        body -= at * Cylinder(p.M2_CLEAR / 2, p.WALL_T, align=MIN_Z)
        body -= at * Cylinder(p.VTX_HEAD_D / 2, p.VTX_HEAD_T, align=MIN_Z)

    # два ребра жёсткости на спинке, они же держатели антенны: снаружи ложбинка под трубку, сквозь оба ребра прорези под
    # её стяжки, а у плиты - под стяжку проводов питания, которые выходят из окна и ложатся под рёбра
    back = y0 - p.RIB_D
    for s in (-1, 1):
        rib = box(*sorted((s * r0, s * r1)), back, y0 + 1, 0, wall_top)
        rib -= Pos(s * (r1 - p.ANT_GROOVE + 2.2), p.ANT_Y, T + 9) * Cylinder(2.2, wall_top, align=MIN_Z)
        for z in (T + q for q in p.ANT_TIES):
            rib -= box(-9, 9, y0 - 1.6, y0, z, z + 3.2)
        body += rib - box(-9, 9, back + 1.5, back + 4.7, 1.8, 3.4)

    body -= horn_seat(horn)
    for s in (-1, 1):                                                 # пазы вилки
        body -= Pos(s * p.YOKE_SCREW_X, p.YOKE_SLOT_Y, 0) * extrude(
            Rot(0, 0, 90) * SlotOverall(p.YOKE_SLOT[1], p.YOKE_SLOT[0]), T)
    return named(body, f"Pan_platform_{tag(horn)}", TEAL)


def tenon(grip=True):
    """Шип вилки под прорезь платформы, вниз от z = 0. Рёбрышки по бокам держат его без люфта."""
    w, length = (q - 2 * p.TENON_GAP for q in p.YOKE_SLOT)
    body = extrude(Rot(0, 0, 90) * SlotOverall(length, w), -p.TENON_H)
    body = chamfer(body.edges().group_by(Axis.Z)[0], 0.3)
    if grip:
        x = p.YOKE_SLOT[0] / 2 + p.TENON_GRIP - 0.5
        for s in (-1, 1):
            for y in (-1.2, 1.2):
                body += Pos(s * x, y, -0.6) * Cylinder(0.5, p.TENON_H - 1.2, align=ref.MAX_Z)
    return body


def yoke(grip=True):
    """Вилка камеры на двух шипах. Низ z = 0, ось наклона (0, 0, TILT_Z). Печатать на спинке (грань -Y на столе).

    Шип входит в прорезь платформы, сквозь него снизу идёт саморез 2x8: его шайба шире прорези и прижимает плиту.
    Отверстие сквозное, кончик самореза выходит над полкой на 0,8 мм.
    """
    y0, y1 = -p.YOKE_BACK, p.YOKE_FRONT
    a0 = p.CAM.w / 2 + p.YOKE_GAP
    a1 = a0 + p.YOKE_ARM_T
    top = p.TILT_Z + 4.5
    body = box(-a0, a0, y0, y1, 0, p.YOKE_WEB_T)
    for s in (-1, 1):
        arm = box(min(s * a0, s * a1), max(s * a0, s * a1), y0, y1, 0, top)
        arm = chamfer(arm.edges().filter_by(Axis.X).group_by(Axis.Z)[-1], 2.8)
        body += arm + box(min(s * a0, s * p.YOKE_OUT), max(s * a0, s * p.YOKE_OUT), y0, y1, 0, p.YOKE_SIDE_T)
    front = [e for e in body.edges().filter_by(Axis.Z)
             if abs(abs(e.center().X) - p.YOKE_OUT) < 1e-3 and e.center().Y > 0]
    body = chamfer(front, 2.8)
    at = p.YOKE_SLOT_Y - CAM_Y                                        # середина прорези от оси наклона
    body += box(-40, 40, y0, y1, -p.TENON_H, 0) & Compound(
        children=[Pos(s * p.YOKE_SCREW_X, at, 0) * tenon(grip) for s in (-1, 1)])
    for s in (-1, 1):
        x0, x1 = min(s * a0, s * a1), max(s * a0, s * a1)
        body -= hole_x(2.3, x0 - 1, x1 + 1, 0, p.TILT_Z)
        sink = (a0 + p.YOKE_ARM_LEFT, a1 + 1)
        body -= hole_x(4.6, min(s * sink[0], s * sink[1]), max(s * sink[0], s * sink[1]), 0, p.TILT_Z)
        body -= Pos(s * p.YOKE_SCREW_X, at, -p.TENON_H) * Cylinder(p.M2_TAP / 2, p.TENON_H + p.YOKE_SIDE_T, align=MIN_Z)
    return named(body, "Camera_yoke", GREEN)


# ---------------------------------------------------------------- сборка

def coax():
    pts, r, need = ref.coax_points((0, p.CAM_REAR_Y - p.COAX.d / 2 - 0.1, T + p.TILT_Z),
                                   (-p.VTX.side / 2, p.WALL_FRONT + p.VTX.coax_z, T + p.VTX_MID_Z), p.COAX.free_l)
    body, length = ref.tube(pts, p.COAX.d, "Coax_stock_5.5cm", ref.BLACK)
    return body, r, need, length


def antenna_cable():
    return ref.antenna_cable((p.VTX.side / 2 + 0.8, p.WALL_FRONT + p.VTX.ant_z, T + p.VTX_MID_Z), ANT_END)


def screw_m2(length, use):
    return ref.screw(2.0, length, 3.8, 1.4, f"Screw_M2x{length}_{use}")


def turntable(horn=p.HORN, bore=p.SRV.spline_d, plate=None, floor=p.FLOOR):
    """Низ вращающейся части: платформа, качалка в её пазу и винты, низ плиты z = 0.

    plate - готовая платформа вместо новой, floor - толщина её дна."""
    seat = floor + horn.t                                             # верх плеч
    parts = {"platform": plate or platform(horn), "horn": Pos(0, 0, seat) * ref.horn(horn, bore)}
    t = p.TAB_SCREW                                                   # вилку держат такие же саморезы, как уши сервы
    for i, (arm, r, length) in enumerate(ref.horn_screws(horn)):
        parts[f"s_horn{i}"] = Rot(0, 0, arm.angle) * Pos(r, 0, seat) * screw_m2(length, "horn")
    for i, s in enumerate((-1, 1)):
        parts[f"s_yoke{i}"] = Pos(s * p.YOKE_SCREW_X, p.YOKE_SLOT_Y, 0) * Rot(180, 0, 0) * ref.screw(
            t.d, t.len, t.head_d, t.head_h, "Screw_yoke_2x8")
    return parts


def rotating():
    """Всё, что вращается, в координатах платформы (низ плиты z = 0)."""
    parts = turntable() | {
        "yoke": Pos(0, CAM_Y, T) * yoke(),
        "camera": Pos(0, CAM_Y, T + p.TILT_Z) * ref.camera(),
        "vtx": VTX_LOC * ref.vtx(),
        "coax": coax()[0],
        "antenna": Pos(*ANT_END) * ref.antenna(),
        "ant_cable": antenna_cable()[0],
    }
    # два других угла VTX заняты винтами, стягивающими его корпус
    for i, (x, z) in enumerate(((-1, 1), (1, -1))):
        at = Pos(x * p.VTX.hole_pitch / 2, WALL_BACK + p.VTX_HEAD_T, T + p.VTX_MID_Z + z * p.VTX.hole_pitch / 2)
        parts[f"s_vtx{i}"] = at * Rot(90, 0, 0) * screw_m2(4, "VTX")
    for i, s in enumerate((-1, 1)):
        at = Pos(s * (p.CAM.w / 2 + p.YOKE_GAP + p.YOKE_ARM_LEFT), CAM_Y, T + p.TILT_Z)
        parts[f"s_cam{i}"] = at * Rot(0, s * 90, 0) * screw_m2(4, "camera")
    return parts


def static(srv=p.SRV, stand=None):
    """Неподвижная часть: основание, серва, саморезы ушей. stand - готовое основание вместо нового."""
    loc = Pos(0, shaft_y(srv), p.SEAT_Z) * Rot(0, 0, -90)
    body, shaft, cable = (loc * s for s in ref.servo(srv))
    parts = {"base": stand or base(), "servo": body, "shaft": shaft, "cable": cable}
    t = p.TAB_SCREW
    for i, s in enumerate((-1, 1)):
        y = p.SEAT_YC + s * srv.hole_pitch / 2
        parts[f"s_tab{i}"] = Pos(0, y, p.SEAT_Z + srv.tab_t) * ref.screw(t.d, t.len, t.head_d, t.head_h, "Screw_servo_2x8")
    return parts


def volume(a, b):
    """Объём пересечения двух тел, мм3."""
    c = a & b
    if c is None:
        return 0.0
    return sum(s.volume for s in c.solids()) if hasattr(c, "solids") else sum(
        s.volume for item in c for s in item.solids())


def main(args):
    p.check_port(args)
    fixed, moving = static(), rotating()
    bases = [fixed["base"]] + [base(name) for name in list(PLATES)[1:]]
    platforms = [moving["platform"]] + [platform(horn) for horn in p.HORNS[1:]]
    parts = {part.label.lower(): part for part in (*bases, *platforms, yoke())}
    ok = True
    for name, part in parts.items():
        good = part.is_valid and len(part.solids()) == 1
        ok &= good
        print(f"{name}: {'ок' if good else 'ОШИБКА'}, {part.volume / 1000:.1f} см3, "
              f"{part.volume * 1.27 / 1000:.1f} г при 100 % PETG")

    for horn, part in zip(p.HORNS, platforms):
        errors = []
        if not heads_at_back(part):
            errors.append("выборки под головки винтов VTX не с той стороны, нужны на спинке стенки")
        if horn_reach(horn) + p.HORN_WALL > p.PLT_X:
            errors.append(f"качалка длиннее плиты: паз доходит до {horn_reach(horn):.1f} мм, нужно plate не меньше "
                          f"{horn_reach(horn) + p.HORN_WALL:.1f}")
        if horn.t > p.CHANNEL_D:
            errors.append(f"качалка торчит из паза: плечо {horn.t} мм, паз {p.CHANNEL_D:.1f}, уменьшите floor")
        if (v := horn_clash(Pos(0, 0, p.FLOOR + horn.t) * ref.horn(horn), part, horn)) > 0.05:
            errors.append(f"качалка не входит в паз, пересечение {v:.2f} мм3")
        ok &= not errors
        print(f"{part.label.lower()}:", "; ".join(errors) or "качалка входит, головки винтов VTX сзади, спереди стенка гладкая")

    _, r, need, length = coax()
    print(f"коаксиал: по раскладке нужно {need:.1f} мм из {p.COAX.free_l:.1f}, радиус изгиба {r:.1f} мм")
    ok &= need <= p.COAX.free_l
    _, length, bend = antenna_cable()
    print(f"кабель антенны: по раскладке нужно {length:.1f} мм из {p.ANT.cable_l:.1f}, радиус изгиба {bend:.1f} мм")
    ok &= length <= p.ANT.cable_l

    # винты по замыслу входят в пластик и резьбу, шлицы - в качалку: эти пары не проверяем
    keys = [k for k in moving if not k.startswith("s_")]
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if (a, b) == ("platform", "horn"):                        # уже проверено выше
                continue
            if (a, b) == ("platform", "yoke"):                        # рёбрышки шипов сминаются, их не считаем
                v = volume(moving[a], Pos(0, CAM_Y, T) * yoke(grip=False))
            else:
                v = volume(moving[a], moving[b])
            if v > 0.05:
                ok = False
                print(f"ПЕРЕСЕЧЕНИЕ {a} и {b}: {v:.2f} мм3")
    for stand in bases:
        for name in ("servo", "cable"):
            if (v := volume(stand, fixed[name])) > 0.05:
                ok = False
                print(f"ПЕРЕСЕЧЕНИЕ {stand.label.lower()} и {name}: {v:.2f} мм3")

    if not ok:
        sys.exit("Есть ошибки, STEP не выгружены")

    parts["camera_yoke"] = named(Pos(0, 0, p.YOKE_BACK) * Rot(90, 0, 0) * parts["camera_yoke"], "Camera_yoke", GREEN)
    for name, part in parts.items():                                  # вилка печатается на спинке, поэтому повёрнута
        save(part, PRINT / f"{name}.step")

    up = Pos(0, shaft_y(p.SRV), platform_z(p.SRV, p.HORN))
    children = [named(s, s.label, s.color) for s in fixed.values()]
    for s in moving.values():
        children.append(named(up * s, s.label, s.color))
    save(Compound(label=f"Pan_1D_assembly_{p.PORT}", children=children), ASSEMBLY / f"pan_assembly_{p.PORT}.step")


if __name__ == "__main__":
    main(sys.argv[1:])
