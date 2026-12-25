"""Oyna bilan dastur orasidagi mahalliy server. Faqat shu kompyuterning o'zida, maxfiy kalit bilan ishlaydi."""
import base64
import hmac
import html
import inspect
import json
import logging
import os
import re
import secrets
import select
import socket
import socketserver
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from telethon import errors, utils

from . import VERSIYA
from .aloqa import KirishKerak, xato_matni
from .ilova import Ilova
from .manba import BLOK, YuklabBolmaydi
from .matn import KENGAYTMALAR
from .yuklovchi import claudeda

jurnal = logging.getLogger("dastur.server")

_OYNA = Path(__file__).with_name("oyna")
_FAYLLAR = {
    "/": ("index.html", "text/html; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"), "/belgi.svg": ("belgi.svg", "image/svg+xml"),
    "/pleyer.css": ("pleyer.css", "text/css; charset=utf-8"),
}
_XAVFSIZLIK = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
                               "media-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; "
                               "frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store",
    "Cross-Origin-Resource-Policy": "same-origin",
}
_TURLAR = {k: t for t, k in KENGAYTMALAR.items()}


class Xato(Exception):
    """Oynada foydalanuvchiga ko'rsatiladigan xato."""


def _juftlar(juftlar) -> list[tuple[int, int]]:
    return [(int(kanal), int(post)) for kanal, post in juftlar]


def _idlar(idlar):
    return None if idlar is None else [int(i) for i in idlar]


class Amallar:
    """Oyna chaqira oladigan amallar: ommaviy metod nomi = /api/nom."""

    def __init__(self, dastur):
        self._dastur, self._i, self._tizim = dastur, dastur.ilova, dastur.tizim

    # --- kirish
    async def kalit(self, api_id, api_hash):
        await self._i.aloqa.kalit(str(api_id), str(api_hash))

    async def kalit_oynasi(self):
        await self._i.aloqa.kalit_oynasi()

    async def qr_oynasi(self):
        await self._i.aloqa.qr_oynasi()

    async def telefon_oynasi(self):
        await self._i.aloqa.telefon_oynasi()

    async def telefon(self, raqam):
        await self._i.aloqa.telefon(str(raqam))

    async def kod(self, kod):
        await self._i.aloqa.kod(str(kod))

    async def parol(self, parol):
        await self._i.aloqa.parol(str(parol))

    async def chiqish(self):
        await self._i.chiq()

    # --- katalog
    def kanallar(self):
        return dict(kanallar=[dict(id=k["id"], nom=k["title"], ochiq=k["username"], himoya=bool(k["protected"]),
                                   guruh=bool(k["is_group"]), soni=k["videos"], hajm=k["size"],
                                   oqilgan=bool(k["synced_at"])) for k in self._i.baza.kanallar()])

    async def kanallarni_yangila(self):
        await self._i.manba.kanallarni_yangila()

    async def oqi(self, kanal, toliq=False):
        await self._i.manba.oqi(int(kanal), bool(toliq))

    async def hammasini_oqi(self):
        self._i.manba.hammasini_oqi()

    async def oqishni_toxtat(self):
        self._i.manba.oqishni_toxtat()

    async def havola(self, matn):
        kanal, post = await self._i.manba.havolani_och(str(matn))
        return dict(kanal=kanal, post=post)

    def _videoni_oching(self, v, rasmlar):
        return dict(
            kanal=v["channel_id"], post=v["message_id"], nom=v["title"], izoh=v["caption"], davomi=v["duration"],
            hajm=v["size"], sana=v["posted_at"], doc=str(v["doc_id"]), rasm=v["doc_id"] in rasmlar,
            xira="data:image/jpeg;base64," + base64.b64encode(utils.stripped_photo_to_jpg(v["preview"])).decode()
            if v["preview"] else None,
            himoya=bool(v["protected"]), kanal_nomi=v["channel_title"], yuklash=v["download_id"], holat=v["state"],
            xato=v["error"], claude=claudeda(v["path"]))

    def videolar(self, kanal=None, sorov="", tartib="yangi", holat=None, dan=0, soni=60):
        r = self._i.baza.videolar(kanal, str(sorov), tartib, holat, min(600, int(soni)), int(dan))
        rasmlar = self._i.rasmlar.bor(v["doc_id"] for v in r["videolar"])
        return dict(r, videolar=[self._videoni_oching(v, rasmlar) for v in r["videolar"]])

    def video(self, kanal, post):
        v = self._i.baza.video(int(kanal), int(post))
        if not v or v["deleted"]:
            raise Xato("Video topilmadi.")
        return dict(video=self._videoni_oching(v, self._i.rasmlar.bor([v["doc_id"]])))

    async def rasmlar(self, juftlar):
        self._i.fonda(self._i.manba.rasmlarni_ol(_juftlar(juftlar)[:200]))

    # --- yuklash
    def yukla(self, juftlar):
        return self._i.yuklovchi.qosh(_juftlar(juftlar))

    def yuklash_hisobi(self, kanal=None, sorov=""):
        return self._i.baza.yuklash_hisobi(kanal, str(sorov))

    def hammasini_yukla(self, kanal=None, sorov="", holat=None):
        return self._i.yuklovchi.qosh(self._i.baza.topilganlar(kanal, str(sorov), holat))

    def yuklashlar(self, dan=0):
        return dict(yuklashlar=[dict(
            id=y["id"], kanal=y["channel_id"], post=y["message_id"], nom=y["title"], kanal_nomi=y["channel_title"],
            holat=y["state"], hajm=y["size"], xato=y["error"], claude=claudeda(y["path"]),
            foiz=100 if y["state"] == "tayyor" else min(99, y["done"] * 100 // max(1, y["size"])))
            for y in self._i.baza.yuklash_sahifasi(int(dan))])

    async def toxtat(self, idlar=None):
        await self._i.yuklovchi.toxtatib_tur(_idlar(idlar))

    def davom(self, idlar=None):
        self._i.yuklovchi.davom(_idlar(idlar))

    async def bekor(self, idlar=None):
        await self._i.yuklovchi.bekor(_idlar(idlar))

    # --- kompyuter
    def _tayyor_fayl(self, kanal, post):
        v = self._i.baza.video(int(kanal), int(post))
        if not v or v["state"] != "tayyor" or not os.path.isfile(v["path"]):
            raise Xato("Fayl topilmadi: u ko'chirilgan yoki o'chirilgan. Qayta yuklab oling.")
        return v["path"]

    def _windows(self, amal, *a):
        try:
            return amal(*a)
        except OSError as e:
            jurnal.warning("Windows amali bajarilmadi: %s", e)
            raise Xato(f"Windows buni ocholmadi ({e.strerror or e}).") from None

    def och(self, kanal, post):
        self._windows(self._tizim.faylni_och, self._tayyor_fayl(kanal, post))

    def papkada(self, kanal, post):
        self._windows(self._tizim.papkada_korsat, self._tayyor_fayl(kanal, post))

    def papkani_och(self):
        papka = self._i.yuklovchi.papka()
        self._papkani_tekshir(papka)
        self._windows(self._tizim.faylni_och, str(papka))

    def telegramda(self, kanal, post):
        k = self._i.baza.kanal(int(kanal))
        if not k:
            raise Xato("Bu kanal ro'yxatda yo'q.")
        havola = (f"tg://resolve?domain={k['username']}&post={int(post)}" if k["username"]
                  else f"tg://privatepost?channel={k['id']}&post={int(post)}")
        try:
            self._tizim.havolani_och(havola)
        except OSError:
            raise Xato("Telegram ilovasi topilmadi. Kompyuteringizga Telegram Desktop o'rnating.") from None

    def yorliq(self):
        self._windows(self._tizim.yorliq_yasa)

    def sozlamalar(self):
        return dict(papka=str(self._i.yuklovchi.papka()), versiya=VERSIYA)

    @staticmethod
    def _papkani_tekshir(papka):
        try:
            papka.mkdir(parents=True, exist_ok=True)
            sinov = papka / f".sinov-{secrets.token_hex(4)}"
            sinov.write_bytes(b"")
            sinov.unlink()
        except OSError as e:
            raise Xato(f"Bu papkaga yozib bo'lmadi ({e.strerror or e}). Boshqa papka tanlang.") from None

    def papkani_ozgartir(self, yol):
        papka = Path(str(yol))
        if not papka.is_absolute():
            raise Xato("Papkaning to'liq manzilini yozing, masalan D:\\Videolar")
        self._papkani_tekshir(papka)
        self._i.baza.sozla(papka=str(papka))
        return self.sozlamalar()

    def papka_tanla(self):
        yol = self._windows(self._tizim.papka_tanla, str(self._i.yuklovchi.papka()))
        return self.papkani_ozgartir(yol) if yol else self.sozlamalar()

    def dasturni_yop(self):
        self._dastur.tugadi.set()


_AMALLAR = {nom for nom in vars(Amallar) if not nom.startswith("_")}


class _Server(ThreadingHTTPServer):
    daemon_threads, block_on_close = True, False
    allow_reuse_address = False         # Windows'da boshqa dastur shu portga ulanib olmasin
    request_queue_size = 64

    def server_bind(self):              # HTTPServer bu yerda kompyuter nomini qidirib, sekinlashadi
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address

    def handle_error(self, request, client_address):
        jurnal.debug("Oyna ulanishi uzildi", exc_info=True)


class Dastur:
    KUTISH = 15         # soniya: oyna yopilgach shuncha kutib, dastur ham yopiladi (sahifa yangilanayotgan bo'lsa-chi)
    KUTISH_BOSHI = 120  # brauzer birinchi marta ochilguncha

    def __init__(self, malumot, videolar, tizim, bulut=None, amallar=Amallar):
        self.tizim = tizim
        self.ilova = Ilova(malumot, videolar, tizim.uxlatma, bulut)
        self.amallar = amallar(self)
        self.kalit = secrets.token_urlsafe(32)
        self.tugadi = threading.Event()
        self._yopilmoqda = threading.Event()
        self._oynalar, self._ochilgan, self._qulf = 0, False, threading.Lock()
        self._server = _Server(("127.0.0.1", 0), type("Sorov", (_Sorov,), dict(dastur=self)))
        self.port = self._server.server_port

    @property
    def manzil(self):
        return f"http://127.0.0.1:{self.port}/?k={self.kalit}"

    def boshla(self):
        self.ilova.boshla()
        threading.Thread(target=self._server.serve_forever, args=(0.2,), name="server", daemon=True).start()
        threading.Thread(target=self._kuzat, name="kuzatuv", daemon=True).start()

    def yop(self):
        self._yopilmoqda.set()
        self.tugadi.set()
        self._server.shutdown()
        self._server.server_close()
        self.ilova.yop()

    def oyna_ochildi(self, soni):
        with self._qulf:
            self._oynalar += soni
            self._ochilgan = True

    def _kuzat(self):
        """Oyna yopilgan va yuklash qolmagan bo'lsa, dasturni tugatadi. Kompyuter uxlagan vaqt hisobga kirmaydi."""
        oynasiz = 0.0
        while not self._yopilmoqda.wait(0.1):
            oynasiz = 0.0 if self._oynalar else oynasiz + 0.1
            if oynasiz > (self.KUTISH if self._ochilgan else self.KUTISH_BOSHI):
                if self.ilova.band():
                    oynasiz = 0.0
                else:
                    self.tugadi.set()
                    return


class _Sorov(BaseHTTPRequestHandler):
    dastur: Dastur
    protocol_version = "HTTP/1.1"
    server_version, sys_version = "VideoYuklagich", ""
    timeout = 60
    disable_nagle_algorithm = True

    def log_message(self, *a):
        pass

    # --- javoblar
    def _boshi(self, holat, tur, uzunlik, **sarlavhalar):
        self.send_response(holat)
        self.send_header("Content-Type", tur)
        if uzunlik is not None:
            self.send_header("Content-Length", str(uzunlik))
        for nom, qiymat in (_XAVFSIZLIK | {k.replace("_", "-"): v for k, v in sarlavhalar.items()}).items():
            self.send_header(nom, qiymat)
        self.end_headers()

    def _javob(self, holat, tana: bytes, tur="text/plain; charset=utf-8", **sarlavhalar):
        self._boshi(holat, tur, len(tana), **sarlavhalar)
        self.wfile.write(tana)

    def _json(self, holat, malumot):
        self._javob(holat, json.dumps(malumot, ensure_ascii=False).encode("utf-8", "replace"), "application/json")

    # --- ruxsat
    def _ruxsat(self) -> bool:
        """Boshqa sayt yoki dastur emas, aynan bizning oynamiz so'rayaptimi."""
        if self.dastur._yopilmoqda.is_set():        # ochiq qolgan ulanishlar yopilayotgan dasturga murojaat qilmasin
            return False
        manzil = f"127.0.0.1:{self.dastur.port}"
        if self.headers.get("Host") != manzil or self.headers.get("Origin", f"http://{manzil}") != f"http://{manzil}":
            return False
        for qism in self.headers.get("Cookie", "").split(";"):
            nom, _, qiymat = qism.strip().partition("=")
            if nom == f"kalit{self.dastur.port}" and self._togri(qiymat):
                return True
        return False

    def _togri(self, kalit) -> bool:
        return hmac.compare_digest(kalit.encode("utf-8", "replace"), self.dastur.kalit.encode())

    def _rad(self):
        self.close_connection = True
        self._javob(403, "Dasturni o'zining yorlig'i orqali oching.".encode())

    def do_GET(self):
        u = urlsplit(self.path)
        kalit = parse_qs(u.query).get("k")
        if u.path == "/" and kalit and self.headers.get("Host") == f"127.0.0.1:{self.dastur.port}" \
                and self._togri(kalit[0]):
            v = re.fullmatch(r"\d{1,18}/\d{1,18}", parse_qs(u.query).get("v", [""])[0])
            return self._javob(303, b"", Location=f"/pleyer/{v[0]}" if v else "/", Set_Cookie=f"kalit{self.dastur.port}={self.dastur.kalit}; "
                                                                 "Path=/; HttpOnly; SameSite=Strict")
        if not self._ruxsat():
            return self._rad()
        if u.path in _FAYLLAR:
            nom, tur = _FAYLLAR[u.path]
            return self._javob(200, (_OYNA / nom).read_bytes(), tur)
        if u.path == "/holat":
            return self._holat_oqimi()
        if m := re.fullmatch(r"/rasm/(\d{1,20})", u.path):
            jpg = self.dastur.ilova.rasmlar.ol(int(m[1])) if int(m[1]) < 2**63 else None
            return self._javob(200, jpg, "image/jpeg", Cache_Control="private, max-age=86400") if jpg \
                else self._javob(404, b"")
        if m := re.fullmatch(r"/pleyer/(\d{1,18})/(\d{1,18})", u.path):
            return self._pleyer(int(m[1]), int(m[2]))
        if m := re.fullmatch(r"/video/(\d{1,18})/(\d{1,18})", u.path):
            return self._video(int(m[1]), int(m[2]))
        self._javob(404, "Bunday sahifa yo'q.".encode())

    # --- amallar
    def do_POST(self):
        if not self._ruxsat():
            return self._rad()
        try:
            uzunlik = int(self.headers.get("Content-Length", ""))
        except ValueError:
            uzunlik = -1
        if not 0 <= uzunlik <= 4 * 1024 * 1024:
            self.close_connection = True
            return self._json(413, dict(xato="So'rov juda katta."))
        tana = self.rfile.read(uzunlik)
        if self.headers.get_content_type() != "application/json":
            return self._json(415, dict(xato="JSON kerak."))
        nom = urlsplit(self.path).path.removeprefix("/api/")
        if nom not in _AMALLAR or not self.path.startswith("/api/"):
            return self._json(404, dict(xato="Bunday amal yo'q."))
        self._json(*self._amal(getattr(self.dastur.amallar, nom), tana))

    def _amal(self, amal, tana):
        try:
            kw = json.loads(tana)
            inspect.signature(amal).bind(**kw)
        except (ValueError, TypeError):
            return 400, dict(xato="So'rov noto'g'ri tuzilgan.")
        try:
            natija = amal(**kw)
            if inspect.iscoroutine(natija):
                natija = self.dastur.ilova.bajar(natija)
            return 200, natija or {}
        except (Xato, YuklabBolmaydi) as e:
            return 400, dict(xato=str(e))
        except KirishKerak:
            return 409, dict(xato="Avval Telegram hisobingizga kiring.")
        except (errors.RPCError, ConnectionError, TimeoutError) as e:
            return 502, dict(xato=xato_matni(e))
        except (ValueError, TypeError):
            jurnal.warning("Noto'g'ri qiymat", exc_info=True)
            return 400, dict(xato="So'rov noto'g'ri tuzilgan.")
        except Exception as e:
            jurnal.exception("Amal bajarilmadi")
            return 500, dict(xato=f"Kutilmagan xato: {type(e).__name__}")

    # --- jonli holat
    def _oyna_yopildimi(self) -> bool:
        """Oyna bu ulanishga hech narsa yozmaydi: o'qishga tayyor bo'lsa, demak yopilgan."""
        return bool(select.select([self.connection], [], [], 0)[0])

    def _holat_oqimi(self):
        self.close_connection = True
        i, d = self.dastur.ilova, self.dastur
        d.oyna_ochildi(1)
        try:
            self._boshi(200, "text/event-stream", None, Connection="close")
            n, rasm = i.holat_n, 0
            holat = i.bajar(i.holat())
            while not d._yopilmoqda.is_set():
                if holat is not None:
                    yangi_rasm = i.rasm_n
                    xabar = json.dumps(dict(holat, rasmlar=i.rasm_xabarlari(rasm)), ensure_ascii=False)
                    rasm = yangi_rasm
                    self.wfile.write(b"data: " + xabar.encode("utf-8", "replace") + b"\n\n")
                else:
                    self.wfile.write(b":\n\n")
                with i.xabar:
                    if i.xabar.wait_for(lambda: i.holat_n != n, 1):
                        n, holat = i.holat_n, i.oxirgi_holat
                    else:
                        holat = None
                if self._oyna_yopildimi():
                    return
        finally:
            d.oyna_ochildi(-1)

    # --- video
    def _pleyer(self, kanal, post):
        """Faqat bitta videoni ko'rsatadigan alohida oyna."""
        v = self.dastur.ilova.baza.video(kanal, post)
        if not v:
            return self._javob(404, "Video topilmadi.".encode())
        self._javob(200, f"""<!doctype html><html lang="uz"><meta charset="utf-8"><title>{html.escape(v["title"])}</title>
<link rel="icon" href="/belgi.svg"><link rel="stylesheet" href="/pleyer.css">
<video controls autoplay src="/video/{kanal}/{post}"></video></html>""".encode("utf-8", "replace"),
                    "text/html; charset=utf-8")

    def _video(self, kanal, post):
        i = self.dastur.ilova
        v = i.baza.video(kanal, post)
        if v and v["state"] == "tayyor" and os.path.isfile(v["path"]):
            with open(v["path"], "rb") as f:
                return self._oqim(os.fstat(f.fileno()).st_size, _TURLAR.get(v["ext"], "video/mp4"),
                                  lambda n: (f.seek(n * BLOK), f.read(BLOK))[1])
        try:
            h = i.bajar(i.manba.korish(kanal, post))
        except YuklabBolmaydi as e:
            return self._javob(403, str(e).encode())
        except KirishKerak:
            return self._javob(409, "Avval Telegram hisobingizga kiring.".encode())
        except (errors.RPCError, ConnectionError, TimeoutError) as e:
            return self._javob(502, xato_matni(e).encode())
        self._oqim(h.hajm, _TURLAR.get(v and v["ext"], "video/mp4"), lambda n: i.bajar(i.manba.korish_blogi(h, n)))

    def _oqim(self, hajm, tur, blok):
        """Pleyer so'ragan oraliqni bo'laklab beradi."""
        boshi, oxiri, holat, sarlavha = 0, hajm, 200, {}
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", "").strip())
        if m and (m[1] or m[2]):
            if m[1]:
                boshi, oxiri = int(m[1]), min(int(m[2]) + 1, hajm) if m[2] else hajm
            else:
                boshi = max(0, hajm - int(m[2]))
            if boshi >= hajm or boshi >= oxiri:
                return self._javob(416, b"", Content_Range=f"bytes */{hajm}")
            holat, sarlavha = 206, dict(Content_Range=f"bytes {boshi}-{oxiri - 1}/{hajm}")
        self._boshi(holat, tur, oxiri - boshi, Accept_Ranges="bytes", **sarlavha)
        self.connection.settimeout(None)            # pauza qilingan pleyer uzoq vaqt o'qimasligi mumkin
        try:
            while boshi < oxiri:
                n = boshi // BLOK
                baytlar = blok(n)[boshi - n * BLOK:oxiri - n * BLOK]
                if not baytlar:
                    raise ConnectionError("fayl kutilganidan qisqa")
                self.wfile.write(baytlar)
                boshi += len(baytlar)
        except (YuklabBolmaydi, KirishKerak, errors.RPCError, OSError) as e:
            self.close_connection = True            # sarlavha ketib bo'lgan: pleyer uzilishni o'zi sezadi
            if not isinstance(e, socket.error):
                jurnal.warning("Video oqimi to'xtadi: %s", type(e).__name__)
        finally:
            self.connection.settimeout(self.timeout)
