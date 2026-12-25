"""Dasturni ishga tushirish: python -m dastur"""
import json
import logging
import logging.handlers
import os
import platform
import sys
import threading
import time
import urllib.request
from pathlib import Path

from . import VERSIYA

jurnal = logging.getLogger("dastur")


class _Yagona:
    """Dastur bir vaqtda faqat bitta nusxada ishlaydi; ikkinchisi birinchisining oynasini ochadi."""

    def __init__(self, papka: Path):
        papka.mkdir(parents=True, exist_ok=True)
        self._manzil = papka / "oyna.json"
        self._fayl = open(papka / "qulf", "a+b")

    def _qulfla(self) -> bool:
        try:
            if os.name == "nt":
                import msvcrt
                self._fayl.seek(0)
                msvcrt.locking(self._fayl.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self._fayl, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            return False

    def ol(self) -> str | None:
        """None: biz yagona nusxamiz. Aks holda ishlab turgan nusxaning manzili."""
        tugash = time.monotonic() + 30
        while not self._qulfla():
            try:
                manzil = json.loads(self._manzil.read_text())
                ochuvchi = urllib.request.build_opener(urllib.request.ProxyHandler({}), _Qaytmas)
                if ochuvchi.open(manzil, timeout=3).status == 303:
                    return manzil
            except (OSError, ValueError):
                pass                            # hali ochilyapti yoki yopilyapti
            if time.monotonic() > tugash:
                raise RuntimeError("Dasturning oldingi nusxasi yopilmayapti. Kompyuterni qayta yoqib ko'ring.")
            time.sleep(0.3)
        self._manzil.unlink(missing_ok=True)
        return None

    def elon(self, manzil):
        self._manzil.write_text(json.dumps(manzil))

    def yashir(self):
        self._manzil.unlink(missing_ok=True)

    def yop(self):
        self._fayl.close()


class _Qaytmas(urllib.request.HTTPErrorProcessor):
    """303 javobining ortidan bormaydi."""

    def http_response(self, request, response):
        return response


def _jurnalni_och(papka: Path):
    ishlovchi = logging.handlers.RotatingFileHandler(papka / "jurnal.txt", maxBytes=1_000_000, backupCount=1,
                                                     encoding="utf-8")
    ishlovchi.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    ildiz = logging.getLogger()
    ildiz.addHandler(ishlovchi)
    ildiz.setLevel(logging.WARNING)
    jurnal.setLevel(logging.INFO)
    logging.getLogger("telethon").setLevel(logging.ERROR)       # internetsiz har 3 soniyada yozib, jurnalni to'ldiradi
    return ishlovchi


def ishga_tushir(malumot: Path, videolar: Path, tizim):
    ishlovchi = yagona = None
    try:
        yagona = _Yagona(malumot)
        if manzil := yagona.ol():
            return tizim.oyna_och(manzil)
        ishlovchi = _jurnalni_och(malumot)
        jurnal.info("%s boshlandi: Python %s, %s", VERSIYA, platform.python_version(), platform.platform())
        from .server import Dastur
        d = Dastur(malumot, videolar, tizim)
        d.boshla()
        try:
            yagona.elon(d.manzil)
            tizim.oyna_och(d.manzil)
            d.tugadi.wait()
        finally:
            yagona.yashir()
            d.yop()
        jurnal.info("yopildi")
    except Exception as e:
        jurnal.exception("Dastur ishga tushmadi")
        tizim.xato_oynasi(f"Dastur ishga tushmadi.\n\n{e}\n\nTafsilotlar: {malumot / 'jurnal.txt'}")
    finally:
        if yagona:
            yagona.yop()
        if ishlovchi:
            logging.getLogger().removeHandler(ishlovchi)
            ishlovchi.close()


def asosiy():
    from . import tizim
    if sys.stderr is None:                      # pythonw.exe da konsol yo'q
        sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")
    ishga_tushir(tizim.malumot_papkasi(), tizim.videolar_papkasi(), tizim)
    # Diskdagi qotib qolgan amal dasturni ko'rinmas holda ushlab turmasin
    kutuvchi = threading.Timer(20, os._exit, (0,))
    kutuvchi.daemon = True
    kutuvchi.start()


if __name__ == "__main__":
    asosiy()
