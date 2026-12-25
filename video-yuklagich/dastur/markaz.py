"""Fayl bo'laklarini Telegram'ning o'sha fayl turgan ma'lumot markazidan (DC) olish.

Ro'yxat va kirish so'rovlari asosiy ulanishda qoladi, shuning uchun yuklash paytida ham oyna tez javob beradi.
"""
import asyncio
import contextlib
import copy
import time

from telethon.network import MTProtoSender
from telethon.network.connection import ConnectionTcpFull
from telethon.tl import functions
from telethon.tl.alltlobjects import LAYER


class _Quvur(ConnectionTcpFull):
    """Oxirgi bayt qachon kelganini eslab qoladi: sekin internet bilan o'lik ulanish shundan ajratiladi."""
    oxirgi = 0.0

    async def _connect(self, timeout=None, ssl=None):
        await super()._connect(timeout=timeout, ssl=ssl)
        qabul, self.oxirgi = self._reader.feed_data, time.monotonic()

        def feed_data(baytlar):
            self.oxirgi = time.monotonic()
            qabul(baytlar)
        self._reader.feed_data = feed_data

    def uz(self):
        if self._writer:
            self._writer.transport.abort()


class _Yol:
    """Bitta ulanish va unda javob kutayotgan so'rovlar soni."""
    sender: MTProtoSender | None = None
    kutayotgan = 0

    def tirik(self):
        return bool(self.sender and self.sender.is_connected() and not self.sender._reconnecting)


def _oqilgan(f):
    """Hech kim kutmayotgan xato jurnalni "never retrieved" yozuvlari bilan to'ldirmasin."""
    f.cancelled() or f.exception()


class Markaz:
    YOLLAR = 2

    def __init__(self, aloqa, dc: int, kutish: float):
        self.client = aloqa.client
        self._sora, self.dc, self.kutish = aloqa.sora, dc, kutish
        self._uy = dc == self.client.session.dc_id
        self._kalit = self.client.session.auth_key if self._uy else None
        self._yollar = [_Yol() for _ in range(self.YOLLAR)]
        self._qulf = asyncio.Lock()

    async def sora(self, sorov):
        """Bitta so'rov. Ulanish uzilsa yoki qotib qolsa ConnectionError/TimeoutError beradi."""
        yol = min(self._yollar, key=lambda y: y.kutayotgan)
        yol.kutayotgan += 1
        try:
            if not yol.tirik():
                async with self._qulf:
                    if not yol.tirik():
                        yol.sender = await self._och()
            return await self._javob(yol.sender, sorov)
        finally:
            yol.kutayotgan -= 1

    async def _och(self):
        ruxsat = None
        if not self._kalit:
            ruxsat = await self._sora(functions.auth.ExportAuthorizationRequest(self.dc))
        c = self.client
        sender = MTProtoSender(self._kalit, loggers=c._log, retries=0, delay=0, auto_reconnect=False,
                               connect_timeout=10)
        try:
            async with asyncio.timeout(self.kutish):
                manzil = await c._get_dc(self.dc)
                await sender.connect(_Quvur(manzil.ip_address, manzil.port, manzil.id, loggers=c._log))
                sender._disconnected.add_done_callback(_oqilgan)
                tanishuv = copy.copy(c._init_request)
                if ruxsat:
                    tanishuv.query = functions.auth.ImportAuthorizationRequest(ruxsat.id, ruxsat.bytes)
                else:
                    tanishuv.query = functions.help.GetConfigRequest()
                    tanishuv = functions.InvokeWithoutUpdatesRequest(tanishuv)
                await self._javob(sender, functions.InvokeWithLayerRequest(LAYER, tanishuv))
        except BaseException:
            await sender.disconnect()
            raise
        self._kalit = sender.auth_key
        return sender

    async def _javob(self, sender, sorov):
        quvur, uzildi, boshi = sender._connection, sender._disconnected, time.monotonic()
        javob = sender.send(sorov)
        javob.add_done_callback(_oqilgan)
        while not javob.done():
            if uzildi.done():
                raise ConnectionError("fayl ulanishi uzildi")
            jim = time.monotonic() - max(boshi, quvur.oxirgi)
            if jim >= self.kutish:
                quvur.uz()
                raise ConnectionError("Telegram javob bermay qoldi")
            await asyncio.wait({javob, uzildi}, timeout=self.kutish - jim, return_when=asyncio.FIRST_COMPLETED)
        if javob.cancelled():
            raise ConnectionError("fayl ulanishi uzildi")
        return javob.result()

    async def kalitni_unut(self):
        """Markaz ruxsatni tanimadi: keyingi safar ruxsat qaytadan olinadi."""
        if not self._uy:
            self._kalit = None
        await self.yop()

    async def yop(self):
        for yol in self._yollar:
            sender, yol.sender = yol.sender, None
            if sender:
                with contextlib.suppress(Exception):
                    await sender.disconnect()
