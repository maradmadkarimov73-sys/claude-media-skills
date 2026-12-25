"""Sinov uchun kichik Telegram serveri (faqat 127.0.0.1).

Haqiqiy MTProto bilan gaplashadi: TCP, kalit almashish, AES-IGE shifrlash, bir nechta
ma'lumot markazi (DC). Shu tufayli sinovda dastur haqiqiy Telethon tarmoq qatlami orqali
ishlaydi: uzilish, qotib qolish, eskirgan havola, FLOOD_WAIT va hokazo.
"""
import asyncio
import collections
import datetime
import gzip
import hashlib
import os
import random
import struct
import subprocess
import threading
import time
import traceback
from zlib import crc32

import rsa as rsa_kutubxona
from telethon import helpers, password as srp
from telethon.crypto import AES, AuthKey, rsa
from telethon.extensions import BinaryReader
from telethon.network.mtprotostate import MTProtoState
from telethon.tl import functions as f, types as t
from telethon.tl.core import GzipPacked, MessageContainer

API_ID, API_HASH = 1234567, "0123456789abcdef0123456789abcdef"
# Telegram hujjatidagi misol: pq = 1229739323 * 1402015859
P, Q = 1229739323, 1402015859
SAHIFA = 4096


def _yaxshi_tub_son():
    """Telegram ishlatadigan 2048 bitli son; Telethon'ning o'z tekshiruvidan olinadi."""
    kod = srp.check_prime_and_good.__code__
    return next(c for c in kod.co_consts if isinstance(c, tuple) and len(c) == 256)


DH_TUB = int.from_bytes(bytes(_yaxshi_tub_son()), "big")


class RpcXato(Exception):
    def __init__(self, kod, matn):
        super().__init__(matn)
        self.kod, self.matn = kod, matn


def seriya(obj):
    if isinstance(obj, bool):
        return struct.pack("<I", 0x997275B5 if obj else 0xBC799737)
    if isinstance(obj, (list, tuple)):
        return struct.pack("<Ii", 0x1CB5C415, len(obj)) + b"".join(seriya(x) for x in obj)
    return bytes(obj)


class Hisob:
    def __init__(self, id=777001, ism="Sinov", telefon="998901234567", kod="54321", parol=None, dc=2):
        self.id, self.ism, self.telefon, self.kod, self.parol, self.dc = id, ism, telefon, kod, parol, dc

    def user(self):
        return t.User(id=self.id, is_self=True, access_hash=99, first_name=self.ism, phone=self.telefon,
                      status=t.UserStatusRecently())


class Fayl:
    """Serverdagi fayl: tayyor baytlar yoki hisoblab chiqariladigan katta fayl."""

    def __init__(self, id, dc, baytlar=None, hajm=None):
        self.id, self.dc, self.baytlar = id, dc, baytlar
        self.hajm = len(baytlar) if baytlar is not None else hajm
        self.havola = os.urandom(20)
        self.access_hash = random.getrandbits(62)
        self.rasm = None  # kichik rasm (JPEG baytlari)

    def olish(self, boshi, soni):
        soni = max(0, min(soni, self.hajm - boshi))
        if self.baytlar is not None:
            return self.baytlar[boshi:boshi + soni]
        birinchi = boshi // SAHIFA
        oxirgi = (boshi + soni + SAHIFA - 1) // SAHIFA
        butun = b"".join(struct.pack("<QQ", self.id, n) * (SAHIFA // 16) for n in range(birinchi, oxirgi))
        return butun[boshi - birinchi * SAHIFA:][:soni]

    def sha(self):
        h = hashlib.sha256()
        for b in range(0, self.hajm, 1 << 20):
            h.update(self.olish(b, 1 << 20))
        return h.hexdigest()


class Kanal:
    def __init__(self, server, id, nomi, username=None, himoya=False, guruh=False, azo=True):
        self.server, self.id, self.nomi, self.username = server, id, nomi, username
        self.himoya, self.guruh, self.azo = himoya, guruh, azo
        self.hash = random.getrandbits(62)
        self.peer = t.PeerChannel(id)
        self.postlar = {}
        self.pts = 1
        self.qadalgan = False

    @property
    def oxirgi(self):
        return max(self.postlar, default=0)

    def tl(self):
        return t.Channel(
            id=self.id, title=self.nomi, photo=t.ChatPhotoEmpty(), date=vaqt(0), access_hash=self.hash,
            broadcast=not self.guruh, megagroup=self.guruh, noforwards=self.himoya, username=self.username,
            left=not self.azo, participants_count=100)

    def post(self, media=None, matn="", himoya=False, kun=None):
        id = self.oxirgi + 1
        self.postlar[id] = t.Message(
            id=id, peer_id=t.PeerChannel(self.id), date=vaqt(id if kun is None else kun), message=matn,
            post=not self.guruh, noforwards=himoya, media=media)
        self.pts += 1
        return self.postlar[id]

    def video(self, baytlar=None, hajm=None, matn="", nom=None, davomi=60, mime="video/mp4", dc=2, eni=1280,
              boyi=720, himoya=False, rasm=None, siqilgan=None, atributlar=(), kun=None, video_atributi=True,
              dumaloq=False, ttl=None):
        id = self.server.yangi_id()
        fayl = self.server.fayllar[id] = Fayl(id, dc, baytlar, hajm)
        attr = list(atributlar)
        if video_atributi:
            attr.append(t.DocumentAttributeVideo(duration=davomi, w=eni, h=boyi, supports_streaming=True,
                                                 round_message=dumaloq))
        if nom:
            attr.append(t.DocumentAttributeFilename(nom))
        thumbs = []
        if siqilgan:
            thumbs.append(t.PhotoStrippedSize("i", siqilgan))
        if rasm:
            fayl.rasm = rasm
            thumbs.append(t.PhotoSize("m", 320, 180, len(rasm)))
        doc = t.Document(id=id, access_hash=fayl.access_hash, file_reference=fayl.havola, date=vaqt(0),
                         mime_type=mime, size=fayl.hajm, dc_id=dc, attributes=attr, thumbs=thumbs or None)
        m = self.post(t.MessageMediaDocument(document=doc, video=video_atributi, ttl_seconds=ttl), matn, himoya, kun)
        m.fayl = fayl
        return m

    def ochir(self, id):
        self.postlar.pop(id)
        self.pts += 1


class Suhbat:
    """Kanal bo'lmagan suhbat: odam yoki kichik guruh. Dastur ularni ko'rsatmasligi kerak."""
    pts, azo = None, True

    def __init__(self, id, nomi, guruh, kun):
        self.id, self.nomi, self.guruh = id, nomi, guruh
        self.peer = t.PeerChat(id) if guruh else t.PeerUser(id)
        self.postlar = {id: t.Message(id=id, peer_id=self.peer, date=vaqt(kun), message="salom")}
        self.oxirgi = id

    def tl(self):
        if self.guruh:
            return t.Chat(id=self.id, title=self.nomi, photo=t.ChatPhotoEmpty(), participants_count=3, date=vaqt(0),
                          version=1)
        return t.User(id=self.id, access_hash=self.id * 7, first_name=self.nomi, status=t.UserStatusRecently())


def vaqt(kun):
    return datetime.datetime(2026, 1, 1, 9, tzinfo=datetime.timezone.utc) + datetime.timedelta(days=kun)


class Kalit:
    """Bitta avtorizatsiya kaliti (Telegram'dagi "seans")."""

    def __init__(self, kalit):
        self.auth = AuthKey(kalit)
        self.salt = random.getrandbits(62)
        self.hisob = None       # kirgan bo'lsa
        self.kutilmoqda = None  # parol kutilayotgan hisob
        self.skanerlangan = None
        self.ulanishlar = set()


class Ulanish:
    def __init__(self, server, dc, reader, writer):
        self.server, self.dc, self.reader, self.writer = server, dc, reader, writer
        self.kalit = self.sessiya = None
        self.yuborildi = self.seq = self.oxirgi_id = 0
        self.vazifalar = set()
        self.navbat = asyncio.Lock()
        self.yangilanishsiz = False         # InvokeWithoutUpdates bilan ochilgan: yangilanish yuborilmaydi

    # --- TCP paketlari
    async def paket_oqi(self):
        bosh = await self.reader.readexactly(8)
        uzunlik, _ = struct.unpack("<ii", bosh)
        qolgan = await self.reader.readexactly(uzunlik - 8)
        assert crc32(bosh + qolgan[:-4]) == struct.unpack("<I", qolgan[-4:])[0]
        return qolgan[:-4]

    def paket_yoz(self, tana):
        bosh = struct.pack("<ii", len(tana) + 12, self.yuborildi)
        self.yuborildi += 1
        self.writer.write(bosh + tana + struct.pack("<I", crc32(bosh + tana)))

    def msg_id(self, tur=1):
        yangi = (int(time.time() * 2 ** 32) & ~3) | tur
        if yangi <= self.oxirgi_id:
            yangi = ((self.oxirgi_id & ~3) + 4) | tur
        self.oxirgi_id = yangi
        return yangi

    def yubor(self, tana, tur=1):
        """Shifrlangan xabar yuborish."""
        kalit = self.kalit.auth.key
        self.seq += 2
        ichki = struct.pack("<qqqii", self.kalit.salt, self.sessiya, self.msg_id(tur), self.seq - 1, len(tana)) + tana
        ichki += os.urandom(-(len(ichki) + 12) % 16 + 12)
        msg_key = hashlib.sha256(kalit[96:128] + ichki).digest()[8:24]
        aes = MTProtoState._calc_key(kalit, msg_key, False)
        self.paket_yoz(struct.pack("<Q", self.kalit.auth.key_id) + msg_key + AES.encrypt_ige(ichki, *aes))

    # --- asosiy sikl
    async def ishla(self):
        qol_siqish = {}
        while True:
            tana = await self.paket_oqi()
            if tana[:8] == bytes(8):
                javob = self.server.kalit_almashish(self.dc, BinaryReader(tana[20:]).tgread_object(), qol_siqish)
                javob = seriya(javob)
                self.paket_yoz(struct.pack("<qqi", 0, self.msg_id(), len(javob)) + javob)
                continue
            kalit = self.server.kalitlar[self.dc].get(struct.unpack("<Q", tana[:8])[0])
            if kalit is None:
                self.paket_yoz(struct.pack("<i", -404))
                return
            self.kalit = kalit
            kalit.ulanishlar.add(self)
            msg_key = tana[8:24]
            ochiq = AES.decrypt_ige(tana[24:], *MTProtoState._calc_key(kalit.auth.key, msg_key, True))
            assert hashlib.sha256(kalit.auth.key[88:120] + ochiq).digest()[8:24] == msg_key
            salt, self.sessiya, msg_id, seq, uzunlik = struct.unpack("<qqqii", ochiq[:32])
            if self.dc in self.server.muzlagan:
                continue
            if salt != kalit.salt:
                self.yubor(seriya(t.BadServerSalt(msg_id, seq, 48, kalit.salt)))
                continue
            self.xabar(msg_id, BinaryReader(ochiq[32:32 + uzunlik]).tgread_object())

    def xabar(self, msg_id, obj):
        if isinstance(obj, MessageContainer):
            for m in obj.messages:
                self.xabar(m.msg_id, m.obj)
        elif isinstance(obj, GzipPacked):
            self.xabar(msg_id, BinaryReader(obj.data).tgread_object())
        elif isinstance(obj, (t.MsgsAck, t.HttpWait if hasattr(t, "HttpWait") else t.MsgsAck)):
            pass
        elif isinstance(obj, (f.PingRequest, f.PingDelayDisconnectRequest)):
            self.yubor(seriya(t.Pong(msg_id, obj.ping_id)))
        else:
            v = asyncio.ensure_future(self.javob(msg_id, obj))
            self.vazifalar.add(v)
            v.add_done_callback(self.vazifalar.discard)

    async def javob(self, msg_id, sorov):
        try:
            natija = seriya(await self.server.bajar(self, sorov))
            if len(natija) > 1024 and not natija.startswith(struct.pack("<I", t.upload.File.CONSTRUCTOR_ID)):
                natija = struct.pack("<I", GzipPacked.CONSTRUCTOR_ID) + GzipPacked.serialize_bytes(gzip.compress(natija))
        except RpcXato as e:
            natija = seriya(t.RpcError(e.kod, e.matn))
        except Exception as e:              # sinov serverining o'z xatosi: jim qolmasin
            traceback.print_exc()
            self.server.nosozliklar.append(e)
            natija = seriya(t.RpcError(400, "SOXTA_SERVER_XATOSI"))
        if self.dc in self.server.muzlagan or self.writer.is_closing():
            return
        self.yubor(struct.pack("<Iq", 0xF35C6D01, msg_id) + natija)


class SoxtaTelegram:
    """Alohida ipda ishlaydi, shuning uchun uni sinovning istalgan joyidan boshqarsa bo'ladi."""

    def __init__(self, hisob=None, dclar=(1, 2, 4), kirish_dc=2):
        self.hisob = hisob or Hisob(dc=kirish_dc)
        self.dclar, self.kirish_dc = dclar, kirish_dc
        self.portlar, self.kalitlar = {}, {dc: {} for dc in dclar}
        self.kanallar, self.fayllar, self.suhbatlar = {}, {}, []
        self.tokenlar, self.eksport, self.srp = {}, {}, {}
        self.muzlagan = set()                              # javob bermaydigan DC'lar
        self.xatolar = collections.defaultdict(collections.deque)  # {So'rov nomi: [(kod, matn), ...]}
        self.sorovlar = []                                 # (dc, so'rov) — hammasi yozib boriladi
        self.tezlik = None                                 # bayt/soniya, bitta ulanish uchun
        self.sekin = {}                                    # {so'rov nomi: soniya}
        self.ulanishlar = set()
        self.nosozliklar = []
        self._id = 5_000_000_000
        self._rsa = self._rsa_kalit()
        self._tayyor = threading.Event()

    # --- boshqaruv
    def __enter__(self):
        self.loop = asyncio.new_event_loop()
        self._ip = threading.Thread(target=self._ip_ishi, daemon=True)
        self._ip.start()
        self._tayyor.wait(10)
        return self

    def __exit__(self, *_):
        async def yop():
            for s in self._serverlar:
                s.close()
            for u in list(self.ulanishlar):
                u.writer.transport.abort()
            qolgan = [v for v in asyncio.all_tasks() if v is not asyncio.current_task()]
            for v in qolgan:
                v.cancel()
            await asyncio.gather(*qolgan, return_exceptions=True)
        asyncio.run_coroutine_threadsafe(yop(), self.loop).result(10)
        self.loop.call_soon_threadsafe(self.loop.stop)
        self._ip.join(10)
        self.loop.close()
        assert not self.nosozliklar, self.nosozliklar

    def _ip_ishi(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._och())
        self._tayyor.set()
        self.loop.run_forever()

    async def _och(self):
        self._serverlar = []
        for dc in self.dclar:
            s = await asyncio.start_server(lambda r, w, dc=dc: self._qabul(dc, r, w), "127.0.0.1",
                                           self.portlar.get(dc, 0))
            self.portlar[dc] = s.sockets[0].getsockname()[1]
            self._serverlar.append(s)

    async def _qabul(self, dc, reader, writer):
        u = Ulanish(self, dc, reader, writer)
        self.ulanishlar.add(u)
        try:
            await u.ishla()
        except (asyncio.IncompleteReadError, ConnectionError, OSError):
            pass
        finally:
            self.ulanishlar.discard(u)
            if u.kalit:
                u.kalit.ulanishlar.discard(u)
            for v in u.vazifalar:
                v.cancel()
            writer.close()

    def _ichida(self, ish):
        async def bajar():
            return ish()
        return asyncio.run_coroutine_threadsafe(bajar(), self.loop).result(10)

    def uz(self, dc=None):
        """Ulanishlarni birdan uzib tashlash (internet uzildi)."""
        def ish():
            tanlangan = [u for u in self.ulanishlar if dc in (None, u.dc)]
            for u in tanlangan:
                u.writer.transport.abort()
            return len(tanlangan)
        return self._ichida(ish)

    def ochir(self):
        """Server umuman yo'q: yangi ulanishlar ham rad etiladi."""
        self._ichida(lambda: [s.close() for s in self._serverlar])
        self.uz()

    def yoq(self):
        asyncio.run_coroutine_threadsafe(self._och(), self.loop).result(10)

    def havolalarni_eskirt(self):
        """Barcha fayl havolalari (file_reference) yangilanadi, eskilari yaramaydi."""
        for k in self.kanallar.values():
            for m in k.postlar.values():
                if getattr(m, "fayl", None):
                    m.fayl.havola = m.media.document.file_reference = os.urandom(20)

    def seanslarni_yop(self):
        """Foydalanuvchi telefonidan seansni tugatdi."""
        for dc in self.kalitlar.values():
            for k in dc.values():
                k.hisob = None

    def yangi_id(self):
        self._id += 1
        return self._id

    def kanal(self, nomi, id=None, **kw):
        id = id or 1_000_000_000 + len(self.kanallar) + 1
        self.kanallar[id] = Kanal(self, id, nomi, **kw)
        return self.kanallar[id]

    def suhbat(self, nomi, guruh=False, kun=0):
        self.suhbatlar.append(Suhbat(2000 + len(self.suhbatlar), nomi, guruh, kun))

    def soni(self, nom):
        return sum(type(s).__name__ == nom for _, s in self.sorovlar)

    def ochiq_kalit(self):
        return self._rsa[0].save_pkcs1().decode()

    @staticmethod
    def _rsa_kalit():
        pem = subprocess.run(["openssl", "genrsa", "-traditional", "2048"], capture_output=True, check=True).stdout
        maxfiy = rsa_kutubxona.PrivateKey.load_pkcs1(pem)
        return rsa_kutubxona.PublicKey(maxfiy.n, maxfiy.e), maxfiy

    # --- kalit almashish (MTProto auth_key)
    def kalit_almashish(self, dc, s, holat):
        if isinstance(s, f.ReqPqMultiRequest):
            holat["server_nonce"] = int.from_bytes(os.urandom(16), "big", signed=True)
            iz = rsa._compute_fingerprint(self._rsa[0])
            return t.ResPQ(s.nonce, holat["server_nonce"], rsa.get_byte_array(P * Q), [iz])
        if isinstance(s, f.ReqDHParamsRequest):
            ochiq = pow(int.from_bytes(s.encrypted_data, "big"), self._rsa[1].d, self._rsa[1].n).to_bytes(255, "big")
            ichki = BinaryReader(ochiq[20:]).tgread_object()
            assert (int.from_bytes(s.p, "big"), int.from_bytes(s.q, "big")) == (P, Q)
            holat["new_nonce"] = ichki.new_nonce
            holat["a"] = int.from_bytes(os.urandom(256), "big")
            holat["aes"] = helpers.generate_key_data_from_nonce(s.server_nonce, ichki.new_nonce)
            javob = bytes(t.ServerDHInnerData(
                s.nonce, s.server_nonce, 3, rsa.get_byte_array(DH_TUB),
                rsa.get_byte_array(pow(3, holat["a"], DH_TUB)), int(time.time())))
            javob = hashlib.sha1(javob).digest() + javob
            javob += os.urandom(-len(javob) % 16)
            return t.ServerDHParamsOk(s.nonce, s.server_nonce, AES.encrypt_ige(javob, *holat["aes"]))
        ochiq = AES.decrypt_ige(s.encrypted_data, *holat["aes"])
        ichki = BinaryReader(ochiq[20:]).tgread_object()
        umumiy = pow(int.from_bytes(ichki.g_b, "big"), holat["a"], DH_TUB)
        kalit = Kalit(rsa.get_byte_array(umumiy))
        self.kalitlar[dc][kalit.auth.key_id] = kalit
        return t.DhGenOk(s.nonce, s.server_nonce, kalit.auth.calc_new_nonce_hash(holat["new_nonce"], 1))

    # --- so'rovlar
    async def bajar(self, u, s):
        while isinstance(s, (f.InvokeWithLayerRequest, f.InitConnectionRequest, f.InvokeWithoutUpdatesRequest)):
            if isinstance(s, f.InvokeWithoutUpdatesRequest) and isinstance(s.query, f.InitConnectionRequest):
                u.yangilanishsiz = True
            s = s.query
        nom = type(s).__name__
        self.sorovlar.append((u.dc, s))
        if nom in self.sekin:
            await asyncio.sleep(self.sekin[nom])
        if self.xatolar[nom]:
            raise RpcXato(*self.xatolar[nom].popleft())
        amal = getattr(self, "_" + nom, None)
        if amal is None:
            raise RpcXato(400, "METHOD_INVALID_" + nom.upper())
        if nom not in self.KIRMAGANGA and not u.kalit.hisob:
            raise RpcXato(401, "AUTH_KEY_UNREGISTERED")
        natija = amal(u, s)
        return await natija if asyncio.iscoroutine(natija) else natija

    KIRMAGANGA = {"GetConfigRequest", "ExportLoginTokenRequest", "ImportLoginTokenRequest", "SendCodeRequest",
                  "SignInRequest", "GetPasswordRequest", "CheckPasswordRequest", "ImportAuthorizationRequest"}

    def _GetConfigRequest(self, u, s):
        return t.Config(
            date=datetime.datetime.now(datetime.timezone.utc), expires=vaqt(900), test_mode=False, this_dc=u.dc,
            dc_options=[t.DcOption(dc, "127.0.0.1", p) for dc, p in self.portlar.items()], dc_txt_domain_name="",
            **{k: 1 for k in (
                "chat_size_max megagroup_size_max forwarded_count_max online_update_period_ms offline_blur_timeout_ms "
                "offline_idle_timeout_ms online_cloud_timeout_ms notify_cloud_delay_ms notify_default_delay_ms "
                "push_chat_period_ms push_chat_limit edit_time_limit revoke_time_limit revoke_pm_time_limit "
                "rating_e_decay stickers_recent_limit channels_read_media_period call_receive_timeout_ms "
                "call_ring_timeout_ms call_connect_timeout_ms call_packet_timeout_ms caption_length_max "
                "message_length_max webfile_dc_id").split()}, me_url_prefix="https://t.me/")

    def _api_tekshir(self, s):
        if (s.api_id, s.api_hash) != (API_ID, API_HASH):
            raise RpcXato(400, "API_ID_INVALID")

    # kirish: QR
    def _ExportLoginTokenRequest(self, u, s):
        self._api_tekshir(s)
        if u.kalit.skanerlangan:
            if self.hisob.dc != u.dc:
                token = os.urandom(16)
                self.tokenlar[token] = "kochirildi"
                return t.auth.LoginTokenMigrateTo(self.hisob.dc, token)
            return self._kirdi_token(u)
        token = os.urandom(32)
        self.tokenlar[token] = u.kalit
        self.oxirgi_token = token
        return t.auth.LoginToken(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=30), token)

    def _ImportLoginTokenRequest(self, u, s):
        if self.tokenlar.pop(s.token, None) != "kochirildi":
            raise RpcXato(400, "AUTH_TOKEN_INVALID")
        return self._kirdi_token(u)

    def _kirdi_token(self, u):
        return t.auth.LoginTokenSuccess(self._kirdi(u))

    def _kirdi(self, u):
        if self.hisob.parol:
            u.kalit.kutilmoqda = self.hisob
            raise RpcXato(401, "SESSION_PASSWORD_NEEDED")
        u.kalit.hisob = self.hisob
        return t.auth.Authorization(self.hisob.user())

    def skanerla(self, token):
        """Telefon QR kodni o'qidi va foydalanuvchi tasdiqladi."""
        kalit = self.tokenlar[token]
        kalit.skanerlangan = self.hisob

        def xabar():
            for u in kalit.ulanishlar:
                if u.yangilanishsiz:
                    continue
                u.yubor(seriya(t.UpdateShort(t.UpdateLoginToken(), datetime.datetime.now(datetime.timezone.utc))), 3)
        self._ichida(xabar)

    # kirish: telefon
    def _SendCodeRequest(self, u, s):
        self._api_tekshir(s)
        if s.phone_number.lstrip("+") != self.hisob.telefon:
            raise RpcXato(400, "PHONE_NUMBER_INVALID")
        if self.hisob.dc != u.dc:
            raise RpcXato(303, f"PHONE_MIGRATE_{self.hisob.dc}")
        return t.auth.SentCode(t.auth.SentCodeTypeApp(5), "kod-hash")

    def _SignInRequest(self, u, s):
        if s.phone_code != self.hisob.kod or s.phone_code_hash != "kod-hash":
            raise RpcXato(400, "PHONE_CODE_INVALID")
        return self._kirdi(u)

    # kirish: ikki bosqichli parol (SRP)
    def _GetPasswordRequest(self, u, s):
        if not (u.kalit.kutilmoqda or u.kalit.hisob):
            raise RpcXato(401, "AUTH_KEY_UNREGISTERED")
        algo = t.PasswordKdfAlgoSHA256SHA256PBKDF2HMACSHA512iter100000SHA256ModPow(
            b"tuz-1", b"tuz-2", 3, DH_TUB.to_bytes(256, "big"))
        v = pow(3, int.from_bytes(srp.compute_hash(algo, self.hisob.parol), "big"), DH_TUB)
        k = int.from_bytes(srp.sha256(DH_TUB.to_bytes(256, "big"), srp.big_num_for_hash(3)), "big")
        b = int.from_bytes(os.urandom(256), "big")
        B = (k * v + pow(3, b, DH_TUB)) % DH_TUB
        id = random.getrandbits(60)
        self.srp[id] = (algo, v, b, B)
        return t.account.Password(new_algo=t.PasswordKdfAlgoUnknown(), new_secure_algo=t.SecurePasswordKdfAlgoUnknown(),
                                  secure_random=b"x", has_password=True, current_algo=algo,
                                  srp_B=B.to_bytes(256, "big"), srp_id=id, hint="it nomi")

    def _CheckPasswordRequest(self, u, s):
        algo, v, b, B = self.srp.pop(s.password.srp_id)
        A = s.password.A
        uu = int.from_bytes(srp.sha256(A, B.to_bytes(256, "big")), "big")
        S = pow(int.from_bytes(A, "big") * pow(v, uu, DH_TUB), b, DH_TUB)
        M1 = srp.sha256(srp.xor(srp.sha256(algo.p), srp.sha256(srp.big_num_for_hash(3))), srp.sha256(algo.salt1),
                        srp.sha256(algo.salt2), A, B.to_bytes(256, "big"), srp.sha256(srp.big_num_for_hash(S)))
        if M1 != s.password.M1:
            raise RpcXato(400, "PASSWORD_HASH_INVALID")
        u.kalit.hisob = self.hisob
        return t.auth.Authorization(self.hisob.user())

    def _LogOutRequest(self, u, s):
        u.kalit.hisob = u.kalit.skanerlangan = None
        return t.auth.LoggedOut()

    def _ExportAuthorizationRequest(self, u, s):
        token = os.urandom(64)
        self.eksport[token] = s.dc_id
        return t.auth.ExportedAuthorization(self.hisob.id, token)

    def _ImportAuthorizationRequest(self, u, s):
        if self.eksport.pop(s.bytes, None) != u.dc:
            raise RpcXato(400, "AUTH_BYTES_INVALID")
        u.kalit.hisob = self.hisob
        return t.auth.Authorization(self.hisob.user())

    # hisob va yangilanishlar
    def _GetUsersRequest(self, u, s):
        return [self.hisob.user()]

    def _GetStateRequest(self, u, s):
        return t.updates.State(1, 0, vaqt(300), 1, 0)

    def _GetDifferenceRequest(self, u, s):
        return t.updates.DifferenceEmpty(vaqt(300), 1)

    def _GetChannelDifferenceRequest(self, u, s):
        return t.updates.ChannelDifferenceEmpty(s.pts, final=True)

    # kanallar
    def _kanal(self, peer):
        k = self.kanallar.get(getattr(peer, "channel_id", None))
        if k is None or not (k.azo or k.username):
            raise RpcXato(400, "CHANNEL_PRIVATE")
        if peer.access_hash != k.hash:
            raise RpcXato(400, "CHANNEL_INVALID")
        return k

    def _GetDialogsRequest(self, u, s):
        hammasi = sorted((k for k in (*self.kanallar.values(), *self.suhbatlar) if k.azo and k.postlar),
                         key=lambda k: (k.postlar[k.oxirgi].date, k.id), reverse=True)
        qadalgan = [k for k in hammasi if getattr(k, "qadalgan", False)]
        jami = len(hammasi)
        hammasi = [k for k in hammasi if k not in qadalgan]
        if s.offset_id:
            raqam = next(iter({getattr(s.offset_peer, n, None) for n in ("channel_id", "user_id", "chat_id")} - {None}))
            boshi = next(i for i, k in enumerate(hammasi) if k.id == raqam and k.oxirgi == s.offset_id) + 1
            hammasi = hammasi[boshi:]
        if not s.exclude_pinned:
            hammasi = qadalgan + hammasi
        olindi = hammasi[:s.limit]
        kanal_emas = [k for k in olindi if isinstance(k, Suhbat)]
        qism = dict(
            dialogs=[t.Dialog(k.peer, k.oxirgi, 0, 0, 0, 0, 0, 0, t.PeerNotifySettings(), pts=k.pts,
                              pinned=k in qadalgan) for k in olindi],
            messages=[k.postlar[k.oxirgi] for k in olindi],
            chats=[k.tl() for k in olindi if k not in kanal_emas or k.guruh],
            users=[k.tl() for k in kanal_emas if not k.guruh])
        return t.messages.Dialogs(**qism) if jami <= s.limit else t.messages.DialogsSlice(count=jami, **qism)

    def _GetChannelsRequest(self, u, s):
        return t.messages.Chats([self._kanal(p).tl() for p in s.id])

    def _ResolveUsernameRequest(self, u, s):
        for k in self.kanallar.values():
            if k.username and k.username.lower() == s.username.lower():
                return t.contacts.ResolvedPeer(t.PeerChannel(k.id), [k.tl()], [])
        raise RpcXato(400, "USERNAME_NOT_OCCUPIED")

    def _GetMessagesRequest(self, u, s):
        k = self._kanal(s.channel)
        xabarlar = [k.postlar.get(i.id) or t.MessageEmpty(i.id, t.PeerChannel(k.id)) for i in s.id]
        return t.messages.ChannelMessages(k.pts, len(xabarlar), xabarlar, [], [k.tl()], [])

    @staticmethod
    def _mos(m, filtr):
        doc = getattr(m.media, "document", None)
        if isinstance(filtr, t.InputMessagesFilterEmpty):
            return True
        if doc is None:
            return False
        v = next((a for a in doc.attributes if isinstance(a, t.DocumentAttributeVideo)), None)
        gif = any(isinstance(a, t.DocumentAttributeAnimated) for a in doc.attributes)
        if isinstance(filtr, t.InputMessagesFilterVideo):
            return bool(v and not v.round_message and not gif)
        if isinstance(filtr, t.InputMessagesFilterRoundVideo):
            return bool(v and v.round_message)
        if isinstance(filtr, t.InputMessagesFilterDocument):
            return not v and not gif
        raise RpcXato(400, "INPUT_FILTER_INVALID")

    def _SearchRequest(self, u, s):
        k = self._kanal(s.peer)
        hammasi = [k.postlar[i] for i in sorted(k.postlar, reverse=True) if self._mos(k.postlar[i], s.filter)]
        olindi = [m for m in hammasi if not s.offset_id or m.id < s.offset_id][:min(s.limit, 100)]
        return t.messages.ChannelMessages(k.pts, len(hammasi), olindi, [], [k.tl()], [])

    def _GetHistoryRequest(self, u, s):
        k = self._kanal(s.peer)
        idlar = [i for i in sorted(k.postlar, reverse=True) if not s.offset_id or i < s.offset_id]
        return t.messages.ChannelMessages(k.pts, len(k.postlar), [k.postlar[i] for i in idlar[:min(s.limit, 100)]],
                                          [], [k.tl()], [])

    # fayllar
    async def _GetFileRequest(self, u, s):
        fayl = self.fayllar.get(s.location.id)
        if fayl is None or fayl.access_hash != s.location.access_hash:
            raise RpcXato(400, "LOCATION_INVALID")
        if s.location.file_reference != fayl.havola:
            raise RpcXato(400, "FILE_REFERENCE_EXPIRED")
        if fayl.dc != u.dc:
            raise RpcXato(303, f"FILE_MIGRATE_{fayl.dc}")
        if s.limit % SAHIFA or s.limit > 1 << 20 or (1 << 20) % s.limit:
            raise RpcXato(400, "LIMIT_INVALID")
        if s.offset % s.limit:
            raise RpcXato(400, "OFFSET_INVALID")
        baytlar = fayl.rasm[s.offset:s.offset + s.limit] if s.location.thumb_size else fayl.olish(s.offset, s.limit)
        if self.tezlik:
            async with u.navbat:
                await asyncio.sleep(len(baytlar) / (self.tezlik or 1e12))
        return t.upload.File(t.storage.FilePartial(), 0, baytlar)


def ulash(server=None, *, ochiq_kalit=None, port=None):
    """Shu jarayondagi Telethon'ni haqiqiy Telegram o'rniga sinov serveriga yo'naltiradi."""
    from telethon import TelegramClient
    from telethon.client import telegrambaseclient as tb
    rsa.add_key(ochiq_kalit or server.ochiq_kalit(), old=False)
    tb.DEFAULT_IPV4_IP, tb.DEFAULT_PORT = "127.0.0.1", port or server.portlar[server.kirish_dc]
    TelegramClient._config = None       # Telethon DC manzillarini sinf darajasida eslab qoladi
