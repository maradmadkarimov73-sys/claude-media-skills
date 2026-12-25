"""Butun dastur: haqiqiy brauzer oynasi + dastur + mini Telegram. OYNA_RASMLARI=papka berilsa, rasmga oladi."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from dastur.server import Dastur

from . import namoyish
from . import soxta_telegram as st
from .test_ishga_tushirish import Tizim, kut

pytestmark = pytest.mark.skipif(not shutil.which("node") or not shutil.which("ffmpeg"), reason="node va ffmpeg kerak")


@pytest.mark.timeout(100)
@pytest.mark.parametrize("nom", ["kirish", "royxat", "korish", "yuklash", "qorongi"])
def test_oyna(tg, tmp_path, nom):
    namoyish.toldir(tg)
    tizim, papka = Tizim(), tmp_path / "Videolar"
    d = Dastur(tmp_path / "m", papka, tizim)
    m = d.ilova
    if nom != "kirish":
        m.baza.sozla(api_id=st.API_ID, api_hash=st.API_HASH)
    d.boshla()

    def kir():
        kut(lambda: m.aloqa.bosqich == "qr")
        tg.skanerla(tg.oxirgi_token)
        kut(lambda: m.aloqa.bosqich == "tayyor")
    muhit = dict(st=st, tg=tg, d=d, m=m, tizim=tizim, papka=papka, kir=kir)
    js = subprocess.Popen(["node", str(Path(__file__).with_name("oyna_sinovi.js")), d.manzil, nom,
                           os.environ.get("OYNA_RASMLARI", "")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    yozuv = []
    try:
        for qator in js.stdout:
            if qator.startswith("> "):
                js.stdin.write(json.dumps(eval(qator[2:], muhit), default=str) + "\n")
                js.stdin.flush()
            else:
                yozuv.append(qator)
        assert js.wait(10) == 0, "".join(yozuv)
    finally:
        js.kill()
        if not d._yopilmoqda.is_set():
            d.yop()
