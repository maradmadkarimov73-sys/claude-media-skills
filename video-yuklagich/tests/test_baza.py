"""Katalog: kanallar, videolar, qidiruv, yuklash navbati."""
import threading

import pytest

from dastur.baza import Baza


@pytest.fixture
def b(tmp_path):
    baza = Baza(tmp_path / "katalog.db")
    yield baza
    baza.yop()


def kanal(id, nomi="Kurs", **kw):
    return dict(dict(id=id, title=nomi, access_hash=1, username=None, protected=0, is_group=0, position=0), **kw)


def video(id, nomi=None, **kw):
    v = dict(message_id=id, title=nomi or f"{id}-dars", caption="", ext=".mp4", mime="video/mp4", duration=60,
             size=1000 * id, width=1280, height=720, posted_at=1_700_000_000 + id, protected=0, doc_id=9000 + id,
             preview=None, file_name=None)
    return dict(v, **kw)


def idlar(natija):
    return [(v["channel_id"], v["message_id"]) for v in natija["videolar"]]


def test_kanallar_soni_va_tartibi_bilan(b):
    b.kanallarni_saqla([kanal(1, "Ikkinchi", position=1), kanal(2, "Birinchi", position=0)])
    b.videolarni_saqla(1, [video(1), video(2)])
    assert [(k["title"], k["videos"]) for k in b.kanallar()] == [("Birinchi", 0), ("Ikkinchi", 2)]


def test_kanaldan_chiqib_ketsa_royxatdan_yoqoladi_videolari_saqlanadi(b):
    b.kanallarni_saqla([kanal(1), kanal(2)])
    b.videolarni_saqla(1, [video(1)])
    b.kanallarni_saqla([kanal(2)])
    assert [k["id"] for k in b.kanallar()] == [2]
    b.kanallarni_saqla([kanal(1), kanal(2)])
    assert [(k["id"], k["videos"]) for k in b.kanallar()] == [(1, 1), (2, 0)]


def test_videolar_yangidan_eskiga_va_qismlab(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(i) for i in range(1, 6)])
    natija = b.videolar(kanal=1, soni=2)
    assert idlar(natija) == [(1, 5), (1, 4)] and natija["jami"] == 5
    assert idlar(b.videolar(kanal=1, soni=2, dan=4)) == [(1, 1)]
    assert idlar(b.videolar(kanal=1, tartib="eski", soni=2)) == [(1, 1), (1, 2)]
    assert idlar(b.videolar(kanal=1, tartib="hajm", soni=1)) == [(1, 5)]


def test_qayta_saqlash_takrorlamaydi_yangilaydi(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1, "Eski nom")])
    b.videolarni_saqla(1, [video(1, "Yangi nom")])
    assert [v["title"] for v in b.videolar(kanal=1)["videolar"]] == ["Yangi nom"]
    assert idlar(b.videolar(sorov="eski")) == []


def test_qidiruv_kirill_lotin_izoh_va_bir_nechta_soz(b):
    b.kanallarni_saqla([kanal(1), kanal(2)])
    b.videolarni_saqla(1, [video(1, "Ranglar bilan ishlash"), video(2, "Kirish", caption="Kirish\nshriftlar haqida")])
    b.videolarni_saqla(2, [video(3, "ШРИФТЛАР ва ранглар")])
    assert idlar(b.videolar(sorov="ранглар")) == [(2, 3), (1, 1)]
    assert idlar(b.videolar(sorov="shrift")) == [(2, 3), (1, 2)]
    assert idlar(b.videolar(sorov="rang shrift")) == [(2, 3)]
    assert idlar(b.videolar(sorov="rang", kanal=1)) == [(1, 1)]


def test_qidiruvda_raqam_butun_mos_keladi(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1, "5-dars"), video(2, "15-dars"), video(3, "05. Dars"), video(4, "2025 yil")])
    assert idlar(b.videolar(sorov="5 dars")) == idlar(b.videolar(sorov="5-dars")) == [(1, 3), (1, 1)]


def test_qidiruvdagi_maxsus_belgilar_hammasiga_mos_kelib_qolmaydi(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1, "100% natija"), video(2, "ikki kun")])
    assert idlar(b.videolar(sorov="100%")) == [(1, 1)]
    assert idlar(b.videolar(sorov="%")) == idlar(b.videolar(sorov="_")) == []


def test_fayl_nomi_boyicha_ham_topiladi(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1, "Yangi dars", file_name="excel_formulalar.mp4")])
    assert idlar(b.videolar(sorov="formula")) == [(1, 1)]


def test_xato_yozilgan_soz_uchun_yaqini_taklif_qilinadi(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1, "Ranglar bilan ishlash"), video(2, "Kirish")])
    natija = b.videolar(sorov="rangalr")
    assert idlar(natija) == [(1, 1)] and natija["tuzatildi"] == "ranglar"
    assert idlar(b.videolar(sorov="matematika")) == [] 


def test_ochirilgan_video_korinmaydi(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1), video(2)])
    b.ochirildi(1, [1])
    assert idlar(b.videolar(kanal=1)) == [(1, 2)] and b.kanallar()[0]["videos"] == 1


def test_navbatga_qoshish_takrorlanmaydi_va_himoyalangani_kirmaydi(b):
    b.kanallarni_saqla([kanal(1), kanal(2, protected=1)])
    b.videolarni_saqla(1, [video(1), video(2, protected=1), video(3)])
    b.videolarni_saqla(2, [video(1)])
    assert b.navbatga([(1, 1), (1, 2), (1, 3), (2, 1)]) == dict(qoshildi=2, himoyalangan=2)
    assert b.navbatga([(1, 1)]) == dict(qoshildi=0, himoyalangan=0)
    assert [(y["message_id"], y["state"]) for y in b.yuklashlar()] == [(1, "navbat"), (3, "navbat")]


def test_navbat_tartibi_va_holat(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(i) for i in (1, 2, 3)])
    b.navbatga([(1, 3), (1, 1), (1, 2)])
    birinchi = b.navbatdagi()
    assert birinchi["message_id"] == 3                      # qo'shilgan tartibida
    b.yuklash_holati(birinchi["id"], state="tayyor", path="C:\\v\\3.mp4")
    assert b.navbatdagi()["message_id"] == 1
    assert b.videolar(kanal=1, soni=1)["videolar"][0]["state"] == "tayyor"


def test_yuklangan_va_yuklanmaganlarni_ajratish(b):
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1), video(2)])
    b.navbatga([(1, 1)])
    b.yuklash_holati(b.navbatdagi()["id"], state="tayyor", path="x")
    assert idlar(b.videolar(kanal=1, holat="yuklangan")) == [(1, 1)]
    assert idlar(b.videolar(kanal=1, holat="yuklanmagan")) == [(1, 2)]


def test_dastur_yopilganda_yuklanayotgani_navbatga_qaytadi(tmp_path):
    b = Baza(tmp_path / "k.db")
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1)])
    b.navbatga([(1, 1)])
    b.yuklash_holati(b.navbatdagi()["id"], state="yuklanmoqda")
    b.yop()
    b = Baza(tmp_path / "k.db")
    assert b.navbatdagi()["message_id"] == 1
    b.yop()


def test_sozlamalar(b):
    assert b.sozlama("papka") is None
    b.sozla(papka="D:\\Video", yangi=5)
    assert (b.sozlama("papka"), b.sozlama("yangi")) == ("D:\\Video", 5)


def test_boshqa_hisobga_otganda_katalog_tozalanadi(b):
    b.sozla(papka="D:\\Video")
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(1)])
    b.navbatga([(1, 1)])
    b.tozala()
    assert b.kanallar() == [] and b.yuklashlar() == [] and b.videolar()["jami"] == 0
    assert b.sozlama("papka") == "D:\\Video"


def test_bir_nechta_ipdan_bir_vaqtda_ishlaydi(b):
    b.kanallarni_saqla([kanal(1)])
    xatolar = []

    def ish(n):
        try:
            for i in range(30):
                b.videolarni_saqla(1, [video(n * 100 + i)])
                b.videolar(kanal=1, sorov="dars")
        except Exception as e:  # noqa: BLE001
            xatolar.append(e)

    iplar = [threading.Thread(target=ish, args=(n,)) for n in range(6)]
    [i.start() for i in iplar]
    [i.join() for i in iplar]
    assert xatolar == [] and b.videolar(kanal=1)["jami"] == 180


def test_buzilgan_baza_fayli_chetga_olinadi_dastur_ochiladi(tmp_path):
    yol = tmp_path / "k.db"
    yol.write_bytes(b"bu sqlite emas" * 1000)
    b = Baza(yol)
    assert b.kanallar() == []
    b.yop()
    assert len(list(tmp_path.glob("k.db.buzilgan*"))) == 1


def test_rasmlar_keshi_chegaradan_oshmaydi(tmp_path):
    from dastur.baza import Rasmlar
    r = Rasmlar(tmp_path / "rasmlar.db", eng_kop=100)
    for i in range(150):
        r.qoy(i, b"jpg%d" % i)
    assert r.ol(149) == b"jpg149" and r.ol(0) is None
    assert sum(r.ol(i) is not None for i in range(150)) <= 110
    r.tozala()
    assert r.ol(149) is None
    r.yop()


def test_katta_katalogda_qidiruv_tez(b):
    import time
    b.kanallarni_saqla([kanal(1)])
    b.videolarni_saqla(1, [video(i, f"{i}-dars mavzu{i % 5000}") for i in range(1, 50_001)])
    boshi = time.perf_counter()
    assert b.videolar(sorov="mavzu4321 dars", soni=60)["jami"] == 10
    assert b.videolar(sorov="mavuz4321", soni=60)["jami"] == 10        # xato yozilgan
    assert time.perf_counter() - boshi < 3


def test_himoya_belgisi_kanaldan_ham_postdan_ham_olinadi(b):
    b.kanallarni_saqla([kanal(1), kanal(2, protected=1)])
    b.videolarni_saqla(1, [video(1), video(2, protected=1)])
    b.videolarni_saqla(2, [video(1)])
    kutilgan = {(1, 1): 0, (1, 2): 1, (2, 1): 1}
    assert {juft: b.video(*juft)["protected"] for juft in kutilgan} == kutilgan
    assert {(v["channel_id"], v["message_id"]): v["protected"] for v in b.videolar()["videolar"]} == kutilgan
