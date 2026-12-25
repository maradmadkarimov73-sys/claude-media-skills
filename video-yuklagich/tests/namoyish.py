"""Namoyish uchun mini Telegram: haqiqiy (ffmpeg yasagan) videolari bor kanallar. Oyna va Windows sinovlari ishlatadi."""
import io
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from . import soxta_telegram as st

_MANBALAR = [
    "testsrc2=s=640x360:r=25", "gradients=s=640x360:r=25:c0=0x0b6b5d:c1=0xffc46b:n=2:speed=0.05",
    "mandelbrot=s=640x360:r=25:start_scale=2", "gradients=s=640x360:r=25:c0=0x7a1f3d:c1=0x20304f:n=2:speed=0.05",
    "life=s=640x360:r=25:mold=10:life_color=#6bd0ff:death_color=#0a1a24:ratio=0.1",
    "gradients=s=640x360:r=25:c0=0x204080:c1=0xd0e8ff:c2=0x305030:n=3:speed=0.05", "smptehdbars=s=640x360:r=25",
]


def _video(papka: Path, n: int, soniya: int) -> tuple[bytes, bytes, bytes]:
    fayl = papka / f"{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", _MANBALAR[n], "-f", "lavfi", "-i",
                    f"sine=f={220 + 60 * n}", "-t", str(soniya), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt",
                    "yuv420p", "-c:a", "aac", "-movflags", "+faststart", str(fayl)], check=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", str(fayl), "-frames:v", "1", "-f", "image2pipe", "-c:v",
                        "png", "-"], check=True, capture_output=True).stdout
    rasm = Image.open(io.BytesIO(r)).convert("RGB")
    katta, kichik = io.BytesIO(), io.BytesIO()
    rasm.resize((320, 180)).save(katta, "JPEG", quality=80)
    rasm.resize((40, 22)).save(kichik, "JPEG", quality=20)
    boshi = kichik.getvalue().index(b"\xff\xda")
    return fayl.read_bytes(), katta.getvalue(), bytes([1, 22, 40]) + kichik.getvalue()[boshi + 14:-2]


def videolar(soniya=6):
    with tempfile.TemporaryDirectory() as p, ThreadPoolExecutor(3) as ip:
        return list(ip.map(lambda n: _video(Path(p), n, soniya), range(len(_MANBALAR))))


def toldir(tg: st.SoxtaTelegram, soniya=6):
    """Kanallar va videolarni joylaydi."""
    v = videolar(soniya)

    def qoy(k, n, matn, **kw):
        baytlar, rasm, xira = v[n % len(v)]
        return k.video(baytlar, matn=matn, rasm=rasm, siqilgan=xira, davomi=kw.pop("davomi", soniya), eni=640, boyi=360,
                       dc=2 if n % 2 else 4, **kw)
    kurs = tg.kanal("Python kursi (yopiq)")
    mavzular = ["O'rnatish va birinchi dastur", "O'zgaruvchilar", "Shartli operatorlar", "Sikllar: for va while",
                "Funksiyalar", "Ro'yxatlar va lug'atlar", "Fayllar bilan ishlash", "Xatolarni ushlash", "Klasslar",
                "Modullar va paketlar", "Telegram bot yozamiz", "Bazalar bilan ishlash: SQLite va PostgreSQL, indekslar, "
                "tranzaksiyalar hamda so'rovlarni tezlashtirish usullari", "Yakuniy loyiha"]
    for i in range(78):
        mavzu = mavzular[i % len(mavzular)]
        qoy(kurs, i, f"{i + 1}-dars. {mavzu}\n\nDars materiallari va uy vazifasi shu yerda. Savollar guruhda.\n#python",
            himoya=i == 75, davomi=600 + i * 37, kun=i * 2)
    oshpaz = tg.kanal("Oshxona sirlari")
    for i, m in enumerate(["Палов тайёрлаш", "Lag'mon hamiri", "Somsa", "Norin"]):
        qoy(oshpaz, i + 1, m)
    himoyali = tg.kanal("Maxfiy marafon", himoya=True)
    for i in range(3):
        qoy(himoyali, i, f"{i + 1}-kun")
    tg.kanal("Bo'sh kanal").post(matn="salom")
    tg.kanal("Suhbatlar guruhi", guruh=True).post(matn="salom")
    yangilik = tg.kanal("Yangiliklar", username="yangiliklar_kanali")
    qoy(yangilik, 2, "Kun xabarlari")
    return kurs, oshpaz, himoyali, yangilik
