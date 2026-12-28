"""Чтение размеров покупных деталей из папки sizes.

Это копии файлов sizes.toml из базы github.com/J2GIS/3d-design-skills: сервы, качалки, винты, камера, передатчик, антенна.
Здесь их не правят: новые замеры вносят в базу, а сюда берут командой --update.

В коде:     srv = device("servo.sg90"); srv.body_l           -> 22.2
            device("servo.sg90", body_l="max").body_l        -> 23.1, край разброса вместо значения
В консоли:  python devices.py                - проверить файлы и показать список
            python devices.py servo.sg90     - одно устройство, самые ненадёжные размеры сверху
            python devices.py --update ПАПКА - взять свежие размеры из локальной копии 3d-design-skills
"""
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace

SIZES = Path(__file__).resolve().parent / "sizes"

KINDS = ("замер", "снимок", "паспорт", "чертёж", "масштаб", "фото", "аналог", "типовое")   # от надёжного к ненадёжному
NO_LINK = ("замер", "снимок", "аналог", "типовое")


def load():
    data = {}
    for path in sorted(SIZES.glob("*/*.toml")):
        for group, items in tomllib.loads(path.read_text(encoding="utf-8")).items():
            if twice := data.setdefault(group, {}).keys() & items.keys():
                sys.exit(f"{path.name}: {group}.{', '.join(sorted(twice))} уже есть в другом файле")
            data[group].update(items)
    return data


DATA = load()


def keys(group=None):
    return [f"{g}.{n}" for g in DATA for n in DATA[g] if group in (None, g)]


def record(key):
    group, name = key.split(".")
    if name not in DATA.get(group, {}):
        raise KeyError(f"нет устройства {key}, есть: {', '.join(keys())}")
    return DATA[group][name]


def sizes(key):
    """Только строки размеров: имя -> [значение, мин, макс, откуда, что это]."""
    return {k: v for k, v in record(key).items() if isinstance(v, list)}


def device(key, **edge):
    """Устройство как объект с полями в мм. edge: имя размера = "min" или "max"."""
    rec = {k: v for k, v in record(key).items() if not isinstance(v, list)}
    column = {"min": 1, "max": 2}
    dims = {k: v[column[edge[k]] if k in edge else 0] for k, v in sizes(key).items()}
    if unknown := edge.keys() - dims.keys():
        raise KeyError(f"{key}: нет размеров {sorted(unknown)}")
    return SimpleNamespace(key=key, **rec, **dims)


def problems():
    """Ошибки в файлах: границы, неизвестные метки, метки без ссылки, нет качалки или винта."""
    out = []
    for key in keys():
        links = record(key).get("links", {})
        for name, row in sizes(key).items():
            if len(row) != 5:
                out.append(f"{key}.{name}: нужно 5 полей, а их {len(row)}")
                continue
            value, low, high, kind, _ = row
            if not low <= value <= high:
                out.append(f"{key}.{name}: {value} вне границ {low}..{high}")
            if kind not in KINDS:
                out.append(f"{key}.{name}: неизвестная метка {kind!r}")
            elif kind not in NO_LINK and {"масштаб": "чертёж"}.get(kind, kind) not in links:
                out.append(f"{key}.{name}: метка {kind!r} без ссылки")
        for ref in ("horn", "tab_screw", "shaft_screw"):
            if ref in record(key) and record(key)[ref] not in keys():
                out.append(f"{key}: нет записи {record(key)[ref]}")
    return out


def update(repo):
    """Скопировать размеры из локальной копии 3d-design-skills: skills/<тип>/<модель>/sizes.toml -> sizes/<тип>/<модель>.toml."""
    found = sorted((Path(repo) / "skills").glob("*/*/sizes.toml"))
    if not found:
        sys.exit(f"в {repo} нет skills/*/*/sizes.toml")
    for source in found:
        copy = SIZES / source.parent.parent.name / f"{source.parent.name}.toml"
        copy.parent.mkdir(parents=True, exist_ok=True)
        text = source.read_text(encoding="utf-8")
        state = "новая" if not copy.exists() else "без изменений" if copy.read_text(encoding="utf-8") == text else "обновлена"
        copy.write_text(text, encoding="utf-8", newline="\n")
        print(f"{copy.parent.name}/{copy.name}: {state}")


def show(key):
    rec = record(key)
    print(f"{key}: {rec['title']}")
    for name, (value, low, high, kind, what) in sorted(sizes(key).items(), key=lambda i: -KINDS.index(i[1][3])):
        print(f"  {name:<15}{value:>6}  {low:>5} .. {high:<5}  {kind:<8} {what}")
    for table in ("spec", "links"):
        for name, value in rec.get(table, {}).items():
            print(f"  {table}.{name}: {value}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["--update"] and len(sys.argv) == 3:
        update(sys.argv[2])
    elif len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            show(arg)
    else:
        for item in keys():
            print(f"{item:<26}{record(item)['title']}, размеров: {len(sizes(item))}")
        bad = problems()
        print("\n".join(bad) if bad else "Ошибок нет")
        sys.exit(bool(bad))
