"""Matn: sarlavha, qidiruv kaliti, fayl nomi, Telegram havolasi."""
import pytest

from dastur import matn


def test_sarlavha_izohning_birinchi_bosh_bolmagan_qatori():
    assert matn.sarlavha("\n  \n 5-dars: Ranglar \nqo'shimcha", "a.mp4", 7) == "5-dars: Ranglar"


def test_sarlavha_izoh_bolmasa_fayl_nomi_kengaytmasiz():
    assert matn.sarlavha("", "Kirish_darsi.mp4", 7) == "Kirish_darsi"


def test_sarlavha_hech_narsa_bolmasa_post_raqami():
    assert matn.sarlavha("", None, 7) == "Video 7"


@pytest.mark.parametrize("sorov, matni", [
    ("o'zbek", "Oʻzbek tili"), ("o‘zbek", "O'zbek tili"), ("ozbek", "O`zbek tili"),   # apostroflar
    ("ranglar", "РАНГЛАР билан ишлаш"), ("қўшиқ", "Qo'shiq darsi"), ("ғалаба", "G'alaba"),  # kirill va lotin
    ("xisob", "Hisob-kitob"), ("ҳисоб", "Xisob"),                                      # x va h ko'p adashtiriladi
    ("yer", "Ер юзи"), ("dars 5", "5-DARS"),
])
def test_qidiruv_kaliti_turli_yozuvlarni_tenglashtiradi(sorov, matni):
    assert all(soz in matn.kalit(matni) for soz in matn.kalit(sorov).split())


def test_oxshash_soz_topiladi_boshqa_soz_topilmaydi():
    lugat = {"ranglar", "kirish", "darslik", "fotoshop"}
    assert matn.oxshash("rangalr", lugat) == ["ranglar"]
    assert matn.oxshash("matematika", lugat) == []


def test_fayl_nomi_windowsda_yaroqli():
    assert matn.fayl_nomi(12, 'Dars: "Rang/Shakl" <1>?', ".mp4") == "12 - Dars Rang Shakl 1.mp4"
    assert matn.fayl_nomi(12, "  ...  ", ".mp4") == "12.mp4"
    assert len(matn.fayl_nomi(12, "a" * 500, ".mp4")) <= 100


def test_fayl_nomi_yozuv_yonalishini_ozgartiruvchi_belgini_olib_tashlaydi():
    # U+202E yordamida "cod.exe" nomi "exe.doc" bo'lib ko'rinishi mumkin
    assert matn.fayl_nomi(1, "dars\u202e4pm", ".mp4") == "1 - dars4pm.mp4"


def test_papka_nomi():
    assert matn.papka_nomi("Kurs: A/B ") == "Kurs A B"
    assert matn.papka_nomi("CON") == "CON_"           # Windows'da band nom
    assert matn.papka_nomi("...") == "Kanal"


@pytest.mark.parametrize("mime, nom, kutilgan", [
    ("video/mp4", "dars.MKV", ".mkv"), ("video/quicktime", None, ".mov"), ("video/mp4", "virus.exe", ".mp4"),
    ("video/x-matroska", "nomsiz", ".mkv"), ("video/nomalum", "x.html", ".mp4"),
])
def test_kengaytma_faqat_video_turlari(mime, nom, kutilgan):
    assert matn.kengaytma(mime, nom) == kutilgan


@pytest.mark.parametrize("havola, kutilgan", [
    ("https://t.me/c/1234567890/55", (1234567890, 55)),
    ("t.me/c/1234567890/7/55", (1234567890, 55)),                 # guruh mavzusi ichidagi post
    ("https://t.me/c/1234567890/55?single", (1234567890, 55)),
    ("https://t.me/UstozKanal/12", ("UstozKanal", 12)),
    ("https://telegram.me/ustoz_kanal", ("ustoz_kanal", None)),
    ("tg://privatepost?channel=1234567890&post=55", (1234567890, 55)),
    ("ranglar bilan ishlash", None), ("https://example.com/c/1/2", None),
])
def test_telegram_havolasi(havola, kutilgan):
    assert matn.havola(havola) == kutilgan


@pytest.mark.parametrize("havola", ["https://t.me/+AbCdEf123", "https://t.me/joinchat/AbCdEf123"])
def test_taklif_havolasi_alohida_belgilanadi(havola):
    assert matn.havola(havola) == ("taklif", None)


def test_hajm():
    assert [matn.hajm(x) for x in (0, 900_000, 310 * 1024**2, 1.25 * 1024**3)] == ["0 MB", "0.9 MB", "310 MB", "1.2 GB"]


@pytest.mark.parametrize("fayl, natija", [
    ("kino.MKV", True), ("dars.avi", True), ("main.ts", False), ("kitob.pdf", False), (None, False), ("mp4", False),
])
def test_video_fayli_nomidan_bilinadi(fayl, natija):
    assert matn.video_fayli(fayl) is natija


def test_oxshash_soz_qoshimchali_sozni_ham_topadi():
    """O'zbekchada so'zlar ko'pincha qo'shimcha bilan keladi: tranzaksiyalar, tranzaksiyalarning."""
    lugat = {"tranzaksiyalarning", "tarix", "tajriba", "toshkentdagi"}
    assert "tranzaksiyalarning".startswith(matn.oxshash("tanzaksiya", lugat)[0])
    assert "toshkentdagi".startswith(matn.oxshash("tashkent", lugat)[0])
    assert matn.oxshash("televizor", lugat) == []
