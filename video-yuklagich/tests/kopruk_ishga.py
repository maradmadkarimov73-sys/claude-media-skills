"""Ko'prikni mini Telegram'ga yo'naltirib ishga tushiradi: Claude ilovasi o'rnidagi sinov oynasi shu jarayon bilan gaplashadi.

    python kopruk_ishga.py <loyiha papkasi> <port> <ochiq kalit PEM fayli> <ochilgan manzillar yoziladigan fayl>
"""
import sys

loyiha, port, kalit, yozuv = sys.argv[1:]
sys.path.append(loyiha)                 # faqat tests/ uchun; dastur o'rnatilgan joyidan olinadi

from dastur import kopruk, tizim        # noqa: E402
from tests import soxta_telegram as st  # noqa: E402


def yoz(*a):
    with open(yozuv, "a", encoding="utf-8") as f:
        print(*a, file=f)


yoz("DASTUR", tizim.__file__, sys.executable)
st.ulash(ochiq_kalit=open(kalit).read(), port=int(port))
tizim.oyna_och = lambda manzil: yoz("OYNA", manzil)
tizim.faylni_och = tizim.havolani_och = tizim.papkada_korsat = lambda yol: yoz("OCHILDI", yol)
kopruk.asosiy()
