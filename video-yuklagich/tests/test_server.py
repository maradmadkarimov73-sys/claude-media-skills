"""Oyna bilan gaplashadigan mahalliy server: haqiqiy HTTP so'rovlar, butun dastur ishlab turgan holatda."""
import http.client
import json
import time
from pathlib import Path

import pytest

from dastur.manba import BLOK
from dastur.server import Dastur

from . import soxta_telegram as st

JPG = b"\xff\xd8\xff\xe0" + b"rasm" * 500 + b"\xff\xd9"


class SoxtaTizim:
    """Windows amallari o'rniga: nima so'ralganini yozib boradi."""

    def __init__(self):
        self.ochilgan, self.tanlov = [], None

    def faylni_och(self, yol):
        self.ochilgan.append(("fayl", yol))

    def papkada_korsat(self, yol):
        self.ochilgan.append(("papkada", yol))

    def havolani_och(self, havola):
        self.ochilgan.append(("havola", havola))

    def papka_tanla(self, boshlangich):
        return self.tanlov

    def yorliq_yasa(self):
        self.ochilgan.append(("yorliq", ""))

    def uxlatma(self, band):
        pass


class Oyna:
    """Brauzer o'rnidagi mijoz."""

    def __init__(self, dastur, tg):
        self.dastur, self.tg = dastur, tg
        self.cookie = None

    def sora(self, usul, yol, tana=None, **sarlavhalar):
        u = http.client.HTTPConnection("127.0.0.1", self.dastur.port, timeout=20)
        h = {"Cookie": self.cookie or "", **{k.replace("_", "-"): v for k, v in sarlavhalar.items()}}
        if tana is not None and not isinstance(tana, bytes):
            tana = json.dumps(tana).encode()
            h.setdefault("Content-Type", "application/json")
        u.request(usul, yol, tana, h)
        j = u.getresponse()
        j.tana = b"" if j.headers.get_content_type() == "text/event-stream" else j.read()
        j.ulanish = u
        return j

    def kir(self):
        j = self.sora("GET", "/?k=" + self.dastur.kalit)
        assert (j.status, j.headers["Location"]) == (303, "/")
        self.cookie = j.headers["Set-Cookie"].split(";")[0]
        return j

    def amal(self, nom, kutilgan=200, **kw):
        j = self.sora("POST", "/api/" + nom, kw)
        assert j.status == kutilgan, (j.status, j.tana)
        return json.loads(j.tana)

    def holat(self):
        """SSE oqimidagi birinchi xabar: hozirgi holat."""
        oqim = self.oqim()
        try:
            return next(oqim)
        finally:
            oqim.close()

    def oqim(self):
        j = self.sora("GET", "/holat")
        assert j.status == 200
        try:
            while True:
                qator = j.fp.readline().decode()
                if not qator:
                    return
                if qator.startswith("data: "):
                    yield json.loads(qator[6:])
        finally:
            j.ulanish.close()

    def kut(self, shart, soniya=15):
        tugash = time.monotonic() + soniya
        for h in self.oqim():
            if shart(h):
                return h
            assert time.monotonic() < tugash, h


@pytest.fixture
def tizim():
    return SoxtaTizim()


@pytest.fixture
def oyna(tg, tmp_path, tizim):
    d = Dastur(tmp_path / "malumot", tmp_path / "Videolar", tizim)
    d.ilova.baza.sozla(api_id=st.API_ID, api_hash=st.API_HASH)
    d.boshla()
    o = Oyna(d, tg)
    o.kir()
    yield o
    d.yop()


@pytest.fixture
def kirgan(oyna, tg):
    oyna.kut(lambda h: h["bosqich"] == "qr")
    tg.skanerla(tg.oxirgi_token)
    oyna.kut(lambda h: h["bosqich"] == "tayyor")
    return oyna


# --- ruxsat
def test_kalitsiz_hech_narsa_berilmaydi(oyna):
    oyna.cookie = None
    for yol in ("/", "/?k=xato", "/app.js", "/holat", "/video/1/1", "/rasm/1"):
        assert oyna.sora("GET", yol).status == 403, yol
    assert oyna.sora("POST", "/api/kanallar", {}).status == 403


def test_oyna_sahifasi_va_xavfsizlik_sarlavhalari(oyna):
    j = oyna.kir()
    assert "HttpOnly" in j.headers["Set-Cookie"] and "SameSite=Strict" in j.headers["Set-Cookie"]
    j = oyna.sora("GET", "/")
    assert j.status == 200 and j.headers["Content-Type"].startswith("text/html") and b"<html" in j.tana
    assert "default-src 'none'" in j.headers["Content-Security-Policy"]
    assert j.headers["X-Content-Type-Options"] == "nosniff"
    for nom in ("app.js", "app.css"):
        assert oyna.sora("GET", "/" + nom).status == 200


def test_boshqa_saytdan_kelgan_sorov_rad_etiladi(oyna):
    assert oyna.sora("GET", "/", Host="yomon.example").status == 403
    assert oyna.sora("POST", "/api/kanallar", {}, Origin="https://yomon.example").status == 403
    assert oyna.sora("POST", "/api/kanallar", {}, Origin=f"http://127.0.0.1:{oyna.dastur.port}").status == 200
    assert oyna.sora("POST", "/api/kanallar", b"{}", Content_Type="text/plain").status == 415


@pytest.mark.parametrize("yol", ["/../baza.py", "/%2e%2e/baza.py", "/baza.py", "/yoq", "/oyna/app.js", "/video/a/b", "/"
                                 "rasm/abc"])
def test_begona_yollar_topilmaydi(oyna, yol):
    assert oyna.sora("GET", yol).status == 404


def test_notogri_amal_yoki_maydon(oyna):
    assert oyna.amal("yoq", 404)["xato"]
    assert oyna.amal("videolar", 400, begona=1)["xato"]
    assert oyna.amal("_kut", 404)["xato"]
    assert oyna.sora("POST", "/api/kanallar", b"{buzuq", Content_Type="application/json").status == 400


# --- kirish
def test_qr_orqali_kirish_oynada_korinadi(oyna, tg):
    h = oyna.kut(lambda h: h["bosqich"] == "qr")
    assert h["qr"].startswith("data:image/svg+xml")
    tg.skanerla(tg.oxirgi_token)
    h = oyna.kut(lambda h: h["bosqich"] == "tayyor" and h["ism"])
    assert h["ism"] == "Sinov" and h["qr"] == "" and h["ulangan"]


def test_telefon_va_parol_bilan_kirish(oyna, tg):
    tg.hisob.parol = "p"
    oyna.kut(lambda h: h["bosqich"] == "qr")
    oyna.amal("telefon_oynasi")
    oyna.amal("telefon", raqam="+998901234567")
    assert oyna.holat()["bosqich"] == "kod"
    oyna.amal("kod", kod="54321")
    assert oyna.holat()["bosqich"] == "parol"
    oyna.amal("parol", parol="p")
    assert oyna.holat()["bosqich"] == "tayyor"


def test_kirmasdan_turib_telegram_amali(oyna):
    oyna.kut(lambda h: h["bosqich"] == "qr")
    assert "kiring" in oyna.amal("kanallarni_yangila", 409)["xato"]


# --- katalog
def test_kirgach_kanallar_ozi_oqiladi_va_videolar_korinadi(oyna, tg):
    k = tg.kanal("Yopiq kurs")
    k.video(hajm=1000, matn="1-dars", siqilgan=b"\x01\x10\x10abc", rasm=JPG, dc=4)
    k.video(hajm=2000, matn="2-dars", himoya=True)
    oyna.kut(lambda h: h["bosqich"] == "qr")
    tg.skanerla(tg.oxirgi_token)
    oyna.kut(lambda h: h["bosqich"] == "tayyor" and h["kanallar"] == 1)
    kanal, = oyna.amal("kanallar")["kanallar"]
    assert (kanal["id"], kanal["nom"], kanal["ochiq"], kanal["himoya"]) == (k.id, "Yopiq kurs", None, False)
    assert oyna.amal("oqi", kanal=k.id) == {}
    r = oyna.amal("videolar", kanal=k.id)
    assert (r["jami"], r["hajm"]) == (2, 3000)
    ikki, bir = r["videolar"]
    assert (bir["nom"], bir["hajm"], bir["himoya"], bir["holat"], bir["rasm"]) == ("1-dars", 1000, False, None, False)
    assert bir["xira"].startswith("data:image/jpeg;base64,") and ikki["himoya"] and ikki["xira"] is None
    assert isinstance(bir["doc"], str) and "access_hash" not in json.dumps(r)

    oyna.amal("rasmlar", juftlar=[[k.id, 1], [k.id, 2]])
    h = oyna.kut(lambda h: h["rasmlar"])
    assert h["rasmlar"] == [[k.id, 1]]
    j = oyna.sora("GET", "/rasm/" + bir["doc"])
    assert (j.status, j.headers["Content-Type"], j.tana) == (200, "image/jpeg", JPG)
    assert [v["rasm"] for v in oyna.amal("videolar", kanal=k.id)["videolar"]] == [False, True]


def test_havola_orqali_topilgan_bitta_video(kirgan, tg):
    k = tg.kanal("Kurs")
    k.video(hajm=10, matn="bir")
    assert kirgan.amal("havola", matn=f"https://t.me/c/{k.id}/1") == dict(kanal=k.id, post=1)
    v = kirgan.amal("video", kanal=k.id, post=1)["video"]
    assert (v["nom"], v["kanal_nomi"], v["holat"], v["himoya"]) == ("bir", "Kurs", None, False)
    assert "topilmadi" in kirgan.amal("video", 400, kanal=k.id, post=9)["xato"]


def test_xato_foydalanuvchiga_tushunarli_qaytadi(kirgan, tg):
    k = tg.kanal("Kurs")
    k.video(hajm=10)
    kirgan.amal("kanallarni_yangila")
    k.azo = False
    assert "a'zosi emassiz" in kirgan.amal("oqi", 400, kanal=k.id)["xato"]
    assert "havolasi emas" in kirgan.amal("havola", 400, matn="salom")["xato"]


# --- ko'rish
@pytest.fixture
def video(kirgan, tg):
    k = tg.kanal("Kurs")
    post = k.video(hajm=6 * BLOK + 321, matn="dars", nom="dars.mp4")
    k.video(hajm=5000, himoya=True)
    kirgan.amal("kanallarni_yangila")
    kirgan.amal("oqi", kanal=k.id)
    return kirgan, k, post


@pytest.mark.parametrize("oraliq, boshi, oxiri", [
    (None, 0, 6 * BLOK + 321), ("bytes=0-", 0, 6 * BLOK + 321), ("bytes=100-199", 100, 200),
    (f"bytes={BLOK - 10}-{BLOK + 9}", BLOK - 10, BLOK + 10), ("bytes=-500", 6 * BLOK - 179, 6 * BLOK + 321),
    (f"bytes={6 * BLOK}-99999999999", 6 * BLOK, 6 * BLOK + 321),
])
def test_video_oqimi_telegramdan(video, oraliq, boshi, oxiri):
    oyna, k, post = video
    j = oyna.sora("GET", f"/video/{k.id}/1", **({"Range": oraliq} if oraliq else {}))
    assert j.status == (206 if oraliq else 200) and j.tana == post.fayl.olish(boshi, oxiri - boshi)
    assert (j.headers["Content-Type"], j.headers["Accept-Ranges"]) == ("video/mp4", "bytes")
    if oraliq:
        assert j.headers["Content-Range"] == f"bytes {boshi}-{oxiri - 1}/{post.fayl.hajm}"


def test_video_oqimida_notogri_oraliq(video):
    oyna, k, post = video
    j = oyna.sora("GET", f"/video/{k.id}/1", Range=f"bytes={post.fayl.hajm}-")
    assert j.status == 416 and j.headers["Content-Range"] == f"bytes */{post.fayl.hajm}"


def test_himoyalangan_video_oynada_ham_berilmaydi(video, tg):
    oyna, k, _ = video
    j = oyna.sora("GET", f"/video/{k.id}/2")
    assert j.status == 403 and tg.soni("GetFileRequest") == 0


def test_yuklangan_video_diskdan_korsatiladi(video, tg):
    oyna, k, post = video
    oyna.amal("yukla", juftlar=[[k.id, 1]])
    oyna.kut(lambda h: h["sanoq"].get("tayyor"))
    oldin = tg.soni("GetFileRequest")
    j = oyna.sora("GET", f"/video/{k.id}/1", Range="bytes=700000-")
    assert j.status == 206 and j.tana == post.fayl.olish(700000, 10**9)
    assert tg.soni("GetFileRequest") == oldin


# --- yuklash
def test_yuklash_boshidan_oxirigacha(video, tizim, tg):
    oyna, k, post = video
    tg.tezlik = 4 * BLOK
    assert oyna.amal("yukla", juftlar=[[k.id, 1], [k.id, 2]]) == dict(qoshildi=1, himoyalangan=1)
    h = oyna.kut(lambda h: any(f["done"] for f in h["faol"].values()))
    f, = h["faol"].values()
    assert f["size"] == post.fayl.hajm
    tg.tezlik = None
    oyna.kut(lambda h: h["sanoq"].get("tayyor"))
    y, = oyna.amal("yuklashlar")["yuklashlar"]
    assert (y["nom"], y["holat"], y["kanal_nomi"], y["foiz"]) == ("dars", "tayyor", "Kurs", 100)
    oyna.amal("och", kanal=k.id, post=1)
    oyna.amal("papkada", kanal=k.id, post=1)
    yol = str(oyna.dastur.ilova.yuklovchi.standart_papka / "Kurs" / "1 - dars.mp4")
    assert tizim.ochilgan == [("fayl", yol), ("papkada", yol)] and Path(yol).read_bytes() == post.fayl.olish(0, 10**9)
    Path(yol).unlink()
    assert "topilmadi" in oyna.amal("och", 400, kanal=k.id, post=1)["xato"]


def test_topilgan_hammasini_yuklash(kirgan, tg):
    k = tg.kanal("Kurs")
    for i in range(8):
        k.video(hajm=10, matn=f"{'Rang' if i % 2 else 'Forma'} {i}")
    kirgan.amal("kanallarni_yangila")
    kirgan.amal("oqi", kanal=k.id)
    assert kirgan.amal("hammasini_yukla", kanal=k.id, sorov="rang") == dict(qoshildi=4, himoyalangan=0)
    kirgan.kut(lambda h: h["sanoq"].get("tayyor") == 4)
    assert len(list((kirgan.dastur.ilova.yuklovchi.papka() / "Kurs").iterdir())) == 4


def test_hammasini_yuklashdan_oldin_aniq_hisob_beriladi(kirgan, tg):
    k = tg.kanal("Kurs")
    for i in range(5):
        k.video(hajm=1000 + i, matn=f"dars {i}", himoya=i == 4)
    kirgan.amal("kanallarni_yangila")
    kirgan.amal("oqi", kanal=k.id)
    kirgan.amal("yukla", juftlar=[[k.id, 1]])
    assert kirgan.amal("yuklash_hisobi", kanal=k.id, sorov="dars") == dict(soni=3, hajm=3006, himoyalangan=1)
    assert kirgan.amal("yuklash_hisobi", kanal=k.id, sorov="yoq") == dict(soni=0, hajm=0, himoyalangan=0)


def test_pauza_davom_bekor(video, tg):
    oyna, k, _ = video
    tg.tezlik = BLOK
    oyna.amal("yukla", juftlar=[[k.id, 1]])
    oyna.kut(lambda h: h["faol"])
    oyna.amal("toxtat")
    assert oyna.holat()["sanoq"] == {"toxtatildi": 1}
    oyna.amal("davom")
    oyna.kut(lambda h: h["faol"])
    oyna.amal("bekor")
    assert oyna.holat()["sanoq"] == {}


# --- boshqa
def test_telegramda_ochish(video, tizim, tg):
    oyna, k, _ = video
    ochiq = tg.kanal("Ochiq", username="ochiq_kanal")
    ochiq.video(hajm=10)
    oyna.amal("kanallarni_yangila")
    oyna.amal("telegramda", kanal=k.id, post=2)
    oyna.amal("telegramda", kanal=ochiq.id, post=1)
    assert tizim.ochilgan == [("havola", f"tg://privatepost?channel={k.id}&post=2"),
                              ("havola", "tg://resolve?domain=ochiq_kanal&post=1")]


def test_yuklash_papkasini_almashtirish(oyna, tizim, tmp_path):
    assert oyna.amal("sozlamalar")["papka"] == str(tmp_path / "Videolar")
    tizim.tanlov = str(tmp_path / "Boshqa")
    assert oyna.amal("papka_tanla")["papka"] == str(tmp_path / "Boshqa")
    tizim.tanlov = None                                             # foydalanuvchi bekor qildi
    assert oyna.amal("papka_tanla")["papka"] == str(tmp_path / "Boshqa")
    (tmp_path / "fayl").write_text("x")
    assert "papka" in oyna.amal("papkani_ozgartir", 400, yol=str(tmp_path / "fayl" / "ichi"))["xato"].lower()
    assert oyna.amal("sozlamalar")["papka"] == str(tmp_path / "Boshqa")


def test_chiqish_hammasini_toxtatadi_va_katalogni_tozalaydi(video, tg):
    oyna, k, _ = video
    tg.tezlik = BLOK
    oyna.amal("yukla", juftlar=[[k.id, 1]])
    oyna.kut(lambda h: h["faol"])
    oyna.amal("chiqish")
    h = oyna.kut(lambda h: h["bosqich"] == "qr")
    assert h["sanoq"] == {} and h["faol"] == {} and oyna.amal("kanallar")["kanallar"] == []


def test_oyna_yopilsa_dastur_ham_yopiladi_lekin_yuklash_tugaguncha_kutadi(video, tg, monkeypatch):
    oyna, k, _ = video
    tugadi = oyna.dastur.tugadi
    oqim = oyna.oqim()
    next(oqim)
    monkeypatch.setattr(Dastur, "KUTISH", 0.5)
    time.sleep(0.8)
    assert not tugadi.is_set()                                      # oyna ochiq
    tg.tezlik = 4 * BLOK
    oyna.amal("yukla", juftlar=[[k.id, 1]])
    oqim.close()
    time.sleep(1)
    assert not tugadi.is_set()                                      # oyna yopildi, yuklash davom etyapti
    assert tugadi.wait(10)
    assert oyna.dastur.ilova.baza.yuklash(1)["state"] == "tayyor"
