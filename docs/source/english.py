"""Перевод инструкции на английский: строка из pages.py, за ней перевод.

Русская строка служит ключом, переносы и пробелы в ней значения не имеют. Если строки здесь нет или она больше не нужна,
pages.py остановится и назовёт её.
"""
PAIRS = [
    ("Поворотник камеры Walksnail Ascent Lite+ на серве MG90D. Инструкция по сборке",
     "Pan mount for the Walksnail Ascent Lite+ camera on an MG90D servo. Assembly guide"),
    ("Антенна", "Antenna"),
    ("Пруток 1,75 мм", "1.75 mm rod"),
    ("Платформа", "Platform"),
    ("Провода питания", "Power wires"),
    ("Основание", "Base"),
    ("Передатчик", "VTX"),
    ("Коаксиал", "Coax"),
    ("Камера", "Camera"),
    ("Вилка камеры", "Camera yoke"),
    ("Серва", "Servo"),
    ("""Верхнюю часть собираем на столе целиком: качалка, вилка, передатчик, камера и антенна. Потом надеваем её на
        серву и держим одним винтом вала. Крутится всё, кроме сервы и основания.""",
     """The whole top is put together on the desk: horn, yoke, VTX, camera and antenna. Then it goes onto the servo
        and is held by the single shaft screw. Everything turns except the servo and the base."""),
    ("""На картинках шагов цветным показано то, что ставится сейчас, бледным то, что уже стоит. Пунктир со стрелкой
        показывает, куда идёт деталь. Стяжки красные. Цвета условные.""",
     """In the step pictures the parts being fitted are in full colour, the ones already in place are pale. A dashed
        arrow shows where a part goes. Zip ties are red. The colours are only for clarity."""),
    ("""<b>Стороны.</b> Перед там, куда смотрит камера. Лево и право в шагах названы так, как их видно <b>сзади</b>,
        со стороны спинки с отверстиями.""",
     """<b>Sides.</b> The front is where the camera looks. Left and right in the steps are as seen <b>from
        behind</b>, from the side of the back plate with the holes."""),
    ("Порядок", "Steps"),
    ("Рассверлить качалку", "Drill the horn"),
    ("стр.", "page"),
    ("Качалка в платформу", "Horn into the platform"),
    ("Камера и коаксиал", "Camera and coax"),
    ("Антенна на прутке", "Antenna on the rod"),
    ("Серва и основание", "Servo and base"),
    ("Верх на серву", "Top onto the servo"),
    ("Провода и проверка хода", "Wires and travel check"),
    ("Варианты: антенна по центру, вентилятор", "Options: antenna in the centre, fan"),
    ("Ascent Lite+ Servo Gimbal 1D, сборка", "Ascent Lite+ Servo Gimbal 1D, assembly"),
    ("Что понадобится", "What you need"),
    ("""<b>Печать:</b> три детали из папки <b>print</b>: pan_platform_mg90d_cross, camera_yoke и pan_base_rc_car.
        PETG, слой 0,2 мм, 3&nbsp;стенки, заполнение 15 %, <b class='r'>поддержки выключить</b>. Платформу печатайте
        отдельно от двух других деталей, иначе её тонкая спинка может выйти хрупкой. На Bambu Lab A1 платформа занимает
        50&nbsp;минут и 5&nbsp;г пластика, вилка с основанием 42&nbsp;минуты и 10&nbsp;г.""",
     """<b>Print:</b> three parts from the <b>print</b> folder: pan_platform_mg90d_cross, camera_yoke and
        pan_base_rc_car. PETG, 0.2 mm layers, 3&nbsp;walls, 15 % infill, <b class='r'>supports off</b>. Print the
        platform apart from the other two parts, or its thin back may come out brittle. On a Bambu Lab A1 the platform
        takes 50&nbsp;minutes and 5&nbsp;g of plastic, the yoke and the base 42&nbsp;minutes and 10&nbsp;g."""),
    ("""<b>Из комплектов:</b> камера, передатчик, коаксиал и антенна Ascent Lite+, серва MG90D с чёрной крестовой
        качалкой.""",
     "<b>From the kits:</b> the Ascent Lite+ camera, VTX, coax and antenna, an MG90D servo with the black cross horn."),
    ("""<b>Пруток под антенну:</b> кусок обычного филамента 1,75 мм. Возьмите PETG или ABS: пруток стоит рядом с
        горячим передатчиком, и PLA там размягчится.""",
     """<b>Antenna rod:</b> a piece of ordinary 1.75 mm filament. Use PETG or ABS: the rod stands next to the hot
        VTX, and PLA softens there."""),
    ("""<b>Инструмент:</b> сверло 2,1 или 2,2 мм, отвёртки под винты M2 и саморезы, кусачки, паяльник для проводов
        питания.""",
     """<b>Tools:</b> a 2.1 or 2.2 mm drill bit, screwdrivers for the M2 and self-tapping screws, side cutters, a
        soldering iron for the power wires."""),
    ("Крепёж", "Fastener"),
    ("Шт.", "Qty"),
    ("Куда", "Where"),
    ("Шаг", "Step"),
    ("Винт M2×6", "M2×6 screw"),
    ("длинный отрезок качалки, сверху", "long arms of the horn, from above"),
    ("Винт M2×4", "M2×4 screw"),
    ("переднее ушко качалки, сверху", "front short arm of the horn, from above"),
    ("Саморез 2×8", "2×8 self-tapper"),
    ("шипы вилки, снизу; для машинки можно без них", "yoke pegs, from below; a car can do without them"),
    ("передатчик, <b>сзади</b>", "VTX, <b>from behind</b>"),
    ("камера, с боков", "camera, from the sides"),
    ("антенна, кусок 63 мм", "antenna, a 63 mm piece"),
    ("Стяжка 2,5 мм", "2.5 mm zip tie"),
    ("антенна 2, провода питания 1", "2 on the antenna, 1 on the power wires"),
    ("уши сервы, сверху", "servo tabs, from above"),
    ("Винт M3", "M3 screw"),
    ("основание к шасси, длина по шасси", "base to the chassis, length to suit it"),
    ("Винт вала M2×4", "M2×4 shaft screw"),
    ("качалка к серве, сверху; лежит в комплекте сервы", "horn to the servo, from above; comes with the servo"),
    ("""<b>Винтов M2×4 нужно пять, а в комплекте передатчика их четыре.</b> Если запасного нет, оставьте без винта
        переднее ушко качалки: по расчёту платформу удержат и два M2×6 в длинном отрезке.""",
     """<b>You need five M2×4 screws, the VTX kit has four.</b> If there is no spare one, leave the front short arm
        of the horn without a screw: by calculation the two M2×6 in the long arms hold the platform on their own."""),
    ("""<b>Саморезов 2×8 в комплекте сервы два,</b> они нужны ушам. Вилка и без саморезов плотно сидит на шипах. Для
        дрона лучше найти ещё два: от вибрации и нагрева такая посадка со временем слабеет.""",
     """<b>The servo kit has two 2×8 self-tappers,</b> and the servo tabs need them. The yoke sits tight on its pegs
        even without screws. For a drone it is better to find two more: vibration and heat loosen such a fit over
        time."""),
    ("""<b>Про затяжку.</b> В отверстиях платформы и основания резьбы нет, винт нарезает её сам. Крутите до упора
        головки и чуть-чуть дальше: сорвать резьбу в пластике легко.""",
     """<b>Tightening.</b> The holes in the platform and the base have no thread, the screw cuts its own. Turn until
        the head touches and only a little further: a thread in plastic strips easily."""),
    ("""<b>Не держите передатчик включённым без обдува:</b> на столе он перегревается примерно за 5 минут. Если
        машинка подолгу стоит, на спинку можно поставить вентилятор, см. стр. 8.""",
     """<b>Do not leave the VTX powered without airflow:</b> on the bench it overheats in about 5 minutes. If the
        car stands still for long, a fan fits on the back, see page 8."""),
    ("Рассверлите качалку", "Drill the horn"),
    ("""Нужны три отверстия под винты M2, на картинке они обведены: <b>предпоследнее</b> на длинном плече,
        <b>последнее</b> на плече напротив и <b>второе от втулки</b> на одном из коротких ушек. Сверло 2,1 мм,
        подойдёт и 2,2. Крутите рукой, пластик мягкий.""",
     """Three holes are needed for M2 screws, they are circled in the picture: the <b>last but one</b> on the longer
        arm, the <b>last</b> on the opposite arm and the <b>second from the hub</b> on one of the short arms. Use a
        2.1 mm bit, 2.2 will also do. Turn it by hand, the plastic is soft."""),
    ("это плечо длиннее", "this arm is longer"),
    ("предпоследнее", "last but one"),
    ("последнее", "last"),
    ("второе от втулки", "second from the hub"),
    ("это ушко остаётся как есть", "leave this arm as it is"),
    ("Вставьте качалку в платформу", "Put the horn into the platform"),
    ("""Качалка входит <b>сверху, втулкой вниз</b>. Длинное плечо кладите туда, где паз выходит вбок насквозь:
        кончик встанет вровень с краем платформы. Рассверленное ушко смотрит вперёд, заднее висит в окне, так и
        задумано. Нажмите до щелчка: верх плеч окажется чуть ниже платформы.""",
     """The horn goes in <b>from above, hub down</b>. Lay the longer arm where the pocket runs out through the side:
        its tip ends flush with the edge of the platform. The drilled short arm points forward, the rear one hangs
        in the window, as intended. Press until it clicks: the arms end up just below the top of the platform."""),
    ("""Сверху закрутите M2×6 в длинный отрезок и M2×4 в переднее ушко. <b class='r'>Местами не меняйте:</b> M2×6
        ближе к втулке может задеть серву. Закрутите все винты сейчас, потом вилка и передатчик закроют доступ.""",
     """From above drive the M2×6 screws into the long arms and the M2×4 into the front short arm. <b class='r'>Do
        not swap them:</b> an M2×6 closer to the hub can touch the servo. Drive all the screws now, later the yoke
        and the VTX will be in the way."""),
    ("паз выходит вбок: сюда длинное плечо", "the pocket is open here:\nthe longer arm goes this way"),
    ("Поставьте вилку камеры", "Fit the camera yoke"),
    ("""Вставьте шипы вилки в прорези платформы, скошенными углами вперёд, и прижмите, пока вилка не ляжет на
        платформу. Шипы входят туго, и вилка держится даже без винтов. Для дрона всё же закрутите снизу два самореза
        2×8. Кончики должны выйти сверху на 0,8 мм.""",
     """Push the pegs of the yoke into the slots of the platform, bevelled corners forward, and press until the yoke
        lies flat on the platform. The pegs are a tight fit, and the yoke holds even without screws. For a drone
        still drive two 2×8 self-tappers from below. Their tips come out 0.8 mm at the top."""),
    ("саморез 2×8", "2×8 self-tapper"),
    ("вилка", "yoke"),
    ("Прикрутите передатчик", "Screw on the VTX"),
    ("""Кабель питания подключите заранее. Передатчик опускается между спинкой и вилкой и прижимается к ушкам спинки
        <b>дном</b>: рёбра охлаждения вперёд, надпись V&nbsp;G&nbsp;R&nbsp;T вниз. Штекер и провода проходят в окно
        под ним. Если понадобится USB, подключитесь к нему до установки: слева щека спинки доходит до края
        разъёма.""",
     """Connect the power cable first. The VTX goes down between the back and the yoke and rests on the lugs of the
        back with its <b>bottom</b>: cooling fins forward, V&nbsp;G&nbsp;R&nbsp;T marking down. The plug and the
        wires pass through the window below it. If you need the USB port, use it before fitting: on the left the
        side wall of the back ends at its edge."""),
    ("""Штатные винты M2×4 закручиваются <b class='r'>сзади</b>, головка ложится прямо на ушко. Нужны два: <b>левый
        верхний</b> и <b>правый нижний</b>. Не давите: винт входит в передатчик всего на 2 мм. Передатчик можно
        поставить и антенной вверх, это вариант на стр. 8. Выберите сейчас, винты у него в двух других отверстиях.""",
     """The stock M2×4 screws go in <b class='r'>from behind</b>, the head sits right on the lug. Two are needed:
        <b>top left</b> and <b>bottom right</b>. Do not force them: the screw goes only 2 mm into the VTX. The VTX
        can also stand antenna up, that option is on page 8. Decide now: its screws go into the other two holes."""),
    ("вид спереди", "front view"),
    ("рёбра вперёд", "fins\nforward"),
    ("V G R T вниз", "V G R T\ndown"),
    ("вид сзади", "rear view"),
    ("здесь винты корпуса, не трогаем", "case screws here,\nleave them alone"),
    ("Поставьте камеру", "Fit the camera"),
    ("""Камера входит между плечами вилки объективом вперёд, с каждого бока по винту M2×4. Они же держат наклон: по
        модели камера свободна от 30° вниз до 60° вверх.""",
     """The camera goes between the arms of the yoke, lens forward, with one M2×4 screw on each side. The same
        screws hold the tilt: in the model the camera is free from 30° down to 60° up."""),
    ("""Коаксиал идёт от камеры вбок, делает петлю и приходит в <b>левый</b> борт передатчика, если смотреть сзади.
        Наклоните камеру до нужного угла: кабель не должен натягиваться. Потом затяните винты.""",
     """The coax leaves the camera sideways, makes a loop and enters the <b>left</b> side of the VTX, as seen from
        behind. Tilt the camera to the angle you want: the cable must not be pulled tight. Then tighten the screws."""),
    ("коаксиал петлёй, без натяга", "coax in a loop,\nnot pulled"),
    ("Закрепите антенну на прутке", "Tie the antenna to the rod"),
    ("пруток", "rod"),
    ("две стяжки", "two zip ties"),
    ("кабель дугой, без петель", "cable\nin an arc, no loops"),
    ("""Отрежьте 63 мм прутка 1,75 мм и подровняйте конец, если кусачки его сплющили. Вставьте пруток сверху в
        отверстие <b>правой</b> щеки до упора: канал идёт почти до самого низа платформы. Если пруток ходит
        свободно, закрепите его каплей клея.""",
     """Cut 63 mm of 1.75 mm filament and trim the end if the cutters flattened it. Push the rod from above into the
        hole in the <b>right</b> side wall until it stops: the channel runs almost to the bottom of the platform. If
        the rod moves freely, fix it with a drop of glue."""),
    ("""Наденьте разъём кабеля антенны на гнездо в <b>правом</b> борту передатчика. Приложите трубку к прутку
        спереди, кабелем вниз: её нижний конец на 11 мм выше спинки. Затяните две стяжки и обрежьте хвосты. Вместо
        стяжек подойдёт термоусадка.""",
     """Press the antenna connector onto the socket on the <b>right</b> side of the VTX. Hold the tube against the
        front of the rod, cable down: its lower end is 11 mm above the back. Tighten two zip ties and cut off the
        tails. Heat-shrink works as well."""),
    ("Другую антенну ставьте так же, длину прутка подберите под её кабель.",
     "Another antenna goes on the same way, choose the rod length to suit its cable."),
    ("<b>Без антенны передатчик не включайте,</b> он может сгореть.",
     "<b>Do not power the VTX without an antenna,</b> it can burn out."),
    ("Соберите основание", "Assemble the base"),
    ("""Сначала проденьте стяжку в две прорези основания: потом снизу к ним не подобраться. Серву вдвиньте сбоку, с
        открытой стороны: вал и провод назад, к этим прорезям. Закрутите два самореза 2×8 через уши.""",
     """First thread a zip tie through the two slots in the base: later you cannot reach them from below. Slide the
        servo in sideways, from the open side: shaft and wire to the rear, towards those slots. Drive two 2×8
        self-tappers through the tabs."""),
    ("""<b>Провод сервы</b> выходит вбок или вниз. Если вниз, до установки сервы пропустите разъём через окно, а
        потом уложите провод в прорезь у её торца. В шасси под разъём нужно отверстие Ø9: посередине между задними
        винтами M3, на 8 мм ближе к центру основания.""",
     """<b>The servo wire</b> comes out sideways or downwards. For downwards, pass the plug through the window
        before the servo goes in, then lay the wire into the slot at its end. The chassis needs a Ø9 hole for the
        plug: midway between the rear M3 screws and 8 mm closer to the centre of the base."""),
    ("Прикрутите основание к шасси четырьмя M3, пока сверху ничего не мешает. Прорези под стяжку смотрят назад.",
     """Screw the base to the chassis with four M3 screws while nothing is in the way above. The zip tie slots point
        to the rear."""),
    ("2 × саморез 2×8", "2 × self-tapper 2×8"),
    ("4 × M3 к шасси", "4 × M3 to chassis"),
    ("вал и провод назад", "shaft and wire to the rear"),
    ("прорези под стяжку", "zip tie slots"),
    ("вид снизу", "bottom view"),
    ("провод сервы в прорези", "servo wire\nin the slot"),
    ("Наденьте верх на серву", "Put the top on the servo"),
    ("Включите серву и поставьте её в середину: 1500 мкс.",
     "Power the servo and set it to the middle: 1500 µs."),
    ("""Наденьте платформу втулкой качалки на вал, камерой вперёд. На валу 20 зубьев, соседние положения через 18°.
        Если ровно не встаёт, возьмите ближайшее, остаток уберите подстройкой в прошивке.""",
     """Put the platform on the shaft by the hub of the horn, camera forward. The shaft has 20 teeth, so the
        positions are 18° apart. If none is straight, take the nearest one and trim the rest in the firmware."""),
    ("Сверху, между передатчиком и камерой, закрутите винт вала M2×4 из комплекта сервы. Отвёртка до Ø6 проходит.",
     """From above, between the VTX and the camera, drive the M2×4 shaft screw from the servo kit. A screwdriver up
        to Ø6 fits."""),
    ("Между платформой и сервой должен остаться просвет, по расчёту 1,7 мм.",
     "There must be a gap between the platform and the servo, 1.7 mm by calculation."),
    ("винт вала", "shaft screw"),
    ("Закрепите провода и проверьте ход", "Tie the wires and check the travel"),
    ("петля около 5 см", "loop of\nabout 5 cm"),
    ("стяжка", "zip tie"),
    ("""Провода питания выходят вниз сквозь окно платформы. Оставьте им петлю около 5 см и притяните стяжкой к
        основанию: тогда при повороте они не натянутся. Красный 3–12,6 В, чёрный минус, белый RX, серый TX.""",
     """The power wires go down through the window of the platform. Leave them a loop of about 5 cm and tie them to
        the base: then they are not pulled when it turns. Red is 3–12.6 V, black is ground, white is RX, grey is TX."""),
    ("""Медленно прогоните поворот в обе стороны и посмотрите, что ничего не цепляет, а коаксиал и провода не
        натягиваются. На обычных 988–2012 мкс MG90D даёт примерно ±45°, а по модели свободны все ±90°.""",
     """Slowly run the pan both ways and check that nothing catches and that neither the coax nor the wires are
        pulled. On the usual 988–2012 µs the MG90D gives about ±45°, by the model the full ±90° is free."""),
    ("""<b>Привязка к очкам.</b> Кнопка передатчика смотрит вниз, в окно платформы, справа. До неё достаёт тонкая
        отвёртка, снизу и сзади, с наклоном около 30°.""",
     """<b>Binding to the goggles.</b> The button of the VTX points down into the window of the platform, on the
        right. A thin screwdriver reaches it from below and behind, tilted by about 30°."""),
    ("Что проверить руками", "What to check by hand"),
    ("""Посадка качалки, вилка на шипах, винты передатчика и пруток антенны проверены на напечатанных деталях.
        Остальное взято из расчёта, фото или инструкции Caddx, сверьте это по ходу сборки.""",
     """The fit of the horn, the yoke on its pegs, the VTX screws and the antenna rod were checked on printed parts.
        The rest comes from calculation, photos or the Caddx manual, check it as you go."""),
    ("""<b>Дно передатчика.</b> Лежит на всех ушках. В инструкции Caddx головки винтов корпуса заподлицо с дном.
        Если у вас они выступают, рассверлите под них два свободных отверстия в ушках.""",
     """<b>VTX bottom.</b> Rests on all the lugs. In the Caddx manual the heads of the case screws are flush with
        the bottom. If yours stick out, widen the two free holes in the lugs for them."""),
    ("""<b>Винты передатчика.</b> Прижали передатчик, а не упёрлись в дно резьбы. Если резьба у вас на другой
        диагонали, возьмите два других отверстия: все четыре одинаковые.""",
     """<b>VTX screws.</b> They clamp the VTX and do not bottom out in the thread. If your threads are on the other
        diagonal, use the other two holes: all four are the same."""),
    ("<b>Коаксиал.</b> Не натянут ни в одном положении наклона, которым вы пользуетесь.",
     "<b>Coax.</b> Not pulled tight at any tilt you use."),
    ("<b>Провод сервы.</b> Свободно лежит в прорези основания, и шасси его не пережимает.",
     "<b>Servo wire.</b> Lies loose in the slot of the base, and the chassis does not pinch it."),
    ("""<b>Просвет над сервой.</b> Виден при повороте в обе стороны. По расчёту 1,7 мм, при неудачных размерах сервы
        0,9.""",
     """<b>Gap above the servo.</b> Visible while turning both ways. By calculation 1.7 mm, or 0.9 if the servo
        comes out at the worst sizes."""),
    ("""<b>Если что-то не сходится,</b> запишите, что именно и примерно на сколько миллиметров: размеры в модели
        правятся по одному числу.""",
     """<b>If something does not fit,</b> write down what it is and by roughly how many millimetres: the model is
        corrected one number at a time."""),
    ("Варианты на той же платформе", "Options on the same platform"),
    ("Антенна по центру", "Antenna in the centre"),
    ("пруток 80 мм", "80 mm rod"),
    ("коаксиал", "coax"),
    ("гнездо", "socket"),
    ("кнопка привязки", "bind\nbutton"),
    ("провода питания", "power\nwires"),
    ("""Антенна стоит посередине и выше: верх на 86 мм над платформой вместо 69. Передатчик для этого повёрнут на
        четверть оборота.""",
     """The antenna stands in the middle and higher: its top is 86 mm above the platform instead of 69. For this the
        VTX is given a quarter turn."""),
    ("""<b>Шаг 4.</b> Гнездо антенны <b>вверх</b>, надпись V&nbsp;G&nbsp;R&nbsp;T вправо. Винты M2×4 идут в два
        других отверстия: <b>правое верхнее</b> и <b>левое нижнее</b>. Провода питания спускаются справа, между
        передатчиком и щекой, в то же окно.""",
     """<b>Step 4.</b> Antenna socket <b>up</b>, V&nbsp;G&nbsp;R&nbsp;T marking to the right. The M2×4 screws go
        into the other two holes: <b>top right</b> and <b>bottom left</b>. The power wires run down on the right,
        between the VTX and the side wall, into the same window."""),
    ("""<b>Шаг 5.</b> Коаксиал выходит из передатчика вниз и ложится петлёй под ним, для неё там 7 мм. Эта петля
        проверена только на модели.""",
     """<b>Step 5.</b> The coax leaves the VTX downwards and loops under it, there are 7 mm for that. This loop was
        checked only in the model."""),
    ("""<b>Шаг 6.</b> Отрежьте 80 мм прутка, проведите его сверху сквозь отверстие в перекладине и вставьте в гнездо
        за окном. Пруток слегка изогнётся, это нормально. Нижний конец трубки на 28 мм выше спинки.""",
     """<b>Step 6.</b> Cut 80 mm of filament, pass it from above through the hole in the crossbar and into the
        socket behind the window. The rod bends slightly, that is fine. The lower end of the tube is 28 mm above the
        back."""),
    ("<b>Шаг 9.</b> Кнопка привязки смотрит вправо, до неё достаёт отвёртка сбоку.",
     "<b>Step 9.</b> The bind button points to the right, a screwdriver reaches it from the side."),
    ("Вентилятор", "Fan"),
    ("25 × 25 мм", "25 × 25 mm"),
    ("""Нужен, если машинка подолгу стоит или едет медленно. На ходу передатчик охлаждает встречный воздух, щёки
        спинки направляют его за дно.""",
     """Needed if the car stands still for long or drives slowly. On the move the oncoming air cools the VTX, the
        side walls of the back lead it behind the bottom."""),
    ("""Подходит вентилятор 25 × 25 мм с шагом отверстий 20 мм. Он ложится на задние края щёк и прикручен вместе с
        передатчиком, теми же двумя винтами, только длиннее: <b>M2×12</b> для толщины 6&nbsp;мм, <b>M2×14</b> с
        шайбами для 7&nbsp;мм.""",
     """A 25 × 25 mm fan with 20 mm between the holes fits. It lies on the rear edges of the side walls and is held
        together with the VTX by the same two screws, only longer: <b>M2×12</b> for a 6&nbsp;mm fan, <b>M2×14</b>
        with washers for 7&nbsp;mm."""),
    ("Дуть он должен <b>вперёд</b>, на дно передатчика. Питание своё, обычно 5&nbsp;В.",
     "It must blow <b>forward</b>, onto the bottom of the VTX. It needs its own power, usually 5&nbsp;V."),
    ("Размеры взяты с чертежа, с живым вентилятором ещё не проверяли.",
     "The sizes come from a drawing, no real fan has been tried yet."),
    ("Картинки построены по модели", "Pictures made from the model,"),
    ("Ascent Lite+ Servo Gimbal 1D: инструкция по сборке", "Ascent Lite+ Servo Gimbal 1D: assembly guide"),
    ("Поворотник камеры Walksnail Ascent Lite+ на серве MG90D",
     "Pan mount for the Walksnail Ascent Lite+ camera on an MG90D servo"),
]
ENGLISH = {" ".join(ru.split()): en for ru, en in PAIRS}
