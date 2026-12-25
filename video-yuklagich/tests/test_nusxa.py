"""Katalogning Claude xotirasidagi nusxasi: qayta tiklanganda hech narsa yo'qolmasligi kerak."""
import json

from dastur import nusxa
from dastur.baza import Baza


def video(post, **kw):
    return dict(dict(message_id=post, title=f"{post}-dars. Палов", caption="izoh " * 40, file_name=None, ext=".mp4",
                     mime="video/mp4", duration=60, size=2**33 + post, width=1, height=2, posted_at=1_700_000_000 + post,
                     protected=0, doc_id=2**62 + post, preview=b"\x00\xff" if post % 2 else None), **kw)


def toldir(b, soni=900):
    b.kanallarni_saqla([dict(id=5, title="Kurs", access_hash=-2**62 - 1, username=None, protected=0, is_group=0, position=1),
                        dict(id=6, title="Bo'sh", access_hash=7, username="ochiq", protected=1, is_group=1, position=2)])
    b.videolarni_saqla(5, [video(p) for p in range(1, soni + 1)])
    b.kanal_holati(5, last_id=soni, synced_at=12.5)
    b.ochirildi(5, [3])
    b.navbatga([(5, 1), (5, 2)])
    b.yuklash_holati(1, state="tayyor", path="claude:" + "a" * 32, done=5)
    b.sozla(api_id=123, api_hash="juda-maxfiy", hisob=42, papka="D:\\Videolar")


def jadvallar(b):
    return [[tuple(q) for q in b._oqi(f"SELECT * FROM {j} ORDER BY 1, 2")] for j in ("channels", "videos", "downloads")]


def test_hammasi_qayta_tiklanadi(tmp_path):
    a, b = Baza(tmp_path / "a.db"), Baza(tmp_path / "b.db")
    toldir(a)
    hujjatlar = json.loads(json.dumps(nusxa.ol(a)))
    nusxa.tikla(b, hujjatlar)
    assert jadvallar(a) == jadvallar(b)
    assert b.videolar(5, "palov 7-dars")["jami"] >= 1
    assert b.sozlama("hisob") == 42


def test_maxfiy_kalitlar_nusxaga_tushmaydi(tmp_path):
    a = Baza(tmp_path / "a.db")
    toldir(a, 3)
    matn = json.dumps(nusxa.ol(a))
    assert "maxfiy" not in matn and "api_" not in matn and "Videolar" not in matn


def test_claude_chegaralariga_sigadi(tmp_path):
    a = Baza(tmp_path / "a.db")
    toldir(a)
    a.videolarni_saqla(5, [video(p, caption="ж" * 4000) for p in range(1000, 1100)])
    hujjatlar = nusxa.ol(a)
    assert all(len(json.dumps(json.dumps(d, ensure_ascii=False), ensure_ascii=False).encode()) < 250_000 for d in hujjatlar.values())
    assert all(set(id) <= set("abcdefghijklmnopqrstuvwxyz0123456789-") for id in hujjatlar)

    def katta_sonlar(x):        # Claude bazasi sonlarni double qilib saqlaydi: katta raqam matn bo'lishi shart
        if isinstance(x, (list, tuple)):
            return [s for y in x for s in katta_sonlar(y)]
        if isinstance(x, dict):
            return katta_sonlar(list(x.values()))
        return [x] if isinstance(x, int) and abs(x) > 2**53 else []
    assert katta_sonlar(list(hujjatlar.values())) == []


def test_yangi_video_faqat_oxirgi_bolakni_ozgartiradi(tmp_path):
    a = Baza(tmp_path / "a.db")
    toldir(a)
    oldin = nusxa.belgilar(nusxa.ol(a))
    a.videolarni_saqla(5, [video(5000)])
    keyin = nusxa.belgilar(nusxa.ol(a))
    ozgargan = [i for i in keyin if keyin[i] != oldin.get(i)]
    assert len(keyin) > 4 and len(ozgargan) == 1


def test_tiklash_eski_mahalliy_katalogni_almashtiradi(tmp_path):
    a, b = Baza(tmp_path / "a.db"), Baza(tmp_path / "b.db")
    toldir(a, 3)
    b.kanallarni_saqla([dict(id=99, title="Eski", access_hash=1, username=None, protected=0, is_group=0, position=0)])
    b.sozla(api_id=9, api_hash="z")
    nusxa.tikla(b, nusxa.ol(a))
    assert {k["id"] for k in b.kanallar()} == {5, 6}
    assert b.sozlama("api_id") == 9
