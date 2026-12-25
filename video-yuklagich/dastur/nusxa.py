"""Katalogning Claude xotirasiga mos nusxasi: kichik JSON hujjatlar. Telegram kalitlari unga hech qachon tushmaydi."""
import base64
import hashlib
import json

from .baza import _VIDEO

CHEGARA = 120_000       # bayt: Claude bazasida bitta hujjat 256 KB, matn ichiga o'ralganda esa hajm oshadi
_KANAL = ("id", "title", "access_hash", "username", "protected", "is_group", "position", "member", "last_id", "synced_at")
_YUKLASH = ("id", "channel_id", "message_id", "state", "done", "path", "error", "finished_at")
_VIDEOLAR = (*_VIDEO, "deleted")


def _json(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def _bolakla(qatorlar):
    bolak, hajm = [], 0
    for q in qatorlar:
        uzunlik = len(_json(q).encode("utf-8", "replace")) + 1
        if bolak and hajm + uzunlik > CHEGARA:
            yield bolak
            bolak, hajm = [], 0
        bolak.append(q)
        hajm += uzunlik
    if bolak:
        yield bolak


def _oching(qator, ustunlar):
    """Bazadagi qator -> JSON: 64 bitli raqamlar matn, baytlar base64 bo'ladi."""
    natija = []
    for u in ustunlar:
        x = qator[u]
        if u in ("access_hash", "doc_id"):
            x = str(x)
        elif isinstance(x, bytes):
            x = base64.b64encode(x).decode()
        natija.append(x)
    return natija


def _yopish(qator, ustunlar) -> dict:
    d = dict(zip(ustunlar, qator, strict=True))
    for u in ("access_hash", "doc_id"):
        if u in d:
            d[u] = int(d[u])
    if d.get("preview") is not None:
        d["preview"] = base64.b64decode(d["preview"])
    return d


def ol(baza) -> dict[str, dict]:
    """Hozirgi katalog: hujjat nomi -> hujjat."""
    hujjatlar = {"hisob": dict(hisob=baza.sozlama("hisob"))}

    def qosh(nom, sorov, ustunlar, qiymat=(), **qoshimcha):
        for n, bolak in enumerate(_bolakla(_oching(q, ustunlar) for q in baza._oqi(sorov, qiymat))):
            hujjatlar[f"{nom}-{n}"] = dict(qoshimcha, qatorlar=bolak)

    qosh("kanallar", "SELECT * FROM channels ORDER BY id", _KANAL)
    for (kanal,) in baza._oqi("SELECT DISTINCT channel_id FROM videos ORDER BY 1"):
        qosh(f"videolar-{kanal}", "SELECT * FROM videos WHERE channel_id = ? ORDER BY message_id", _VIDEOLAR, (kanal,),
             kanal=kanal)
    qosh("yuklashlar", "SELECT * FROM downloads ORDER BY id", _YUKLASH)
    return hujjatlar


def belgilar(hujjatlar) -> dict[str, str]:
    """Har bir hujjatning qisqa belgisi: qaysilari o'zgarganini bilish uchun."""
    return {nom: hashlib.sha256(_json(h).encode("utf-8", "replace")).hexdigest()[:16] for nom, h in hujjatlar.items()}


def tikla(baza, hujjatlar):
    """Mahalliy katalog o'rniga nusxadagisini qo'yadi. Shu kompyuterdagi kalit va sozlamalarga tegmaydi."""
    def qatorlar(nom, ustunlar):
        return [_yopish(q, ustunlar) for h in hujjatlar if h.split("-")[0] == nom for q in hujjatlar[h]["qatorlar"]]

    def qoy(u, jadval, ustunlar, qiymatlar):
        u.executemany(f"INSERT INTO {jadval} ({', '.join(ustunlar)}) VALUES ({', '.join(':' + x for x in ustunlar)})",
                      qiymatlar)

    baza.tozala()
    with baza._yoz() as u:
        qoy(u, "channels", _KANAL, qatorlar("kanallar", _KANAL))
    ochirilgan = []
    for h in hujjatlar.values():
        if "kanal" in h:
            videolar = [_yopish(q, _VIDEOLAR) for q in h["qatorlar"]]
            baza.videolarni_saqla(h["kanal"], videolar)
            ochirilgan += [(h["kanal"], v["message_id"]) for v in videolar if v["deleted"]]
    with baza._yoz() as u:
        u.executemany("UPDATE videos SET deleted = 1 WHERE channel_id = ? AND message_id = ?", ochirilgan)
        qoy(u, "downloads", _YUKLASH, qatorlar("yuklashlar", _YUKLASH))
        u.execute("UPDATE downloads SET state = 'navbat' WHERE state = 'yuklanmoqda'")
    baza.sozla(hisob=hujjatlar.get("hisob", {}).get("hisob"))
