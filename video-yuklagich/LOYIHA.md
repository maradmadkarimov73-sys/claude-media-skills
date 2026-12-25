# Video yuklagich

Foydalanuvchi **a'zo bo'lgan** yopiq Telegram kanallardagi videolarni topadigan, oynada ko'rsatadigan va yuklab oladigan
Windows dasturi. Foydalanuvchi yo'riqnomasi: [`paket/YORIQNOMA.txt`](paket/YORIQNOMA.txt).

## Tuzilishi

```
Edge oynasi (dastur/oyna)  <-- faqat 127.0.0.1, maxfiy kalit -->  server.py
                                                                     |
                                                                  ilova.py
                                   +--------------+-----------------+---------------+
                               aloqa.py       manba.py          yuklovchi.py     baza.py
                               kirish, QR,    kanallar,         navbat, pauza,   SQLite katalog
                               uzilishlar     videolar, bloklar davom ettirish   (schema.sql)
                                   |
                               markaz.py  (fayl serverlariga alohida ulanishlar)  shifr.py (tez AES)
```

| Fayl | Vazifasi |
|---|---|
| `dastur/__main__.py` | Ishga tushirish, bitta nusxa, jurnal |
| `dastur/tizim.py` | Windows: oyna, papka tanlash, yorliq, uxlatmaslik |
| `dastur/matn.py` | Qidiruv kaliti (kirill = lotin), fayl nomi, t.me havolasi |
| `dastur/schema.sql` | Baza: sozlamalar, kanallar, videolar, yuklashlar |
| `paket/yig.py` | Python ichiga joylangan ZIP yasaydi |
| `tests/soxta_telegram.py` | Sinov uchun mini Telegram serveri (MTProto) |

## O'zgarmas qoidalar

- Egasi saqlashni taqiqlagan (`noforwards`) video yuklanmaydi va oynaga berilmaydi. Belgi har safar Telegram'dan qayta tekshiriladi.
- Faqat foydalanuvchining o'z hisobi va u a'zo bo'lgan kanallar.
- Kalitlar, kod, parol va seans kompyuterdan chiqmaydi va jurnalga yozilmaydi.

## Ishlab chiqish

```bash
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt pytest pytest-xdist pytest-timeout pillow
python -m pytest                        # oyna sinovlari uchun node, playwright va ffmpeg ham kerak
python paket/yig.py --python python.3.13.17.nupkg
```
