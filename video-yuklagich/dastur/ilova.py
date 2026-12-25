"""Dasturning yuragi: barcha qismlarni bog'laydi va ularni alohida ipda ishlatadi."""
import asyncio
import collections
import functools
import logging
import threading
from pathlib import Path

import segno
from telethon import errors

from . import shifr
from .aloqa import Aloqa, KirishKerak
from .baza import Baza, Rasmlar, XotiradagiBaza, XotiradagiRasmlar
from .manba import Manba, YuklabBolmaydi
from .yuklovchi import Yuklovchi

jurnal = logging.getLogger("dastur.ilova")


@functools.lru_cache(maxsize=2)
def _qr_rasmi(havola: str) -> str:
    return segno.make(havola, error="m", micro=False).svg_data_uri(scale=8, border=3, light="white")


class Ilova:
    def __init__(self, malumot, videolar, uxlatma=lambda band: None, bulut=None):
        shifr.ulash()
        malumot = Path(malumot)
        malumot.mkdir(parents=True, exist_ok=True)
        if bulut:           # katalog Claude'da saqlanadi
            self.baza, self.rasmlar = XotiradagiBaza(malumot / "sozlama.json"), XotiradagiRasmlar()
        else:
            self.baza, self.rasmlar = Baza(malumot / "katalog.db"), Rasmlar(malumot / "rasmlar.db")
        self.aloqa = Aloqa(malumot, self.baza, self.rasmlar, self._aloqa_ozgardi)
        self.manba = Manba(self.aloqa, self.baza, self.rasmlar, self._katalog_ozgardi, self._rasm_keldi)
        self.yuklovchi = Yuklovchi(self.aloqa, self.manba, self.baza, videolar, self._yuklash_ozgardi, uxlatma,
                                   bulut)

        self.xabar = threading.Condition()                  # oynalar yangi holatni shu orqali kutadi
        self.holat_n, self.oxirgi_holat = 0, {}
        self.rasm_n, self._rasm_xabarlari = 0, collections.deque(maxlen=500)
        self._katalog_n = self._yuklash_n = 0
        self._ozgardi = asyncio.Event()
        self._fon: set[asyncio.Task] = set()
        self._tayyor_edi = False
        self.halqa = asyncio.new_event_loop()
        self._ip = threading.Thread(target=self.halqa.run_forever, name="telegram", daemon=True)

    # --- ishga tushirish
    def boshla(self):
        self._ip.start()
        self.bajar(self._boshla())

    async def _boshla(self):
        self.yuklovchi.boshla()
        await self.aloqa.boshla()
        self.fonda(self._xabarchi())

    def yop(self):
        self.bajar(self._yop(), 20)
        self.halqa.call_soon_threadsafe(self.halqa.stop)
        self._ip.join(10)
        self.halqa.close()
        self.baza.yop()
        self.rasmlar.yop()

    async def _yop(self):
        await self.yuklovchi.yop()
        await self.manba.yop()
        await self.aloqa.yop()
        for ish in self._fon:
            ish.cancel()
        if self._fon:
            await asyncio.wait(self._fon)

    def bajar(self, ish, muddat=None):
        """Boshqa ipdan: ishni Telegram ipida bajarib, natijasini kutadi."""
        return asyncio.run_coroutine_threadsafe(ish, self.halqa).result(muddat)

    def fonda(self, ish):
        ish = asyncio.create_task(ish)
        self._fon.add(ish)

        def tugadi(f):
            self._fon.discard(f)
            if not f.cancelled() and (e := f.exception()):
                jurnal.warning("Fondagi ish bajarilmadi: %s: %s", type(e).__name__, e)
        ish.add_done_callback(tugadi)

    # --- o'zgarishlar haqida xabar (yuklovchi boshqa ipdan ham chaqirishi mumkin)
    def _belgila(self):
        if not self.halqa.is_closed():
            self.halqa.call_soon_threadsafe(self._ozgardi.set)

    def _aloqa_ozgardi(self):
        tayyor = self.aloqa.bosqich == "tayyor"
        if tayyor and not self._tayyor_edi:
            self.fonda(self._kanallarni_ol())
        self._tayyor_edi = tayyor
        self._belgila()

    def _katalog_ozgardi(self):
        self._katalog_n += 1
        self._belgila()

    def _yuklash_ozgardi(self):
        self._yuklash_n += 1
        self._belgila()

    def _rasm_keldi(self, kanal, post):
        self.rasm_n += 1
        self._rasm_xabarlari.append((self.rasm_n, kanal, post))
        self._belgila()

    def rasm_xabarlari(self, dan=0) -> list:
        return [[kanal, post] for n, kanal, post in list(self._rasm_xabarlari) if n > dan]

    async def _kanallarni_ol(self):
        try:
            await self.manba.kanallarni_yangila()
        except (KirishKerak, YuklabBolmaydi, errors.RPCError) as e:
            jurnal.warning("Kanallar ro'yxati olinmadi: %s", type(e).__name__)

    async def holat(self) -> dict:
        a, m = self.aloqa, self.manba
        return dict(
            bosqich=a.bosqich, xabar=a.xabar, qr=_qr_rasmi(a.qr) if a.qr else "", ism=a.ism, ulangan=a.ulangan(),
            hisob=self.baza.sozlama("hisob") is not None,
            kutish=a.kutish_tugashi, kanallar=self.baza.kanallar_soni(), oqish=m.oqilmoqda(), umumiy=m.umumiy,
            sanoq=self.baza.yuklash_soni(), faol=self.yuklovchi.faol(),
            katalog=self._katalog_n, yuklash=self._yuklash_n)

    async def _xabarchi(self):
        """Holat o'zgarganda (yuklash paytida har yarim soniyada) oynalarga xabar beradi."""
        while True:
            try:
                async with asyncio.timeout(0.5 if self.yuklovchi.faol() else None):
                    await self._ozgardi.wait()
            except TimeoutError:
                pass
            self._ozgardi.clear()
            holat = await self.holat()
            with self.xabar:
                self.oxirgi_holat = holat
                self.holat_n += 1
                self.xabar.notify_all()
            await asyncio.sleep(0.15)

    def band(self) -> bool:
        """Oyna yopilsa ham tugatilishi kerak bo'lgan yuklash bormi."""
        return self.aloqa.tayyor.is_set() and bool(self.baza.yuklash_soni().keys() & {"yuklanmoqda", "navbat"})

    async def chiq(self):
        """Hisobdan chiqish: avval barcha ishlar to'xtaydi, keyin seans yopiladi."""
        await self.yuklovchi.bekor()
        await self.manba.toxtat()
        await self.aloqa.chiq()
        self._katalog_ozgardi()
        self._yuklash_ozgardi()
