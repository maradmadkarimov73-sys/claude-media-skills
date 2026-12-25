"""Claude ilovasidagi oyna uchun ko'prik: oyna o'rnida shu sinov turadi, Claude xotirasi o'rnida oddiy lug'at."""
import base64
import hashlib
import json
import os
import threading
import time

import pytest

from dastur import kopruk
from dastur.manba import BLOK

from . import soxta_telegram as st
from .test_server import SoxtaTizim

MB = 2**20


class Tizim(SoxtaTizim):
    def oyna_och(self, manzil):
        self.ochilgan.append(("oyna", manzil))


class Claude:
    """Claude ilovasidagi oyna: ko'prikni ishga tushiradi, katalog nusxasi va fayllarni o'zida saqlaydi."""

    def __init__(self, tg, papka):
        self.tg, self.papka, self.tizim = tg, papka, Tizim()
        self.xotira, self.belgilar, self.fayllar = {}, None, {}
        self.fayl_xatosi = None

    def och(self):
        r, self._kirish = os.pipe()
        self._chiqish, w = os.pipe()
        self._n, self._javoblar, self.holat, self.toxtadi = 0, {}, None, None
        self._bolaklar, self.eng_uzun = {}, 0
        self._yangi = threading.Condition()
        self._ip = threading.Thread(target=self._ishla, args=(open(r, "rb"), open(w, "wb")), daemon=True)
        self._ip.start()
        threading.Thread(target=self._oqi, daemon=True).start()
        for nom, h in self.xotira.items():
            self.sora("tikla", nom=nom, hujjat=h)
        self.sora("boshla")
        return self

    def _ishla(self, r, w):
        kopruk.ishga_tushir(r, w, self.papka / "m", self.papka / "Videolar", self.tizim)
        w.close()

    def _oqi(self):
        for q in open(self._chiqish, "rb"):
            assert q.isascii()
            x = json.loads(q)
            if "bulut" in x:
                threading.Thread(target=self._bulut, args=(x["bulut"],), daemon=True).start()
            with self._yangi:
                if "id" in x:
                    self._javoblar[x["id"]] = x
                self.holat = x.get("holat", self.holat)
                self.toxtadi = x.get("toxtadi", self.toxtadi)
                self._yangi.notify_all()

    def _bulut(self, b):
        if b.get("bekor"):
            self._bolaklar.pop(b["s"], None)
            return
        javob = {}
        if "bolak" in b:
            self._bolaklar[b["s"]] = self._bolaklar.get(b["s"], b"") + base64.b64decode(b["bolak"])
        elif self.fayl_xatosi:
            javob = dict(xato=self.fayl_xatosi)
        else:
            raqam = f"{len(self.fayllar):032x}"
            self.fayllar[raqam] = self._bolaklar.pop(b["s"])
            javob = dict(raqam=raqam)
        self.yoz("bulut_javobi", s=b["s"], qiymat=javob)

    def yoz(self, nom_, /, **qiymat):
        with self._yangi:
            self._n += 1
            n = self._n
        os.write(self._kirish, json.dumps(dict(id=n, nom=nom_, qiymat=qiymat)).encode() + b"\n")
        return n

    def sora(self, nom_, /, **qiymat):
        n = self.yoz(nom_, **qiymat)
        with self._yangi:
            assert self._yangi.wait_for(lambda: n in self._javoblar, 20), nom_
            j = self._javoblar.pop(n)
        if "xato" in j:
            raise RuntimeError(j["xato"])
        return j["ok"]

    def kut(self, shart, soniya=20):
        with self._yangi:
            assert self._yangi.wait_for(lambda: self.holat and shart(self.holat), soniya), self.holat
        return self.holat

    def kir(self):
        self.kut(lambda h: h["bosqich"] == "kalit")
        self.sora("kalit", api_id=st.API_ID, api_hash=st.API_HASH)
        self.kut(lambda h: h["bosqich"] == "qr")
        self.tg.skanerla(self.tg.oxirgi_token)
        self.kut(lambda h: h["bosqich"] == "tayyor" and h["kanallar"])
        return self

    def saqla(self):
        r = self.sora("nusxa_royxati")
        for nom, belgi in r["belgilar"].items():
            if (self.belgilar or {}).get(nom) != belgi:
                self.xotira[nom] = self.sora("nusxa_bolagi", nom=nom)["hujjat"]
        for nom in set(self.xotira) - set(r["belgilar"]):
            del self.xotira[nom]
        self.belgilar = r["belgilar"]
        self.sora("nusxa_saqlandi", n=r["n"])

    def yop(self):
        os.close(self._kirish)
        self._ip.join(20)
        assert not self._ip.is_alive()


@pytest.fixture
def claude(tg, tmp_path):
    return Claude(tg, tmp_path)


def _kurs(tg):
    k = tg.kanal("Kurs")
    k.video(hajm=3 * BLOK + 5, matn="1-dars")
    k.video(hajm=33 * MB, matn="Katta dars")
    k.video(hajm=BLOK, matn="Yopiq dars", himoya=True)
    return k


def test_malumot_claudeda_saqlanib_kompyuterda_qolmaydi(tg, claude):
    k = _kurs(tg)
    c = claude.och().kir()
    c.sora("oqi", kanal=k.id)
    assert c.sora("yukla", juftlar=[[k.id, 1]]) == dict(qoshildi=1, himoyalangan=0, kompyuter=dict(soni=0, hajm=0))
    c.kut(lambda h: h["sanoq"].get("tayyor") == 1)
    v = c.sora("video", kanal=k.id, post=1)["video"]
    assert hashlib.sha256(c.fayllar[v["claude"]]).hexdigest() == k.postlar[1].fayl.sha()
    assert not (claude.papka / "Videolar").exists()                 # diskka hech narsa yozilmadi
    c.saqla()
    c.kut(lambda h: not h["saqlanmagan"])
    c.yop()
    qolgan = {f.name: f.read_bytes() for f in (claude.papka / "m").iterdir()}
    assert set(qolgan) <= {"sozlama.json", "hisob.session", "jurnal.txt", "qulf"}
    assert json.loads(qolgan["sozlama.json"])["api_id"] == st.API_ID            # kirish kaliti shu yerda qoladi
    assert not any(b"1-dars" in x or b"Kurs" in x for x in qolgan.values())     # kanal va videolar esa yo'q
    assert st.API_HASH not in json.dumps(c.xotira)

    c = claude.och()                                                # keyingi safar hammasi Claude'dan qaytadi
    r = c.sora("videolar", kanal=k.id)
    assert r["jami"] == 3 and {x["post"]: x["claude"] for x in r["videolar"]}[1] == v["claude"]
    c.kut(lambda h: h["bosqich"] == "tayyor")
    c.yop()


def test_saqlashga_ulgurmasa_ham_hisob_qoladi_va_kanal_qayta_oqiladi(tg, claude):
    k = _kurs(tg)
    claude.och().kir().yop()
    c = claude.och()
    c.kut(lambda h: h["bosqich"] == "tayyor" and h["kanallar"] and h["saqlanmagan"])
    c.sora("oqi", kanal=k.id)
    assert c.sora("videolar", kanal=k.id)["jami"] == 3
    c.yop()


def test_katta_video_sorab_keyin_kompyuterga_tushadi(tg, claude):
    k = _kurs(tg)
    c = claude.och().kir()
    c.sora("oqi", kanal=k.id)
    assert c.sora("yuklash_hisobi", kanal=k.id)["kompyuter"] == dict(soni=1, hajm=33 * MB)
    r = c.sora("yukla", juftlar=[[k.id, 2]])
    assert r == dict(qoshildi=0, himoyalangan=0, kompyuter=dict(soni=1, hajm=33 * MB))
    assert not c.sora("yuklashlar")["yuklashlar"]
    assert c.sora("yukla", juftlar=[[k.id, 2]], kompyuterga=True)["qoshildi"] == 1
    c.kut(lambda h: h["sanoq"].get("tayyor") == 1)
    assert (claude.papka / "Videolar" / "Kurs" / "2 - Katta dars.mp4").stat().st_size == 33 * MB
    c.yop()


def test_himoyalangan_video_claudega_ham_oynaga_ham_berilmaydi(tg, claude):
    k = _kurs(tg)
    c = claude.och().kir()
    c.sora("oqi", kanal=k.id)
    assert c.sora("yukla", juftlar=[[k.id, 3]], kompyuterga=True)["himoyalangan"] == 1
    with pytest.raises(RuntimeError, match="taqiqla"):
        c.sora("pleyer", kanal=k.id, post=3)
    assert c.fayllar == {} and c.tizim.ochilgan == []
    k.postlar[1].noforwards = True                                    # katalogdan keyin taqiqlansa ham
    c.sora("yukla", juftlar=[[k.id, 1]])
    c.kut(lambda h: h["sanoq"].get("xato") == 1)
    assert c.fayllar == {}
    c.yop()


def test_claude_rad_etsa_sababi_korinadi_va_qayta_urinsa_boladi(tg, claude):
    k = _kurs(tg)
    c = claude.och().kir()
    c.sora("oqi", kanal=k.id)
    c.fayl_xatosi = "Claude xotirasi to'lgan."
    c.sora("yukla", juftlar=[[k.id, 1]])
    c.kut(lambda h: h["sanoq"].get("xato") == 1)
    assert c.sora("yuklashlar")["yuklashlar"][0]["xato"] == "Claude xotirasi to'lgan."
    c.fayl_xatosi = None
    c.sora("davom")
    c.kut(lambda h: h["sanoq"].get("tayyor") == 1)
    y = c.sora("yuklashlar")["yuklashlar"][0]
    assert c.sora("claudedagilar")["raqamlar"] == [y["claude"]]
    c.sora("bekor", idlar=[y["id"]])                                # Claude'dan o'chirilgach ro'yxatdan ham chiqadi
    assert c.sora("video", kanal=k.id, post=1)["video"]["holat"] is None
    c.yop()


def test_pleyer_oynasi_videoni_diskka_yozmasdan_beradi(tg, claude):
    import http.client
    k = _kurs(tg)
    c = claude.och().kir()
    c.sora("oqi", kanal=k.id)
    c.sora("pleyer", kanal=k.id, post=1)
    (_, manzil), = c.tizim.ochilgan
    port, yol = manzil.removeprefix("http://127.0.0.1:").split("/", 1)

    def ol(yol, cookie=""):
        u = http.client.HTTPConnection("127.0.0.1", int(port), timeout=10)
        u.request("GET", yol, headers={"Cookie": cookie})
        j = u.getresponse()
        j.tana = j.read()
        return j
    j = ol("/" + yol)
    assert (j.status, j.headers["Location"]) == (303, f"/pleyer/{k.id}/1")
    cookie = j.headers["Set-Cookie"].split(";")[0]
    assert ol(j.headers["Location"]).status == 403
    sahifa = ol(j.headers["Location"], cookie).tana.decode()
    assert "<title>1-dars</title>" in sahifa and f'src="/video/{k.id}/1"' in sahifa
    assert hashlib.sha256(ol(f"/video/{k.id}/1", cookie).tana).hexdigest() == k.postlar[1].fayl.sha()
    assert not (claude.papka / "Videolar").exists()
    c.yop()


def test_ikkinchi_oyna_aniq_xabar_oladi(tg, claude, monkeypatch):
    c = claude.och()
    boshlandi = time.monotonic
    ikkinchi, chiq = [], os.pipe()
    vaqt = [0.0]
    monkeypatch.setattr(kopruk.time, "monotonic", lambda: boshlandi() * 40)     # 10 soniyani kutmaslik uchun
    with open(chiq[1], "wb") as w:
        kopruk.ishga_tushir([], w, claude.papka / "m", claude.papka / "Videolar", claude.tizim)
    monkeypatch.undo()
    assert "boshqa oynada" in json.loads(open(chiq[0], "rb").readline())["toxtadi"]
    c.yop()
