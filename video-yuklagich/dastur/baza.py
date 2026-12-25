"""Mahalliy katalog: kanallar, videolar, yuklash navbati, sozlamalar (SQLite)."""
import contextlib
import json
import sqlite3
import threading
import time
from pathlib import Path

from .matn import kalit, oxshash

_TARTIB = {"yangi": "v.posted_at DESC, v.message_id DESC", "eski": "v.posted_at, v.message_id", "hajm": "v.size DESC"}
_HOLAT = {"yuklangan": "d.state = 'tayyor'", "yuklanmagan": "(d.state IS NULL OR d.state <> 'tayyor')"}
_VIDEO = ("message_id", "title", "caption", "file_name", "ext", "mime", "duration", "size", "width", "height",
          "posted_at", "protected", "doc_id", "preview")
_KORINADI = """FROM videos v JOIN channels c ON c.id = v.channel_id AND c.member
               LEFT JOIN downloads d ON d.channel_id = v.channel_id AND d.message_id = v.message_id
               WHERE NOT v.deleted"""


class _Sqlite:
    """Bitta yozuvchi ulanish va bir nechta o'qiydigan ulanish: o'qish yozishni kutib qolmaydi."""

    def __init__(self, yol, schema: str):
        self.yol = Path(yol)
        self._qulf = threading.RLock()
        self._boshlari: list[sqlite3.Connection] = []
        self.ozgarish = 0
        try:
            self._yozuvchi = self._ulan(schema)
        except sqlite3.DatabaseError:       # fayl buzilgan: chetga olamiz, katalog qaytadan o'qiladi
            for f in self.yol.parent.glob(self.yol.name + "*"):
                if "buzilgan" not in f.name:
                    f.replace(f"{f}.buzilgan-{int(time.time())}")
            self._yozuvchi = self._ulan(schema)

    def _ulan(self, schema=None):
        u = sqlite3.connect(self.yol, timeout=30, isolation_level=None, check_same_thread=False)
        try:
            u.row_factory = sqlite3.Row
            u.execute("PRAGMA foreign_keys = ON")
            if schema:
                u.execute("PRAGMA journal_mode = WAL")
                u.executescript(schema)
            u.execute("PRAGMA synchronous = NORMAL")
        except BaseException:
            u.close()
            raise
        return u

    @contextlib.contextmanager
    def _yoz(self):
        with self._qulf:
            self._yozuvchi.execute("BEGIN IMMEDIATE")
            try:
                yield self._yozuvchi
            except BaseException:
                self._yozuvchi.execute("ROLLBACK")
                raise
            self._yozuvchi.execute("COMMIT")
            self.ozgarish += 1

    def _oqi(self, sql, qiymatlar=()):
        with self._qulf:
            u = self._boshlari.pop() if self._boshlari else None
        u = u or self._ulan()
        try:
            return u.execute(sql, qiymatlar).fetchall()
        finally:
            with self._qulf:
                self._boshlari.append(u)

    def yop(self):
        with self._qulf:
            for u in [*self._boshlari, self._yozuvchi]:
                u.close()
            self._boshlari.clear()


class Baza(_Sqlite):
    def __init__(self, yol):
        super().__init__(yol, Path(__file__).with_name("schema.sql").read_text("utf-8"))
        self._lugat = (None, set())
        with self._yoz() as u:              # dastur o'tgan safar yuklash o'rtasida yopilgan bo'lsa
            u.execute("UPDATE downloads SET state = 'navbat' WHERE state = 'yuklanmoqda'")

    # --- sozlamalar
    def sozlama(self, nom, standart=None):
        qator = self._oqi("SELECT value FROM settings WHERE key = ?", (nom,))
        return json.loads(qator[0][0]) if qator else standart

    def sozla(self, **qiymatlar):
        with self._yoz() as u:
            u.executemany("INSERT INTO settings VALUES (?, ?) ON CONFLICT DO UPDATE SET value = excluded.value",
                          [(k, json.dumps(v)) for k, v in qiymatlar.items()])

    def tozala(self):
        """Hisobdan chiqilganda: katalog o'chadi, sozlamalar va yuklangan fayllar qoladi."""
        with self._yoz() as u:
            for jadval in ("downloads", "videos", "channels"):
                u.execute(f"DELETE FROM {jadval}")

    # --- kanallar
    def kanallarni_saqla(self, kanallar):
        with self._yoz() as u:
            u.execute("UPDATE channels SET member = 0")
            u.executemany(
                """INSERT INTO channels (id, title, access_hash, username, protected, is_group, position)
                   VALUES (:id, :title, :access_hash, :username, :protected, :is_group, :position)
                   ON CONFLICT DO UPDATE SET title = excluded.title, access_hash = excluded.access_hash, member = 1,
                     username = excluded.username, protected = excluded.protected, is_group = excluded.is_group,
                     position = excluded.position""", kanallar)

    def kanal_holati(self, id, **maydonlar):
        self._yangila("channels", id, maydonlar)

    def _yangila(self, jadval, id, maydonlar):
        with self._yoz() as u:
            u.execute(f"UPDATE {jadval} SET {', '.join(f'{k} = ?' for k in maydonlar)} WHERE id = ?",
                      (*maydonlar.values(), id))

    def kanallar(self):
        return [dict(q) for q in self._oqi(
            """SELECT c.*, count(v.message_id) AS videos, coalesce(sum(v.size), 0) AS size
               FROM channels c LEFT JOIN videos v ON v.channel_id = c.id AND NOT v.deleted
               WHERE c.member GROUP BY c.id ORDER BY c.position""")]

    def kanallar_soni(self) -> int:
        return self._oqi("SELECT count(*) FROM channels WHERE member")[0][0]

    def kanal(self, id):
        qator = self._oqi("SELECT * FROM channels WHERE id = ?", (id,))
        return dict(qator[0]) if qator else None

    # --- videolar
    def videolarni_saqla(self, kanal, videolar):
        qatorlar = [dict(v, channel_id=kanal, search=kalit(f"{v['title']} {v['caption']} {v['file_name'] or ''}"))
                    for v in videolar]
        ustunlar = ("channel_id", *_VIDEO, "search")
        with self._yoz() as u:
            u.executemany(
                f"""INSERT INTO videos ({', '.join(ustunlar)}) VALUES ({', '.join(':' + x for x in ustunlar)})
                    ON CONFLICT DO UPDATE SET deleted = 0,
                    {', '.join(f'{x} = excluded.{x}' for x in ustunlar[2:])}""", qatorlar)

    def ochirildi(self, kanal, postlar):
        with self._yoz() as u:
            u.executemany("UPDATE videos SET deleted = 1 WHERE channel_id = ? AND message_id = ?",
                          [(kanal, p) for p in postlar])

    def postlar(self, kanal):
        return {q[0] for q in self._oqi("SELECT message_id FROM videos WHERE channel_id = ? AND NOT deleted", (kanal,))}

    def video(self, kanal, post):
        qator = self._oqi(
            """SELECT v.*, c.title AS channel_title, c.username, c.protected AS kanal_himoyasi, d.id AS download_id,
                      d.state, d.path, d.error FROM videos v JOIN channels c ON c.id = v.channel_id
               LEFT JOIN downloads d ON d.channel_id = v.channel_id AND d.message_id = v.message_id
               WHERE v.channel_id = ? AND v.message_id = ?""", (kanal, post))
        if not qator:
            return None
        v = dict(qator[0])
        kanal_himoyasi = v.pop("kanal_himoyasi")
        return dict(v, protected=v["protected"] or kanal_himoyasi)

    def videolar(self, kanal=None, sorov="", tartib="yangi", holat=None, soni=60, dan=0):
        """Ro'yxatning bir qismi. Xato yozilgan so'z topilmasa, eng yaqin so'z bilan qidiradi."""
        sozlar = kalit(sorov).split()
        if sorov.strip() and not sozlar:
            return dict(videolar=[], jami=0, hajm=0, tuzatildi=None)
        natija = self._videolar(kanal, sozlar, tartib, holat, soni, dan)
        if sozlar and not natija["jami"]:
            tuzatilgan = self._tuzat(sozlar)
            if tuzatilgan != sozlar:
                natija = self._videolar(kanal, tuzatilgan, tartib, holat, soni, dan)
                natija["tuzatildi"] = " ".join(tuzatilgan) if natija["jami"] else None
        return natija

    @staticmethod
    def _shart(kanal, sozlar, holat):
        shart, qiymat = "", []
        if kanal is not None:
            shart, qiymat = " AND v.channel_id = ?", [kanal]
        for s in sozlar:                    # raqam butun, qisqa so'z boshidan, uzun so'z istalgan joyidan mos keladi
            shart += " AND instr(v.search, ?)"
            qiymat.append(f" {s} " if s.isdecimal() else f" {s}" if len(s) < 3 else s)
        if holat in _HOLAT:
            shart += " AND " + _HOLAT[holat]
        return shart, qiymat

    def _videolar(self, kanal, sozlar, tartib, holat, soni, dan):
        shart, qiymat = self._shart(kanal, sozlar, holat)
        jami, hajm = self._oqi(f"SELECT count(*), coalesce(sum(v.size), 0) {_KORINADI}{shart}", qiymat)[0]
        qatorlar = self._oqi(
            f"""SELECT v.channel_id, v.message_id, v.title, v.caption, v.duration, v.size, v.posted_at, v.doc_id,
                       v.preview, v.width, v.height, v.protected OR c.protected AS protected, c.title AS channel_title,
                       c.username, d.id AS download_id, d.state, d.path, d.error
                {_KORINADI}{shart} ORDER BY {_TARTIB.get(tartib, _TARTIB['yangi'])} LIMIT ? OFFSET ?""",
            [*qiymat, soni, dan]) if jami else []
        return dict(videolar=[dict(q) for q in qatorlar], jami=jami, hajm=hajm, tuzatildi=None)

    def topilganlar(self, kanal=None, sorov="", holat=None):
        """Shu qidiruvga mos barcha videolarning (kanal, post) juftlari, eskidan yangiga."""
        shart, qiymat = self._shart(kanal, kalit(sorov).split(), holat)
        return [tuple(q) for q in self._oqi(
            f"SELECT v.channel_id, v.message_id {_KORINADI}{shart} ORDER BY {_TARTIB['eski']}", qiymat)]

    def yuklash_hisobi(self, kanal=None, sorov="") -> dict:
        """Shu qidiruvdagi hali navbatga qo'yilmagan videolar: nechta, qancha joy, nechtasi himoyalangan."""
        shart, qiymat = self._shart(kanal, kalit(sorov).split(), None)
        himoya = "(v.protected OR c.protected)"
        return dict(self._oqi(
            f"""SELECT coalesce(sum(NOT {himoya}), 0) AS soni, coalesce(sum(v.size * NOT {himoya}), 0) AS hajm,
                       coalesce(sum({himoya}), 0) AS himoyalangan {_KORINADI}{shart}
                AND (d.state IS NULL OR d.state IN ('toxtatildi', 'xato'))""", qiymat)[0])

    def _tuzat(self, sozlar):
        if self._lugat[0] != self.ozgarish:
            nishon = self.ozgarish
            self._lugat = nishon, {w for q in self._oqi("SELECT search FROM videos WHERE NOT deleted")
                                   for w in q[0].split() if len(w) > 3}
        lugat = self._lugat[1]
        return [s if len(s) < 4 or s.isdecimal() or any(s in w for w in lugat) else (oxshash(s, lugat) or [s])[0]
                for s in sozlar]

    # --- yuklash navbati
    def navbatga(self, juftlar):
        """Himoyalangan video navbatga hech qachon kirmaydi."""
        natija = dict(qoshildi=0, himoyalangan=0)
        with self._yoz() as u:
            for kanal, post in juftlar:
                q = u.execute(
                    """SELECT v.protected OR c.protected AS himoya, d.state FROM videos v
                       JOIN channels c ON c.id = v.channel_id
                       LEFT JOIN downloads d ON d.channel_id = v.channel_id AND d.message_id = v.message_id
                       WHERE v.channel_id = ? AND v.message_id = ? AND NOT v.deleted""", (kanal, post)).fetchone()
                if q is None or q["state"] in ("navbat", "yuklanmoqda", "tayyor"):
                    continue
                if q["himoya"]:
                    natija["himoyalangan"] += 1
                    continue
                u.execute("""INSERT INTO downloads (channel_id, message_id) VALUES (?, ?)
                             ON CONFLICT DO UPDATE SET state = 'navbat', error = NULL""", (kanal, post))
                natija["qoshildi"] += 1
        return natija

    _YUKLASH = """SELECT d.*, v.title, v.size, v.ext, v.doc_id, c.title AS channel_title FROM downloads d
                  JOIN videos v ON v.channel_id = d.channel_id AND v.message_id = d.message_id
                  JOIN channels c ON c.id = d.channel_id"""

    def yuklashlar(self):
        return [dict(q) for q in self._oqi(self._YUKLASH + " ORDER BY d.id")]

    def yuklash_sahifasi(self, dan=0, soni=100):
        """Oynadagi ro'yxat: avval yuklanayotgani, keyin navbatdagilar, eng oxirida tayyorlari (yangisi tepada)."""
        return [dict(q) for q in self._oqi(self._YUKLASH + """
            ORDER BY CASE d.state WHEN 'yuklanmoqda' THEN 0 WHEN 'xato' THEN 1 WHEN 'navbat' THEN 2
                                  WHEN 'toxtatildi' THEN 3 ELSE 4 END, d.finished_at DESC, d.id LIMIT ? OFFSET ?""",
                                                      (soni, dan))]

    def yuklash_soni(self) -> dict[str, int]:
        return {q[0]: q[1] for q in self._oqi("SELECT state, count(*) FROM downloads GROUP BY state")}

    def yuklash(self, id):
        qator = self._oqi(self._YUKLASH + " WHERE d.id = ?", (id,))
        return dict(qator[0]) if qator else None

    def navbatdagi(self):
        qator = self._oqi(self._YUKLASH + " WHERE d.state = 'navbat' ORDER BY d.id LIMIT 1")
        return dict(qator[0]) if qator else None

    def yuklash_holati(self, id, **maydonlar):
        self._yangila("downloads", id, maydonlar)

    def yuklashlarni_otkaz(self, dan, ga, idlar=None):
        """`dan` holatlaridagi yuklashlarni `ga` holatiga o'tkazadi (idlar berilmasa hammasini)."""
        sorov = f"UPDATE downloads SET state = ?, error = NULL WHERE state IN ({', '.join('?' * len(dan))})"
        with self._yoz() as u:
            if idlar is None:
                u.execute(sorov, (ga, *dan))
            else:
                u.executemany(sorov + " AND id = ?", [(ga, *dan, i) for i in idlar])

    def yuklashni_ochir(self, id):
        with self._yoz() as u:
            u.execute("DELETE FROM downloads WHERE id = ?", (id,))


class Rasmlar(_Sqlite):
    """Video rasmlarining keshi. O'chib ketsa ham zarari yo'q, qayta yuklanadi."""

    def __init__(self, yol, eng_kop=20_000):
        super().__init__(yol, "CREATE TABLE IF NOT EXISTS thumbs (n INTEGER PRIMARY KEY AUTOINCREMENT, "
                              "doc_id INTEGER UNIQUE, jpg BLOB NOT NULL)")
        self.eng_kop = eng_kop

    def ol(self, doc_id):
        qator = self._oqi("SELECT jpg FROM thumbs WHERE doc_id = ?", (doc_id,))
        return qator[0][0] if qator else None

    def bor(self, idlar) -> set[int]:
        idlar = list(idlar)
        return {q[0] for q in self._oqi(
            f"SELECT doc_id FROM thumbs WHERE doc_id IN ({', '.join('?' * len(idlar))})", idlar)}

    def qoy(self, doc_id, jpg):
        with self._yoz() as u:
            u.execute("INSERT OR REPLACE INTO thumbs (doc_id, jpg) VALUES (?, ?)", (doc_id, jpg))
            u.execute("DELETE FROM thumbs WHERE n <= (SELECT max(n) FROM thumbs) - ?", (self.eng_kop,))

    def tozala(self):
        with self._yoz() as u:
            u.execute("DELETE FROM thumbs")


class _Xotirada(_Sqlite):
    """Diskka hech narsa yozmaydigan baza: bitta ulanish, navbat bilan ishlatiladi."""

    def _ulan(self, schema=None):
        u = sqlite3.connect(":memory:", isolation_level=None, check_same_thread=False)
        u.row_factory = sqlite3.Row
        u.execute("PRAGMA foreign_keys = ON")
        u.executescript(schema)
        return u

    def _oqi(self, sql, qiymatlar=()):
        with self._qulf:
            return self._yozuvchi.execute(sql, qiymatlar).fetchall()


class XotiradagiBaza(_Xotirada, Baza):
    """Katalogi Claude xotirasida turadigan baza. Shu kompyuterda faqat sozlamalar (kirish kaliti, papka) qoladi."""

    def __init__(self, yol):
        self._sozlama_yoli = Path(yol)
        super().__init__(yol)
        try:
            super().sozla(**json.loads(self._sozlama_yoli.read_text("utf-8")))
        except (OSError, ValueError, TypeError):
            pass

    def sozla(self, **qiymatlar):
        with self._qulf:
            super().sozla(**qiymatlar)
            hammasi = {q[0]: json.loads(q[1]) for q in self._oqi("SELECT key, value FROM settings")}
            vaqtincha = self._sozlama_yoli.with_suffix(".yangi")
            vaqtincha.write_text(json.dumps(hammasi), "utf-8")
            vaqtincha.replace(self._sozlama_yoli)


class XotiradagiRasmlar(_Xotirada, Rasmlar):
    def __init__(self):
        super().__init__("rasmlar", eng_kop=3000)
