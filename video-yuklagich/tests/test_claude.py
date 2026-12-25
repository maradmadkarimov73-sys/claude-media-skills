"""Claude'ga joylanadigan sahifa: haqiqiy brauzer + o'rnatuvchi + ko'prik + mini Telegram. Claude'ning o'zi o'rnida claude_sinovi.js."""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

from dastur import ornat

from . import namoyish
from . import soxta_telegram as st

ILDIZ = Path(__file__).parents[1]
sys.path.insert(0, str(ILDIZ / "claude"))


def _kutubxona(papka):
    """PyPI'dagi ikki xil arxivning kichik namunalari."""
    whl, sdist = papka / "telethon-9-py3-none-any.whl", papka / "pyaes-9.tar.gz"
    with zipfile.ZipFile(whl, "w") as z:
        z.writestr("telethon/__init__.py", "a = 1")
    with tarfile.open(sdist, "w:gz") as t:
        for nom in ("pyaes-9/setup.py", "pyaes-9/pyaes/__init__.py"):
            a = tarfile.TarInfo(nom)
            a.size = 1
            t.addfile(a, io.BytesIO(b"#"))
    return [dict(paket=f.name.split("-")[0], fayl=f.name, hajm=f.stat().st_size, manzil=f.as_uri(),
                 sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in (whl, sdist)]


def test_kutubxonalar_joylanadi_va_eskisi_almashadi(tmp_path):
    royxat, joy = _kutubxona(tmp_path), tmp_path / "kutubxona"
    joy.mkdir()
    (joy / "eski.py").write_text("")
    ornat.kutubxonalar(tmp_path, joy, royxat)
    assert sorted(f.relative_to(joy).as_posix() for f in joy.rglob("*.py")) == ["pyaes/__init__.py", "telethon/__init__.py"]


def test_boshqa_fayl_kelsa_kutubxona_joylanmaydi(tmp_path):
    royxat, joy = _kutubxona(tmp_path), tmp_path / "kutubxona"
    (tmp_path / royxat[1]["fayl"]).write_bytes(b"boshqa narsa")
    with pytest.raises(SystemExit, match="kutilgan fayl emas"):
        ornat.kutubxonalar(tmp_path, joy, royxat)
    assert not joy.exists()


def test_sahifa_fayllari(tmp_path):
    import yig
    p = yig.yig(tmp_path / "s")
    html = (p / "index.html").read_text("utf-8")
    assert html.startswith("<!DOCTYPE html>") and len(yig.IZOH) < 600
    programma = json.loads((p / "programma.json").read_text("utf-8"))
    assert {"dastur/kopruk.py", "dastur/ornat.py", "dastur/schema.sql", "dastur/oyna/pleyer.css"} <= set(programma["fayllar"])
    kerak = {q.split("==")[0].lower() for q in (ILDIZ / "requirements.txt").read_text().split() if "==" in q}
    assert kerak == {k["paket"] for k in programma["kutubxonalar"]}
    assert all(k["fayl"].split("-")[1].removesuffix(".tar.gz") in (ILDIZ / "requirements.txt").read_text() for k in programma["kutubxonalar"])


@pytest.mark.skipif(not shutil.which("node") or not shutil.which("ffmpeg"), reason="node va ffmpeg kerak")
@pytest.mark.timeout(150)
@pytest.mark.parametrize("nom", ["taklif", "toliq", "xatolar"])
def test_claude_oynasi(tg, tmp_path, nom):
    import yig
    kurs = namoyish.toldir(tg)[0]
    sahifa, uy, yozuv = yig.yig(tmp_path / "s"), tmp_path / "uy", tmp_path / "ochilgan.txt"
    uy.mkdir()
    nupkg, kalit = tmp_path / "python.nupkg", tmp_path / "kalit.pem"
    with zipfile.ZipFile(nupkg, "w") as z:
        z.writestr("tools/pythonw.exe", "namuna")
        z.writestr("python.nuspec", "x")
    kalit.write_text(st.ochiq_kalit() if hasattr(st, "ochiq_kalit") else tg.ochiq_kalit())
    p = json.loads((sahifa / "programma.json").read_text("utf-8"))
    p["python"] = dict(manzil=nupkg.as_uri(), hajm=nupkg.stat().st_size, sha512=hashlib.sha512(nupkg.read_bytes()).hexdigest())
    p["kutubxonalar"] = _kutubxona(tmp_path)
    (sahifa / "programma.json").write_text(json.dumps(p), "utf-8")
    joy, butun = uy / "AppData/Local/VideoYuklagichClaude", nupkg.read_bytes()
    videolar = uy / "Videos/VideoYuklagich"

    muhit = dict(st=st, tg=tg, kurs=kurs, yozuv=yozuv, videolar=videolar,
                 buz=lambda ha: nupkg.write_bytes(b"boshqa" if ha else butun) and None,
                 ornatilgan=lambda q: (joy / q).exists(),
                 izlar=lambda b: sum(b in f.read_bytes() for f in joy.rglob("malumot/*") if f.is_file()))
    sozlama = dict(sahifa=str(sahifa), uy=str(uy), python=sys.executable, rasmlar=os.environ.get("OYNA_RASMLARI", ""), kopruk=dict(
        ornat=[sys.executable],
        ish=[sys.executable, str(ILDIZ / "tests/kopruk_ishga.py"), str(ILDIZ), str(tg.portlar[tg.kirish_dc]), str(kalit), str(yozuv)],
        muhit=dict(HOME=str(uy), XDG_DATA_HOME=str(uy / "AppData/Local"), PYTHONPATH=str(joy), PYTHONDONTWRITEBYTECODE="1")))
    js = subprocess.Popen(["node", str(ILDIZ / "tests/claude_sinovi.js"), nom, json.dumps(sozlama)],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    chiqdi = []
    try:
        for qator in js.stdout:
            if qator.startswith("> "):
                js.stdin.write(json.dumps(eval(qator[2:], muhit), default=str) + "\n")
                js.stdin.flush()
            else:
                chiqdi.append(qator)
        assert js.wait(10) == 0, "".join(chiqdi)
    finally:
        js.kill()
