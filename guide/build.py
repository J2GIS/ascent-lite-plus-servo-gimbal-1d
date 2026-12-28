"""Собирает инструкцию целиком: детали из модели, картинки, PDF.

Запуск: python build.py - около минуты. Результат: ../docs/assembly.pdf и ../docs/cover.png для README.
"""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from figures import FIGURES, OUT

HERE = OUT.parent


def run(*args):
    subprocess.run([sys.executable, *args], cwd=HERE, check=True)


if __name__ == "__main__":
    run("parts.py")
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda name: run("figures.py", name), FIGURES))
    run("pages.py")
    shutil.copy(OUT / "cover.png", HERE.parent / "docs" / "cover.png")
