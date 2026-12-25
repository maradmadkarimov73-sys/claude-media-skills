"""Yuklash navbati: haqiqiy Telethon + sinov serveri + haqiqiy fayllar."""
import asyncio
import hashlib
import os
import shutil
from pathlib import Path

import pytest

from dastur import yuklovchi as modul
from dastur.manba import BLOK
from dastur.yuklovchi import Yuklovchi

from . import soxta_telegram as st
from .conftest import kut, muhit


def sha(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def holatlar(m):
    return {y["message_id"]: y["state"] for y in m.baza.yuklashlar()}


async def tayyor(m, soni=1, soniya=15):
    await kut(lambda: list(holatlar(m).values()).count("tayyor") >= soni, soniya, f"yuklanishi: {m.baza.yuklashlar()}")


async def kanalni_oqi(m, *kanallar):
    await m.manba.kanallarni_yangila()
    for k in kanallar:
        await m.manba.oqi(k.id)


def test_video_kanal_papkasiga_togri_nom_bilan_tushadi(tg, tmp_path):
    k = tg.kanal("Kurs: 1-bosqich?")
    post = k.video(hajm=3 * BLOK + 777, matn='5-dars "Ranglar"')

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            assert m.yuklovchi.qosh([(k.id, 1)]) == dict(qoshildi=1, himoyalangan=0)
            await tayyor(m)
            fayl = m.papka / "Kurs 1-bosqich" / "1 - 5-dars Ranglar.mp4"
            assert sha(fayl) == post.fayl.sha()
            y = m.baza.yuklashlar()[0]
            assert (y["path"], y["done"]) == (str(fayl), post.fayl.hajm) and y["finished_at"]
            assert [f.name for f in fayl.parent.iterdir()] == [fayl.name]
    asyncio.run(ish())


def test_bosh_fayl_ham_xatosiz_tugaydi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=0, matn="bo'sh")

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await tayyor(m)
    asyncio.run(ish())


def test_navbat_tartibi_va_bir_vaqtdagi_soni(tg, tmp_path):
    k = tg.kanal("Kurs")
    videolar = [k.video(hajm=BLOK, matn=f"{i}-dars") for i in range(1, 13)]
    tg.tezlik = 10 * BLOK
    eng_kop = 0

    async def ish():
        nonlocal eng_kop
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, i) for i in range(1, 13)])
            while list(holatlar(m).values()).count("tayyor") < 12:
                eng_kop = max(eng_kop, list(holatlar(m).values()).count("yuklanmoqda"))
                await asyncio.sleep(0.01)
            tugagan = [y["message_id"] for y in sorted(m.baza.yuklashlar(), key=lambda y: y["finished_at"])]
            assert set(tugagan[:4]) <= {1, 2, 3, 4, 5} and eng_kop == 2
            assert all(sha(y["path"]) == v.fayl.sha() for y, v in zip(m.baza.yuklashlar(), videolar))
    asyncio.run(ish())


def test_dastur_yopilib_qayta_ochilsa_qolgan_joyidan_davom_etadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=40 * BLOK)
    tg.tezlik = 20 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: tg.soni("GetFileRequest") > 20)
        tg.tezlik, birinchi = None, tg.soni("GetFileRequest")
        async with muhit(tmp_path) as m:
            assert m.baza.yuklashlar()[0]["done"] >= 8 * BLOK      # yopilishda qayerga yetgani saqlangan
            await tayyor(m)
            assert sha(m.baza.yuklashlar()[0]["path"]) == post.fayl.sha()
            assert tg.soni("GetFileRequest") - birinchi <= 32
    asyncio.run(ish())


def test_tok_ochib_qolganda_fayl_oxiridagi_buzuq_qism_qayta_yuklanadi(tg, tmp_path):
    """Tok o'chsa, fayl oxirida diskka yetib bormagan (nol to'ldirilgan) bo'laklar qolishi mumkin."""
    k = tg.kanal("Kurs")
    post = k.video(hajm=10 * BLOK)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            qism = m.papka / "Kurs" / f"{post.fayl.id}.part"
            qism.parent.mkdir(parents=True)
            qism.write_bytes(post.fayl.olish(0, 3 * BLOK) + bytes(4 * BLOK))
            m.baza.navbatga([(k.id, 1)])
            m.baza.yuklash_holati(1, path=str(qism), done=3 * BLOK)
            oldin = tg.soni("GetFileRequest")
            m.yuklovchi.davom()
            await tayyor(m)
            assert sha(m.baza.yuklashlar()[0]["path"]) == post.fayl.sha()
            assert tg.soni("GetFileRequest") - oldin == 7 and not qism.exists()
    asyncio.run(ish())


def test_pauza_va_davom_ettirish(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=30 * BLOK)
    tg.tezlik = 20 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: tg.soni("GetFileRequest") > 10)
            await m.yuklovchi.toxtatib_tur([1])
            assert holatlar(m) == {1: "toxtatildi"} and m.yuklovchi.faol() == {}
            done = m.baza.yuklash(1)["done"]
            assert done and Path(m.baza.yuklash(1)["path"]).stat().st_size == done
            await asyncio.sleep(0.3)
            oldin = tg.soni("GetFileRequest")
            await asyncio.sleep(0.3)
            assert tg.soni("GetFileRequest") == oldin
            tg.tezlik = None
            m.yuklovchi.davom([1])
            await tayyor(m)
            assert sha(m.baza.yuklashlar()[0]["path"]) == post.fayl.sha()
    asyncio.run(ish())


def test_hammasini_toxtatish_va_davom(tg, tmp_path):
    k = tg.kanal("Kurs")
    for _ in range(5):
        k.video(hajm=4 * BLOK)
    tg.tezlik = 4 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, i) for i in range(1, 6)])
            await kut(lambda: len(m.yuklovchi.faol()) == 2)
            await m.yuklovchi.toxtatib_tur()
            assert set(holatlar(m).values()) == {"toxtatildi"}
            tg.tezlik = None
            m.yuklovchi.davom()
            await tayyor(m, 5)
    asyncio.run(ish())


def test_bekor_qilinsa_yarim_fayl_ochadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=30 * BLOK)
    k.video(hajm=BLOK)
    tg.tezlik = 10 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: tg.soni("GetFileRequest") > 6)
            await m.yuklovchi.bekor([1])
            assert m.baza.yuklashlar() == [] and list((m.papka / "Kurs").iterdir()) == []
            assert m.yuklovchi.qosh([(k.id, 1)])["qoshildi"] == 1         # keyin yana qo'shsa bo'ladi
    asyncio.run(ish())


def test_tayyor_videoni_royxatdan_olsa_fayl_qoladi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=100)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await tayyor(m)
            fayl = Path(m.baza.yuklash(1)["path"])
            await m.yuklovchi.bekor([1])
            assert m.baza.yuklashlar() == [] and fayl.exists()
    asyncio.run(ish())


def test_xatolar_sababi_bilan_korinadi_va_navbat_davom_etadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    for i in range(3):
        k.video(hajm=BLOK, matn=f"{i + 1}")

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            k.ochir(1)
            k.postlar[2].noforwards = True                              # navbatga kirgandan keyin himoya yoqildi
            m.yuklovchi.qosh([(k.id, i) for i in (1, 2, 3)])
            await tayyor(m)
            xato = {y["message_id"]: y["error"] for y in m.baza.yuklashlar() if y["state"] == "xato"}
            assert "o'chirilgan" in xato[1] and "taqiqlagan" in xato[2] and holatlar(m)[3] == "tayyor"
            assert len(list((m.papka / "Kurs").iterdir())) == 1
    asyncio.run(ish())


def test_diskda_joy_yetmasa_boshlanmaydi(tg, tmp_path, monkeypatch):
    k = tg.kanal("Kurs")
    k.video(hajm=700 * 1024 * 1024)
    monkeypatch.setattr(shutil, "disk_usage", lambda _: shutil._ntuple_diskusage(10**12, 10**12, 500 * 1024 * 1024))

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: holatlar(m) == {1: "xato"})
            assert "joy yetmaydi" in m.baza.yuklash(1)["error"] and "700 MB" in m.baza.yuklash(1)["error"]
            assert tg.soni("GetFileRequest") == 0
    asyncio.run(ish())


def test_disk_yuklash_ortasida_tolsa(tg, tmp_path, monkeypatch):
    k = tg.kanal("Kurs")
    k.video(hajm=10 * BLOK)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            asl, yozildi = modul._yoz, 0

            def yoz(f, baytlar):
                nonlocal yozildi
                yozildi += 1
                if yozildi == 4:
                    raise OSError(28, "No space left on device")
                asl(f, baytlar)
            monkeypatch.setattr(modul, "_yoz", yoz)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: holatlar(m) == {1: "xato"})
            assert "joy tugadi" in m.baza.yuklash(1)["error"]
            m.yuklovchi.davom([1])                                      # joy bo'shatildi
            await tayyor(m)
    asyncio.run(ish())


def test_papkaga_yozib_bolmasa_tushunarli_xabar(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=10)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            (tmp_path / "fayl").write_text("papka emas")
            m.baza.sozla(papka=str(tmp_path / "fayl" / "ichi"))
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: holatlar(m) == {1: "xato"})
            assert "papka" in m.baza.yuklash(1)["error"].lower()
    asyncio.run(ish())


def test_shu_nomli_boshqa_fayl_ustidan_yozilmaydi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=BLOK, matn="dars")

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            bor = m.papka / "Kurs" / "1 - dars.mp4"
            bor.parent.mkdir(parents=True)
            bor.write_bytes(b"foydalanuvchining fayli")
            m.yuklovchi.qosh([(k.id, 1)])
            await tayyor(m)
            assert bor.read_bytes() == b"foydalanuvchining fayli"
            assert sha(m.papka / "Kurs" / "1 - dars (2).mp4") == post.fayl.sha()
    asyncio.run(ish())


def test_oldin_yuklangan_fayl_qayta_yuklanmaydi(tg, tmp_path):
    """Hisobdan chiqib qayta kirilganda katalog bo'sh bo'ladi, lekin fayllar joyida."""
    k = tg.kanal("Kurs")
    post = k.video(hajm=BLOK + 5, matn="dars")

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            bor = m.papka / "Kurs" / "1 - dars.mp4"
            bor.parent.mkdir(parents=True)
            bor.write_bytes(post.fayl.olish(0, 10**9))
            m.yuklovchi.qosh([(k.id, 1)])
            await tayyor(m)
            assert tg.soni("GetFileRequest") == 0 and m.baza.yuklash(1)["path"] == str(bor)
    asyncio.run(ish())


def test_ochirib_yuborilgan_faylni_qayta_yuklasa_boladi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=100)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await tayyor(m)
            assert m.yuklovchi.qosh([(k.id, 1)])["qoshildi"] == 0
            Path(m.baza.yuklashlar()[0]["path"]).unlink()
            assert m.yuklovchi.qosh([(k.id, 1)])["qoshildi"] == 1
            await tayyor(m)
            assert Path(m.baza.yuklashlar()[0]["path"]).exists()
    asyncio.run(ish())


def test_post_videosi_almashtirilgan_bolsa_yarim_fayl_ustiga_yozilmaydi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=30 * BLOK)
    tg.tezlik = 20 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: tg.soni("GetFileRequest") > 10)
            await m.yuklovchi.toxtatib_tur()
            yangi = k.video(hajm=20 * BLOK)
            k.postlar[1].media = yangi.media
            tg.tezlik = None
            m.yuklovchi.davom()
            await tayyor(m)
            assert sha(m.baza.yuklash(1)["path"]) == yangi.fayl.sha()
            assert len(list((m.papka / "Kurs").iterdir())) == 1
    asyncio.run(ish())


def test_internet_uzilib_tiklansa_yuklash_davom_etadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=30 * BLOK, dc=4)
    tg.tezlik = 20 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: tg.soni("GetFileRequest") > 10)
            tg.ochir()
            await asyncio.sleep(1)
            assert holatlar(m) == {1: "yuklanmoqda"}
            tg.yoq()
            await tayyor(m, soniya=25)
            assert sha(m.baza.yuklash(1)["path"]) == post.fayl.sha()
    asyncio.run(ish())


def test_seans_yopilsa_navbat_saqlanadi_va_qayta_kirgach_davom_etadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=30 * BLOK)
    tg.tezlik = 20 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: tg.soni("GetFileRequest") > 10)
            tg.seanslarni_yop()
            await m.bosqich("qr")
            await kut(lambda: holatlar(m) == {1: "navbat"}, nima="navbatga qaytishi")
            tg.tezlik = None
            tg.skanerla(tg.oxirgi_token)
            await m.bosqich("tayyor")
            await tayyor(m)
            assert sha(m.baza.yuklash(1)["path"]) == post.fayl.sha()
    asyncio.run(ish())


def test_antivirus_faylni_band_qilib_tursa_kutib_nomlaydi(tg, tmp_path, monkeypatch):
    k = tg.kanal("Kurs")
    k.video(hajm=100)
    asl, urinish = os.rename, 0

    def rename(a, b):
        nonlocal urinish
        urinish += 1
        if urinish < 3:
            raise PermissionError(13, "The process cannot access the file")
        asl(a, b)
    monkeypatch.setattr(os, "rename", rename)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await tayyor(m)
    asyncio.run(ish())


def test_uzun_papkada_ham_yol_windows_chegarasidan_oshmaydi():
    papka = Path("C:/" + "a" * 120)
    kanal = Yuklovchi.kanal_papkasi(papka, "k" * 200)
    nom = Yuklovchi.fayl_nomi(kanal, 123456, "Juda uzun nom " * 20, ".mp4")
    assert len(str(kanal / nom)) <= 245 and nom.startswith("123456 - Juda uzun")


def test_holat_tezlik_va_foiz_bilan(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=30 * BLOK)
    tg.tezlik = 10 * BLOK

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            await kanalni_oqi(m, k)
            m.yuklovchi.qosh([(k.id, 1)])
            await kut(lambda: tg.soni("GetFileRequest") > 14)
            f = m.yuklovchi.faol()[1]
            assert 0 < f["done"] < 30 * BLOK and BLOK < f["tezlik"] < 40 * BLOK
    asyncio.run(ish())


def test_video_korilayotganda_yuklash_internetni_boshatadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=30 * BLOK)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            assert m.yuklovchi.oqim() == Yuklovchi.OQIM
            await kanalni_oqi(m, k)
            await m.manba.korish_blogi(await m.manba.korish(k.id, 1), 0)
            assert m.yuklovchi.oqim() == 1
    asyncio.run(ish())
