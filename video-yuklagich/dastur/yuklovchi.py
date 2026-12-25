"""Yuklash navbati: bir vaqtda bir nechta video, uzilgan joyidan davom etish, pauza."""
import asyncio
import collections
import contextlib
import errno
import logging
import os
import shutil
import time
from pathlib import Path

from telethon import errors

from . import matn
from .aloqa import KirishKerak, xato_matni
from .manba import BLOK, YuklabBolmaydi

jurnal = logging.getLogger("dastur.yuklovchi")

MB = 1024 * 1024
_YOL_CHEGARASI = 245        # Windows'da to'liq yo'l 260 belgidan oshmasligi kerak


def _yoz(f, baytlar):
    qoldiq = memoryview(baytlar)
    while qoldiq:
        qoldiq = qoldiq[f.write(qoldiq):]


async def _ipda(ish, *a):
    """Disk sekin bo'lsa ham oyna qotmasin: alohida ipda bajaradi. Bekor qilinsa ham ish oxirigacha kutiladi."""
    f = asyncio.get_running_loop().run_in_executor(None, ish, *a)
    try:
        return await asyncio.shield(f)
    except asyncio.CancelledError:
        await asyncio.wait({f})
        f.exception()
        raise


def claudeda(yol) -> str | None:
    """Claude xotirasida saqlangan videoning u yerdagi raqami."""
    return yol.removeprefix("claude:") if yol and yol.startswith("claude:") else None


def _disk_xatosi(e: OSError, papka) -> str:
    if e.errno == errno.ENOSPC or getattr(e, "winerror", None) in (39, 112):
        return "Diskda joy tugadi. Joy bo'shatib, davom ettirish tugmasini bosing."
    return f"\"{papka}\" papkasiga yozib bo'lmadi ({e.strerror or e}). Sozlamalardan boshqa papka tanlang."


class _Faol:
    """Hozir yuklanayotgan video: qancha yuklangani va tezligi."""

    def __init__(self, y):
        self.done, self.size = y["done"], y["size"]
        self.ish: asyncio.Task | None = None
        self._olchov = collections.deque()

    def keldi(self, bayt):
        self.done += bayt
        self._olchov.append((time.monotonic(), bayt))

    def tezlik(self) -> float:
        """Oxirgi 5 soniyadagi o'rtacha tezlik, bayt/soniya."""
        hozir = time.monotonic()
        while self._olchov and hozir - self._olchov[0][0] > 5:
            self._olchov.popleft()
        return sum(b for _, b in self._olchov) / max(1.0, hozir - self._olchov[0][0]) if self._olchov else 0.0


class Yuklovchi:
    BIRGA = 2           # bir vaqtda yuklanadigan videolar
    OQIM = 4            # har bir video uchun parallel so'raladigan bo'laklar
    SAQLASH = 5         # soniya: diskka yetib borgani shuncha vaqtda bir tasdiqlanadi

    def __init__(self, aloqa, manba, baza, standart_papka, ozgardi=lambda: None, uxlatma=lambda band: None,
                 bulut=None):
        self.aloqa, self.manba, self.baza, self.standart_papka = aloqa, manba, baza, Path(standart_papka)
        self.bulut = bulut          # Claude xotirasi: unga sig'adigan videolar diskka tushmaydi
        self._ozgardi, self._uxlatma = ozgardi, uxlatma
        self._faol: dict[int, _Faol] = {}
        self._uygot = asyncio.Event()
        self._navbatchi_ish: asyncio.Task | None = None

    def boshla(self):
        self._halqa = asyncio.get_running_loop()
        self._navbatchi_ish = asyncio.create_task(self._navbatchi())

    async def yop(self):
        if self._navbatchi_ish:
            self._navbatchi_ish.cancel()
            await asyncio.wait({self._navbatchi_ish})
        await self._ishlarni_toxtat(list(self._faol))

    # --- papka va nomlar
    def papka(self) -> Path:
        return Path(self.baza.sozlama("papka") or self.standart_papka)

    @staticmethod
    def kanal_papkasi(papka, kanal) -> Path:
        return Path(papka) / matn.papka_nomi(kanal)

    @staticmethod
    def fayl_nomi(papka, post, nom, kengaytma) -> str:
        joy = _YOL_CHEGARASI - len(str(papka)) - len(f"/{post} -  (2){kengaytma}")
        return matn.fayl_nomi(post, nom, kengaytma, max(10, min(80, joy)))

    # --- boshqaruv
    def qosh(self, juftlar) -> dict:
        """Videolarni navbatga qo'shadi. Oldin yuklangan, lekin diskdan o'chirilgan bo'lsa qayta yuklanadi."""
        for kanal, post in juftlar:
            v = self.baza.video(kanal, post)
            if v and v["state"] == "tayyor" and not claudeda(v["path"]) and not os.path.exists(v["path"]):
                self.baza.yuklashni_ochir(v["download_id"])
        natija = self.baza.navbatga(juftlar)
        self._uygotish()
        return natija

    def davom(self, idlar=None):
        """To'xtatilgan yoki xato bo'lganlarni yana navbatga qaytaradi."""
        self.baza.yuklashlarni_otkaz(("toxtatildi", "xato"), "navbat", idlar)
        self._uygotish()

    async def toxtatib_tur(self, idlar=None):
        self.baza.yuklashlarni_otkaz(("navbat", "yuklanmoqda"), "toxtatildi", idlar)
        await self._ishlarni_toxtat(list(self._faol) if idlar is None else idlar)
        self._ozgardi()

    async def bekor(self, idlar=None):
        """Navbatdan oladi va yarim yuklangan faylni o'chiradi. Tayyor fayllarga tegmaydi."""
        if idlar is None:
            idlar = [y["id"] for y in self.baza.yuklashlar() if y["state"] != "tayyor"]
        await self._ishlarni_toxtat(idlar)
        for id in idlar:
            y = self.baza.yuklash(id)
            if y:
                self._qismni_ochir(y["path"])
                self.baza.yuklashni_ochir(id)
        self._ozgardi()

    def faol(self) -> dict[int, dict]:
        return {id: dict(done=f.done, size=f.size, tezlik=f.tezlik()) for id, f in self._faol.items()}

    def oqim(self) -> int:
        """Oynada video ko'rilayotgan bo'lsa, yuklash internetni unga bo'shatib beradi."""
        return 1 if self.manba.korilmoqda() else self.OQIM

    def _uygotish(self):
        self._halqa.call_soon_threadsafe(self._uygot.set)
        self._ozgardi()

    async def _ishlarni_toxtat(self, idlar):
        ishlar = {self._faol[i].ish for i in idlar if i in self._faol}
        for ish in ishlar:
            ish.cancel()
        if ishlar:
            await asyncio.wait(ishlar)

    @staticmethod
    def _qismni_ochir(yol):
        if yol and yol.endswith(".part"):
            with contextlib.suppress(OSError):
                os.unlink(yol)

    # --- ish
    async def _navbatchi(self):
        while True:
            self._uygot.clear()
            await self.aloqa.tayyor.wait()
            while len(self._faol) < self.BIRGA and (y := self.baza.navbatdagi()):
                if not self._faol:
                    self._uxlatma(True)
                f = self._faol[y["id"]] = _Faol(y)
                self.baza.yuklash_holati(y["id"], state="yuklanmoqda", error=None)
                f.ish = asyncio.create_task(self._bajar(y, f))
            self._ozgardi()
            await self._uygot.wait()

    async def _bajar(self, y, f):
        id, xato = y["id"], None
        try:
            yol = await self._yukla(y, f)
            self.baza.yuklash_holati(id, state="tayyor", path=str(yol), done=f.size, finished_at=time.time())
        except KirishKerak:
            self.baza.yuklash_holati(id, state="navbat")        # qayta kirilgach o'zi davom etadi
        except YuklabBolmaydi as e:
            xato = str(e)
        except (errors.RPCError, ConnectionError, TimeoutError) as e:
            xato = xato_matni(e)
        except OSError as e:
            xato = _disk_xatosi(e, self.papka())
        except Exception as e:
            jurnal.exception("Yuklashda kutilmagan xato")
            xato = f"Kutilmagan xato: {type(e).__name__}"
        finally:
            del self._faol[id]
            if not self._faol:
                self._uxlatma(False)
            self._uygot.set()
        if xato:
            jurnal.warning("Yuklanmadi: %s", xato)
            self.baza.yuklash_holati(id, state="xato", error=xato)
        self._ozgardi()

    async def _yukla(self, y, f) -> Path:
        h = await self.manba.hujjat(y["channel_id"], y["message_id"])       # ruxsat va fayl yangidan tekshiriladi
        v = self.baza.video(y["channel_id"], y["message_id"])
        f.size = h.hajm
        if self.bulut and self.bulut.sigadi(v["mime"], h.hajm):
            return await self._bulutga(h, v, f)
        qism = Path(y["path"]) if y["path"] else None
        if qism and qism.name != f"{h.id}.part":        # postdagi video almashtirilgan
            self._qismni_ochir(y["path"])
            qism = None
        if qism is None:
            papka = self.kanal_papkasi(self.papka(), v["channel_title"])
            await _ipda(lambda: papka.mkdir(parents=True, exist_ok=True))
            bor = papka / self.fayl_nomi(papka, h.post, v["title"], v["ext"])
            if bor.is_file() and bor.stat().st_size == h.hajm:
                return bor                              # shu video oldin yuklangan
            qism, f.done = papka / f"{h.id}.part", 0
        await self._yozib_ol(y["id"], h, qism, f)
        return await self._nomla(qism, self.fayl_nomi(qism.parent, h.post, v["title"], v["ext"]))

    async def _bloklar(self, h, boshi=0):
        """Faylning bo'laklari ketma-ket, bir nechtasi oldindan so'ralgan holda."""
        kutilmoqda, keyingi = collections.deque(), boshi
        try:
            while kutilmoqda or keyingi < h.bolaklar:
                while keyingi < h.bolaklar and len(kutilmoqda) < self.oqim():
                    kutilmoqda.append(asyncio.create_task(self.manba.blok(h, keyingi)))
                    keyingi += 1
                baytlar = await kutilmoqda[0]
                kutilmoqda.popleft()
                yield baytlar
        finally:
            for ish in kutilmoqda:
                ish.cancel()

    async def _bulutga(self, h, v, f) -> str:
        f.done = 0
        self._ozgardi()
        video = bytearray()
        async with contextlib.aclosing(self._bloklar(h)) as bloklar:
            async for baytlar in bloklar:
                video += baytlar
                f.keldi(len(baytlar))
        return "claude:" + await self.bulut.saqla(v["mime"], bytes(video))

    async def _yozib_ol(self, id, h, qism, f):
        await _ipda(lambda: qism.parent.mkdir(parents=True, exist_ok=True))
        f.done = min(f.done, qism.stat().st_size if qism.exists() else 0) // BLOK * BLOK
        kerak, bor = h.hajm - f.done, (await _ipda(shutil.disk_usage, qism.parent)).free
        if kerak + 100 * MB > bor:
            raise YuklabBolmaydi(f"Diskda joy yetmaydi: {matn.hajm(kerak)} kerak, {matn.hajm(bor)} bo'sh.")
        self.baza.yuklash_holati(id, path=str(qism), done=f.done)
        self._ozgardi()

        fayl = open(qism, "r+b" if qism.exists() else "wb", buffering=0)
        saqlandi = time.monotonic()
        try:
            fayl.truncate(f.done)
            fayl.seek(f.done)
            async with contextlib.aclosing(self._bloklar(h, f.done // BLOK)) as bloklar:
                async for baytlar in bloklar:
                    def yoz(baytlar=baytlar):       # pauza yozish paytida bosilsa ham hisob faylga mos qoladi
                        _yoz(fayl, baytlar)
                        f.keldi(len(baytlar))
                    await _ipda(yoz)
                    if time.monotonic() - saqlandi > self.SAQLASH:
                        await _ipda(os.fsync, fayl.fileno())
                        self.baza.yuklash_holati(id, done=f.done)
                        saqlandi = time.monotonic()
            await _ipda(os.fsync, fayl.fileno())
        finally:
            with contextlib.suppress(OSError):
                os.fsync(fayl.fileno())
                self.baza.yuklash_holati(id, done=f.done)
            fayl.close()

    async def _nomla(self, qism, nom) -> Path:
        asos, kengaytma = os.path.splitext(nom)
        urinish, n = 0, 1
        while True:
            yol = qism.with_name(nom if n == 1 else f"{asos} ({n}){kengaytma}")
            if yol.exists():
                n += 1
                continue
            try:
                os.rename(qism, yol)
                return yol
            except FileExistsError:
                n += 1
            except PermissionError:                     # antivirus yangi faylni tekshirayotgan bo'lishi mumkin
                urinish += 1
                if urinish > 20:
                    raise
                await asyncio.sleep(0.5)
