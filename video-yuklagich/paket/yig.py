"""Windows uchun tayyor papka va ZIP yasaydi: ichida rasmiy Python, kutubxonalar va dastur.

    python paket/yig.py --python python.3.13.17.nupkg --chiqish chiqish/

nupkg: https://www.nuget.org/packages/python/3.13.17 (Python Software Foundation imzolagan)
"""
import argparse
import compileall
import hashlib
import py_compile
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ILDIZ = Path(__file__).parents[1]
NUPKG_SHA512 = ("0e667928bb4f19573c6cd88f65133b2e07b243a5c716f335b56aa66bb9ec6f82"
                "328256d22c3a29e23a0276ac5c6a6d786211feab524890ad1e56629196c6b29c")
KERAKSIZ_LIB = ["site-packages", "ensurepip", "venv", "pydoc_data", "unittest", "_pyrepl", "curses", "__pycache__"]
KERAKSIZ_DLL = ["winsound.pyd", "_elementtree.pyd"]


def yig(nupkg: Path, chiqish: Path) -> Path:
    if sys.version_info[:2] != (3, 13):
        raise SystemExit("Oldindan tayyorlangan .pyc mos kelishi uchun Python 3.13 kerak")
    if hashlib.sha512(nupkg.read_bytes()).hexdigest() != NUPKG_SHA512:
        raise SystemExit("Python paketi kutilgan fayl emas")
    papka = chiqish / "VideoYuklagich"
    if papka.exists():
        shutil.rmtree(papka)
    papka.mkdir(parents=True)

    py = papka / "python"
    with tempfile.TemporaryDirectory() as t:
        with zipfile.ZipFile(nupkg) as z:
            z.extractall(t, [n for n in z.namelist() if n.startswith("tools/")])
        shutil.copytree(Path(t) / "tools", py, ignore=shutil.ignore_patterns("include", "libs"))
    for nom in KERAKSIZ_LIB:
        shutil.rmtree(py / "Lib" / nom, ignore_errors=True)
    for nom in KERAKSIZ_DLL:
        (py / "DLLs" / nom).unlink(missing_ok=True)
    # Faqat shu papkadagi kutubxonalar: kompyuterdagi boshqa Python va sozlamalar aralashmaydi
    (py / "python313._pth").write_text("Lib\nDLLs\n..\\kutubxona\n..\n", newline="\r\n")

    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "--no-compile",
                    "--no-deps", "--target", papka / "kutubxona", "-r", ILDIZ / "requirements.txt"], check=True)
    shutil.rmtree(papka / "kutubxona" / "bin", ignore_errors=True)
    if ikkilik := [f for f in (papka / "kutubxona").rglob("*") if f.suffix in (".so", ".pyd", ".dll")]:
        raise SystemExit(f"Linux uchun yig'ilgan fayl aralashib qoldi: {ikkilik}")

    shutil.copytree(ILDIZ / "dastur", papka / "dastur", ignore=shutil.ignore_patterns("__pycache__"))
    bat = (ILDIZ / "paket" / "ishga_tushirish.bat").read_text("ascii")
    (papka / "Video yuklagich.bat").write_text(bat, "ascii", newline="\r\n")
    (papka / "YORIQNOMA.txt").write_text((ILDIZ / "paket" / "YORIQNOMA.txt").read_text("utf-8"), "utf-8-sig",
                                         newline="\r\n")
    # Papka faqat o'qish uchun bo'lsa ham birinchi ochilish tez bo'lsin
    if not compileall.compile_dir(papka, quiet=1, workers=0, stripdir=str(papka),
                                  invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH):
        raise SystemExit("Ba'zi fayllar kompilyatsiya bo'lmadi")

    zip_yoli = chiqish / "VideoYuklagich.zip"
    with zipfile.ZipFile(zip_yoli, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(papka.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(chiqish))
    return zip_yoli


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--python", type=Path, required=True)
    a.add_argument("--chiqish", type=Path, default=ILDIZ / "chiqish")
    natija = yig(a.parse_args().python, a.parse_args().chiqish)
    print(natija, f"{natija.stat().st_size / 2**20:.1f} MB")
