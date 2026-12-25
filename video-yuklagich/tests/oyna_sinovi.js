// Oynani haqiqiy brauzerda bosib chiqadi. test_oyna.py ishga tushiradi: "> buyruq" qatoriga Python javob qaytaradi.
const { chromium } = require("playwright");
const assert = require("assert/strict");
const javoblar = require("readline").createInterface({ input: process.stdin })[Symbol.asyncIterator]();
const py = async buyruq => { console.log("> " + buyruq); return JSON.parse((await javoblar.next()).value); };
const [, , manzil, nom, rasmlar] = process.argv;

async function kut(shart, nima) {
  for (let i = 0; i < 150; i++) { if (await shart()) return; await new Promise(r => setTimeout(r, 80)); }
  throw new Error("kutilgan holat bo'lmadi: " + nima);
}

const sinovlar = {
  async kirish(p, foto) {
    await foto("kalit");
    await p.fill("[name=api_id]", "salom");
    await p.fill("[name=api_hash]", "x");
    await p.click("#b-kalit .asosiy");
    await p.waitForSelector("#kirish-xabar:has-text('faqat raqamlardan')");
    await p.fill("[name=api_id]", String(await py("st.API_ID")));
    await p.fill("[name=api_hash]", await py("st.API_HASH"));
    await p.click("#b-kalit .asosiy");
    await p.waitForSelector("#b-qr:not([hidden])");
    await kut(() => p.evaluate(() => document.getElementById("qr").naturalWidth > 0), "QR rasmi");
    await foto("qr");
    await py("setattr(tg.hisob, 'parol', 'sir')");
    await p.click("text=Telefon raqami bilan kirish");
    await p.fill("[name=raqam]", "90 123 45 67");
    await p.click("#b-telefon .asosiy");
    await p.fill("[name=kod]", "11111");
    await p.click("#b-kod .asosiy");
    await p.waitForSelector("#kirish-xabar:has-text('Kod noto')");
    await foto("kod");
    await p.fill("[name=kod]", "54321");
    await p.keyboard.press("Enter");
    await p.fill("[name=parol]", "sir");
    await foto("parol");
    await p.click("#b-parol .asosiy");
    await p.waitForSelector("#kanallar >> text=Python kursi");
    assert.equal(await p.inputValue("[name=parol]"), "");          // parol sahifada qolmaydi
    assert.equal(await p.textContent("#ism"), "Sinov");
    // hisobdan chiqish
    await p.click("#sozlama-och");
    await foto("sozlamalar");
    await p.click("#chiqish");
    await p.click("#savol-ha");
    await p.waitForSelector("#b-qr:not([hidden])");
    assert.equal(await p.locator("dialog[open]").count(), 0);
  },

  async royxat(p, foto) {
    await py("kir()");
    await p.waitForSelector("#kanallar >> text=Python kursi");
    assert.equal(await p.locator("#kanallar >> text=Yangiliklar").count(), 0);      // ochiq kanal yashirin
    await foto("boshi");
    await p.click("#kanallar >> text=Python kursi");
    await p.waitForSelector(".karta >> nth=59");
    await kut(() => p.evaluate(() => document.querySelectorAll('.karta img[src^="/rasm/"]').length > 7), "rasmlar");
    await p.waitForTimeout(400);
    await foto("kurs");
    assert.match(await p.textContent(".karta >> nth=0"), /78-dars/);
    // pastga tushganda davomi yuklanadi
    await p.evaluate(() => { const r = document.getElementById("royxat"); r.scrollTop = r.scrollHeight; });
    await p.waitForSelector(".karta >> nth=77");
    // qidiruv va tartib
    await p.fill("#qidir", "tanzaksiya");
    await kut(async () => await p.locator(".karta").count() === 6, "xato yozilgan so'z bilan qidiruv");
    await foto("qidiruv");
    await p.fill("#qidir", "yoqbunday");
    await p.waitForSelector("#bosh >> text=Hech narsa topilmadi");
    await p.fill("#qidir", "");
    await p.selectOption("#tartib", "eski");
    await p.waitForSelector(".karta:first-child:has-text('1-dars')");
    // kirill yozuvli nomni lotincha topish; ochiq kanallar
    await p.click("#kanallar >> text=Oshxona");
    await p.waitForSelector(".karta >> nth=3");
    await p.fill("#qidir", "palov");
    await kut(async () => await p.locator(".karta").count() === 1, "kirill nom");
    await p.check("#ochiqlari");
    await p.waitForSelector("#kanallar >> text=Yangiliklar");
    // butunlay himoyalangan kanal
    await p.click("#kanallar >> text=Maxfiy");
    await p.waitForSelector(".karta >> nth=2");
    await foto("himoya");
    assert.equal(await p.locator("#hammasini").isVisible(), false);
    await p.click(".karta >> nth=0 >> .rasm > button");
    await kut(async () => (await py("tizim.ochilgan")).some(x => x[1].startsWith("tg://privatepost")), "Telegram'da ochish");
    assert.equal(await p.locator("#pleyer").isVisible(), false);
    // yangi post jonli paydo bo'ladi
    await p.click("#kanallar >> text=Bo'sh kanal");
    await p.waitForSelector("#bosh >> text=Bu kanalda video yo'q");
    await py("[k for k in tg.kanallar.values() if k.nomi.startswith('Bo')][0].video(hajm=1000, matn='<img src=x onerror=alert(1)><b>yangi</b>') and None");
    await p.click("#oqish");
    await p.waitForSelector(".karta h3:text-is('<img src=x onerror=alert(1)><b>yangi</b>')");
    await p.click("#kanallar >> text=Barcha kanallar");
    await p.click("#oqish");
    await kut(async () => /86 ta video/.test(await p.textContent("#kanal-izoh")), "hamma kanallar o'qilishi");
    await foto("barchasi");
  },

  async korish(p, foto) {
    await py("kir()");
    await p.click("#kanallar >> text=Python kursi");
    await p.click(".karta:has-text('75-dars') .rasm > button");
    const holat = () => p.evaluate(() => { const v = document.getElementById("video"); return { vaqt: v.currentTime, uzunlik: v.duration, eni: v.videoWidth, xato: v.error?.message }; });
    await kut(async () => (await holat()).vaqt > 0.5, "video boshlanishi");
    assert.deepEqual([(await holat()).uzunlik, (await holat()).eni], [6, 640]);
    await foto("pleyer");
    await p.evaluate(() => { document.getElementById("video").currentTime = 5; });
    await kut(async () => (await holat()).vaqt > 5.2, "oldinga o'tkazish");
    await p.click("#keyingi");
    await kut(async () => /74-dars/.test(await p.textContent("#pleyer-nom")) && (await holat()).vaqt > 0.2, "keyingi video");
    await p.click("#oldingi"); await p.click("#oldingi");           // 76-dars himoyalangan: u sakrab o'tiladi
    assert.match(await p.textContent("#pleyer-nom"), /77-dars/);
    await p.click("#pleyer-tugmalar >> text=Yuklab olish");
    await p.waitForSelector("#pleyer-tugmalar >> text=Papkada ko'rsatish");
    await p.keyboard.press("Escape");
    assert.equal(await p.locator("#pleyer").isVisible(), false);
    // oyna ko'rsata olmaydigan fayl
    await py("[k for k in tg.kanallar.values() if k.nomi.startswith('Bo')][0].video(hajm=5000, matn='buzuq') and None");
    await p.click("#kanallar >> text=Bo'sh kanal");
    await p.click(".karta:has-text('buzuq') .rasm > button");
    await p.waitForSelector("#video-xato:has-text('VLC')");
    await p.keyboard.press("Escape");
    // havola orqali
    const id = await py("[k.id for k in tg.kanallar.values() if k.nomi.startswith('Oshxona')][0]");
    await p.click("#havola-och");
    await p.fill("#havola [name=matn]", "salom");
    await p.click("#havola .asosiy");
    await p.waitForSelector("#havola-xato:has-text('havolasi emas')");
    await foto("havola");
    await p.fill("#havola [name=matn]", `https://t.me/c/${id}/2`);
    await p.click("#havola .asosiy");
    await p.waitForSelector("#pleyer-nom:has-text('Lag')");
    await kut(async () => (await holat()).vaqt > 0.2, "havoladagi video");
  },

  async yuklash(p, foto) {
    await py("kir()");
    await p.click("#kanallar >> text=Python kursi");
    await p.waitForSelector(".karta >> nth=59");
    await p.click("#yuklash-och");
    await py("setattr(tg, 'tezlik', 700_000)");
    await p.click(".karta:has-text('75-dars') .pasti button");
    await p.waitForSelector(".yuk:has-text('75-dars'):has-text('MB/s')");
    await foto("yuklanmoqda");
    await p.click(".yuk >> [aria-label=\"To'xtatib turish\"]");
    await p.waitForSelector(".yuk:has-text('To\\'xtatilgan')");
    await py("setattr(tg, 'tezlik', None)");
    await p.click(".yuk >> [aria-label='Davom ettirish']");
    await p.waitForSelector(".yuk:has-text('Tayyor')");
    await p.click(".yuk >> [aria-label='Videoni ochish']");
    await kut(async () => (await py("tizim.ochilgan")).some(x => x[0] === "fayl"), "faylni ochish");
    // Shift bilan bir nechtasini tanlash
    await p.hover(".karta >> nth=4");
    await p.click(".karta >> nth=4 >> input");
    await p.click(".karta >> nth=7 >> input", { modifiers: ["Shift"] });
    assert.match(await p.textContent("#tanlov-soni"), /^4 ta/);
    await foto("tanlov");
    await p.click("#tanlov-yukla");
    await kut(async () => await p.locator(".yuk:has-text('Tayyor')").count() === 5, "tanlanganlar yuklanishi");
    await p.click("#hammasini");
    await p.waitForSelector("#savol[open]");
    assert.match(await p.textContent("#savol-nom"), /^72 ta/);
    await foto("savol");
    await p.click("#savol-ha");
    await kut(async () => await py("m.baza.yuklash_soni()['tayyor']") === 77, "hammasi yuklanishi");
    assert.equal(await py("sum(1 for _ in (papka / 'Python kursi (yopiq)').iterdir())"), 77);
    await p.selectOption("#holat-tanla", "yuklanmagan");
    await p.waitForSelector("#kanal-izoh:has-text('1 ta video')");
    await foto("tugadi");
    // dastur yopilganda oyna buni aytadi
    await py("d.tugadi.set() or d.yop()");
    await p.waitForSelector("#uzildi:not([hidden])");
    await foto("uzildi");
  },

  async qorongi(p, foto) {
    await py("kir()");
    await p.setViewportSize({ width: 820, height: 640 });
    await p.click("#kanallar >> text=Python kursi");
    await p.waitForSelector(".karta >> nth=59");
    await py("setattr(tg, 'tezlik', 100_000)");
    await p.click(".karta >> nth=0 >> .pasti button");
    await p.waitForTimeout(700);
    await foto("tor");
    await p.click("#yuklash-och");
    await foto("tor-panel");
    const toshgan = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    assert.equal(toshgan, false);
    await py("tg.ochir()");
    await p.waitForSelector(".ogoh:has-text('aloqa yo')");
    await foto("internet-yoq");
  },
};

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 820 }, deviceScaleFactor: rasmlar ? 2 : 1, colorScheme: nom === "qorongi" ? "dark" : "light" });
  p.setDefaultTimeout(12000);
  const xatolar = [];
  p.on("pageerror", e => xatolar.push(e.stack));
  p.on("dialog", d => { xatolar.push("dialog: " + d.message()); d.dismiss(); });
  p.on("console", m => { if (/Content Security|Refused/.test(m.text())) xatolar.push(m.text()); });
  const foto = n => rasmlar && p.screenshot({ path: `${rasmlar}/${nom}-${n}.png` });
  try {
    await p.goto(manzil);
    await sinovlar[nom](p, foto);
    assert.deepEqual(xatolar, []);
  } catch (e) {
    console.log("XATO " + e.stack + "\n" + xatolar.join("\n"));
    await foto("xato");
    process.exitCode = 1;
  }
  await b.close();
  process.exit();
})();
