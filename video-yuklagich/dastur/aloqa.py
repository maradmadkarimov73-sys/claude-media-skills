"""Telegram hisobiga kirish va aloqani ushlab turish (Telethon, foydalanuvchi hisobi).

Bosqichlar: kalit -> ulanish -> qr (yoki telefon -> kod) -> parol -> tayyor
"""
import asyncio
import base64
import contextlib
import logging
import re
import time

from telethon import TelegramClient, errors, events, utils
from telethon.errors.common import AuthKeyNotFound
from telethon.tl import functions, types

from . import VERSIYA
from .markaz import Markaz

jurnal = logging.getLogger("dastur.aloqa")

_KALIT_XATO = (errors.ApiIdInvalidError, errors.ConnectionApiIdInvalidError, errors.ApiIdPublishedFloodError)
_TARMOQ_XATO = (ConnectionError, OSError, TimeoutError, asyncio.IncompleteReadError)
_XABARLAR = {
    errors.PhoneNumberInvalidError: "Telefon raqami noto'g'ri. Davlat kodi bilan yozing: +998 90 123 45 67",
    errors.PhoneNumberUnoccupiedError: "Bu raqamga Telegram hisobi ochilmagan.",
    errors.PhoneNumberBannedError: "Telegram bu raqamni bloklagan.",
    errors.PhoneNumberFloodError: "Bu raqamga juda ko'p kod so'raldi. Bir necha soatdan keyin urinib ko'ring.",
    errors.PhonePasswordFloodError: "Juda ko'p urinish bo'ldi. Bir necha soatdan keyin urinib ko'ring.",
    errors.PhoneCodeInvalidError: "Kod noto'g'ri. Telegram'dan kelgan oxirgi kodni yozing.",
    errors.PhoneCodeEmptyError: "Kodni yozing.",
    errors.PhoneCodeExpiredError: "Kodning muddati o'tdi. Orqaga qaytib, yangi kod so'rang.",
    errors.PasswordHashInvalidError: "Parol noto'g'ri. Katta-kichik harflarga e'tibor bering.",
}


class KirishKerak(Exception):
    """Hisobga kirilmagan yoki seans yopilgan."""


def vaqt_matni(soniya: float) -> str:
    daqiqa = max(1, round(soniya / 60))
    return f"{daqiqa} daqiqa" if daqiqa < 90 else f"{round(daqiqa / 60)} soat"


def xato_matni(e: BaseException) -> str:
    if isinstance(e, (errors.FloodWaitError, errors.FloodPremiumWaitError)):
        return f"Telegram biroz kutishni so'radi. {vaqt_matni(e.seconds)}dan keyin urinib ko'ring."
    if isinstance(e, _TARMOQ_XATO):
        return "Telegram javob bermadi. Internetni tekshirib, qayta urinib ko'ring."
    return next((m for tur, m in _XABARLAR.items() if isinstance(e, tur)), f"Telegram xatosi: {e}")


class Aloqa:
    QR_MUDDAT = 25          # soniya: Telegram QR kodni taxminan 30 soniyada eskirtiradi
    JAVOB_KUTISH = 45       # shuncha vaqt javob kelmasa, ulanish qotgan deb almashtiriladi
    BLOK_KUTISH = 30        # fayl ulanishidan shuncha vaqt bitta ham bayt kelmasa, almashtiriladi

    def __init__(self, papka, baza, rasmlar, ozgardi=lambda: None):
        self.papka, self.baza, self.rasmlar, self._ozgardi = papka, baza, rasmlar, ozgardi
        self.client: TelegramClient | None = None
        self.bosqich, self.xabar, self.qr = "ulanish", "", ""
        self.ism = ""
        self.kutish_tugashi = 0.0       # Telegram "kuting" degan bo'lsa, qachongacha (Unix vaqti)
        self.tayyor = asyncio.Event()
        self._holat_xabari = asyncio.Event()    # har bir bosqich almashganda yangisi bilan almashtiriladi
        self._raqam = ""
        self._markazlar: dict[int, Markaz] = {}
        self._fon: asyncio.Task | None = None
        self._kuzatuv: asyncio.Task | None = None
        self._amal = asyncio.Lock()     # foydalanuvchi amallari navbat bilan bajariladi
        self._tiklash = asyncio.Lock()

    # --- umumiy
    def _holat(self, bosqich, xabar=""):
        self.bosqich, self.xabar = bosqich, xabar
        if bosqich != "qr":
            self.qr = ""
        if bosqich == "tayyor":
            self.tayyor.set()
        else:
            self.tayyor.clear()
            self.ism = ""
        self._holat_xabari.set()
        self._holat_xabari = asyncio.Event()
        self._ozgardi()

    async def boshla(self):
        self._kuzatuv = asyncio.create_task(self._kuzat())
        if self.baza.sozlama("api_id") and self.baza.sozlama("api_hash"):
            self._kirishni_boshla()
        else:
            self._holat("kalit")

    async def yop(self):
        await self._fonni_toxtat()
        if self._kuzatuv:
            self._kuzatuv.cancel()
        await self._uzil()

    async def _uzil(self):
        markazlar, self._markazlar = self._markazlar, {}
        for m in markazlar.values():
            await m.yop()
        if self.client:
            await self.client.disconnect()

    def _kirishni_boshla(self, xabar="", seans_yopiq=False):
        self._holat("ulanish", xabar)
        self._fon = asyncio.create_task(self._kir(xabar, seans_yopiq))

    async def _fonni_toxtat(self):
        if self._fon and self._fon is not asyncio.current_task():
            self._fon.cancel()
            await asyncio.wait({self._fon})

    def ulangan(self) -> bool:
        return bool(self.client and self.client._sender._transport_connected())

    async def _kuzat(self):
        """Oynadagi "internet yo'q" belgisi uchun."""
        oldingi = None
        while True:
            if (hozir := self.ulangan()) != oldingi:
                oldingi = hozir
                self._ozgardi()
            await asyncio.sleep(0.5)

    # --- ulanish
    @property
    def _seans(self):
        return self.papka / "hisob.session"

    def _yangi_client(self):
        self.client = TelegramClient(
            str(self._seans), self.baza.sozlama("api_id"), self.baza.sozlama("api_hash"),
            connection_retries=None, retry_delay=3, request_retries=3, raise_last_call_error=True,
            flood_sleep_threshold=0,            # kutishni sora() bajaradi va oynada ko'rsatadi
            receive_updates=not self._seans.exists(),       # yangilanish faqat QR bilan kirishda kerak
            device_model="Video yuklagich", system_version="Windows", app_version=VERSIYA,
            lang_code="uz", system_lang_code="uz")
        self.client.session.save_entities = False      # kirish faylida kanal va odamlarning nomlari yig'ilmasin

    async def _ulan(self):
        """Internet bo'lmasa kutadi; ulanib, javob kelmay qolsa qaytadan ulanadi."""
        c = self.client
        while True:
            ish = asyncio.create_task(c.connect())
            osilgan = time.monotonic()
            try:
                while not ish.done() and time.monotonic() - osilgan < self.JAVOB_KUTISH:
                    await asyncio.wait({ish}, timeout=1)
                    if not c._sender._transport_connected():
                        osilgan = time.monotonic()
                if ish.done() and not ish.cancelled():
                    return ish.result()
            finally:
                if not ish.done():
                    ish.cancel()
                    await asyncio.wait({ish})
            await c._disconnect()

    async def _qayta_ulan(self, yangilanish: bool):
        self.client._no_updates = not yangilanish
        await self.client._disconnect()
        await self._ulan()

    async def _javob(self, ish):
        """Javobni kutadi. Ulanish yopilsa, Telethon javobni "bekor qiladi": bu bizning ishimiz bekor bo'lgani emas."""
        ish = asyncio.ensure_future(ish)
        try:
            await asyncio.wait({ish}, timeout=self.JAVOB_KUTISH)
        finally:
            tugadi = ish.done()
            ish.cancel()
        if not tugadi:
            raise TimeoutError("javob kelmadi")
        if ish.cancelled():
            raise ConnectionError("ulanish yopildi")
        return ish.result()

    async def _seansni_ochir(self):
        await self._uzil()
        self.client = None
        for f in self.papka.glob("hisob.session*"):
            f.unlink(missing_ok=True)

    async def _kir(self, xabar, seans_yopiq):
        """Ulanadi; hisobga kirilmagan bo'lsa QR kod ko'rsatadi."""
        if seans_yopiq:
            await self._seansni_ochir()
        while True:
            try:
                await self._uzil()
                self._yangi_client()
                await self._ulan()
                if await self._javob(self.client.is_user_authorized()):
                    return await self._kirildi()
                return await self._qr_sikli(xabar)
            except _KALIT_XATO:
                self.baza.sozla(api_id=None, api_hash=None)
                await self._seansni_ochir()
                return self._holat("kalit", "Telegram bu kalitlarni qabul qilmadi: api_id yoki api_hash noto'g'ri "
                                            "ko'chirilgan. Ikkalasini qaytadan nusxalang.")
            except errors.SessionPasswordNeededError:
                return self._holat("parol")
            except (AuthKeyNotFound, errors.AuthKeyDuplicatedError):
                await self._seansni_ochir()
            except (errors.FloodWaitError, errors.FloodPremiumWaitError) as e:
                await self._kut(e.seconds)
            except (errors.RPCError, ValueError, *_TARMOQ_XATO) as e:
                jurnal.warning("Kirishda xato: %s: %s", type(e).__name__, e)
                await asyncio.sleep(3)

    async def _qr_sikli(self, xabar=""):
        c = self.client
        if c._no_updates:
            await self._qayta_ulan(True)
        tasdiq = asyncio.Event()

        async def keldi(_):
            tasdiq.set()

        c.add_event_handler(keldi, events.Raw(types.UpdateLoginToken))
        try:
            while True:
                tasdiq.clear()
                javob = await self._javob(c(functions.auth.ExportLoginTokenRequest(c.api_id, c.api_hash, [])))
                if isinstance(javob, types.auth.LoginTokenMigrateTo):
                    await self._javob(c._switch_dc(javob.dc_id))
                    javob = await self._javob(c(functions.auth.ImportLoginTokenRequest(javob.token)))
                if isinstance(javob, types.auth.LoginTokenSuccess):
                    await c._on_login(javob.authorization.user)
                    return await self._kirildi()
                self.qr = "tg://login?token=" + base64.urlsafe_b64encode(javob.token).decode().rstrip("=")
                self._holat("qr", xabar)
                with contextlib.suppress(TimeoutError):
                    async with asyncio.timeout(self.QR_MUDDAT):
                        await tasdiq.wait()
        finally:
            c.remove_event_handler(keldi)

    async def _kirildi(self):
        c = self.client
        if not c._no_updates:
            await self._qayta_ulan(False)
        men = await self._javob(c.get_me())
        if men is None:
            raise ConnectionError("hisob ma'lumoti kelmadi")
        if self.baza.sozlama("hisob") not in (None, men.id):
            self.baza.tozala()
            self.rasmlar.tozala()
        self.baza.sozla(hisob=men.id)
        self._holat("tayyor")
        self.ism = utils.get_display_name(men)
        self._ozgardi()

    # --- foydalanuvchi amallari
    async def kalit(self, api_id: str, api_hash: str):
        async with self._amal:
            raqam = re.search(r"(?<![\w])\d{4,12}(?![\w])", api_id)
            xesh = re.search(r"(?<![0-9a-z])[0-9a-f]{32}(?![0-9a-z])", api_hash.lower())
            if not raqam:
                return self._holat("kalit", "api_id faqat raqamlardan iborat bo'ladi, masalan 1234567.")
            if not xesh:
                return self._holat("kalit", "api_hash 32 ta harf va raqamdan iborat. Uni to'liq nusxalang.")
            await self._fonni_toxtat()
            self.baza.sozla(api_id=int(raqam[0]), api_hash=xesh[0])
            self._kirishni_boshla()

    async def kalit_oynasi(self):
        """Kalitlarni qaytadan kiritish."""
        async with self._amal:
            await self._fonni_toxtat()
            self._holat("kalit")

    async def telefon_oynasi(self):
        async with self._amal:
            await self._fonni_toxtat()
            self._holat("telefon")

    async def qr_oynasi(self):
        async with self._amal:
            await self._fonni_toxtat()
            self._kirishni_boshla()

    async def _bajar(self, ish, oyna):
        """Kirish amalini bajaradi; xato bo'lsa shu oynada tushunarli xabar ko'rsatadi."""
        try:
            await self._javob(ish)
            return True
        except errors.SessionPasswordNeededError:
            self._holat("parol")
        except (errors.RPCError, ValueError, *_TARMOQ_XATO) as e:
            jurnal.warning("Kirish amalida xato: %s", type(e).__name__)
            aniq = isinstance(e, tuple(_XABARLAR)) and not isinstance(e, errors.PhoneCodeExpiredError)
            if oyna in ("kod", "parol") and not aniq and await self._kirilganmi():
                return True
            self._holat(oyna, xato_matni(e))
        return False

    async def _kirilganmi(self) -> bool:
        """Telegram kirishni qabul qilgan, lekin javobi yetib kelmagan bo'lishi mumkin. Kod esa bir martalik."""
        with contextlib.suppress(errors.RPCError, ValueError, *_TARMOQ_XATO):
            await self._javob(self.client(functions.updates.GetStateRequest()))
            return True
        return False

    async def telefon(self, raqam: str):
        async with self._amal:
            raqam = re.sub(r"\D", "", raqam)
            if len(raqam) == 9:             # davlat kodisiz O'zbekiston raqami
                raqam = "998" + raqam
            if not 8 <= len(raqam) <= 15:
                return self._holat("telefon", _XABARLAR[errors.PhoneNumberInvalidError])
            self._raqam = "+" + raqam
            turi = None

            async def yubor():
                nonlocal turi
                self.client._phone_code_hash.clear()
                turi = (await self.client.send_code_request(self._raqam)).type
            if await self._bajar(yubor(), "telefon"):
                ilova = isinstance(turi, types.auth.SentCodeTypeApp)
                self._holat("kod", "Kod Telegram ilovangizga keldi (Telegram nomli suhbat)." if ilova
                            else "Kod SMS yoki qo'ng'iroq orqali keladi.")

    async def kod(self, kod: str):
        async with self._amal:
            if await self._bajar(self.client.sign_in(self._raqam, re.sub(r"\D", "", kod)), "kod"):
                await self._kirishni_tugat()

    async def parol(self, parol: str):
        async with self._amal:
            if not parol:
                return self._holat("parol", "Parolni yozing.")
            if await self._bajar(self.client.sign_in(password=parol), "parol"):
                await self._kirishni_tugat()

    async def _kirishni_tugat(self):
        try:
            await self._javob(self._kirildi())
        except (errors.RPCError, ValueError, *_TARMOQ_XATO):
            self._kirishni_boshla()         # Telegram kirishni qabul qilgan, faqat aloqa uzilgan: fonda davom etadi

    async def chiq(self):
        """Hisobdan chiqadi: seans, katalog va rasmlar o'chadi, yuklangan fayllar qoladi."""
        async with self._amal:
            self.tayyor.clear()
            await self._fonni_toxtat()
            xabar = ""
            try:
                async with asyncio.timeout(15):
                    await self.client(functions.auth.LogOutRequest())
            except (errors.RPCError, ValueError, *_TARMOQ_XATO):
                xabar = ("Internet yo'q edi. Telefoningizda Telegram > Sozlamalar > Qurilmalar bo'limidan "
                         "\"Video yuklagich\"ni o'chirib qo'ying.")
            await self._seansni_ochir()
            self.baza.tozala()
            self.rasmlar.tozala()
            self.baza.sozla(hisob=None)
            self._kirishni_boshla(xabar)

    # --- so'rovlar
    async def _kut(self, soniya):
        self.kutish_tugashi = max(self.kutish_tugashi, time.time() + soniya)
        self._ozgardi()
        await asyncio.sleep(soniya + 0.5)
        if time.time() >= self.kutish_tugashi:
            self.kutish_tugashi = 0.0
            self._ozgardi()

    async def _tayyorlik(self):
        """Ulanish bo'lguncha kutadi; hisobga kirish kerak bo'lsa kutmaydi, KirishKerak beradi."""
        while not self.tayyor.is_set():
            if self.bosqich != "ulanish":
                raise KirishKerak
            await self._holat_xabari.wait()

    async def sora(self, sorov):
        """So'rov yuboradi. Internet uzilsa, ulanish qotsa yoki Telegram kutishni so'rasa, o'zi davom ettiradi."""
        while True:
            await self._tayyorlik()
            c = self.client
            try:
                return await self._javob(c(sorov))
            except (errors.FloodWaitError, errors.FloodPremiumWaitError) as e:
                await self._kut(e.seconds)
            except (errors.UnauthorizedError, errors.AuthKeyDuplicatedError):
                self._seans_yopildi(c)
                raise KirishKerak from None
            except _TARMOQ_XATO:
                if c._sender._transport_connected():
                    c._sender._start_reconnect(TimeoutError())      # ochiq ko'rinadi, lekin javob yo'q
                elif not c.is_connected():
                    await self._tikla(c)
                await asyncio.sleep(0.2)

    async def fayl_sora(self, dc, sorov):
        """Faylga oid so'rovni o'sha fayl turgan markazga yuboradi; uzilish va kutishlarni o'zi hal qiladi."""
        nosozlik = 0
        while True:
            await self._tayyorlik()
            m = self._markazlar.get(dc)
            if m is None or m.client is not self.client:
                m = self._markazlar[dc] = Markaz(self, dc, self.BLOK_KUTISH)
            try:
                return await m.sora(sorov)
            except (errors.FloodWaitError, errors.FloodPremiumWaitError) as e:
                await self._kut(e.seconds)
            except (errors.UnauthorizedError, AuthKeyNotFound) as e:
                nosozlik += 1
                await m.kalitni_unut()
                await self.sora(functions.updates.GetStateRequest())    # seans yopilgan bo'lsa KirishKerak beradi
                if nosozlik > 3:
                    raise ConnectionError("fayl markazi ruxsatni qabul qilmadi") from e
            except (errors.ServerError, errors.TimedOutError):          # Telegram ichidagi vaqtinchalik nosozlik
                nosozlik += 1
                if nosozlik > 6:
                    raise
                await asyncio.sleep(min(2 ** nosozlik / 2, 15))
            except _TARMOQ_XATO:
                await asyncio.sleep(1)

    def _seans_yopildi(self, c):
        if self.client is c and self.bosqich == "tayyor":
            self._kirishni_boshla("Bu qurilmadagi seans yopilgan. Hisobingizga qayta kiring.", seans_yopiq=True)

    async def _tikla(self, c):
        async with self._tiklash:
            if self.client is not c or c.is_connected() or not self.tayyor.is_set():
                return
            try:
                await self._ulan()
                kirilgan = await self._javob(c.get_me()) is not None
            except AuthKeyNotFound:
                kirilgan = False
            except _TARMOQ_XATO:
                return
            if not kirilgan:
                self._seans_yopildi(c)
                raise KirishKerak
