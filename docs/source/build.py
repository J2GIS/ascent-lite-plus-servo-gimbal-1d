"""Собирает инструкцию целиком: детали из модели, картинки, PDF на двух языках.

Запуск: python build.py - около минуты. Результат на папку выше: assembly_en.pdf, assembly_ru.pdf и картинки для README.
"""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from figures import FIGURES, OUT

HERE = OUT.parent
README = {"pan": "fpv-camera-pan-mount", "s2": "servo-horn-pocket", "center": "antenna-in-the-centre", "fan": "vtx-cooling-fan"}


def run(*args):
    subprocess.run([sys.executable, *args], cwd=HERE, check=True)


if __name__ == "__main__":
    run("parts.py")
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda name: run("figures.py", name), FIGURES))
        list(pool.map(lambda lang: run("pages.py", lang), ("ru", "en")))
    for name, file in README.items():
        shutil.copy(OUT / f"{name}.png", HERE.parent / f"{file}.png")
