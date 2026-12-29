"""Пробники паза качалки: кусок платформы, паз в точности как на ней.

Запуск: python horn_test.py        - выгружает в print/test по пробнику на каждую качалку порта
        python horn_test.py sg90   - то же для другого порта из PORTS в params.py
Печатать как выгружено, пазом вверх. Качалка должна войти сверху с лёгким щелчком, не болтаться и не выступать,
а винты M2 - попасть в отверстия.
"""
import sys

from build123d import Axis, Color, Cylinder, extrude, fillet

import params as p
import reference_parts as ref
from pan_mount import T, box, horn_seat
from reference_parts import MIN_Z, TEST, named, save_print, tag

WALL = 2.2                                                        # стенка вокруг паза


def horn_test(horn=p.HORN):
    height = T                                                    # толщина как у платформы
    if hasattr(horn, "long_r"):                                   # крестовая: пробник повторяет форму качалки
        parts = [extrude(a.outline(p.HORN_GAP + WALL, p.HORN_END + WALL), height) for a in ref.horn_arms(horn)]
        body = sum(parts[1:], parts[0]) + Cylinder(horn.hub_d / 2 + p.HUB_GAP + WALL, height, align=MIN_Z)
        body &= box(-p.PLT_X, 40, -20, 20, 0, height)             # длинное плечо кончается там же, где край платформы
    else:
        x, y = horn.len / 2 + p.HORN_END + WALL, 6.5
        body = box(-x, x, -y, y, 0, height)
        body = fillet(body.edges().filter_by(Axis.Z), 2)
    return named(body - horn_seat(horn), f"Horn_test_{tag(horn)}", Color(0.10, 0.60, 0.65))


if __name__ == "__main__":
    p.check_port(sys.argv[1:])
    for horn in p.HORNS:
        part = horn_test(horn)
        assert part.is_valid and len(part.solids()) == 1, f"{part.label} должен быть одним телом"
        save_print(part, TEST / f"horn_{tag(horn)}.step")
        b = part.bounding_box().size
        print(f"  {b.X:.1f} x {b.Y:.1f} x {b.Z:.1f} мм, {part.volume * 1.27 / 1000:.1f} г")
