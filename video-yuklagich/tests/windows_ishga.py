"""Windows (yoki Wine) ichida: tayyor paketni mini Telegram'ga yo'naltirib ishga tushiradi, oyna o'rniga manzilini yozadi.

    python\\python.exe windows_ishga.py <loyiha papkasi> <port> <ochiq kalit PEM fayli>
"""
import sys

loyiha, port, kalit = sys.argv[1:]
sys.path.append(loyiha)                 # faqat tests/ uchun; dastur va kutubxonalar paketdan olinadi

from dastur import __main__, tizim      # noqa: E402
from tests import soxta_telegram as st  # noqa: E402

assert "VideoYuklagich" in tizim.__file__
st.ulash(ochiq_kalit=open(kalit).read(), port=int(port))
tizim.oyna_och = lambda manzil: print("MANZIL", manzil, flush=True)
tizim.faylni_och = tizim.havolani_och = lambda yol: print("OCHILDI", yol, flush=True)
tizim.xato_oynasi = lambda matn: print("XATO", matn, flush=True)
print("PAPKALAR", tizim.malumot_papkasi(), "|", tizim.videolar_papkasi(), flush=True)
__main__.asosiy()
