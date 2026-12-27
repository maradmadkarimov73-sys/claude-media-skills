---
name: instagram-razvedka
description: Instagram raqobatchilarini ochiq ma'lumot asosida to'liq razvedka qilish (reels, hook, ritm, daromad manbalari, zaif nuqtalar) va o'zbekcha hisobot tayyorlash. "Instagram razvedka", "konkurent analiz", "raqib sahifani tahlil qil" so'rovlarida ishlat.
---

# Instagram razvedka

Natija: har raqib uchun raqamli hisobot va foydalanuvchi uchun amaliy reja.

## Bosqichlar

1. **Nomlarni aniqla.** Veb-qidiruv + YouTube qidiruvi. Instagram nomini YouTube "About" havolalaridan ol, taxmin qilma.
2. **Ochiq statistikani yig'.**
   `python3 scripts/collect.py --ig NOM --yt @NOM --tg KANAL --out data.json`
3. **Reels raqamlari.** vidIQ `ig_profile_reels` (5 kredit, 12 reels). Avval `balance` bilan qoldiqni tekshir.
   Eng yaxshi 2-3 reels uchun, kredit yetsa: `watch_shortform_content` (10) va `instagram_comment_list` (5).
4. **Hisobla.** Median ko'rish, like/ko'rish foizi, haftalik ritm, mavzu bo'yicha o'rtacha. 48 soatdan yosh reels hali o'sayotganini belgilab qo'y.
5. **Hook tahlili.** Eng ko'p va eng kam ko'rilgan reelslarning birinchi jumlasini solishtir.
6. **Daromad izlari.** Bio, caption, Telegram, sayt: reklama kontakti, promokod, kurs, xizmat, donat. Har biriga dalil yoz.
7. **Zaif nuqtalar.** Raqib qilmayotgan ishlar: voronka, mahsulot, manba, ritm.
8. **Reja.** Pozitsiya, 10 ta reels g'oyasi, daromad zinapoyasi, 30 kun.

## Qoidalar

- Har raqam yonida manba va sana. Uch daraja: **o'lchangan**, **taxmin**, **topilmadi**.
- igtrackr noma'lum profilga @nasa raqamlarini namuna qilib ko'rsatadi. Skript buni `no_data` deb belgilaydi; bu raqamlarni hech qachon yozma.
- Instagram 429 yoki login so'rasa, to'xta. Himoyani chetlab o'tma, yopiq ma'lumotga kirma.
- Raqib daromadini aniq summa qilib yozma: faqat manbasi va bozor narxi oralig'i.
- Raqib videosini ko'chirma; formatni o'rgan, ssenariy va tasvirni o'zing yarat.
- Realistik AI videoga Instagram'da AI belgisi qo'yilsin.
- O'zbekistonda diniy materialga ekspertiza xulosasi kerakligini foydalanuvchiga ayt.
