"""Подойдёт ли серва к поворотнику: макет сервы по размерам против деталей из папки print, то есть того, что печатается.

Запуск: python check_servo.py                      - все сервы
        python check_servo.py servo.sg90           - одна
        python check_servo.py --step папка ...     - против деталей из другой папки
Каждая серва проверяется с обычными размерами и с крайними, см. CASES, и со всеми качалками своего порта. Если порта нет,
берётся её собственная качалка: строки НЕТ показывают, что порту придётся менять. Ошибкой это не считается.
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from devices import device, keys, record, sizes
from params import PORTS

STEP = Path(__file__).resolve().parent.parent / "print"
MIN_PAN_GAP = 0.5            # меньше этого при повороте считаем касанием
FIT = 0.05                   # объём пересечения, который ещё не помеха, мм3
PLUG_T = 2.6                 # толщина обычного разъёма сервы: в прорезь под проводом должен пройти и он

# Какие края разброса взять, чтобы было теснее всего: деталь крупнее, а качалка сидит на валу ниже
TIGHT = dict(body_l="max", body_w="max", body_top="max", tab_t="max", cable_z="max", hole_pitch="min", tower_d="max",
             bump_reach="max", pin_h="max", pin_off="max", pin_d="max",
             w_hub="max", len="max", w_tip="max", long_w_hub="max", short_w_hub="max", side_w="max", long_r="max",
             short_r="max", side_len="max", hub_d="max", ring_d="max", ring_h="max", t="max", above_tower="min")
CASES = {"обычные размеры": {}, "крайние размеры": TIGHT, "крайние размеры, уши выше": TIGHT | {"tab_bottom": "max"}}
NAMES = {"platform": "платформа", "horn": "качалка", "s_horn0": "винт на конце качалки", "s_horn1": "винт на конце качалки",
         "s_horn2": "винт качалки", "s_horn3": "винт качалки",
         "s_yoke0": "винт вилки", "s_yoke1": "винт вилки", "base": "основание", "servo": "серва",
         "s_tab0": "саморез уха", "s_tab1": "саморез уха"}


def port_of(key):
    """Порт сервы и качалки, с которыми её проверять. У MG90S качалки как у MG90D, поэтому и порт тот же."""
    name, own = key.split(".")[1], record(key)["horn"].split(".")[1]
    port = name if name in PORTS else next((q for q in PORTS if own in PORTS[q]["horns"]), None)
    return port, PORTS[port]["horns"] if port else (own,)


def take(key, case):
    return device(key, **{k: v for k, v in CASES[case].items() if k in sizes(key)})


def apart(a, b):
    """Расстояние между габаритными ящиками: сами детали не ближе."""
    gaps = (max(a.min.X - b.max.X, b.min.X - a.max.X, 0), max(a.min.Y - b.max.Y, b.min.Y - a.max.Y, 0),
            max(a.min.Z - b.max.Z, b.min.Z - a.max.Z, 0))
    return sum(g * g for g in gaps) ** 0.5


def voids(base, x, z):
    """Пустоты основания вдоль сервы на прямой x, z: пары (от, до) по Y слева направо."""
    from pan_mount import box

    probe = box(x - 0.05, x + 0.05, -40, 40, z - 0.05, z + 0.05) - base
    return sorted((b.min.Y, b.max.Y) for b in (s.bounding_box() for s in probe.solids()))


def seat_floor(platform):
    """Толщина дна под качалкой, измеренная по самой детали."""
    from pan_mount import box

    column = box(-10.1, -9.9, 0.9, 1.1, -1, 8) & platform
    return min(column.solids(), key=lambda s: s.bounding_box().min.Z).bounding_box().max.Z


def verdict(name, good, text):
    print(f"  {'ок ' if good else 'НЕТ'} {name}: {text}")
    return good


def check(step, key, case, name):
    """Одна серва с одной качалкой, name - имя качалки без horn. Порт выбирает params.py по имени в командной строке."""
    from build123d import Pos, Rot, import_step

    import pan_mount as m
    import params as p

    srv, horn = take(key, case), take(f"horn.{name}", case)
    slot = device(f"horn.{name}") if name in PORTS[p.PORT]["horns"] else p.HORN         # под какую качалку паз в детали
    base, platform = (import_step(str(step / f"{n}.step")).solids()[0] for n in (
        f"pan_base_{next(iter(m.PLATES))}", f"pan_platform_{m.tag(slot)}"))
    hole = next(b - a for a, b in voids(base, -3, p.SEAT_Z - 1) if a < p.SEAT_YC < b)
    row = voids(base, 0, p.SEAT_Z - 1)                                   # отверстия саморезов стоят по бокам проёма
    i = next(i for i, (a, b) in enumerate(row) if a < p.SEAT_YC < b)
    (a0, a1), (b0, b1) = row[i - 1], row[i + 1]
    pitch_min, pitch_max = b0 - a1 + p.M2_TAP, b1 - a0 - p.M2_TAP
    floor = seat_floor(platform)
    fixed, moving = m.static(srv, base), m.turntable(horn, srv.spline_d, platform, floor)

    print(f"\n{srv.title}, качалка {name}: {case}")
    ok = True
    gap = hole - srv.body_l
    ok &= verdict("длина корпуса", gap > 0.19, f"проём {hole:.1f}, корпус {srv.body_l:.1f}, запас {gap:.1f} мм")
    value, low, high = sizes(key)["hole_pitch"][:3]
    span = (value,) if case == "обычные размеры" else (low, high)
    ok &= verdict("отверстия ушей", all(pitch_min - 0.11 < x < pitch_max + 0.11 for x in span),
                  f"между ними {' или '.join(f'{x:.1f}' for x in span)}, "
                  f"основание принимает от {pitch_min:.1f} до {pitch_max:.1f} мм")
    rest = (srv.tab_l - hole) / 2
    ok &= verdict("опора под ушами", rest >= 2.5, f"{rest:.1f} мм с каждой стороны")
    low = p.SEAT_Z - srv.tab_bottom
    ok &= verdict("дно над шасси", low >= 0.5, f"{low:.1f} мм")

    lift = max(0.0, p.BASE_T + 0.3 - (p.SEAT_Z - srv.tab_bottom))       # пока дно ниже плиты, серву ведут чуть выше
    hits = {dx: v for dx in range(20, 0, -4)
            if (v := m.volume(Pos(dx, 0, lift) * fixed["servo"], fixed["base"])) > FIT}
    ok &= verdict("вдвигается сбоку", not hits, "без помех" if not hits else f"задевает основание, мм3: {hits}")
    for part, name in (("servo", "на месте"), ("cable", "выход провода")):
        v = m.volume(fixed[part], fixed["base"])
        ok &= verdict(name, v <= FIT, "без помех" if v <= FIT else f"пересечение {v:.2f} мм3")
    edge = next(a for a, b in voids(base, 0, p.BASE_T / 2) if a < p.SEAT_YC < b)
    down = p.SEAT_YC - srv.body_l / 2 - edge
    ok &= verdict("провод вниз", down >= PLUG_T, f"между сервой и краем прорези {down:.1f} мм")
    v = m.horn_clash(moving["horn"], moving["platform"], slot)
    ok &= verdict("качалка в пазу платформы", v <= FIT, "без помех" if v <= FIT else
                  f"не входит, пересечение {v:.2f} мм3; поворот ниже проверен с платформой под эту качалку")
    if v > FIT:
        moving, floor = m.turntable(horn, srv.spline_d), p.FLOOR

    up = Pos(0, m.shaft_y(srv), m.platform_z(srv, horn, floor))
    still = {k: fixed[k] for k in ("base", "servo", "s_tab0", "s_tab1")}
    boxes = {k: v.bounding_box(optimal=False) for k, v in still.items()}
    pairs = []
    for angle in range(-90, 91, 15):
        for a, part in moving.items():
            placed = up * (Rot(0, 0, angle) * part)
            around = placed.bounding_box(optimal=False)
            pairs += [(apart(around, boxes[b]), a, b, angle, placed) for b in still
                      if (a, b) != ("horn", "servo")]                   # втулка и так стоит вплотную к башенке
    d, a, b, angle = 99.0, "", "", 0
    for least, a1, b1, angle1, placed in sorted(pairs, key=lambda i: i[0]):
        if least >= d:                                                  # дальше только пары, стоящие ещё дальше
            break
        if (gap := placed.distance_to(still[b1])) < d:
            d, a, b, angle = gap, a1, b1, angle1
    ok &= verdict("поворот -90..+90", d >= MIN_PAN_GAP,
                  f"наименьший зазор {d:.1f} мм ({NAMES[a]} и {NAMES[b]} на {angle} градусах)")
    print(f"  низ платформы на высоте {m.platform_z(srv, horn, floor):.1f} мм, "
          f"вал сдвинут на {round(m.shaft_y(srv), 1) + 0.0:.1f} мм")
    return ok


def main(args):
    step = STEP
    if "--step" in args:
        i = args.index("--step")
        step = Path(args[i + 1])
        args = args[:i] + args[i + 2:]
    if len(args) == 4 and args[1] in CASES:                             # запуск из строк ниже: серва, размеры, качалка, порт
        return check(step, *args[:3])

    servos = args or keys("servo")
    if unknown := [key for key in servos if key not in keys("servo")]:
        sys.exit(f"нет {', '.join(unknown)}, есть: {', '.join(keys('servo'))}")
    runs = [(key, case, horn, port_of(key)[0] or next(iter(PORTS)))
            for key in servos for horn in port_of(key)[1] for case in CASES]
    one = lambda run: subprocess.run([sys.executable, __file__, "--step", str(step), *run], stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        done = list(zip(runs, pool.map(one, runs)))
    for _, run in done:
        print(run.stdout.rstrip())

    print("\nИтог:")
    good = True
    for key in servos:
        fits, port = all(run.returncode == 0 for (k, *_), run in done if k == key), port_of(key)[0]
        good &= fits or not port
        print(f"  {record(key)['title']}:", ("подходит" if fits else "НЕ ПОДХОДИТ, см. строки НЕТ") if port else
              "порта нет, что ему менять, отмечено словом НЕТ")
    return good


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(not main(sys.argv[1:]))
