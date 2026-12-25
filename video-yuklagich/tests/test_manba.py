"""Kanallar, videolar ro'yxati, rasmlar va fayl bo'laklari: haqiqiy Telethon + sinov serveri."""
import asyncio

import pytest
from telethon.tl import types as t

from dastur.aloqa import Aloqa
from dastur.manba import BLOK, Manba, YuklabBolmaydi

from . import soxta_telegram as st
from .conftest import kut, muhit

JPG = b"\xff\xd8\xff\xe0" + b"rasm" * 500 + b"\xff\xd9"


def bilan(tg, tmp_path, ish):
    """ish(m, manba) ni hisobga kirilgan holatda bajaradi."""
    async def bajar():
        async with muhit(tmp_path, kir=tg) as m:
            await ish(m, m.manba)
    asyncio.run(bajar())


def nomlar(m, kanal=None):
    return [v["title"] for v in m.baza.videolar(kanal=kanal, soni=1000)["videolar"]]


# --- kanallar
def test_kanallar_royxati_turlari_bilan(tg, tmp_path):
    tg.kanal("Yopiq kurs").video(hajm=10)
    tg.kanal("Himoyalangan", himoya=True).video(hajm=10)
    tg.kanal("Ochiq kanal", username="ochiq").video(hajm=10)
    tg.kanal("Yopiq guruh", guruh=True).post(matn="salom")
    tg.kanal("Chiqib ketilgan", azo=False).video(hajm=10)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        assert {(k["title"], k["username"], k["protected"], k["is_group"]) for k in m.baza.kanallar()} == {
            ("Yopiq kurs", None, 0, 0), ("Himoyalangan", None, 1, 0), ("Ochiq kanal", "ochiq", 0, 0),
            ("Yopiq guruh", None, 0, 1)}
    bilan(tg, tmp_path, ish)


def test_yuzdan_ortiq_kanal_ham_toliq_oqiladi(tg, tmp_path):
    for i in range(230):
        tg.kanal(f"Kanal {i}").post(kun=i % 7)          # bir xil sanali kanallar ham bor

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        assert len(m.baza.kanallar()) == 230
    bilan(tg, tmp_path, ish)


def test_kanallar_oddiy_suhbatlar_orasidan_ajratib_olinadi(tg, tmp_path):
    for i in range(130):
        tg.suhbat(f"Odam {i}", kun=i)
        tg.suhbat(f"Guruh {i}", guruh=True, kun=i)
    for i in range(65):
        tg.kanal(f"Kanal {i}").post(kun=2 * i)
    tg.kanallar[1_000_000_003].qadalgan = True                  # juda eski, lekin tepaga qadab qo'yilgan

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        nomi = [k["title"] for k in m.baza.kanallar()]
        assert nomi[:3] == ["Kanal 2", "Kanal 64", "Kanal 63"] and len(nomi) == len(set(nomi)) == 65
    bilan(tg, tmp_path, ish)


# --- videolar ro'yxati
def test_faqat_haqiqiy_videolar_olinadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=10, matn="Oddiy video")
    k.video(hajm=10, nom="kino.mkv", mime="video/x-matroska", video_atributi=False)          # fayl qilib yuborilgan
    k.video(hajm=10, nom="yozuv.avi", mime="application/octet-stream", video_atributi=False)
    k.video(hajm=10, matn="Dumaloq", dumaloq=True)
    k.video(hajm=10, matn="GIF", atributlar=[t.DocumentAttributeAnimated()])
    k.video(hajm=10, matn="Stiker", mime="video/webm",
            atributlar=[t.DocumentAttributeSticker("x", t.InputStickerSetEmpty())])
    k.video(hajm=10, nom="hujjat.pdf", mime="application/pdf", video_atributi=False)
    k.video(hajm=10, matn="Bir martalik", ttl=10)
    k.post(matn="faqat matn")

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        assert sorted(nomlar(m, k.id)) == ["Dumaloq", "Oddiy video", "kino", "yozuv"]
        v = m.baza.video(k.id, 2)
        assert (v["ext"], v["size"], v["mime"]) == (".mkv", 10, "video/x-matroska")
    bilan(tg, tmp_path, ish)


def test_video_malumotlari(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=123456, matn="5-dars: Ranglar\nizoh", davomi=125, eni=1920, boyi=1080, siqilgan=b"\x01\x10\x10abc")

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        v = m.baza.video(k.id, 1)
        assert (v["title"], v["caption"], v["duration"], v["width"], v["height"], v["preview"], v["posted_at"]) == (
            "5-dars: Ranglar", "5-dars: Ranglar\nizoh", 125, 1920, 1080, b"\x01\x10\x10abc",
            int(st.vaqt(1).timestamp()))
    bilan(tg, tmp_path, ish)


def test_albomdagi_izohsiz_video_albom_izohini_oladi(tg, tmp_path):
    k = tg.kanal("Kurs")
    for i in range(3):
        k.video(hajm=10, matn="7-dars uch qism" if i == 0 else "").grouped_id = 77
    k.video(hajm=10)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        assert nomlar(m) == ["Video 4", "7-dars uch qism", "7-dars uch qism", "7-dars uch qism"]
    bilan(tg, tmp_path, ish)


def test_albom_izohi_rasmda_bolsa_ham_video_oladi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.post(matn="8-dars: rasm va video").grouped_id = 88          # izoh albomning birinchi qismi, rasmda turibdi
    k.video(hajm=10).grouped_id = 88
    k.video(hajm=10, nom="qism2.mp4").grouped_id = 88

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        assert nomlar(m) == ["8-dars: rasm va video"] * 2
        assert m.baza.videolar(sorov="qism2")["jami"] == 1        # fayl nomi bo'yicha ham topiladi
    bilan(tg, tmp_path, ish)


def test_yangi_post_bolmasa_bitta_sorov_yetadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=10)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        oldin = len(tg.sorovlar)
        await manba.oqi(k.id)
        assert [type(s).__name__ for _, s in tg.sorovlar[oldin:]] == ["GetHistoryRequest"]
    bilan(tg, tmp_path, ish)


def test_hammasini_oqish_faqat_yangi_postli_yopiq_kanallarni_oqiydi(tg, tmp_path):
    a, b, ochiq = tg.kanal("A"), tg.kanal("B"), tg.kanal("Ochiq", username="ochiq")
    for k in (a, b, ochiq):
        k.video(hajm=10, matn=k.nomi)

    async def ish(m, manba):
        await manba.hammasini_oqi()
        assert sorted(nomlar(m)) == ["A", "B"]
        b.video(hajm=10, matn="B yangi")
        oldin = tg.soni("GetHistoryRequest")
        await manba.hammasini_oqi()
        assert sorted(nomlar(m)) == ["A", "B", "B yangi"] and tg.soni("GetHistoryRequest") == oldin + 1
        await manba.hammasini_oqi(ochiqlari_ham=True)
        assert "Ochiq" in nomlar(m)
    bilan(tg, tmp_path, ish)


# --- havola bilan ochish
def test_havola_bilan_post_topiladi(tg, tmp_path):
    yopiq, ochiq = tg.kanal("Yopiq"), tg.kanal("Ochiq", username="Ochiq_kanal")
    yopiq.video(hajm=10, matn="Kerakli dars")
    ochiq.video(hajm=10, matn="Ochiq dars")
    yopiq.post(matn="matn")

    async def ish(m, manba):                    # kanallar ro'yxati hali o'qilmagan bo'lsa ham ishlaydi
        assert await manba.havolani_och(f"https://t.me/c/{yopiq.id}/1") == (yopiq.id, 1)
        assert m.baza.video(yopiq.id, 1)["title"] == "Kerakli dars"
        assert await manba.havolani_och("t.me/ochiq_kanal/1") == (ochiq.id, 1)
        assert await manba.havolani_och(f"https://t.me/c/{yopiq.id}") == (yopiq.id, None)
        for havola, sabab in ((f"https://t.me/c/{yopiq.id}/2", "video yo'q"), ("https://t.me/c/123456789/5", "a'zosi"),
                              ("https://t.me/+AbCdEf", "taklif"), ("https://example.com/1", "havolasi emas")):
            with pytest.raises(YuklabBolmaydi, match=sabab):
                await manba.havolani_och(havola)
    bilan(tg, tmp_path, ish)


def test_katta_kanal_toliq_keyin_faqat_yangilari_oqiladi(tg, tmp_path, monkeypatch):
    monkeypatch.setattr(Manba, "SAHIFA_ORASI", 0)
    k = tg.kanal("Kurs")
    for i in range(350):
        k.video(hajm=10, matn=f"{i + 1}-dars")

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        assert m.baza.videolar(kanal=k.id)["jami"] == 350
        oldin = tg.soni("SearchRequest")
        k.video(hajm=10, matn="Yangi dars")
        await manba.oqi(k.id)
        assert nomlar(m)[0] == "Yangi dars" and m.baza.videolar(kanal=k.id)["jami"] == 351
        assert tg.soni("SearchRequest") - oldin <= 3
    bilan(tg, tmp_path, ish)


def test_oqish_paytida_kelgan_video_keyingi_safar_topiladi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=10, matn="birinchi")
    asl = tg._mos

    def mos(m, filtr):                      # videolar o'qib bo'lingach, hujjatlar o'qilayotganda yangi postlar keladi
        if isinstance(filtr, t.InputMessagesFilterDocument) and k.oxirgi == 1:
            k.video(hajm=10, matn="orada kelgan")
            k.video(hajm=10, nom="hujjat.mp4", video_atributi=False)
        return asl(m, filtr)
    tg._mos = mos

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        await manba.oqi(k.id)
        assert set(nomlar(m)) == {"birinchi", "orada kelgan", "hujjat"}
    bilan(tg, tmp_path, ish)


def test_toliq_oqishda_ochirilgan_postlar_yoqoladi(tg, tmp_path):
    k = tg.kanal("Kurs")
    for i in range(3):
        k.video(hajm=10, matn=f"{i + 1}")

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        k.ochir(2)
        await manba.oqi(k.id, toliq=True)
        assert nomlar(m) == ["3", "1"]
    bilan(tg, tmp_path, ish)


def test_oqish_uzilib_qolsa_keyingi_safar_hech_narsa_qolib_ketmaydi(tg, tmp_path, monkeypatch):
    monkeypatch.setattr(Manba, "SAHIFA_ORASI", 0.05)
    k = tg.kanal("Kurs")
    for i in range(250):
        k.video(hajm=10, matn=f"{i + 1}")

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        ish_ = manba.oqi(k.id)
        await kut(lambda: 0 < m.baza.videolar(kanal=k.id)["jami"] < 250, nima="yarmi o'qilgani")
        ish_.cancel()
        await asyncio.wait({ish_})
        await manba.oqi(k.id)
        assert m.baza.videolar(kanal=k.id)["jami"] == 250
    bilan(tg, tmp_path, ish)


def test_kanaldan_chiqarilgan_bolsa_royxatdan_tushadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=10)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        k.azo = False
        with pytest.raises(YuklabBolmaydi, match="a'zosi emassiz"):
            await manba.oqi(k.id)
        assert m.baza.kanallar() == []
    bilan(tg, tmp_path, ish)


def test_bir_kanal_ikki_marta_parallel_oqilmaydi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=10)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        assert manba.oqi(k.id) is manba.oqi(k.id)
        await manba.oqi(k.id)
        assert manba.oqilmoqda() == {}
    bilan(tg, tmp_path, ish)


# --- fayl
async def yukla(manba, h, oqim=4):
    qismlar = [None] * -(-h.hajm // BLOK)

    async def bittasi(i):
        qismlar[i] = await manba.blok(h, i)
    navbat = iter(range(len(qismlar)))

    async def ishchi():
        for i in navbat:
            await bittasi(i)
    await asyncio.gather(*(ishchi() for _ in range(oqim)))
    return b"".join(qismlar)


@pytest.mark.parametrize("dc", [2, 4])
def test_fayl_bolaklari_ozining_markazidan_togri_keladi(tg, tmp_path, dc):
    k = tg.kanal("Kurs")
    post = k.video(hajm=5 * BLOK + 12345, dc=dc)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        h = await manba.hujjat(k.id, 1)
        assert await yukla(manba, h) == post.fayl.olish(0, 10**9)
        assert {d for d, s in tg.sorovlar if type(s).__name__ == "GetFileRequest"} == {dc}
    bilan(tg, tmp_path, ish)


def test_fayl_boshqa_markazga_kochgan_bolsa_topadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=1000, dc=2)
    post.fayl.dc = 4                                    # hujjatda 2 yozilgan, fayl aslida 4 da

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        assert await manba.blok(await manba.hujjat(k.id, 1), 0) == post.fayl.olish(0, 1000)
    bilan(tg, tmp_path, ish)


def test_eskirgan_havola_yuklash_ortasida_yangilanadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=20 * BLOK, dc=4)
    tg.tezlik = 20 * BLOK

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        ish_ = asyncio.create_task(yukla(manba, await manba.hujjat(k.id, 1)))
        await kut(lambda: tg.soni("GetFileRequest") > 6)
        tg.havolalarni_eskirt()
        assert await ish_ == post.fayl.olish(0, 10**9)
    bilan(tg, tmp_path, ish)


def test_uzilishlar_ichida_ham_fayl_togri_yuklanadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=30 * BLOK, dc=4)
    tg.tezlik = 15 * BLOK

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        ish_ = asyncio.create_task(yukla(manba, await manba.hujjat(k.id, 1)))
        for n in (5, 12, 20):
            await kut(lambda n=n: tg.soni("GetFileRequest") > n)
            tg.uz()
        assert await ish_ == post.fayl.olish(0, 10**9)
    bilan(tg, tmp_path, ish)


def test_javob_bermay_qolgan_fayl_ulanishi_almashtiriladi(tg, tmp_path, monkeypatch):
    monkeypatch.setattr(Aloqa, "BLOK_KUTISH", 1)
    k = tg.kanal("Kurs")
    post = k.video(hajm=10 * BLOK, dc=4)
    tg.tezlik = 10 * BLOK

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        ish_ = asyncio.create_task(yukla(manba, await manba.hujjat(k.id, 1)))
        await kut(lambda: tg.soni("GetFileRequest") > 5)
        tg.muzlagan.add(4)
        await asyncio.sleep(1.5)
        tg.muzlagan.clear()
        assert await ish_ == post.fayl.olish(0, 10**9)
    bilan(tg, tmp_path, ish)


def test_sekin_internetda_ulanish_bekorga_almashtirilmaydi(tg, tmp_path, monkeypatch):
    """4 ta bo'lak navbatda tursa, oxirgisi uzoq kutadi, lekin ma'lumot kelib turibdi."""
    monkeypatch.setattr(Aloqa, "BLOK_KUTISH", 1)
    k = tg.kanal("Kurs")
    k.video(hajm=6 * BLOK, dc=4)
    tg.tezlik = BLOK / 0.6                              # bitta bo'lak 0.6 s, to'rttasi 2.4 s

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await yukla(manba, await manba.hujjat(k.id, 1))
        assert tg.soni("GetFileRequest") == 6
    bilan(tg, tmp_path, ish)


def test_telegram_sekinlashtirsa_yoki_adashsa_kutib_davom_etadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=3 * BLOK, dc=4)
    tg.xatolar["GetFileRequest"].extend([(420, "FLOOD_PREMIUM_WAIT_1"), (420, "FLOOD_WAIT_1"), (500, "INTERNAL"),
                                         (-503, "Timeout")])

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        assert await yukla(manba, await manba.hujjat(k.id, 1)) == post.fayl.olish(0, 10**9)
    bilan(tg, tmp_path, ish)


def test_himoyalangan_kanal_yoki_post_fayli_soralmaydi(tg, tmp_path):
    himoyali, oddiy = tg.kanal("Himoyali", himoya=True), tg.kanal("Oddiy")
    himoyali.video(hajm=1000, rasm=JPG)
    oddiy.video(hajm=1000, himoya=True, rasm=JPG)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        for k in (himoyali, oddiy):
            await manba.oqi(k.id)
            with pytest.raises(YuklabBolmaydi, match="taqiqlagan"):
                await manba.hujjat(k.id, 1)
            await manba.rasmlarni_ol([(k.id, 1)])
        assert tg.soni("GetFileRequest") == 0
    bilan(tg, tmp_path, ish)


def test_yuklash_ortasida_himoya_yoqilsa_havola_yangilanganda_toxtaydi(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=3 * BLOK)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        h = await manba.hujjat(k.id, 1)
        await manba.blok(h, 0)
        k.himoya = True
        tg.havolalarni_eskirt()
        with pytest.raises(YuklabBolmaydi, match="taqiqlagan"):
            await manba.blok(h, 1)
        assert m.baza.kanal(k.id)["protected"] == 1
    bilan(tg, tmp_path, ish)


def test_ochirilgan_yoki_almashtirilgan_post(tg, tmp_path):
    k = tg.kanal("Kurs")
    k.video(hajm=1000, matn="A")
    k.video(hajm=2000, matn="B")

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        k.ochir(1)
        with pytest.raises(YuklabBolmaydi, match="o'chirilgan"):
            await manba.hujjat(k.id, 1)
        assert nomlar(m) == ["B"]
        yangi = k.video(hajm=3000, matn="B yangi")
        k.postlar[2].media, k.postlar[2].message = yangi.media, "B yangi"      # post tahrirlanib, video almashdi
        h = await manba.hujjat(k.id, 2)
        assert h.hajm == 3000 and m.baza.video(k.id, 2)["title"] == "B yangi"
    bilan(tg, tmp_path, ish)


# --- rasmlar
def test_rasmlar_yuklanadi_va_keshlanadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    for i in range(30):
        k.video(hajm=1000, rasm=JPG if i else None, dc=4)
    tayyor = []

    async def ish(m, manba):
        manba.rasm_keldi = lambda kanal, post: tayyor.append(post)
        await manba.kanallarni_yangila()
        await manba.oqi(k.id)
        await manba.rasmlarni_ol([(k.id, i) for i in range(1, 31)])
        assert sorted(tayyor) == list(range(2, 31))                 # 1-videoning rasmi yo'q
        assert m.rasmlar.ol(m.baza.video(k.id, 5)["doc_id"]) == JPG
        oldin = len(tg.sorovlar)
        await manba.rasmlarni_ol([(k.id, i) for i in range(1, 31)])
        assert len(tg.sorovlar) == oldin
    bilan(tg, tmp_path, ish)


# --- ko'rish
def test_korishda_bolaklar_keshlanadi_va_oldindan_olinadi(tg, tmp_path):
    k = tg.kanal("Kurs")
    post = k.video(hajm=10 * BLOK)

    async def ish(m, manba):
        await manba.kanallarni_yangila()
        h = await manba.korish(k.id, 1)
        assert await manba.korish_blogi(h, 0) == post.fayl.olish(0, BLOK)
        await kut(lambda: tg.soni("GetFileRequest") >= 3, nima="oldindan olish")
        await asyncio.sleep(0.2)
        oldin = tg.soni("GetFileRequest")
        assert await manba.korish_blogi(h, 1) == post.fayl.olish(BLOK, BLOK)
        assert (await manba.korish(k.id, 1)) is h
        await asyncio.sleep(0.2)
        assert tg.soni("GetFileRequest") <= oldin + 1               # 1-bo'lak qayta so'ralmadi
        assert manba.korilmoqda()
    bilan(tg, tmp_path, ish)
