"""Hisobga kirish va aloqa: haqiqiy Telethon + sinov Telegram serveri."""
import asyncio
import base64
from urllib.parse import parse_qs, urlsplit

import pytest
from telethon.tl import functions as f

from dastur.aloqa import Aloqa, KirishKerak

from . import soxta_telegram as st
from .conftest import kut, muhit


def token(aloqa):
    kod = parse_qs(urlsplit(aloqa.qr).query)["token"][0]
    return base64.urlsafe_b64decode(kod + "=" * (-len(kod) % 4))


def test_kalitlar_kiritilmagan_bolsa_avval_ular_soraladi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kalitlar=False) as m:
            assert m.aloqa.bosqich == "kalit"
            await m.aloqa.kalit(" 1234567 ", f" {st.API_HASH} ")
            await m.bosqich("qr")
            assert m.baza.sozlama("api_id") == st.API_ID
    asyncio.run(ish())


@pytest.mark.parametrize("api_id, api_hash, parcha", [
    ("12a", st.API_HASH, "api_id"), ("1234567", "qisqa", "api_hash"), ("", "", "api_id"),
])
def test_kalit_korinishi_xato_bolsa_tushunarli_xabar(tg, tmp_path, api_id, api_hash, parcha):
    async def ish():
        async with muhit(tmp_path, kalitlar=False) as m:
            await m.aloqa.kalit(api_id, api_hash)
            assert m.aloqa.bosqich == "kalit" and parcha in m.aloqa.xabar
    asyncio.run(ish())


def test_telegram_kalitni_rad_etsa_kalit_oynasiga_qaytadi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kalitlar=False) as m:
            await m.aloqa.kalit("7654321", st.API_HASH)
            await m.bosqich("kalit")
            assert "noto'g'ri" in m.aloqa.xabar
            assert m.baza.sozlama("api_id") is None
    asyncio.run(ish())


def test_qr_kod_bilan_kirish(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path) as m:
            await m.bosqich("qr")
            assert m.aloqa.qr.startswith("tg://login?token=")
            tg.skanerla(token(m.aloqa))
            await m.bosqich("tayyor")
            assert m.aloqa.ism == "Sinov" and m.aloqa.qr == ""
    asyncio.run(ish())


def test_qr_boshqa_markazdagi_hisob(tmp_path):
    with st.SoxtaTelegram(st.Hisob(dc=4)) as tg:
        st.ulash(tg)

        async def ish():
            async with muhit(tmp_path, kir=tg) as m:
                assert m.aloqa.ism == "Sinov"
        asyncio.run(ish())


def test_qr_muddati_tugasa_yangi_kod_chiqadi(tg, tmp_path, monkeypatch):
    monkeypatch.setattr(Aloqa, "QR_MUDDAT", 0.2)

    async def ish():
        async with muhit(tmp_path) as m:
            await m.bosqich("qr")
            birinchi = m.aloqa.qr
            await kut(lambda: m.aloqa.qr not in ("", birinchi), nima="yangi QR")
            tg.skanerla(token(m.aloqa))
            await m.bosqich("tayyor")
    asyncio.run(ish())


@pytest.mark.parametrize("dc", [2, 4])
def test_ikki_bosqichli_parol(tmp_path, dc):
    with st.SoxtaTelegram(st.Hisob(parol="maxfiy so'z", dc=dc)) as tg:
        st.ulash(tg)

        async def ish():
            async with muhit(tmp_path) as m:
                await m.bosqich("qr")
                tg.skanerla(token(m.aloqa))
                await m.bosqich("parol")
                await m.aloqa.parol("boshqa")
                assert m.aloqa.bosqich == "parol" and "noto'g'ri" in m.aloqa.xabar
                await m.aloqa.parol("maxfiy so'z")
                assert m.aloqa.bosqich == "tayyor" and m.aloqa.xabar == ""
        asyncio.run(ish())


def test_telefon_raqami_bilan_kirish(tmp_path):
    with st.SoxtaTelegram(st.Hisob(dc=4, parol="p")) as tg:
        st.ulash(tg)

        async def ish():
            async with muhit(tmp_path) as m:
                await m.bosqich("qr")
                await m.aloqa.telefon_oynasi()
                assert m.aloqa.bosqich == "telefon"
                await m.aloqa.telefon("+998 90 000 00 00")
                assert m.aloqa.bosqich == "telefon" and "raqam" in m.aloqa.xabar.lower()
                await m.aloqa.telefon("+998 (90) 123-45-67")
                assert m.aloqa.bosqich == "kod" and "ilova" in m.aloqa.xabar
                await m.aloqa.kod("11111")
                assert m.aloqa.bosqich == "kod" and "noto'g'ri" in m.aloqa.xabar
                await m.aloqa.kod("54 321")
                assert m.aloqa.bosqich == "parol"
                await m.aloqa.parol("p")
                assert m.aloqa.bosqich == "tayyor"
        asyncio.run(ish())


def test_telefon_oynasidan_qr_ga_qaytish(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path) as m:
            await m.bosqich("qr")
            await m.aloqa.telefon_oynasi()
            await m.aloqa.qr_oynasi()
            await m.bosqich("qr")
            tg.skanerla(token(m.aloqa))
            await m.bosqich("tayyor")
    asyncio.run(ish())


def test_keyingi_safar_kirish_soralmaydi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg):
            pass
        kodlar = tg.soni("ExportLoginTokenRequest")
        async with muhit(tmp_path) as m:
            await m.bosqich("tayyor")
            assert m.aloqa.ism == "Sinov"
        assert tg.soni("ExportLoginTokenRequest") == kodlar
    asyncio.run(ish())


def test_kirgandan_keyin_telegramdan_keraksiz_yangilanish_olinmaydi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg):
            assert all(u.yangilanishsiz for u in tg.ulanishlar)
    asyncio.run(ish())


def test_seans_telefondan_yopilsa_qayta_kirish_soraladi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            tg.seanslarni_yop()
            with pytest.raises(KirishKerak):
                await m.aloqa.sora(f.updates.GetStateRequest())
            await m.bosqich("qr")
            assert "qayta kiring" in m.aloqa.xabar.lower()
            tg.skanerla(token(m.aloqa))
            await m.bosqich("tayyor")
            await m.aloqa.sora(f.updates.GetStateRequest())
    asyncio.run(ish())


def test_chiqishda_seans_va_katalog_ochadi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            m.baza.kanallarni_saqla([dict(id=1, title="K", access_hash=1, username=None, protected=0, is_group=0,
                                          position=0)])
            await m.aloqa.chiq()
            await m.bosqich("qr")
            assert tg.soni("LogOutRequest") == 1 and m.baza.kanallar() == []
            assert m.aloqa.ism == ""
    asyncio.run(ish())


def test_boshqa_hisobga_kirilsa_eski_katalog_tozalanadi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            m.baza.kanallarni_saqla([dict(id=1, title="K", access_hash=1, username=None, protected=0, is_group=0,
                                          position=0)])
            tg.seanslarni_yop()
            tg.hisob = st.Hisob(id=888, ism="Boshqa")
            with pytest.raises(KirishKerak):
                await m.aloqa.sora(f.updates.GetStateRequest())
            await m.bosqich("qr")
            assert len(m.baza.kanallar()) == 1          # hali kim kirishi noma'lum
            tg.skanerla(token(m.aloqa))
            await m.bosqich("tayyor")
            assert m.aloqa.ism == "Boshqa" and m.baza.kanallar() == []
    asyncio.run(ish())


def test_internetsiz_ochilsa_kutadi_va_ozi_ulanadi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg):
            pass
        tg.ochir()
        async with muhit(tmp_path) as m:
            await asyncio.sleep(0.5)
            assert m.aloqa.bosqich == "ulanish"
            tg.yoq()
            await m.bosqich("tayyor", 15)
    asyncio.run(ish())


def test_internet_uzilib_tiklansa_sorov_javobsiz_qolmaydi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            tg.ochir()
            await kut(lambda: not m.aloqa.ulangan(), nima="aloqa yo'qligi bilinishi")
            sorov = asyncio.create_task(m.aloqa.sora(f.updates.GetStateRequest()))
            await asyncio.sleep(0.5)
            assert not sorov.done()
            tg.yoq()
            assert (await asyncio.wait_for(sorov, 15)).pts == 1
            assert m.aloqa.ulangan()
    asyncio.run(ish())


def test_qotib_qolgan_ulanish_almashtiriladi(tg, tmp_path, monkeypatch):
    """Noutbuk uyqudan turganda ulanish ochiq ko'rinadi, lekin javob kelmaydi."""
    monkeypatch.setattr(Aloqa, "JAVOB_KUTISH", 1)

    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            tg.muzlagan.add(2)
            sorov = asyncio.create_task(m.aloqa.sora(f.updates.GetStateRequest()))
            await asyncio.sleep(1.5)
            tg.muzlagan.clear()
            assert (await asyncio.wait_for(sorov, 15)).pts == 1
    asyncio.run(ish())


def test_flood_wait_kutiladi_va_qayta_soraladi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            tg.xatolar["GetStateRequest"].append((420, "FLOOD_WAIT_1"))
            sorov = asyncio.create_task(m.aloqa.sora(f.updates.GetStateRequest()))
            await kut(lambda: m.aloqa.kutish_tugashi, nima="kutish vaqti ko'rsatilishi")
            assert (await asyncio.wait_for(sorov, 10)).pts == 1 and not m.aloqa.kutish_tugashi
    asyncio.run(ish())


def test_kirish_kerak_bolib_qolsa_kutayotgan_sorovlar_osilib_qolmaydi(tg, tmp_path):
    async def ish():
        async with muhit(tmp_path, kir=tg) as m:
            tg.seanslarni_yop()
            sorovlar = [asyncio.create_task(m.aloqa.sora(f.updates.GetStateRequest())) for _ in range(5)]
            await m.bosqich("qr")
            natija = await asyncio.wait_for(asyncio.gather(*sorovlar, return_exceptions=True), 5)
            assert [type(x) for x in natija] == [KirishKerak] * 5
            with pytest.raises(KirishKerak):                    # QR oynasida turganda ham darhol javob beradi
                await asyncio.wait_for(m.aloqa.sora(f.updates.GetStateRequest()), 5)
    asyncio.run(ish())


@pytest.mark.parametrize("sorov, xatolar", [
    ("GetDifferenceRequest", [(400, "SINOV")]),                                   # kirishning o'zi tugayotganda
    ("GetUsersRequest", [(401, "AUTH_KEY_UNREGISTERED"), (400, "SINOV")]),        # kirgandan keyingi birinchi so'rov
])
def test_kod_qabul_qilinib_shu_zahoti_nosozlik_bolsa_ozi_davom_etadi(tmp_path, sorov, xatolar):
    """Kod bir martalik: qabul qilingandan keyin uni qayta so'rab bo'lmaydi."""
    with st.SoxtaTelegram() as tg:
        st.ulash(tg)

        async def ish():
            async with muhit(tmp_path) as m:
                await m.bosqich("qr")
                await m.aloqa.telefon_oynasi()
                await m.aloqa.telefon("998901234567")
                tg.xatolar[sorov].extend(xatolar)
                await m.aloqa.kod("54321")
                await m.bosqich("tayyor")
        asyncio.run(ish())
