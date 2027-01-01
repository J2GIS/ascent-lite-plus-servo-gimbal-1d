"""Страницы инструкции: текст, картинки и подписи к ним.

Запуск: python pages.py en - собирает ../assembly_en.pdf из картинок в out, без en русскую ../assembly_ru.pdf. Всё целиком
пересобирает build.py. Текст написан под MG90D с крестовой качалкой, другие порты этими скриптами не описаны.
Перевод лежит в english.py. Русский текст там служит ключом: поправил его здесь - поправь и там, иначе сборка остановится.
"""
import json
import math
import os
import pickle
import re
import sys
from datetime import date
from pathlib import Path

import pymupdf as fz

from english import ENGLISH

HERE = Path(__file__).resolve().parent
LANG = "en" if "en" in sys.argv else "ru"
DATE = {"ru": "%d.%m.%Y", "en": "%Y-%m-%d"}[LANG]
OUT, PDF = HERE / "out", HERE.parent / f"assembly_{LANG}.pdf"
FONTS = Path(os.environ.get("GUIDE_FONTS", "C:/Windows/Fonts"))       # отсюда берутся segoeui.ttf и segoeuib.ttf

INK, GRAY, TEAL, RED = (.12, .16, .20), (.40, .45, .50), (.05, .47, .52), (.72, .13, .11)
SOFT, ROSE, WHITE = (.91, .965, .97), (.993, .93, .925), (1, 1, 1)
WIDTH, HEIGHT = 595.28, 841.89                                        # A4 в пунктах
L, R = 42, 553.28                                                     # поля
FILES = {"regular": FONTS / "segoeui.ttf", "bold": FONTS / "segoeuib.ttf"}
REGULAR, BOLD = (fz.Font(fontfile=str(f)) for f in FILES.values())
CSS = """
@font-face {font-family: s; src: url(segoeui.ttf);}
@font-face {font-family: s; font-weight: bold; src: url(segoeuib.ttf);}
* {font-family: s; font-size: 11.5px; line-height: 1.34; color: #1f2933;}
p {margin: 0 0 5px 0;}
b {font-weight: bold;}
.r {color: #b3211c;}
"""

with open(OUT / "parts.pkl", "rb") as _f:
    AT = pickle.load(_f)[1]
T, HP, VTX_Z, ROD_X, ANT_Y = AT["T"], AT["hp"], AT["vtx_z"], AT["rod_x"], AT["ant_y"]


USED = set()                                                          # какие строки перевода пригодились


def tr(s):
    """Строка на языке инструкции."""
    key = " ".join(s.split())
    if LANG == "ru" or not re.search("[а-яё]", key, re.I):
        return s
    if key not in ENGLISH:
        sys.exit(f"нет перевода в english.py: {key}")
    USED.add(key)
    return ENGLISH[key]


def U(x, y, z):
    """Точка платформы (низ плиты z = 0) в координатах сборки."""
    return x, y + AT["y0"], z + AT["z0"]


def middle(width):
    return L + (R - L - width) / 2


class Page:
    """Лист A4. Методы, которые пишут текст по ширине, возвращают его нижний край."""

    def __init__(self, doc):
        self.sheet = doc.new_page(width=WIDTH, height=HEIGHT)
        self.archive = fz.Archive(str(FONTS))
        if len(doc) > 1:
            number = str(len(doc))
            self.text(L, 30, "Ascent Lite+ Servo Gimbal 1D, сборка", 9, REGULAR, GRAY)
            self.text(R - REGULAR.text_length(number, 9), 30, number, 9, REGULAR, GRAY)
            self.sheet.draw_line((L, 37), (R, 37), color=(.85, .88, .90), width=.6)

    def text(self, x, y, s, size=9.5, font=BOLD, color=INK, center=False):
        s = tr(s)
        if center:
            x -= font.text_length(s, size) / 2
        name = "bold" if font is BOLD else "regular"
        self.sheet.insert_text((x, y), s, fontsize=size, fontname=name, fontfile=str(FILES[name]), color=color)

    def html(self, x0, y, x1, s, height=400):
        s = re.sub("<p>(.*?)</p>", lambda paragraph: f"<p>{tr(paragraph[1])}</p>", s, flags=re.S)
        spare, scale = self.sheet.insert_htmlbox(fz.Rect(x0, y, x1, y + height), s, css=CSS, archive=self.archive, scale_low=1)
        assert spare >= 0 and scale == 1, f"не поместилось: {s[:60]}"
        return y + height - spare

    def step(self, number, title, body, y):
        self.sheet.draw_circle((L + 13, y + 13), 13, color=None, fill=TEAL)
        self.text(L + 13, y + 18, str(number), 14, BOLD, WHITE, center=True)
        self.text(L + 35, y + 18.5, title, 15.5)
        return self.html(L, y + 33, R, body)

    def note(self, y, s, alarm=False, right=R):
        """Врезка с полосой слева: красная для важного, бирюзовая для полезного."""
        bottom = self.html(L + 12, y + 7, right - 10, s, 293) + 4
        self.sheet.draw_rect(fz.Rect(L, y, L + 3.2, bottom), color=None, fill=RED if alarm else TEAL, overlay=False)
        self.sheet.draw_rect(fz.Rect(L, y, right, bottom), color=None, fill=ROSE if alarm else SOFT, overlay=False)
        return bottom

    def figure(self, name, x, y, width):
        return Figure(self, name, x, y, width)


class Figure:
    """Картинка на листе. Точки задаются в мм в координатах сборки, подписи - долями картинки."""

    def __init__(self, page, name, x, y, width):
        self.page, self.view = page, json.loads((OUT / f"{name}.json").read_text(encoding="utf-8"))
        w, h = self.view["size"]
        self.rect = fz.Rect(x, y, x + width, y + width * h / w)
        self.scale = self.rect.height / 2 / self.view["half"]         # пунктов в миллиметре
        page.sheet.insert_image(self.rect, filename=str(OUT / f"{name}.png"))

    @property
    def bottom(self):
        return self.rect.y1

    def at(self, point):
        q = [a - b for a, b in zip(point, self.view["focus"])]
        right, up = (sum(a * b for a, b in zip(q, self.view[k])) * self.scale for k in "uv")
        return fz.Point(self.rect.x0 + self.rect.width / 2 + right, self.rect.y0 + self.rect.height / 2 - up)

    def move(self, start, end, color=TEAL):
        """Пунктир со стрелкой: откуда и куда идёт деталь."""
        a, b = self.at(start), self.at(end)
        n = math.hypot(b.x - a.x, b.y - a.y)
        ex, ey = (b.x - a.x) / n, (b.y - a.y) / n
        c = fz.Point(b.x - ex * 6, b.y - ey * 6)
        self.page.sheet.draw_line(a, c, color=WHITE, width=2.6)
        self.page.sheet.draw_line(a, c, color=color, width=1.2, dashes="[4 2.6] 0")
        head = [b, (c.x - ey * 2.9, c.y + ex * 2.9), (c.x + ey * 2.9, c.y - ex * 2.9), b]
        self.page.sheet.draw_polyline(head, color=color, fill=color, width=.4, closePath=True)

    def label(self, s, x, y, *targets, color=INK, size=9.5):
        """Подпись и линии от неё к местам на детали."""
        px, py = self.rect.x0 + x * self.rect.width, self.rect.y0 + y * self.rect.height
        rows = tr(s).split("\n")
        w = max(BOLD.text_length(row, size) for row in rows)
        box = fz.Rect(px - w / 2 - 4, py - size - 1, px + w / 2 + 4, py + (len(rows) - 1) * size * 1.25 + 4)
        for target in targets:
            q = self.at(target)
            a = fz.Point(min(max(q.x, box.x0 + 3), box.x1 - 3), min(max(q.y, box.y0), box.y1))
            self.page.sheet.draw_line(a, q, color=WHITE, width=2.4)
            self.page.sheet.draw_line(a, q, color=color, width=.8)
            self.page.sheet.draw_circle(q, 1.9, color=WHITE, fill=color, width=.6)
        self.page.sheet.draw_rect(box, color=None, fill=WHITE, fill_opacity=.86)
        for i, row in enumerate(rows):
            self.page.text(px, py + i * size * 1.25, row, size, BOLD, color, center=True)

    def ring(self, point, r, color=RED):
        self.page.sheet.draw_circle(self.at(point), r * self.scale, color=color, width=1.7)


def cover(doc):
    page = Page(doc)
    page.text(L, 72, "Ascent Lite+ Servo Gimbal 1D", 28)
    page.text(L, 95, "Поворотник камеры Walksnail Ascent Lite+ на серве MG90D. Инструкция по сборке", 11.5, REGULAR, GRAY)
    f = page.figure("cover", L, 108, R - L)
    f.label("Антенна", .18, .07, U(ROD_X, ANT_Y, T + 64))
    f.label("Пруток 1,75 мм", .16, .27, U(ROD_X, AT["seat"], T + 34))
    f.label("Платформа", .16, .50, U(18.2, 2, 2.0))
    f.label("Провода питания", .16, .66, AT["loop"])
    f.label("Основание", .16, .85, (18.2, -12, 1.5))
    f.label("Передатчик", .82, .22, U(-6, -3.4, T + 27))
    f.label("Коаксиал", .84, .36, AT["coax"])
    f.label("Камера", .84, .49, U(-3, 21.5, T + 10.5))
    f.label("Вилка камеры", .84, .59, U(-17, 16, T + 1.5))
    f.label("Серва", .84, .70, (0, 21, 24.5))
    y = page.html(L, f.bottom + 8, R, """
<p>Верхнюю часть собираем на столе целиком: качалка, вилка, передатчик, камера и антенна. Потом надеваем её на серву и
держим одним винтом вала. Крутится всё, кроме сервы и основания.</p>
<p>На картинках шагов цветным показано то, что ставится сейчас, бледным то, что уже стоит. Пунктир со стрелкой показывает,
куда идёт деталь. Стяжки красные. Цвета условные.</p>""")
    page.note(y + 5, """
<p><b>Стороны.</b> Перед там, куда смотрит камера. Лево и право в шагах названы так, как их видно <b>сзади</b>, со стороны
спинки с отверстиями.</p>""")
    y += 62
    page.text(L, y + 12, "Порядок", 13)
    steps = (("Рассверлить качалку", 3), ("Качалка в платформу", 3), ("Вилка камеры", 4), ("Передатчик", 4),
             ("Камера и коаксиал", 5), ("Антенна на прутке", 5), ("Серва и основание", 6), ("Верх на серву", 6),
             ("Провода и проверка хода", 7), ("Варианты: антенна по центру, вентилятор", 8))
    for i, (title, number) in enumerate(steps):
        cx, cy = L + (i // 5) * 240, y + 32 + (i % 5) * 18
        if i < 9:
            page.text(cx + 8, cy, str(i + 1), 11, BOLD, TEAL, center=True)
        page.text(cx + 22, cy, title, 11, REGULAR)
        page.text(cx + (190 if i < 5 else 245), cy, f"{tr('стр.')} {number}", 9.5, REGULAR, GRAY)


def fasteners(page, y):
    """Таблица крепежа. Жирное в тексте выделяется красным."""
    rows = [("Крепёж", "Шт.", "Куда", "Шаг"),
            ("Винт M2×6", "2", "длинный отрезок качалки, сверху", "2"),
            ("Винт M2×4", "1", "переднее ушко качалки, сверху", "2"),
            ("Саморез 2×8", "2", "шипы вилки, снизу; для машинки можно без них", "3"),
            ("Винт M2×4", "2", "передатчик, <b>сзади</b>", "4"),
            ("Винт M2×4", "2", "камера, с боков", "5"),
            ("Пруток 1,75 мм", "1", "антенна, кусок 63 мм", "6"),
            ("Стяжка 2,5 мм", "3", "антенна 2, провода питания 1", "6, 7"),
            ("Саморез 2×8", "2", "уши сервы, сверху", "7"),
            ("Винт M3", "4", "основание к шасси, длина по шасси", "7"),
            ("Винт вала M2×4", "1", "качалка к серве, сверху; лежит в комплекте сервы", "8")]
    columns, height = (L + 8, L + 126, L + 168, R - 44), 23
    for i, row in enumerate(rows):
        fill = TEAL if i == 0 else (.955, .97, .975) if i % 2 == 0 else None
        if fill:
            page.sheet.draw_rect(fz.Rect(L, y, R, y + height), color=None, fill=fill)
        for j, (x, cell) in enumerate(zip(columns, map(tr, row))):
            if i == 0:
                page.text(x, y + 15.5, cell, 10.5, BOLD, WHITE)
            elif "<b>" in cell:
                plain, strong = cell.replace("</b>", "").split("<b>")
                page.text(x, y + 15.5, plain, 11, REGULAR)
                page.text(x + REGULAR.text_length(plain, 11), y + 15.5, strong, 11, BOLD, RED)
            else:
                page.text(x, y + 15.5, cell, 11, BOLD if j == 0 else REGULAR)
        y += height
    return y


def supplies(doc):
    page = Page(doc)
    page.text(L, 66, "Что понадобится", 20)
    y = page.html(L, 80, R, """
<p><b>Печать:</b> три детали из папки <b>print</b>: pan_platform_mg90d_cross, camera_yoke и pan_base_rc_car. PETG, слой
0,2 мм, 3&nbsp;стенки, заполнение 15 %, <b class='r'>поддержки выключить</b>. Платформу печатайте отдельно от двух других
деталей, иначе её тонкая спинка может выйти хрупкой. На Bambu Lab A1 платформа занимает 50&nbsp;минут и 5&nbsp;г пластика, вилка с
основанием 42&nbsp;минуты и 10&nbsp;г.</p>
<p><b>Из комплектов:</b> камера, передатчик, коаксиал и антенна Ascent Lite+, серва MG90D с чёрной крестовой качалкой.</p>
<p><b>Пруток под антенну:</b> кусок обычного филамента 1,75 мм. Возьмите PETG или ABS: пруток стоит рядом с горячим
передатчиком, и PLA там размягчится.</p>
<p><b>Инструмент:</b> сверло 2,1 или 2,2 мм, отвёртки под винты M2 и саморезы, кусачки, паяльник для проводов питания.</p>""")
    y = fasteners(page, y + 8)
    y = page.note(y + 14, """
<p><b>Винтов M2×4 нужно пять, а в комплекте передатчика их четыре.</b> Если запасного нет, оставьте без винта переднее
ушко качалки: по расчёту платформу удержат и два M2×6 в длинном отрезке.</p>
<p><b>Саморезов 2×8 в комплекте сервы два,</b> они нужны ушам. Вилка и без саморезов плотно сидит на шипах. Для дрона
лучше найти ещё два: от вибрации и нагрева такая посадка со временем слабеет.</p>""", alarm=True)
    y = page.note(y + 12, """
<p><b>Про затяжку.</b> В отверстиях платформы и основания резьбы нет, винт нарезает её сам. Крутите до упора головки и
чуть-чуть дальше: сорвать резьбу в пластике легко.</p>""")
    page.note(y + 12, """
<p><b>Не держите передатчик включённым без обдува:</b> на столе он перегревается примерно за 5 минут. Если машинка подолгу
стоит, на спинку можно поставить вентилятор, см. стр. 8.</p>""")


def horn_steps(doc):
    page = Page(doc)
    y = page.step(1, "Рассверлите качалку", """
<p>Нужны три отверстия под винты M2, на картинке они обведены: <b>предпоследнее</b> на длинном плече, <b>последнее</b> на
плече напротив и <b>второе от втулки</b> на одном из коротких ушек. Сверло 2,1 мм, подойдёт и 2,2. Крутите рукой, пластик
мягкий.</p>""", 50)
    holes = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a, r in AT["holes"]]
    f = page.figure("s1", middle(420), y + 2, 420)
    for x, yy in holes:
        f.ring(U(x, yy, 4), 1.75)
    f.label("это плечо длиннее", .17, .90, U(-13, -1.6, 4), color=GRAY)
    f.label("предпоследнее", .10, .17, U(-14.65, 1.75, 4), color=RED)
    f.label("последнее", .93, .22, U(14.15, 1.75, 4), color=RED)
    f.label("второе от втулки", .70, .06, U(1.75, 6.35, 4), color=RED)
    f.label("это ушко остаётся как есть", .74, .97, U(1.5, -6.9, 4), color=GRAY)

    y = page.step(2, "Вставьте качалку в платформу", """
<p>Качалка входит <b>сверху, втулкой вниз</b>. Длинное плечо кладите туда, где паз выходит вбок насквозь: кончик встанет
вровень с краем платформы. Рассверленное ушко смотрит вперёд, заднее висит в окне, так и задумано. Нажмите до щелчка: верх
плеч окажется чуть ниже платформы.</p>
<p>Сверху закрутите M2×6 в длинный отрезок и M2×4 в переднее ушко. <b class='r'>Местами не меняйте:</b> M2×6 ближе к втулке
может задеть серву. Закрутите все винты сейчас, потом вилка и передатчик закроют доступ.</p>""", f.bottom + 12)
    f = page.figure("s2", middle(440), y + 2, 440)
    for i, (x, yy) in enumerate(holes):
        f.move(U(x, yy, 4 + 27 - (6 if i < 2 else 4)), U(x, yy, 4 + 14.2))
    f.move(U(0, 0, 14.4), U(0, 0, 3.0))
    f.label("M2×6", .92, .34, U(-14.65, 0, 32), color=RED)
    f.label("M2×6", .10, .20, U(14.15, 0, 32), color=RED)
    f.label("M2×4", .10, .38, U(1.6, 6.35, 31.8))
    f.label("паз выходит вбок:\nсюда длинное плечо", .88, .80, U(-17.6, .6, 3.4))


def yoke_and_vtx_steps(doc):
    page = Page(doc)
    y = page.step(3, "Поставьте вилку камеры", """
<p>Вставьте шипы вилки в прорези платформы, скошенными углами вперёд, и прижмите, пока вилка не ляжет на платформу. Шипы
входят туго, и вилка держится даже без винтов. Для дрона всё же закрутите снизу два самореза 2×8. Кончики должны выйти
сверху на 0,8 мм.</p>""", 50)
    f = page.figure("s3", middle(376), y + 1, 376)
    sx, sy = AT["slot_x"], AT["slot_y"]
    for s in (-1, 1):
        f.move(U(s * sx, sy, T + 15 - 3.2), U(s * sx, sy, T + .3))
        f.move(U(s * sx, sy, -7.2), U(s * sx, sy, -.2))
    f.label("саморез 2×8", .12, .88, U(sx, sy, -16))
    f.label("саморез 2×8", .93, .84, U(-sx, sy, -16))
    f.label("вилка", .93, .18, U(-9, 17, T + 17))

    y = page.step(4, "Прикрутите передатчик", """
<p>Кабель питания подключите заранее. Передатчик опускается между спинкой и вилкой и прижимается к ушкам спинки
<b>дном</b>: рёбра охлаждения вперёд, надпись V&nbsp;G&nbsp;R&nbsp;T вниз. Штекер и провода проходят в окно под ним. Если понадобится
USB, подключитесь к нему до установки: слева щека спинки доходит до края разъёма.</p>
<p>Штатные винты M2×4 закручиваются <b class='r'>сзади</b>, головка ложится прямо на ушко. Нужны два: <b>левый верхний</b> и
<b>правый нижний</b>. Не давите: винт входит в передатчик всего на 2 мм. Передатчик можно поставить и антенной вверх, это
вариант на стр. 8. Выберите сейчас, винты у него в двух других отверстиях.</p>""", f.bottom + 6)
    width = 238
    front, back = page.figure("s4a", L, y + 2, width), page.figure("s4b", R - width, y + 2, width)
    front.move(U(-11.6, -5, T + 34), U(-11.6, -5, T + 8.5))
    front.label("вид спереди", .80, .035, color=TEAL)
    front.label("рёбра\nвперёд", .88, .15, U(-7, -3.4, T + 50))
    front.label("V G R T\nвниз", .10, .47, U(1, -10.5, T + 34.2))
    seat = AT["seat"]
    for x, z in ((-HP, HP), (HP, -HP)):
        back.move(U(x, seat - 12.6, VTX_Z + z), U(x, seat - .2, VTX_Z + z), RED)
    back.label("вид сзади", .15, .035, color=TEAL)
    back.label("M2×4", .60, .53, U(-HP, seat - 17.4, VTX_Z + HP), color=RED)
    back.label("M2×4", .92, .80, U(HP, seat - 17.4, VTX_Z - HP), color=RED)
    back.label("здесь винты корпуса,\nне трогаем", .76, .05, U(HP, seat, VTX_Z + HP), color=GRAY)


def camera_and_antenna_steps(doc):
    page = Page(doc)
    y = page.step(5, "Поставьте камеру", """
<p>Камера входит между плечами вилки объективом вперёд, с каждого бока по винту M2×4. Они же держат наклон: по модели
камера свободна от 30° вниз до 60° вверх.</p>
<p>Коаксиал идёт от камеры вбок, делает петлю и приходит в <b>левый</b> борт передатчика, если смотреть сзади. Наклоните
камеру до нужного угла: кабель не должен натягиваться. Потом затяните винты.</p>""", 50)
    f = page.figure("s5", middle(400), y + 2, 400)
    cy, cz = AT["cam_y"], T + AT["tilt_z"]
    for s in (-1, 1):
        f.move(U(s * 18, cy, cz), U(s * 9.8, cy, cz))
    f.label("M2×4", .10, .44, U(22, cy, cz))
    f.label("M2×4", .86, .80, U(-22, cy, cz))
    f.label("коаксиал петлёй,\nбез натяга", .90, .33, AT["coax"])

    top = f.bottom + 46
    f = page.figure("s6", R - 296, top - 22, 296)
    page.step(6, "Закрепите антенну на прутке", "", top - 34)
    z = AT["ant_z"]["side"]
    f.label("пруток", .30, .26, U(ROD_X, AT["seat"] - .9, z - 5))
    f.label("две стяжки", .27, .12, *(U(ROD_X - 1.7, AT["seat"] - 5.8, z + h) for h in AT["ties"]), color=RED)
    f.label("кабель\nдугой, без петель", .86, .40, AT["cable"])
    y = page.html(L, top, R - 296 + 24, """
<p>Отрежьте 63 мм прутка 1,75 мм и подровняйте конец, если кусачки его сплющили. Вставьте пруток сверху в отверстие
<b>правой</b> щеки до упора: канал идёт почти до самого низа платформы. Если пруток ходит свободно, закрепите его каплей
клея.</p>
<p>Наденьте разъём кабеля антенны на гнездо в <b>правом</b> борту передатчика. Приложите трубку к прутку спереди, кабелем
вниз: её нижний конец на 11 мм выше спинки. Затяните две стяжки и обрежьте хвосты. Вместо стяжек подойдёт термоусадка.</p>
<p>Другую антенну ставьте так же, длину прутка подберите под её кабель.</p>""")
    page.note(y + 6, "<p><b>Без антенны передатчик не включайте,</b> он может сгореть.</p>", alarm=True, right=R - 296)


def base_and_top_steps(doc):
    page = Page(doc)
    y = page.step(7, "Соберите основание", """
<p>Сначала проденьте стяжку в две прорези основания: потом снизу к ним не подобраться. Серву вдвиньте сбоку, с открытой
стороны: вал и провод назад, к этим прорезям. Закрутите два самореза 2×8 через уши.</p>
<p><b>Провод сервы</b> выходит вбок или вниз. Если вниз, до установки сервы пропустите разъём через окно, а потом уложите
провод в прорезь у её торца. В шасси под разъём нужно отверстие Ø9: посередине между задними винтами M3, на 8 мм ближе к
центру основания.</p>
<p>Прикрутите основание к шасси четырьмя M3, пока сверху ничего не мешает. Прорези под стяжку смотрят назад.</p>""", 50)
    f, under = page.figure("s7", L - 4, y + 2, 316), page.figure("s7b", R - 178, y + 6, 178)
    f.move((21, 5.6, 13), (9.2, 5.6, 13))
    f.label("2 × саморез 2×8", .76, .08, (0, 19.3, 40), (0, -8.1, 40))
    f.label("4 × M3 к шасси", .145, .30, (-15, -16.5, 18), (15, -16.5, 18))
    f.label("вал и провод назад", .90, .92, (28.2, -7.4, 8.6))
    f.label("прорези под стяжку", .17, .95, (0, AT["tie_base"], 3))
    under.label("вид снизу", .16, .06, color=TEAL)
    under.label("провод сервы\nв прорези", .80, .985, (-1.27, AT["lead"], -9))

    top = under.bottom + 24
    page.step(8, "Наденьте верх на серву", "", top)
    f = page.figure("s8", L + 6, top + 30, 262)
    page.html(L + 286, top + 44, R, """
<p>Включите серву и поставьте её в середину: 1500 мкс.</p>
<p>Наденьте платформу втулкой качалки на вал, камерой вперёд. На валу 20 зубьев, соседние положения через 18°. Если ровно
не встаёт, возьмите ближайшее, остаток уберите подстройкой в прошивке.</p>
<p>Сверху, между передатчиком и камерой, закрутите винт вала M2×4 из комплекта сервы. Отвёртка до Ø6 проходит.</p>
<p>Между платформой и сервой должен остаться просвет, по расчёту 1,7 мм.</p>""")
    f.move(U(0, 0, 4 + 60), U(0, 0, 19 + T + 32.5), RED)
    f.move(U(0, 0, 19 - 2), U(0, 0, 1.4))
    f.label("винт вала", .82, .10, U(0, 0, 4 + 65), color=RED)


def final_step(doc):
    page = Page(doc)
    page.step(9, "Закрепите провода и проверьте ход", "", 50)
    f = page.figure("s9", L, 88, 286)
    page.sheet.draw_rect(f.rect, color=(.80, .84, .86), width=.7, radius=.02)
    f.label("петля\nоколо 5 см", .13, .60, AT["loop"])
    f.label("стяжка", .13, .93, (-2, AT["tie_base"] - 1.9, 6.6), color=RED)
    y = page.html(L + 302, 88, R, """
<p>Провода питания выходят вниз сквозь окно платформы. Оставьте им петлю около 5 см и притяните стяжкой к основанию: тогда
при повороте они не натянутся. Красный 3–12,6 В, чёрный минус, белый RX, серый TX.</p>
<p>Медленно прогоните поворот в обе стороны и посмотрите, что ничего не цепляет, а коаксиал и провода не натягиваются. На
обычных 988–2012 мкс MG90D даёт примерно ±45°, а по модели свободны все ±90°.</p>
<p><b>Привязка к очкам.</b> Кнопка передатчика смотрит вниз, в окно платформы, справа. До неё достаёт тонкая отвёртка,
снизу и сзади, с наклоном около 30°.</p>""")
    y = max(f.bottom, y) + 16
    page.text(L, y + 16, "Что проверить руками", 15.5)
    y = page.html(L, y + 28, R, """
<p>Посадка качалки, вилка на шипах, винты передатчика и пруток антенны проверены на напечатанных деталях. Остальное взято из
расчёта, фото или инструкции Caddx, сверьте это по ходу сборки.</p>""") + 4
    items = (
        ("Дно передатчика", "Лежит на всех ушках. В инструкции Caddx головки винтов корпуса заподлицо с дном. Если у вас они "
                            "выступают, рассверлите под них два свободных отверстия в ушках."),
        ("Винты передатчика", "Прижали передатчик, а не упёрлись в дно резьбы. Если резьба у вас на другой диагонали, возьмите "
                              "два других отверстия: все четыре одинаковые."),
        ("Коаксиал", "Не натянут ни в одном положении наклона, которым вы пользуетесь."),
        ("Провод сервы", "Свободно лежит в прорези основания, и шасси его не пережимает."),
        ("Просвет над сервой", "Виден при повороте в обе стороны. По расчёту 1,7 мм, при неудачных размерах сервы 0,9."),
    )
    for title, body in items:
        page.sheet.draw_rect(fz.Rect(L, y + 2.5, L + 11, y + 13.5), color=TEAL, width=1.1, radius=.15)
        y = page.html(L + 22, y, R, f"<p><b>{title}.</b> {body}</p>") + 3
    page.note(y + 6, """
<p><b>Если что-то не сходится,</b> запишите, что именно и примерно на сколько миллиметров: размеры в модели правятся по
одному числу.</p>""")


def variants(doc):
    page = Page(doc)
    page.text(L, 66, "Варианты на той же платформе", 20)
    f = page.figure("center", R - 262, 76, 262)
    page.text(L, 96, "Антенна по центру", 15.5)
    z = AT["ant_z"]["center"]
    f.label("пруток 80 мм", .16, .30, U(0, AT["seat"] - .9, z - 12))
    f.label("коаксиал", .10, .70, AT["center_coax"])
    f.label("гнездо", .10, .88, U(0, AT["back"] - 2, 4))
    f.label("кнопка\nпривязки", .84, .48, U(12.2, -5.8, VTX_Z + 5.8))
    f.label("провода\nпитания", .84, .93, AT["center_wire"])
    y = page.html(L, 106, R - 270, """
<p>Антенна стоит посередине и выше: верх на 86 мм над платформой вместо 69. Передатчик для этого повёрнут на четверть
оборота.</p>
<p><b>Шаг 4.</b> Гнездо антенны <b>вверх</b>, надпись V&nbsp;G&nbsp;R&nbsp;T вправо. Винты M2×4 идут в два других отверстия: <b>правое
верхнее</b> и <b>левое нижнее</b>. Провода питания спускаются справа, между передатчиком и щекой, в то же окно.</p>
<p><b>Шаг 5.</b> Коаксиал выходит из передатчика вниз и ложится петлёй под ним, для неё там 7 мм. Эта петля проверена
только на модели.</p>
<p><b>Шаг 6.</b> Отрежьте 80 мм прутка, проведите его сверху сквозь отверстие в перекладине и вставьте в гнездо за окном.
Пруток слегка изогнётся, это нормально. Нижний конец трубки на 28 мм выше спинки.</p>
<p><b>Шаг 9.</b> Кнопка привязки смотрит вправо, до неё достаёт отвёртка сбоку.</p>""")
    y = max(y, f.bottom) + 14
    page.sheet.draw_line((L, y), (R, y), color=(.85, .88, .90), width=.6)
    f = page.figure("fan", L, y + 30, 262)
    page.text(L, y + 26, "Вентилятор", 15.5)
    f.label("25 × 25 мм", .17, .40, U(-8, AT["back"] - 23, VTX_Z + 11))
    f.label("M2×14", .10, .74, U(-HP, AT["back"] - 38, VTX_Z + HP), color=RED)
    f.label("M2×14", .52, .97, U(HP, AT["back"] - 38, VTX_Z - HP), color=RED)
    page.html(L + 280, y + 38, R, """
<p>Нужен, если машинка подолгу стоит или едет медленно. На ходу передатчик охлаждает встречный воздух, щёки спинки
направляют его за дно.</p>
<p>Подходит вентилятор 25 × 25 мм с шагом отверстий 20 мм. Он ложится на задние края щёк и прикручен вместе с
передатчиком, теми же двумя винтами, только длиннее: <b>M2×12</b> для толщины 6&nbsp;мм, <b>M2×14</b> с шайбами для 7&nbsp;мм.</p>
<p>Дуть он должен <b>вперёд</b>, на дно передатчика. Питание своё, обычно 5&nbsp;В.</p>
<p>Размеры взяты с чертежа, с живым вентилятором ещё не проверяли.</p>""")
    page.text(L, HEIGHT - 40, f"{tr('Картинки построены по модели')} {date.today():{DATE}}", 8.5, REGULAR, GRAY)


def look(doc):
    """Как выглядят страницы, без нижней строки с датой."""
    return [page.get_pixmap(dpi=100, clip=(0, 0, WIDTH, HEIGHT - 52)).digest for page in doc]


def main():
    doc = fz.open()
    for draw in (cover, supplies, horn_steps, yoke_and_vtx_steps, camera_and_antenna_steps, base_and_top_steps, final_step,
                 variants):
        draw(doc)
    doc.set_metadata({"title": tr("Ascent Lite+ Servo Gimbal 1D: инструкция по сборке"), "author": "",
                      "subject": tr("Поворотник камеры Walksnail Ascent Lite+ на серве MG90D")})
    if LANG == "en" and (extra := set(ENGLISH) - USED):
        sys.exit("лишнее в english.py: " + " | ".join(sorted(extra)))
    doc.subset_fonts()
    data = doc.tobytes(garbage=4, deflate=True, deflate_images=True)
    if PDF.exists() and look(fz.open(PDF)) == look(fz.open(stream=data)):   # байты каждый раз другие, а страницы те же
        print(f"{PDF.name}: без изменений")
    else:
        PDF.write_bytes(data)
        print(f"{PDF.name}: записан, страниц {len(doc)}")


if __name__ == "__main__":
    main()
