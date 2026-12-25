"""Dasturni ishga tushirish: bitta nusxa, oynani qayta ochish, xato bo'lsa xabar, jurnal."""
import contextlib
import http.client
import json
import threading
import time

from dastur import __main__ as asosiy

from . import soxta_telegram as st
from .test_server import SoxtaTizim


class Tizim(SoxtaTizim):
    def __init__(self):
        super().__init__()
        self.oynalar, self.xatolar = [], []

    def oyna_och(self, manzil):
        self.oynalar.append(manzil)

    def xato_oynasi(self, matn):
        self.xatolar.append(matn)


def kut(shart, soniya=10):
    tugash = time.monotonic() + soniya
    while not shart():
        assert time.monotonic() < tugash
        time.sleep(0.02)


@contextlib.contextmanager
def ishlayotgan(tmp_path, tizim):
    ip = threading.Thread(target=asosiy.ishga_tushir, args=(tmp_path / "m", tmp_path / "v", tizim), daemon=True)
    ip.start()
    kut(lambda: tizim.oynalar or tizim.xatolar)
    try:
        yield ip
    finally:
        if ip.is_alive():
            yop(tizim.oynalar[0])
        ip.join(10)
        assert not ip.is_alive()


def sora(manzil, usul, yol, tana=None):
    host, _, kalit = manzil.removeprefix("http://").partition("/?k=")
    u = http.client.HTTPConnection(host, timeout=5)
    port = host.split(":")[1]
    u.request(usul, yol, tana, {"Cookie": f"kalit{port}={kalit}", "Content-Type": "application/json"})
    j = u.getresponse()
    return j.status, j.read()


def yop(manzil):
    assert sora(manzil, "POST", "/api/dasturni_yop", b"{}")[0] == 200


def test_ikkinchi_marta_ochilsa_ishlab_turgan_oyna_ochiladi(tg, tmp_path):
    bir, ikki = Tizim(), Tizim()
    with ishlayotgan(tmp_path, bir):
        asosiy.ishga_tushir(tmp_path / "m", tmp_path / "v", ikki)
        assert ikki.oynalar == bir.oynalar and not ikki.xatolar


def test_yopilgach_yangidan_ochiladi(tg, tmp_path):
    bir, ikki = Tizim(), Tizim()
    with ishlayotgan(tmp_path, bir):
        pass
    with ishlayotgan(tmp_path, ikki):
        assert ikki.oynalar != bir.oynalar
        assert sora(ikki.oynalar[0], "GET", "/")[0] == 200


def test_oldin_qulagan_nusxadan_qolgan_manzil_xalaqit_bermaydi(tg, tmp_path):
    (tmp_path / "m").mkdir()
    (tmp_path / "m" / "oyna.json").write_text(json.dumps("http://127.0.0.1:9/?k=eski"))
    t = Tizim()
    with ishlayotgan(tmp_path, t):
        assert t.oynalar[0] != "http://127.0.0.1:9/?k=eski"


def test_ishga_tushmasa_sababi_korsatiladi(tmp_path):
    (tmp_path / "m").write_text("papka emas")
    t = Tizim()
    asosiy.ishga_tushir(tmp_path / "m", tmp_path / "v", t)
    assert not t.oynalar and "ishga tushmadi" in t.xatolar[0]


def test_jurnalda_maxfiy_malumot_yoq(tg, tmp_path):
    t = Tizim()
    with ishlayotgan(tmp_path, t):
        m = t.oynalar[0]
        sora(m, "POST", "/api/kalit", json.dumps(dict(api_id=str(st.API_ID), api_hash=st.API_HASH)).encode())
        kut(lambda: getattr(tg, "oxirgi_token", None))
        sora(m, "POST", "/api/telefon_oynasi", b"{}")
        sora(m, "POST", "/api/telefon", b'{"raqam": "998901234567"}')
        sora(m, "POST", "/api/kod", b'{"kod": "11111"}')
    yozuv = (tmp_path / "m" / "jurnal.txt").read_text("utf-8")
    assert "boshlandi" in yozuv
    for sir in (st.API_HASH, m.partition("k=")[2], "998901234567", "11111"):
        assert sir not in yozuv
