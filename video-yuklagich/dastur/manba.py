"""Telegram'dan o'qish: kanallar, videolar ro'yxati, rasmlar va fayl bo'laklari."""
import asyncio
import collections
import logging
import time
from dataclasses import dataclass, field

from telethon import errors, utils
from telethon.tl import functions, types

from . import matn
from .aloqa import KirishKerak

jurnal = logging.getLogger("dastur.manba")

BLOK = 512 * 1024
_FILTRLAR = (types.InputMessagesFilterVideo, types.InputMessagesFilterDocument, types.InputMessagesFilterRoundVideo)
_VIDEO_EMAS = {types.DocumentAttributeAnimated, types.DocumentAttributeSticker, types.DocumentAttributeCustomEmoji}
_HAVOLA_ESKI = (errors.FileReferenceExpiredError, errors.FileReferenceInvalidError, errors.FileReferenceEmptyError,
                errors.FilerefUpgradeNeededError)
_KANAL_YOPIQ = (errors.ChannelPrivateError, errors.ChannelInvalidError, errors.UserNotParticipantError)
_ALBOM = 10     # Telegram albomida eng ko'pi bilan shuncha post bo'ladi


class YuklabBolmaydi(Exception):
    """Foydalanuvchiga ko'rsatiladigan tushunarli sabab."""


@dataclass(eq=False)
class Hujjat:
    """Bitta video fayl va uni so'rash uchun kerakli ma'lumotlar."""
    kanal: int
    post: int
    id: int
    access_hash: int
    havola: bytes       # Telegram vaqtincha beradigan ruxsat, eskirsa yangilanadi
    dc: int
    hajm: int
    mime: str
    qulf: asyncio.Lock = field(default_factory=asyncio.Lock, repr=False)

    @property
    def bolaklar(self) -> int:
        return -(-self.hajm // BLOK)


def video_malumoti(m, albom_izohi="") -> dict | None:
    """Postdagi video haqida katalog uchun ma'lumot; post video bo'lmasa None."""
    if not isinstance(m, types.Message) or not isinstance(m.media, types.MessageMediaDocument) or m.media.ttl_seconds:
        return None
    doc = m.media.document
    if not isinstance(doc, types.Document):
        return None
    attr = {type(a): a for a in doc.attributes}
    v, nom = attr.get(types.DocumentAttributeVideo), attr.get(types.DocumentAttributeFilename)
    nom = nom and nom.file_name
    if attr.keys() & _VIDEO_EMAS or not (v or doc.mime_type.startswith("video/") or matn.video_fayli(nom)):
        return None
    izoh = m.message or albom_izohi or ""
    return dict(
        message_id=m.id, title=matn.sarlavha(izoh, nom, m.id), caption=izoh, file_name=nom,
        ext=matn.kengaytma(doc.mime_type, nom), mime=doc.mime_type, duration=int(v.duration) if v else 0,
        size=doc.size, width=v.w if v else 0, height=v.h if v else 0, posted_at=int(m.date.timestamp()),
        protected=int(bool(m.noforwards)), doc_id=doc.id,
        preview=next((r.bytes for r in doc.thumbs or () if isinstance(r, types.PhotoStrippedSize)), None))


def _rasm(doc):
    """Oynaga yetarli eng kichik rasm (320 nuqtadan keng)."""
    rasmlar = [r for r in doc.thumbs or () if isinstance(r, (types.PhotoSize, types.PhotoSizeProgressive,
                                                             types.PhotoCachedSize))]
    yetarli = [r for r in rasmlar if r.w >= 320]
    return min(yetarli, key=lambda r: r.w) if yetarli else max(rasmlar, key=lambda r: r.w, default=None)


def _oqilgan(f):
    f.cancelled() or f.exception()


class Manba:
    SAHIFA_ORASI = 0.4      # soniya: ro'yxatni o'qishda sahifalar orasidagi tanaffus
    OLDINDAN = 3            # ko'rishda oldindan olinadigan bo'laklar
    KORISH_KESHI = 64       # ko'rishda xotirada turadigan bo'laklar (32 MB)

    def __init__(self, aloqa, baza, rasmlar, ozgardi=lambda: None, rasm_keldi=lambda kanal, post: None):
        self.aloqa, self.baza, self.rasmlar = aloqa, baza, rasmlar
        self.ozgardi, self.rasm_keldi = ozgardi, rasm_keldi
        self.umumiy: tuple[int, int] | None = None      # hammasini o'qish: (nechtasi, jami)
        self._umumiy_ish: asyncio.Task | None = None
        self._oqish: dict[int, asyncio.Task] = {}
        self._soni: dict[int, int] = {}
        self._tepa: dict[int, int] = {}                 # kanaldagi eng oxirgi post
        self._rasmsiz: set[int] = set()
        self._rasm_olinmoqda: set[tuple[int, int]] = set()
        self._rasm_navbati = asyncio.Semaphore(6)
        self._korilayotgan: Hujjat | None = None
        self._korish_qulfi = asyncio.Lock()
        self._bloklar: collections.OrderedDict[tuple[int, int], asyncio.Task] = collections.OrderedDict()
        self._oxirgi_korish = float("-inf")

    async def toxtat(self):
        """Hisobdan chiqish yoki yopilishdan oldin barcha ishlarni to'xtatadi."""
        ishlar = {i for i in (self._umumiy_ish, *self._oqish.values(), *self._bloklar.values()) if i and not i.done()}
        for ish in ishlar:
            ish.cancel()
        if ishlar:
            await asyncio.wait(ishlar)
        self._bloklar.clear()
        self._korilayotgan = None
        self._tepa.clear()

    yop = toxtat

    # --- kanallar
    async def kanallarni_yangila(self):
        """Foydalanuvchi a'zo bo'lgan barcha kanal va guruhlar, Telegram'dagi tartibda."""
        kanallar, korilgan = {}, set()
        sana, raqam, kimdan = None, 0, types.InputPeerEmpty()
        while True:
            r = await self.aloqa.sora(functions.messages.GetDialogsRequest(
                sana, raqam, kimdan, 100, 0, exclude_pinned=bool(korilgan)))
            kim = {utils.get_peer_id(x): x for x in (*r.users, *r.chats)
                   if not isinstance(x, (types.UserEmpty, types.ChatEmpty))}
            xabar = {(utils.get_peer_id(m.peer_id), m.id): m for m in r.messages
                     if not isinstance(m, types.MessageEmpty)}
            oldingi, oxirgi = len(korilgan), None
            for d in r.dialogs:
                if not isinstance(d, types.Dialog):
                    continue
                id = utils.get_peer_id(d.peer)
                korilgan.add(id)
                c = kim.get(id)
                if (id, d.top_message) in xabar and getattr(c, "access_hash", 0) is not None:
                    oxirgi = xabar[id, d.top_message], c
                if isinstance(c, types.Channel) and c.access_hash and not c.left and not c.monoforum:
                    ochiq = c.username or next((u.username for u in c.usernames or () if u.active), None)
                    kanallar.setdefault(c.id, dict(
                        id=c.id, title=c.title, access_hash=c.access_hash, username=ochiq,
                        protected=int(bool(c.noforwards)), is_group=int(not c.broadcast), position=len(kanallar)))
                    self._tepa[c.id] = d.top_message
            if not isinstance(r, types.messages.DialogsSlice) or not oxirgi or len(korilgan) == oldingi:
                break
            sana, raqam = oxirgi[0].date, oxirgi[0].id
            kimdan = utils.get_input_peer(oxirgi[1], check_hash=False)
        self.baza.kanallarni_saqla(list(kanallar.values()))
        self.ozgardi()

    async def _kanaldan(self, kanal, sorov, *a, **kw):
        """Kanalga so'rov yuboradi va yo'l-yo'lakay a'zolik hamda himoya belgisini yangilab boradi."""
        k = self.baza.kanal(kanal)
        if k is None:
            raise YuklabBolmaydi("Bu kanal ro'yxatda yo'q.")
        try:
            r = await self.aloqa.sora(sorov(types.InputPeerChannel(kanal, k["access_hash"]), *a, **kw))
        except _KANAL_YOPIQ:
            self.baza.kanal_holati(kanal, member=0)
            self.ozgardi()
            raise YuklabBolmaydi("Siz endi bu kanalning a'zosi emassiz.") from None
        c = next((c for c in r.chats if c.id == kanal and isinstance(c, types.Channel)), None)
        if c and int(bool(c.noforwards)) != k["protected"]:
            self.baza.kanal_holati(kanal, protected=int(bool(c.noforwards)))
        return r.messages

    async def _xabarlar(self, kanal, postlar):
        return await self._kanaldan(kanal, functions.channels.GetMessagesRequest,
                                    [types.InputMessageID(p) for p in postlar])

    # --- videolar ro'yxati
    def oqi(self, kanal, toliq=False) -> asyncio.Task:
        """Kanaldagi yangi videolarni (toliq=True bo'lsa hammasini) katalogga o'qiydi."""
        ish = self._oqish.get(kanal)
        if ish is None:
            ish = self._oqish[kanal] = asyncio.create_task(self._oqi(kanal, toliq))
            self._soni[kanal] = 0

            def tugadi(f):
                del self._oqish[kanal], self._soni[kanal]
                _oqilgan(f)
                self.ozgardi()
            ish.add_done_callback(tugadi)
            self.ozgardi()
        return ish

    def oqilmoqda(self) -> dict[int, int]:
        """O'qilayotgan kanallar va ularda hozirgacha topilgan videolar soni."""
        return dict(self._soni)

    async def _oqi(self, kanal, toliq):
        # Chegara o'qishdan OLDIN olinadi: o'qish paytida kelgan postlar keyingi safarga qoladi, yo'qolmaydi.
        tepa = await self._kanaldan(kanal, functions.messages.GetHistoryRequest, 0, None, 0, 1, 0, 0, 0)
        tepa = tepa[0].id if tepa else 0
        chegara = 0 if toliq else self.baza.kanal(kanal)["last_id"]
        bor, topildi = self.baza.postlar(kanal), set()
        if tepa > chegara:
            for filtr in _FILTRLAR:
                await self._filtrni_oqi(kanal, filtr(), chegara, tepa, topildi)
        if toliq:
            self.baza.ochirildi(kanal, [p for p in bor - topildi if p <= tepa])
        self.baza.kanal_holati(kanal, last_id=max(tepa, chegara), synced_at=time.time())

    async def _filtrni_oqi(self, kanal, filtr, chegara, tepa, topildi):
        dan, limit = 0, min(100, tepa - chegara + 5)
        while True:
            xabarlar = await self._kanaldan(kanal, functions.messages.SearchRequest, "", filtr, None, None, dan, 0,
                                            limit, 0, 0, 0)
            yangi = [m for m in xabarlar if m.id > chegara]
            izohlar = await self._albom_izohlari(kanal, yangi)
            videolar = [v for m in yangi if (v := video_malumoti(m, izohlar.get(getattr(m, "grouped_id", None))))]
            if videolar:
                self.baza.videolarni_saqla(kanal, videolar)
                topildi.update(v["message_id"] for v in videolar)
                self._soni[kanal] = len(topildi)
                self.ozgardi()
            # Telegram ba'zan so'ralganidan kam qaytaradi, shuning uchun faqat bo'sh sahifa ro'yxat tugaganini bildiradi
            if len(yangi) < len(xabarlar) or not xabarlar or xabarlar[-1].id <= chegara + 1:
                return
            dan = xabarlar[-1].id
            await asyncio.sleep(self.SAHIFA_ORASI)

    async def _albom_izohlari(self, kanal, xabarlar) -> dict[int, str]:
        """Albomda izoh faqat bitta qismida (ko'pincha rasmda) turadi; izohsiz videolar uchun o'sha izoh topiladi."""
        izoh = {m.grouped_id: m.message for m in xabarlar if isinstance(m, types.Message) and m.grouped_id and m.message}
        yetim = collections.defaultdict(list)
        for m in xabarlar:
            if isinstance(m, types.Message) and m.grouped_id and m.grouped_id not in izoh and video_malumoti(m):
                yetim[m.grouped_id].append(m.id)
        bor = {m.id for m in xabarlar}
        qoshni = sorted({p for idlar in yetim.values()
                         for p in range(max(1, max(idlar) - _ALBOM + 1), min(idlar) + _ALBOM)} - bor)
        for i in range(0, len(qoshni), 100):
            for m in await self._xabarlar(kanal, qoshni[i:i + 100]):
                if isinstance(m, types.Message) and m.grouped_id in yetim and m.message:
                    izoh[m.grouped_id] = m.message
        return izoh

    def hammasini_oqi(self, ochiqlari_ham=False) -> asyncio.Task:
        """Yangi posti bor barcha yopiq kanallarni navbat bilan o'qiydi."""
        if self._umumiy_ish is None or self._umumiy_ish.done():
            self._umumiy_ish = asyncio.create_task(self._hammasini_oqi(ochiqlari_ham))
            self._umumiy_ish.add_done_callback(_oqilgan)
        return self._umumiy_ish

    def oqishni_toxtat(self):
        if self._umumiy_ish:
            self._umumiy_ish.cancel()

    async def _hammasini_oqi(self, ochiqlari_ham):
        try:
            await self.kanallarni_yangila()
            navbat = [k["id"] for k in self.baza.kanallar()
                      if (ochiqlari_ham or not k["username"]) and self._tepa.get(k["id"], 0) > k["last_id"]]
            for n, kanal in enumerate(navbat):
                self.umumiy = n, len(navbat)
                self.ozgardi()
                try:
                    await self.oqi(kanal)
                except (YuklabBolmaydi, errors.RPCError) as e:
                    jurnal.warning("Kanal o'qilmadi: %s", type(e).__name__)
                await asyncio.sleep(self.SAHIFA_ORASI)
        finally:
            self.umumiy = None
            self.ozgardi()

    async def havolani_och(self, havola) -> tuple[int, int | None]:
        """t.me havolasidagi kanal va postni katalogdan topadi, kerak bo'lsa Telegram'dan o'qiydi."""
        kimlik, post = matn.havola(havola) or (None, None)
        if kimlik is None:
            raise YuklabBolmaydi("Bu Telegram havolasi emas. Namuna: https://t.me/c/1234567890/15")
        if kimlik == "taklif":
            raise YuklabBolmaydi("Bu taklif havolasi. Avval uni Telegram'da ochib, kanalga qo'shiling, "
                                 "keyin bu yerda ro'yxatni yangilang.")

        def top():
            return next((k["id"] for k in self.baza.kanallar()
                         if k["id"] == kimlik or (k["username"] or "").lower() == str(kimlik).lower()), None)
        kanal = top()
        if kanal is None:
            await self.kanallarni_yangila()
            kanal = top()
        if kanal is None:
            raise YuklabBolmaydi("Bu kanalning a'zosi emassiz. Avval Telegram'da unga qo'shiling.")
        if post and post not in self.baza.postlar(kanal):
            await self._post(kanal, post)
        return kanal, post

    # --- fayl
    async def _post(self, kanal, post):
        """Postni Telegram'dan yangidan oladi va katalogdagi nusxasini yangilaydi."""
        m = next(iter(await self._xabarlar(kanal, [post])), None)
        eski = self.baza.video(kanal, post)
        albom = getattr(m, "grouped_id", None)
        izohlar = {albom: eski["caption"]} if eski else await self._albom_izohlari(kanal, [m] if m else [])
        v = video_malumoti(m, izohlar.get(albom))
        if v is None:
            self.baza.ochirildi(kanal, [post])
            self.ozgardi()
            raise YuklabBolmaydi("Bu postda video yo'q." if isinstance(m, types.Message)
                                 else "Bu post kanaldan o'chirilgan.")
        self.baza.videolarni_saqla(kanal, [v])
        return m

    async def hujjat(self, kanal, post) -> Hujjat:
        """Videoni yuklash uchun ma'lumot. Egasi saqlashni taqiqlagan bo'lsa bermaydi."""
        doc = (await self._post(kanal, post)).media.document
        if self.baza.video(kanal, post)["protected"]:
            raise YuklabBolmaydi("Kanal egasi bu videoni saqlashni taqiqlagan. Uni Telegram ilovasida ko'rish mumkin.")
        return Hujjat(kanal, post, doc.id, doc.access_hash, doc.file_reference, doc.dc_id, doc.size, doc.mime_type)

    async def _havolani_yangila(self, h, eski):
        async with h.qulf:
            if h.havola != eski:
                return                                      # boshqa bo'lak yangilab bo'ldi
            yangi = await self.hujjat(h.kanal, h.post)      # himoya belgisi ham qayta tekshiriladi
            if yangi.id != h.id:
                raise YuklabBolmaydi("Bu postdagi video almashtirilgan. Qaytadan yuklang.")
            h.havola, h.access_hash, h.dc = yangi.havola, yangi.access_hash, yangi.dc

    async def blok(self, h: Hujjat, i: int) -> bytes:
        """Faylning i-bo'lagi (oxirgisidan boshqa hammasi BLOK uzunligida)."""
        kutilgan = min(BLOK, h.hajm - i * BLOK)
        for _ in range(8):
            havola = h.havola
            joy = types.InputDocumentFileLocation(h.id, h.access_hash, havola, "")
            try:
                r = await self.aloqa.fayl_sora(h.dc, functions.upload.GetFileRequest(joy, i * BLOK, BLOK))
            except errors.FileMigrateError as e:
                h.dc = e.new_dc
            except _HAVOLA_ESKI:
                await self._havolani_yangila(h, havola)
            else:
                if len(r.bytes) == kutilgan:
                    return r.bytes
                jurnal.warning("Bo'lak to'liq kelmadi: %d/%d bayt", len(r.bytes), kutilgan)
                await asyncio.sleep(1)
        raise YuklabBolmaydi("Telegram bu faylni to'liq bermayapti. Birozdan keyin qayta urinib ko'ring.")

    # --- rasmlar
    async def rasmlarni_ol(self, juftlar):
        """Ko'rinib turgan videolarning rasmlarini keshga yuklaydi. Himoyalanganlarniki olinmaydi."""
        kerak = collections.defaultdict(list)
        for kanal, post in juftlar:
            v = self.baza.video(kanal, post)
            if (v and not v["protected"] and not v["deleted"] and v["doc_id"] not in self._rasmsiz
                    and (kanal, post) not in self._rasm_olinmoqda and self.rasmlar.ol(v["doc_id"]) is None):
                kerak[kanal].append(post)
                self._rasm_olinmoqda.add((kanal, post))
        try:
            await asyncio.gather(*(self._kanal_rasmlari(kanal, postlar[i:i + 100])
                                   for kanal, postlar in kerak.items() for i in range(0, len(postlar), 100)))
        finally:
            self._rasm_olinmoqda -= {(kanal, post) for kanal, postlar in kerak.items() for post in postlar}

    async def _kanal_rasmlari(self, kanal, postlar):
        try:
            xabarlar = await self._xabarlar(kanal, postlar)
        except (YuklabBolmaydi, KirishKerak, errors.RPCError):
            return
        if not self.baza.kanal(kanal)["protected"]:
            await asyncio.gather(*(self._rasmni_ol(kanal, m) for m in xabarlar
                                   if video_malumoti(m) and not m.noforwards))

    async def _rasmni_ol(self, kanal, m):
        doc = m.media.document
        r = _rasm(doc)
        try:
            if isinstance(r, types.PhotoCachedSize):
                jpg = r.bytes
            elif r:
                joy = types.InputDocumentFileLocation(doc.id, doc.access_hash, doc.file_reference, r.type)
                async with self._rasm_navbati:
                    jpg = (await self.aloqa.fayl_sora(
                        doc.dc_id, functions.upload.GetFileRequest(joy, 0, BLOK))).bytes
            else:
                jpg = b""
        except errors.RPCError as e:
            jurnal.warning("Rasm olinmadi: %s", type(e).__name__)
            jpg = b""
        except KirishKerak:
            return
        if jpg.startswith(b"\xff\xd8"):
            self.rasmlar.qoy(doc.id, jpg)
            self.rasm_keldi(kanal, m.id)
        else:
            self._rasmsiz.add(doc.id)

    # --- oynada ko'rish
    async def korish(self, kanal, post) -> Hujjat:
        """Ko'rilayotgan video; pleyerning ketma-ket so'rovlarida Telegram'dan qayta so'ralmaydi."""
        async with self._korish_qulfi:
            h = self._korilayotgan
            if h is None or (h.kanal, h.post) != (kanal, post):
                h = self._korilayotgan = await self.hujjat(kanal, post)
            return h

    def _korish_ishi(self, h, i) -> asyncio.Task:
        ish = self._bloklar.get((h.id, i))
        if ish is None or (ish.done() and (ish.cancelled() or ish.exception())):
            ish = self._bloklar[h.id, i] = asyncio.create_task(self.blok(h, i))
            ish.add_done_callback(_oqilgan)
        self._bloklar.move_to_end((h.id, i))
        while len(self._bloklar) > self.KORISH_KESHI:
            self._bloklar.popitem(last=False)[1].cancel()
        return ish

    async def korish_blogi(self, h, i) -> bytes:
        """Pleyer so'ragan bo'lak; keyingi bir nechtasi ham oldindan olinadi."""
        self._oxirgi_korish = time.monotonic()
        ish = self._korish_ishi(h, i)
        for keyingi in range(i + 1, min(i + 1 + self.OLDINDAN, h.bolaklar)):
            self._korish_ishi(h, keyingi)
        return await asyncio.shield(ish)

    def korilmoqda(self) -> bool:
        return time.monotonic() - self._oxirgi_korish < 10
