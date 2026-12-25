"""Matn bilan ishlash: sarlavha, qidiruv kaliti, fayl nomi, Telegram havolasi."""
import re
import unicodedata
from difflib import get_close_matches
from urllib.parse import parse_qs, urlsplit

_APOSTROFLAR = "‘’ʻʼ`´'ʹ′"
_KIRILL = str.maketrans({
    **dict(zip("абвгдезийклмнопрстуфхэўқғҳы", "abvgdeziyklmnoprstufheoqghi")),
    "ё": "yo", "ж": "j", "ц": "s", "ч": "ch", "ш": "sh", "щ": "sh", "ю": "yu", "я": "ya", "ъ": "", "ь": "",
    "x": "h", **dict.fromkeys(_APOSTROFLAR, ""),
})
_BOTIQ_NOMLAR = {"CON", "PRN", "AUX", "NUL", *(f"{p}{n}" for p in ("COM", "LPT") for n in range(1, 10))}

KENGAYTMALAR = {
    "video/mp4": ".mp4", "video/x-matroska": ".mkv", "video/webm": ".webm", "video/quicktime": ".mov",
    "video/x-msvideo": ".avi", "video/mpeg": ".mpg", "video/3gpp": ".3gp", "video/x-ms-wmv": ".wmv",
    "video/x-flv": ".flv", "video/mp2t": ".ts", "video/ogg": ".ogv", "video/x-m4v": ".m4v",
}
_RUXSAT = {*KENGAYTMALAR.values(), ".mpeg", ".m2ts", ".mts"}


def sarlavha(izoh: str, fayl: str | None, post: int) -> str:
    for qator in (izoh or "").splitlines():
        if qator := qator.strip():
            return qator[:100]
    return re.sub(r"\.[^.]+$", "", fayl or "").strip()[:100] or f"Video {post}"


def kalit(s: str) -> str:
    """Qidiruv uchun: kirill = lotin, x = h, o' = o. So'zlar bo'sh joy bilan ajratiladi, chetlarida ham bo'sh joy bor."""
    s = unicodedata.normalize("NFKC", s).casefold().translate(_KIRILL).replace("ye", "e").replace("ts", "s")
    sozlar = re.findall(r"\d+|[^\W\d_]+", s)
    return " " + "".join((w.lstrip("0") or "0" if w.isdecimal() else w) + " " for w in sozlar)


def oxshash(soz: str, lugat) -> list[str]:
    """Xato yozilgan so'zga eng yaqin so'z; qo'shimchali uzun so'zning boshi ham solishtiriladi."""
    yaqin = {w[:len(soz) + d] for w in lugat if w[0] == soz[0] and len(w) >= len(soz) - 2 for d in (0, 1, 2)}
    return get_close_matches(soz, yaqin, n=1, cutoff=0.78)


def _toza(s: str, uzunlik: int) -> str:
    s = "".join(" " if h in '<>:"/\\|?*\t\r\n' else h for h in s
                if h in "\u200d\t\r\n" or unicodedata.category(h) not in ("Cc", "Cf", "Cs", "Co", "Cn"))
    return re.sub(r"\s+", " ", s)[:uzunlik].strip(" .")


def fayl_nomi(post: int, nom: str, kengaytma: str, uzunlik: int = 80) -> str:
    """Windows'da yaroqli nom; boshida post raqami turgani uchun takrorlanmaydi."""
    nom = _toza(nom, uzunlik)
    return f"{post} - {nom}{kengaytma}" if nom else f"{post}{kengaytma}"


def papka_nomi(nom: str) -> str:
    nom = _toza(nom, 60) or "Kanal"
    return nom + "_" if nom.split(".")[0].strip().upper() in _BOTIQ_NOMLAR else nom


def kengaytma(mime: str, fayl: str | None) -> str:
    """Faqat video turlari: kanaldagi fayl nomi .exe bo'lsa ham diskka .mp4 bo'lib tushadi."""
    topildi = re.search(r"\.\w{1,5}$", (fayl or "").lower())
    return topildi[0] if topildi and topildi[0] in _RUXSAT else KENGAYTMALAR.get(mime, ".mp4")


def video_fayli(fayl: str | None) -> bool:
    """Turi ko'rsatilmagan fayl nomidan video ekani bilinadimi (.ts dasturchilarning fayli ham bo'lishi mumkin)."""
    topildi = re.search(r"\.\w{1,5}$", (fayl or "").lower())
    return bool(topildi) and topildi[0] in _RUXSAT - {".ts"}


def havola(s: str) -> tuple | None:
    """t.me havolasi -> (kanal raqami yoki nomi, post). Taklif havolasi -> ("taklif", None)."""
    s = s.strip()
    if re.match(r"(t|telegram)\.me/", s, re.I):
        s = "https://" + s
    try:
        u = urlsplit(s)
    except ValueError:
        return None
    if u.scheme == "tg":
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        kanal, post = q.get("channel") or q.get("domain"), q.get("post", "")
        return (int(kanal) if kanal.isdecimal() else kanal, int(post) if post.isdecimal() else None) if kanal else None
    if u.scheme not in ("http", "https") or (u.hostname or "").lower() not in ("t.me", "telegram.me", "www.t.me"):
        return None
    qism = [x for x in u.path.split("/") if x]
    if qism and (qism[0].startswith("+") or qism[0] == "joinchat"):
        return ("taklif", None)
    if len(qism) >= 2 and qism[0] == "c" and all(x.isdecimal() for x in qism[1:]):
        return int(qism[1]), int(qism[-1]) if len(qism) > 2 else None
    if qism and qism[0] == "s":
        qism = qism[1:]
    if qism and re.fullmatch(r"[A-Za-z]\w{3,31}", qism[0]) and all(x.isdecimal() for x in qism[1:]):
        return qism[0], int(qism[-1]) if len(qism) > 1 else None
    return None


def hajm(b: float) -> str:
    if b >= 1024**3:
        return f"{b / 1024**3:.1f} GB"
    mb = b / 1024**2
    return f"{mb:.1f} MB" if 0 < mb < 10 else f"{mb:.0f} MB"
