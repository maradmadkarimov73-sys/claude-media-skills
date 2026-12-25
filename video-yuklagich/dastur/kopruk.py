"""Claude ilovasiga o'rnatilgan oyna uchun ko'prik: pythonw -m dastur.kopruk

Oyna bu jarayonni o'zi ishga tushiradi. Har bir qator bitta JSON (faqat ASCII):
    kirish:  {"id": 1, "nom": "videolar", "qiymat": {...}}
    chiqish: {"id": 1, "ok": {...}} yoki {"id": 1, "xato": "..."}; {"holat": {...}}; {"bulut": {...}}

Katalog Claude xotirasida saqlanadi, bu yerda esa faqat operativ xotirada turadi va diskka yozilmaydi. Telegram kirish
kaliti aksincha: faqat shu kompyuterda qoladi, Claude'ga yuborilmaydi.
"""
import asyncio
import base64
import inspect
import itertools
import json
import logging
import math
import os
import platform
import sys
import threading
import time
from pathlib import Path

from . import VERSIYA, nusxa
from .__main__ import _jurnalni_och, _Yagona
from .manba import YuklabBolmaydi
from .server import Amallar, Dastur, Xato, _Sorov, _juftlar

jurnal = logging.getLogger("dastur.kopruk")

BOLAK = 384 * 1024          # oynaga bir qatorda beriladigan video bo'lagi


class Bulut:
    """Videoni oyna orqali Claude xotirasiga topshiradi."""

    CHEGARA = 32 * 1024 * 1024                      # Claude bitta fayl uchun shuncha joy beradi
    TURLAR = {"video/mp4", "video/webm"}
    MUDDAT = 300

    def __init__(self, yubor):
        self._yubor, self._raqam, self._javoblar = yubor, itertools.count(1), {}

    def sigadi(self, mime, hajm) -> bool:
        return mime in self.TURLAR and 0 < hajm <= self.CHEGARA

    async def saqla(self, mime, baytlar) -> str:
        s = next(self._raqam)
        try:
            for i in range(0, len(baytlar), BOLAK):
                await self._sora(s, bolak=base64.b64encode(baytlar[i:i + BOLAK]).decode())
            return (await self._sora(s, tugadi=mime))["raqam"]
        except BaseException:
            self._yubor(dict(bulut=dict(s=s, bekor=True)))
            raise

    async def _sora(self, s, **xabar) -> dict:
        kutish = self._javoblar[s] = asyncio.get_running_loop().create_future()
        self._yubor(dict(bulut=dict(s=s, **xabar)))
        try:
            async with asyncio.timeout(self.MUDDAT):
                javob = await kutish
        except TimeoutError:
            raise YuklabBolmaydi("Claude xotirasi javob bermadi. Qayta urinib ko'ring.") from None
        finally:
            self._javoblar.pop(s, None)
        if xato := javob.get("xato"):
            raise YuklabBolmaydi(str(xato))
        return javob

    def javob(self, s, qiymat):
        kutish = self._javoblar.get(s)
        if kutish and not kutish.done():
            kutish.get_loop().call_soon_threadsafe(lambda: kutish.done() or kutish.set_result(qiymat))


class ClaudeAmallari(Amallar):
    """Oynadagi amallarning Claude xotirasi bilan ishlaydigan ko'rinishi."""

    def _ajrat(self, juftlar):
        """Claude'ga sig'adiganlari va faqat kompyuterga yuklash mumkin bo'lganlari."""
        bulut, qolgan = self._i.yuklovchi.bulut, dict(soni=0, hajm=0)
        mos = []
        for kanal, post in juftlar:
            v = self._i.baza.video(kanal, post)
            if not v or v["protected"] or v["state"] in ("tayyor", "navbat", "yuklanmoqda") \
                    or bulut.sigadi(v["mime"], v["size"]):
                mos.append((kanal, post))
            else:
                qolgan["soni"] += 1
                qolgan["hajm"] += v["size"]
        return mos, qolgan

    def _qosh(self, juftlar, kompyuterga):
        mos, qolgan = (juftlar, dict(soni=0, hajm=0)) if kompyuterga else self._ajrat(juftlar)
        return dict(self._i.yuklovchi.qosh(mos), kompyuter=qolgan)

    def yukla(self, juftlar, kompyuterga=False):
        return self._qosh(_juftlar(juftlar), kompyuterga)

    def hammasini_yukla(self, kanal=None, sorov="", holat=None, kompyuterga=False):
        return self._qosh(self._i.baza.topilganlar(kanal, str(sorov), holat), kompyuterga)

    def yuklash_hisobi(self, kanal=None, sorov=""):
        _, qolgan = self._ajrat(self._i.baza.topilganlar(kanal, str(sorov)))
        return dict(super().yuklash_hisobi(kanal, sorov), kompyuter=qolgan)

    def rasm(self, doc):
        jpg = self._i.rasmlar.ol(int(doc))
        return dict(jpg=base64.b64encode(jpg).decode() if jpg else None)

    async def pleyer(self, kanal, post):
        """Videoni saqlamasdan, alohida oynada ko'rsatadi."""
        v = self._i.baza.video(int(kanal), int(post))
        if not (v and v["state"] == "tayyor" and os.path.isfile(v["path"])):
            await self._i.manba.korish(int(kanal), int(post))       # himoyalangan bo'lsa, shu yerda to'xtaydi
        self._tizim.oyna_och(f"{self._dastur.manzil}&v={int(kanal)}/{int(post)}")

    # --- Claude xotirasidagi nusxa
    def nusxa_royxati(self):
        k = self._dastur.kopruk
        n = self._i.baza.ozgarish
        k.hujjatlar = nusxa.ol(self._i.baza)
        return dict(n=n, belgilar=nusxa.belgilar(k.hujjatlar))

    def nusxa_bolagi(self, nom):
        return dict(hujjat=self._dastur.kopruk.hujjatlar[str(nom)])

    def nusxa_saqlandi(self, n):
        self._dastur.kopruk.saqlangan_n = int(n)
        return dict(saqlanmagan=self._i.baza.ozgarish != int(n))

    def bulut_javobi(self, s, qiymat):
        self._i.yuklovchi.bulut.javob(int(s), qiymat)

    def claudedagilar(self):
        return dict(raqamlar=[y["path"].removeprefix("claude:") for y in self._i.baza.yuklashlar()
                              if (y["path"] or "").startswith("claude:")])


class _Dastur(Dastur):
    KUTISH = KUTISH_BOSHI = math.inf        # qachon yopilishini Claude ilovasidagi oyna hal qiladi


_AMALLAR = {nom for sinf in (Amallar, ClaudeAmallari) for nom in vars(sinf) if not nom.startswith("_")}


class Kopruk:
    def __init__(self, kirish, chiqish, malumot, videolar, tizim):
        self.kirish, self.chiqish = kirish, chiqish
        self.malumot, self.videolar, self.tizim = Path(malumot), Path(videolar), tizim
        self.tugadi, self._qulf = threading.Event(), threading.Lock()
        self.dastur: Dastur | None = None
        self.hujjatlar, self._kelgan = {}, {}
        self.saqlangan_n = None             # Claude'ga saqlangan holat raqami

    def yubor(self, xabar: dict):
        qator = json.dumps(xabar, ensure_ascii=True, separators=(",", ":")).encode() + b"\n"
        with self._qulf:
            try:
                self.chiqish.write(qator)
                self.chiqish.flush()
            except (OSError, ValueError):       # oyna yopilgan
                self.tugadi.set()

    # --- ish boshlash
    def _tikla(self, nom, hujjat):
        self._kelgan[str(nom)] = hujjat

    def _boshla(self):
        """Claude'dan kelgan nusxa asosida ish boshlaydi."""
        if self.dastur:
            return
        d = _Dastur(self.malumot, self.videolar, self.tizim, Bulut(self.yubor), ClaudeAmallari)
        d.kopruk = self
        if self._kelgan:
            nusxa.tikla(d.ilova.baza, self._kelgan)
            self._kelgan = {}
        d.boshla()
        self.dastur = d
        threading.Thread(target=self._holatlar, name="holat", daemon=True).start()

    def _holatlar(self):
        i = self.dastur.ilova
        n, rasm = i.holat_n, 0
        holat, kerak_edi = i.bajar(i.holat()), None
        while not self.tugadi.is_set():
            kerak = i.baza.ozgarish != self.saqlangan_n
            if holat is not None or kerak != kerak_edi:
                yangi_rasm = i.rasm_n
                self.yubor(dict(holat=dict(holat or i.oxirgi_holat or i.bajar(i.holat()), rasmlar=i.rasm_xabarlari(rasm),
                                           saqlanmagan=kerak)))
                rasm, kerak_edi = yangi_rasm, kerak
            with i.xabar:
                if i.xabar.wait_for(lambda: i.holat_n != n, 1):
                    n, holat = i.holat_n, i.oxirgi_holat
                else:
                    holat = None

    # --- so'rovlar
    def _bajar(self, so):
        id, nom = so.get("id"), so.get("nom")
        try:
            if nom == "tikla":
                natija = self._tikla(**so["qiymat"])
            elif nom == "boshla":
                natija = self._boshla(**so["qiymat"])
            elif nom not in _AMALLAR:
                raise Xato("Bunday amal yo'q.")
            elif not self.dastur:
                raise Xato("Dastur hali tayyor emas.")
            else:
                kod, natija = _Sorov._amal(_Soragich(self.dastur), getattr(self.dastur.amallar, nom),
                                           json.dumps(so.get("qiymat") or {}))
                if kod != 200:
                    return self.yubor(dict(id=id, xato=natija["xato"]))
            self.yubor(dict(id=id, ok=natija or {}))
        except Xato as e:
            self.yubor(dict(id=id, xato=str(e)))
        except Exception as e:
            jurnal.exception("So'rov bajarilmadi: %s", nom)
            self.yubor(dict(id=id, xato=f"Kutilmagan xato: {type(e).__name__}"))

    def _oqi(self):
        for qator in self.kirish:
            try:
                so = json.loads(qator)
            except ValueError:
                continue
            if so.get("nom") == "tikla":
                self._bajar(so)                         # tartibi muhim: hammasi "boshla"dan oldin tugasin
            else:
                threading.Thread(target=self._bajar, args=(so,), daemon=True).start()
        self.tugadi.set()                               # Claude ilovasidagi oyna yopildi

    def ishla(self):
        self.yubor(dict(salom=dict(versiya=VERSIYA)))
        threading.Thread(target=self._oqi, name="kirish", daemon=True).start()
        while not self.tugadi.wait(0.2):
            if self.dastur and self.dastur.tugadi.is_set():
                time.sleep(0.2)                         # "dasturni_yop" javobi yetib borsin
                self.tugadi.set()
        if self.dastur:
            self.dastur.yop()


class _Soragich:
    """_Sorov._amal faqat shu maydonga qaraydi."""

    def __init__(self, dastur):
        self.dastur = dastur


def ishga_tushir(kirish, chiqish, malumot, videolar, tizim):
    malumot = Path(malumot)
    k = Kopruk(kirish, chiqish, malumot, videolar, tizim)
    yagona, ishlovchi = _Yagona(malumot), None
    try:
        tugash = time.monotonic() + 10              # sahifa yangilanganda oldingi nusxa hali yopilayotgan bo'ladi
        while not yagona._qulfla():
            if time.monotonic() > tugash:
                return k.yubor(dict(toxtadi="Dastur boshqa oynada ochiq. Avval o'shani yoping."))
            time.sleep(0.2)
        ishlovchi = _jurnalni_och(malumot)
        jurnal.info("%s boshlandi: Python %s, %s", VERSIYA, platform.python_version(), platform.platform())
        k.ishla()
        jurnal.info("yopildi")
    except Exception as e:
        jurnal.exception("Dastur ishdan to'xtadi")
        k.yubor(dict(toxtadi=f"Dastur ishdan to'xtadi: {type(e).__name__}"))
    finally:
        yagona.yop()
        if ishlovchi:
            logging.getLogger().removeHandler(ishlovchi)
            ishlovchi.close()


def asosiy():
    from . import tizim
    chiqish, sys.stdout = sys.stdout.buffer, sys.stderr      # tasodifiy print ko'prikni buzmasin
    ishga_tushir(sys.stdin.buffer, chiqish, tizim.malumot_papkasi().with_name("VideoYuklagichClaude") / "malumot",
                 tizim.videolar_papkasi(), tizim)
    os._exit(0)                                         # stdin'ni o'qiyotgan ip chiqishni ushlab turmasin


if __name__ == "__main__":
    asosiy()
