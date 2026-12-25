"""Claude'ga joylanadigan sahifani yig'adi: dastur oynasi, Claude bilan bog'lovchi qism va Python kodi.

    python claude/yig.py chiqish/claude
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

SHU = Path(__file__).parent
ILDIZ = SHU.parent
sys.path.insert(0, str(ILDIZ))
from paket.yig import NUPKG_SHA512  # noqa: E402

PYPI = "https://files.pythonhosted.org/packages/"
PYTHON = dict(manzil="https://api.nuget.org/v3-flatcontainer/python/3.13.17/python.3.13.17.nupkg",
              sha512=NUPKG_SHA512, hajm=14826465)
KUTUBXONALAR = [dict(zip(("paket", "hajm", "sha256", "manzil"), k), fayl=k[3].rsplit("/", 1)[1], manzil=PYPI + k[3]) for k in [
    ("telethon", 836173, "c56e55e4a1f95fde556fe13459a542fc758e8ba501c0bf76f2fc5d8409fa81cb",
     "82/33/30d84b58c52231ae6b3e6b918cee4a8a040338eef814e4e57217e849f18a/telethon-1.46.0-py3-none-any.whl"),
    ("pyaes", 28536, "02c1b1405c38d3c370b085fb952dd8bea3fadcee6411ad99f312cc129c536d8f",
     "44/66/2c17bae31c906613795711fc78045c285048168919ace2220daa372c7d72/pyaes-1.6.1.tar.gz"),
    ("rsa", 34696, "68635866661c6836b8d39430f97a996acbd61bfa49406748ea243539fe239762",
     "64/8d/0133e4eb4beed9e425d9a98ed6e081a55d195481b7632472be1af08d2f6b/rsa-4.9.1-py3-none-any.whl"),
    ("pyasn1", 84807, "4017b0fce125096b8573b39c989fdb1a4b19cf761e683398184550fea0e66587",
     "19/1f/3eefd5c84c35cae44549ce1c7f7e58f7945b34f5a6bce07a135438522073/pyasn1-0.6.5-py3-none-any.whl"),
    ("segno", 76503, "28c7d081ed0cf935e0411293a465efd4d500704072cdb039778a2ab8736190c7",
     "d6/02/12c73fd423eb9577b97fc1924966b929eff7074ae6b2e15dd3d30cb9e4ae/segno-1.6.6-py3-none-any.whl"),
]]
IZOH = ("Telegram a'zosi bo'lgan yopiq kanallardagi videolarni topadigan, ko'rsatadigan va saqlaydigan Windows dasturi. "
        "Claude ilovasidan o'rnatiladi, kanallar ro'yxati va videolar Claude xotirasida turadi. Chapda kanallar, o'rtada "
        "videolar, o'ngda yuklashlar. Telegram video downloader, desktop app.")


def programma() -> dict:
    fayllar = {f.relative_to(ILDIZ).as_posix(): f.read_text("utf-8") for f in sorted((ILDIZ / "dastur").rglob("*"))
               if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".ico"}
    belgi = hashlib.sha256(json.dumps(fayllar, sort_keys=True).encode()).hexdigest()[:16]
    return dict(belgi=belgi, python=PYTHON, kutubxonalar=KUTUBXONALAR, fayllar=fayllar)


def sahifa() -> str:
    s = (ILDIZ / "dastur/oyna/index.html").read_text("utf-8")

    def almashtir(eski, yangi):
        nonlocal s
        assert s.count(eski) == 1, eski
        s = s.replace(eski, yangi)
    almashtir("<!doctype html>", "<!DOCTYPE html>")
    almashtir("<title>Video yuklagich</title>\n", f"""<title>Video yuklagich</title>
<meta name="claude:search" content="{IZOH}">
<script type="application/json" id="claude-artifacts-manifest">{{"permissions": ["full-access"]}}</script>
""")
    almashtir('<link rel="stylesheet" href="app.css">', '<link rel="stylesheet" href="app.css">\n<link rel="stylesheet" href="claude.css">')
    almashtir('<script src="app.js" defer></script>', "\n".join(f'<script src="{f}" defer></script>' for f in ("ornatish.js", "muhit.js", "app.js")))
    almashtir("<!-- Kirish -->\n", (SHU / "tayyorlash.html").read_text("utf-8") + "<!-- Kirish -->\n")
    assert not re.search(r'(?:src|href)="/', s), "sahifada mutlaq yo'l qolgan"
    return s


def yig(chiqish) -> Path:
    chiqish = Path(chiqish)
    chiqish.mkdir(parents=True, exist_ok=True)
    for nom in ("app.css", "app.js", "belgi.svg"):
        shutil.copy(ILDIZ / "dastur/oyna" / nom, chiqish / nom)
    for nom in ("claude.css", "muhit.js", "ornatish.js", "namuna.jpg"):
        shutil.copy(SHU / nom, chiqish / nom)
    (chiqish / "index.html").write_text(sahifa(), "utf-8")
    (chiqish / "programma.json").write_text(json.dumps(programma(), ensure_ascii=False, indent=1), "utf-8")
    return chiqish


if __name__ == "__main__":
    p = yig(sys.argv[1])
    print(*(f"{f.name} {f.stat().st_size}" for f in sorted(p.iterdir())), sep="\n")
