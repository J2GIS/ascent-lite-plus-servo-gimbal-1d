"""Поворотник камеры (1 ось): основание, платформа с VTX, вилка камеры и сборки.

Запуск: python pan_mount.py        - строит детали, проверяет их и выгружает: детали в print, сборки в assembly
        python pan_mount.py sg90   - то же для другого порта из PORTS в params.py. Файлы остальных портов не трогает
Координаты сборки: ось поворота - Z через (0, 0), низ основания z = 0, камера смотрит в +Y.

Платформа одна, а VTX на ней встаёт в двух положениях, и сборок поэтому две:
  side   - антенна сбоку: питание выходит вниз, коаксиал влево, пруток антенны стоит в правой щеке
  center - антенна по центру: VTX повёрнут антенной вверх, коаксиал разворачивается под ним, питание выходит вправо, а
           пруток проходит сквозь перекладину и стоит в гнезде за окном
"""
import math
import sys

from build123d import (Align, Axis, Box, Circle, Color, Compound, Cone, Cylinder, Edge, Ellipse, Location, Plane, Polygon,
                       Pos, RectangleRounded, Rot, SlotOverall, Vector, Wire, chamfer, extrude, fillet, make_hull, mirror,
                       offset)

import params as p
import reference_parts as ref
from reference_parts import ASSEMBLY, MIN_Z, PRINT, named, save, save_print, tag

CORNER = (Align.MIN, Align.MIN, Align.MIN)
MIDDLE = (Align.CENTER, Align.CENTER, Align.CENTER)
ORANGE, TEAL, GREEN = Color(0.95, 0.50, 0.10), Color(0.10, 0.60, 0.65), Color(0.45, 0.75, 0.20)

T = p.PLT_T
CAM_Y = p.CAM_REAR_Y + p.CAM.hole_from_rear  # ось наклона камеры
TIE_Y = p.SEAT_YC - p.SEAT_L / 2 - p.POST_T - 3.2                              # стяжка проводов на основании

HP, MID = p.VTX.hole_pitch / 2, T + p.VTX_MID_Z                                # отверстия VTX: полшага и середина по высоте
SEAT = p.VTX_Y - p.EAR_T                     # зад ушек, сюда ложатся головки винтов VTX. В этой же плоскости оси прутков
BACK = SEAT - p.CHEEK_REAR                   # задние края щёк
TOP = MID + HP + p.EAR_TOP                   # верх спинки
SPAN = HP - p.EAR * math.sqrt(2) + p.BAR - p.EAR_TOP      # до |x| = SPAN перекладина снизу ровная, дальше под 45 градусов
SPLAY = math.atan2(p.WIDTH / 2 - p.CHEEK_X, p.CHEEK_Y - BACK)                  # угол раструба от продольной оси
LIP = (p.VTX_Y + p.CHEEK_FRONT - BACK - p.CHEEK_T * math.sin(SPLAY)) / math.cos(SPLAY)      # вдоль щеки: досюда она на всю высоту
ROD_R = (p.ROD_D + p.ROD_GAP) / 2
# Боковой пруток на равном расстоянии от головки винта и от наружной грани щеки, стенки с обеих сторон по 1 мм
SIDE_X = (HP + p.EAR_ROOM + (p.CHEEK_X + p.CHEEK_REAR * math.tan(SPLAY)) * math.cos(SPLAY)) / (1 + math.cos(SPLAY))

# Положения VTX: дном к ушкам, и углы под два его винта (x, z). Два других заняты винтами, стягивающими корпус
VTX_AT = {"side": Location(Plane((0, p.VTX_Y, MID), x_dir=(0, 0, -1), z_dir=(0, 1, 0))),
          "center": Location(Plane((0, p.VTX_Y, MID), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))}
VTX_SCREWS = {"side": ((-1, 1), (1, -1)), "center": ((1, 1), (-1, -1))}


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=CORNER)


def hole_x(d, x0, x1, y, z):
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0, align=MIN_Z)


def along_x(profile, x0, x1):
    """Тело с профилем (y, z) от x0 до x1. Профиль - точки или плоская фигура."""
    face = Polygon(*profile, align=None) if isinstance(profile, list) else profile
    return Pos(x0, 0, 0) * extrude(Plane.YZ * face, x1 - x0, dir=(1, 0, 0))


def along_y(profile, y0, y1):
    """Тело с профилем (x, z) от y0 до y1."""
    return Pos(0, y0, 0) * extrude(Plane.XZ * Polygon(*profile, align=None), y1 - y0, dir=(0, 1, 0))


def both(body):
    """Правая половина вместе с левой."""
    return body + mirror(body, about=Plane.YZ)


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
    поэтому контур паза печатается обычными стенками, без мостов и без расплющенного первого слоя. Где до края плиты
    осталось бы меньше HORN_WALL, паз выходит вбок насквозь.
    Общий для платформы и пробника (horn_test.py), поэтому пробник проверяет именно эту посадку.
    """
    def slot(z, gap=p.HORN_GAP):
        ends = {arm: p.HORN_END if arm.tip + p.HORN_END + p.HORN_WALL <= p.PLT_X else 40 for arm in ref.horn_arms(horn)}
        parts = [extrude(arm.outline(gap, end + gap - p.HORN_GAP), T + 1 - z) for arm, end in ends.items()]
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


def vtx_holes():
    """Центры крепёжных отверстий VTX 20x20 в ушках: (x, z)."""
    return [(x, z) for x in (-HP, HP) for z in (MID - HP, MID + HP)]


def vtx_errors(plate):
    """Прикрутят ли VTX его штатные винты, если вести их сзади. Меряет готовую деталь."""
    length, head, h, errors = p.VTX_SCREW.len, p.VTX_SCREW.head_d, p.VTX.side / 2, []
    ring = Cylinder(head / 2, 40, align=MIN_Z) - Cylinder(p.M2_CLEAR / 2, 40, align=MIN_Z)       # опора головки и место за ней
    for x, z in vtx_holes():
        deep = 40 * volume(plate, Pos(x, p.VTX_Y, z) * Rot(90, 0, 0) * ring) / ring.volume       # от дна VTX назад
        if abs(deep - p.EAR_T) > 0.01:
            errors.append(f"под головкой винта VTX и за ней {deep:.2f} мм пластика вместо {p.EAR_T}")
        if length - deep < 1.9:
            errors.append(f"штатный винт VTX не достаёт до резьбы: длина {length}, под головкой {deep:.2f} мм")
    if volume(plate, box(-h, h, p.VTX_Y, p.VTX_Y + p.VTX.t, MID - h, MID + h)) > 0.01:
        errors.append("VTX не прилегает к ушкам, спереди торчит пластик")
    return sorted(set(errors))


def contour():
    """Контур платформы в плане: по нему идут и край плиты, и наружные грани щёк."""
    w = p.WIDTH / 2
    half = [(p.CHEEK_X, BACK), (w, p.CHEEK_Y), (w, 14.07), (14.5, 18.2)]
    shape = Polygon(*half, *((-x, y) for x, y in reversed(half)), align=None)
    shape = fillet([v for v in shape.vertices() if abs(v.Y - p.CHEEK_Y) < 0.01], 5)         # этот угол пологий
    return fillet([v for v in shape.vertices() if v.Y < BACK + 0.01 or v.Y > p.CHEEK_Y + 2], 1.5)


def deck():
    """Плита с окном под VTX: сквозь него проходят штекер и провода питания, а снизу достают до кнопки привязки. Заднее
    ушко крестовой качалки висит в окне, если мешает штекеру, его подрезают по краю."""
    (w, front), (x0, y1) = p.WIRE_WINDOW, p.LINK_NOTCH
    shape = contour() - Pos(0, (SEAT + front) / 2) * RectangleRounded(w, front - SEAT, 1.5)
    shape -= Pos((x0 + w / 2) / 2, y1 - 2.2) * RectangleRounded(w / 2 - x0, 4.4, 1.2)
    return extrude(shape, T)


def wings():
    """Крылья плиты под плечи длинной качалки: то, чем она шире спинки."""
    return extrude(RectangleRounded(2 * p.PLT_X, -2 * p.CHEEK_Y, 1.5) - contour(), T)


def arch(x):
    """Нижний край перекладины над точкой x."""
    return TOP - p.BAR - max(abs(x) - SPAN, 0)


def cheek_way(body):
    """Из координат правой щеки в координаты платформы: начало у её заднего угла, Y вдоль щеки вперёд, X наружу."""
    return Pos(p.CHEEK_X, BACK) * Rot(0, 0, -math.degrees(SPLAY)) * body


def cheek():
    """Правая щека: стенка постоянной толщины вдоль края плиты, впереди дугой сходит на неё."""
    length, height = p.CHEEK_SWEEP
    side = Polygon((-9, 0), (-9, TOP), (LIP, TOP), (LIP, 0), align=None) + (
        Polygon((LIP - 1, 0), (LIP - 1, T + height), (LIP + length, T + height), (LIP + length, 0), align=None)
        - Pos(LIP + length, T + height) * Ellipse(length, height))
    return cheek_way(along_x(side, -p.CHEEK_T, 9)) & extrude(contour(), TOP)


def back():
    """Спинка: пластина с четырьмя ушками и перекладиной, сзади к ней приросли стойки, по бокам щёки.

    Печатается без поддержек: снизу всё под 45 градусов, только у перекладины ровный мост 14,5 мм.
    """
    e, x, post = 18.0, HP - p.EAR, HP + p.EAR_ROOM                    # до x = e всё врастает в щёки
    top, low = MID - HP + p.EAR, MID - HP + p.EAR - p.EAR * math.sqrt(2)           # нижние ушки: верх и начало скоса
    plate = along_y([(-e, TOP), (e, TOP), (e, arch(e)), (SPAN, arch(0)), (-SPAN, arch(0)), (-e, arch(e))], SEAT, p.VTX_Y)
    plate += both(along_y([(e, top), (x, top), (x, low), (post, low - post + x), (post, 0), (e, 0)], SEAT, p.VTX_Y))
    plate += both(box(post, e, BACK, SEAT, 0, TOP))                   # стойки, в правой канал под пруток
    ahead = cheek_way(box(-40, 40, LIP, 40, -1, TOP + 1))             # всё, что впереди торцов раструба
    return (plate & extrude(contour(), TOP)) - both(ahead) + both(cheek())


def rod_seats():
    """Под пруток антенны. Первое тело - трубочка у плиты и бугорок за перекладиной для центрального прутка, второе - сами
    отверстия: наклонное гнездо и прямой проход сквозь перекладину для центрального, канал в стойке для бокового."""
    r, floor, deep, z = ROD_R, p.ROD_FLOOR, p.ROD_SOCKET - p.ROD_FLOOR, arch(0)
    lead = Pos(0, 0, -0.5) * Cone(r, r + 1, 1, align=MIN_Z)           # заходная фаска 0,5 мм
    lean = [(SEAT + 1, z), (SEAT, z), (BACK - 1, z + SEAT - BACK + 1), (BACK - 1, TOP), (SEAT + 1, TOP)]      # 45 градусов
    body = Pos(0, BACK) * Cylinder(p.ROD_TUBE, p.ROD_SOCKET, align=MIN_Z)
    body += Pos(0, SEAT, T) * Cylinder(p.ROD_TUBE, TOP - T, align=MIN_Z) & along_x(lean, -p.ROD_TUBE - 1, p.ROD_TUBE + 1)

    holes = Pos(0, SEAT, z - 1) * Cylinder(r, p.BAR + 2, align=MIN_Z) + Pos(0, SEAT, TOP) * lead
    tilt = Pos(0, BACK, floor + deep / 2) * Rot(-p.ROD_TILT, 0, 0)
    holes += tilt * Cylinder(r, 2 * deep, align=MIDDLE) & box(-5, 5, -40, 40, floor, p.ROD_SOCKET + 1)        # дно ровное
    holes += tilt * Pos(0, 0, deep / 2 / math.cos(math.radians(p.ROD_TILT))) * lead

    wide = r + p.ROD_SLACK                                            # боковой держат нижнее гнездо и верхние BAR
    side = Cylinder(r, TOP - floor + 1, align=MIN_Z) + Pos(0, 0, TOP - floor) * lead
    side += Pos(0, 0, deep) * Cylinder(wide, TOP - p.BAR - p.ROD_SOCKET, align=MIN_Z)
    side += Pos(0, 0, deep - 2 * p.ROD_SLACK) * Cone(r, wide, 2 * p.ROD_SLACK, align=MIN_Z)
    return body, holes + Pos(SIDE_X, SEAT, floor) * side


def platform(horn=p.HORN):
    """Платформа: плита с пазом под качалку, сзади спинка под VTX. Низ плиты z = 0, он же ложится на стол."""
    stands, holes = rod_seats()
    body = deck() + back()
    if p.PLT_X > p.WIDTH / 2:                                         # после щёк: их дуга кончается уже над крылом
        body += wings()
    body = body + stands - holes - horn_seat(horn)
    for x, z in vtx_holes():                                          # винты VTX идут сзади вперёд, головка ложится на ушко
        body -= Pos(x, SEAT, z) * Rot(-90, 0, 0) * Cylinder(p.M2_CLEAR / 2, p.EAR_T, align=MIN_Z)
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

def bezier(points):
    """Кривая Безье по точкам, высоты - от верха плиты."""
    return Edge.make_bezier(*(Vector(x, y, z + T) for x, y, z in points))


def coax(way):
    """Коаксиал всей длиной и сколько его нужно: сбоку это кратчайший путь, по центру вместе с петлёй под VTX.

    Для антенны по центру допущение: из камеры кабель выходит вниз."""
    if way == "side":
        points, _, need = ref.coax_points((0, p.CAM_REAR_Y - p.COAX.d / 2 - 0.1, T + p.TILT_Z),
                                          (-p.VTX.side / 2 - 0.1, p.VTX_Y + p.VTX.coax_z, MID), p.COAX.free_l)
        path = ref.spline(points[::8])
    else:
        path = bezier([(0, 5.3, 10.5), (0, 5.3, 7.5), (-3.4, 4.6, -4.2), (-21, 14.5, 0.2), (-19.5, -16.8, 8.6),
                       (-4, -7.7, -7.7), (0, -6.1, 4), (0, -6.1, p.VTX_MID_Z - p.VTX.side / 2)])
        need = path.length
    return ref.tube(path, p.COAX.d, "Coax_stock_5.5cm", ref.BLACK), need


def rod(way, top):
    """Ось прутка от дна до высоты top. Боковой прямой, центральный изогнут: внизу наклонён, как гнездо, вверху вертикален."""
    if way == "side":
        return Edge.make_line((SIDE_X, SEAT, p.ROD_FLOOR), (SIDE_X, SEAT, top))
    slope, middle, foot = math.tan(math.radians(p.ROD_TILT)), (p.ROD_FLOOR + p.ROD_SOCKET) / 2, p.ROD_FLOOR + 0.12
    a, b = (Vector(0, BACK + (z - middle) * slope, z) for z in (foot, p.ROD_SOCKET))      # гнездо
    c = Vector(0, SEAT, arch(0))                                                          # вход в перекладину
    third = (c.Z - b.Z) / 3
    bend = Edge.make_bezier(b, b + Vector(0, slope, 1) * third, c - Vector(0, 0, third), c)
    return Wire([Edge.make_line(a, b), bend, Edge.make_line(c, (0, SEAT, top))])


def antenna(way):
    """Антенна на прутке: сам пруток, трубка, её кабель всей длиной и две стяжки. Возвращает детали, длину кабеля и прутка."""
    x, z, gap = SIDE_X if way == "side" else 0, p.ANT_Z[way], (p.ROD_D + p.ANT.d) / 2       # трубка стоит перед прутком
    if way == "side":                                                 # от гнезда в борту VTX дугой к низу трубки
        bend = [(12.55, -6.5, 18.75), (15.55, -6.5, 18.75), (35.3, -8.4, 24.4), (2.1, -12.6, 42), (23.2, -8.2, 31.9),
                (16.2, -10.5, 30.2)]
    else:
        bend = [(0, -6.5, 31.3), (0, -6.5, 34.3), (0, -6.2, 41), (0, -6.4, 44), (0, -9.7, 50), (0, -10.2, 52)]
    cable, line = bezier([*bend, (x, SEAT + gap, z - 3), (x, SEAT + gap, z)]), rod(way, T + z + p.ROD_ALONG)
    at = Pos(x, SEAT, T + z)
    parts = {"rod": ref.tube(line, p.ROD_D, "Filament_rod_1.75", ref.WHITE),
             "ant_cable": ref.tube(cable, p.ANT.cable_d, "Antenna_cable", ref.BLACK),
             "antenna": named(at * Pos(0, gap, 0) * ref.antenna(), "Antenna_tube", ref.BLACK)}
    hull = make_hull(Circle(p.ROD_D / 2).edges() + (Pos(0, gap) * Circle(p.ANT.d / 2)).edges())
    band = extrude(offset(hull, 1.2) - offset(hull, 0.1), 2.5) + Pos(0, -3.6, -0.7) * Box(3.4, 4.4, 3.9, align=MIN_Z)
    for i, h in enumerate(p.ANT_TIES):
        parts[f"tie_ant{i}"] = named(at * Pos(0, 0, h - 1.25) * band, "Zip_tie", ref.RED)
    return parts, cable.length, line.length


def power_wires(way):
    """Отрезки проводов питания от площадок VTX: вниз сквозь окно плиты, а у повёрнутого VTX сначала вправо."""
    parts, y, foot = {}, p.VTX_Y + 1.0, MID - p.VTX.side / 2
    for i, (name, color) in enumerate(ref.WIRES.items()):
        pad = 2.2 * i - 5.7                                           # от середины VTX
        if way == "side":
            u = -2.4 + 1.3 * (i - 1.5)                                # место в пучке под плитой
            points = [(pad, y, foot + 0.4), (pad, y, foot - 3), (pad + (u - pad) * 0.6, y, 1), (u, y, -5), (u, y, -12)]
        else:                                                         # спускаются между щекой и VTX рядком
            z, k = MID + pad, 1.3 * i
            points = [(11.4, y, z), (12.5, y + 0.1, z), (13, y + 0.7 + k * 0.8, (z + T + 6) / 2 + 1),
                      (13.1 + k / 6, y + 1.2 + k, T + 5), (9.8, y + 1.2 + k, T + 3.2), (7.4 + k / 6, y + 0.4 + k, T - 1),
                      (6.8 + k / 6, y + 0.2 + k, -7), (6.8 + k / 6, y + 0.2 + k, -12)]
        parts[f"wire_{name}"] = ref.tube(ref.spline(points), 1.1, f"Wire_{name}", color)
    return parts


def screw_m2(length, use, head=3.8):
    return ref.screw(2.0, length, head, 1.4, f"Screw_M2x{length:g}_{use}")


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


def rotating(way="side", plate=None):
    """Всё, что вращается, в координатах платформы (низ плиты z = 0). way - положение VTX и антенны, см. начало файла."""
    parts = turntable(plate=plate) | {
        "yoke": Pos(0, CAM_Y, T) * yoke(),
        "camera": Pos(0, CAM_Y, T + p.TILT_Z) * ref.camera(),
        "vtx": VTX_AT[way] * ref.vtx(),
        "button": VTX_AT[way] * ref.link_button(),
        "coax": coax(way)[0],
    } | antenna(way)[0] | power_wires(way)
    for i, (x, z) in enumerate(VTX_SCREWS[way]):
        parts[f"s_vtx{i}"] = Pos(x * HP, SEAT, MID + z * HP) * Rot(90, 0, 0) * screw_m2(p.VTX_SCREW.len, "VTX", p.VTX_SCREW.head_d)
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


def clashes(parts):
    """Какие детали налезли друг на друга: (одна, другая) -> мм3. Винты по замыслу входят в пластик и резьбу, а провода в
    пучке раздвинутся сами, эти пары не проверяем."""
    parts = {k: part for k, part in parts.items() if not k.startswith("s_")}
    if "yoke" in parts:                                               # рёбрышки шипов сминаются, их не считаем
        parts["yoke"] = Pos(0, CAM_Y, T) * yoke(grip=False)
    keys, boxes = list(parts), {k: part.bounding_box(optimal=False) for k, part in parts.items()}
    near = lambda a, b: all(max(i, j) < min(k, n) for i, j, k, n in zip(a.min, b.min, a.max, b.max))
    known = ("platform", "horn"), ("vtx", "button"), ("servo", "shaft"), ("servo", "cable")      # качалку проверяет horn_clash
    found = {(a, b): volume(parts[a], parts[b]) for i, a in enumerate(keys) for b in keys[i + 1:]
             if (a, b) not in known and not (a[:4] == b[:4] == "wire") and near(boxes[a], boxes[b])}
    return {pair: v for pair, v in found.items() if v > 0.05}


def main(args):
    p.check_port(args)
    fixed, side = static(), rotating()
    layouts = {"side": side, "center": rotating("center", side["platform"])}
    bases = [fixed["base"]] + [base(name) for name in list(PLATES)[1:]]
    platforms = [side["platform"]] + [platform(horn) for horn in p.HORNS[1:]]
    parts = {part.label.lower(): part for part in (*bases, *platforms, yoke())}
    ok = True
    for name, part in parts.items():
        good = part.is_valid and len(part.solids()) == 1
        ok &= good
        print(f"{name}: {'ок' if good else 'ОШИБКА'}, {part.volume / 1000:.1f} см3, "
              f"{part.volume * 1.27 / 1000:.1f} г при 100 % PETG")

    for horn, part in zip(p.HORNS, platforms):
        errors, reach = vtx_errors(part), max(arm.tip for arm in ref.horn_arms(horn))
        if reach > p.PLT_X:
            errors.append(f"качалка длиннее плиты: плечо доходит до {reach:.1f} мм, нужно plate не меньше "
                          f"{reach + p.HORN_END + p.HORN_WALL:.1f}")
        if horn.t > p.CHANNEL_D:
            errors.append(f"качалка торчит из паза: плечо {horn.t} мм, паз {p.CHANNEL_D:.1f}, уменьшите floor")
        if (v := horn_clash(Pos(0, 0, p.FLOOR + horn.t) * ref.horn(horn), part, horn)) > 0.05:
            errors.append(f"качалка не входит в паз, пересечение {v:.2f} мм3")
        ok &= not errors
        print(f"{part.label.lower()}:", "; ".join(errors) or "качалка входит, штатные винты VTX достают сзади до резьбы")

    for way, name in (("side", "антенна сбоку"), ("center", "антенна по центру")):
        (_, need), (_, cable, stick) = coax(way), antenna(way)
        fits = need < p.COAX.free_l + 0.1 and cable < p.ANT.cable_l + 0.1
        hits = clashes(layouts[way])
        ok &= fits and not hits
        print(f"{name}: {'ок' if fits else 'НЕ ХВАТАЕТ КАБЕЛЯ'}, коаксиала нужно {need:.1f} мм из {p.COAX.free_l:.1f}, "
              f"кабеля антенны {cable:.1f} из {p.ANT.cable_l:.1f}, пруток {stick:.0f} мм")
        for (a, b), v in hits.items():
            print(f"  ПЕРЕСЕЧЕНИЕ {a} и {b}: {v:.2f} мм3")
    for stand in bases:
        for (a, b), v in clashes(fixed | {"base": stand}).items():
            ok = False
            print(f"ПЕРЕСЕЧЕНИЕ {stand.label.lower()}, {a} и {b}: {v:.2f} мм3")

    if not ok:
        sys.exit("Есть ошибки, файлы не выгружены")

    parts["camera_yoke"] = named(Pos(0, 0, p.YOKE_BACK) * Rot(90, 0, 0) * parts["camera_yoke"], "Camera_yoke", GREEN)
    for name, part in parts.items():                                  # вилка печатается на спинке, поэтому повёрнута
        save_print(part, PRINT / f"{name}.step")

    up = Pos(0, shaft_y(p.SRV), platform_z(p.SRV, p.HORN))
    for way, moving in layouts.items():
        children = [named(s, s.label, s.color) for s in fixed.values()]
        children += [named(up * s, s.label, s.color) for s in moving.values()]
        name = f"assembly_{p.PORT}_antenna_{way}"
        save(Compound(label=f"Pan_1D_{name}", children=children), ASSEMBLY / f"pan_{name}.step")


if __name__ == "__main__":
    main(sys.argv[1:])
