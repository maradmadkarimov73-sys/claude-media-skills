import asyncio
import contextlib
import time

import pytest

from dastur import shifr
from dastur.aloqa import Aloqa
from dastur.baza import Baza, Rasmlar
from dastur.manba import Manba
from dastur.yuklovchi import Yuklovchi

from . import soxta_telegram as st

shifr.ulash()       # sinov serveri ham shu jarayonda shifrlaydi


@pytest.fixture
def tg():
    """Bitta sinov uchun Telegram serveri; Telethon shu serverga ulanadi."""
    with st.SoxtaTelegram() as server:
        st.ulash(server)
        yield server


async def kut(shart, soniya=10, nima=""):
    """Shart bajarilguncha kutadi."""
    tugash = time.monotonic() + soniya
    while not (natija := shart()):
        assert time.monotonic() < tugash, f"kutilgan holat bo'lmadi: {nima}"
        await asyncio.sleep(0.01)
    return natija


class Muhit:
    """Dasturning oynasiz qismi: baza + Telegram aloqasi."""

    def __init__(self, papka, kalitlar=True):
        self.baza, self.rasmlar = Baza(papka / "katalog.db"), Rasmlar(papka / "rasmlar.db")
        if kalitlar:
            self.baza.sozla(api_id=st.API_ID, api_hash=st.API_HASH)
        self.aloqa = Aloqa(papka, self.baza, self.rasmlar)
        self.manba = Manba(self.aloqa, self.baza, self.rasmlar)
        self.papka = papka / "Videolar"
        self.yuklovchi = Yuklovchi(self.aloqa, self.manba, self.baza, self.papka)

    async def yop(self):
        await self.yuklovchi.yop()
        await self.manba.yop()
        await self.aloqa.yop()
        self.baza.yop()
        self.rasmlar.yop()

    async def bosqich(self, nom, soniya=10):
        await kut(lambda: self.aloqa.bosqich == nom, soniya, f"{nom} (hozir: {self.aloqa.bosqich}, {self.aloqa.xabar})")


@contextlib.asynccontextmanager
async def muhit(papka, kir=None, **kw):
    """kir=server berilsa, QR orqali kirib, tayyor holatda beradi."""
    m = Muhit(papka, **kw)
    await m.aloqa.boshla()
    m.yuklovchi.boshla()
    try:
        if kir:
            await m.bosqich("qr")
            kir.skanerla(kir.oxirgi_token)
            await m.bosqich("tayyor")
        yield m
    finally:
        await m.yop()
