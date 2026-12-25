"""Claude ilovasidagi oyna birinchi marta ishlatadi: yuklab olingan kutubxonalarni tekshirib, joyiga qo'yadi.

    python -m dastur.ornat <yuklangan fayllar papkasi> <kutubxona papkasi> <ro'yxat.json>
"""
import hashlib
import json
import shutil
import sys
import tarfile
import time
import zipfile
from pathlib import Path


def kutubxonalar(manba, joy, royxat):
    manba, joy = Path(manba), Path(joy)
    yangi = joy.with_name(joy.name + "-yangi")
    shutil.rmtree(yangi, ignore_errors=True)
    yangi.mkdir(parents=True)
    for k in royxat:
        arxiv = manba / k["fayl"]
        if hashlib.sha256(arxiv.read_bytes()).hexdigest() != k["sha256"]:
            raise SystemExit(f"{k['fayl']}: kutilgan fayl emas")
        if arxiv.suffix == ".whl":
            with zipfile.ZipFile(arxiv) as z:
                z.extractall(yangi)
        else:                               # faqat manba kodi tarqatiladi: ichidagi paketning o'zi olinadi
            with tarfile.open(arxiv) as t:
                ildiz = arxiv.name.removesuffix(".tar.gz") + "/"
                for a in t.getmembers():
                    a.name = a.name.removeprefix(ildiz)
                    if a.name.startswith(k["paket"] + "/"):
                        t.extract(a, yangi, filter="data")
    shutil.rmtree(joy, ignore_errors=True)
    for urinish in range(20):
        try:
            return yangi.rename(joy)
        except PermissionError:             # antivirus yangi fayllarni tekshirayotgan bo'lishi mumkin
            if urinish == 19:
                raise
            time.sleep(0.5)


if __name__ == "__main__":
    kutubxonalar(sys.argv[1], sys.argv[2], json.loads(Path(sys.argv[3]).read_text("utf-8")))
    print("tayyor")
