"use strict";
/* Claude ilovasiga o'rnatilgan oyna: kompyuterdagi Python dasturini ishga tushiradi, ma'lumotlarni esa Claude'dagi
   shaxsiy xotiraga (db va assets) saqlaydi. Telegram kirish kaliti bu yerdan o'tmaydi va Claude'ga yozilmaydi. */

window.MUHIT = (() => {
  const kut = ms => new Promise(r => setTimeout(r, ms));
  let desktop, xotira, assets, holatKeldi, kopruk;

  /* ---------- birinchi oyna ---------- */
  function ekran({ matn = "", izoh = "", xato = "", ulush = null, tugma, ish, ikkinchi, ikkinchiIsh }) {
    $("tayyorlash").hidden = false;
    for (const id of ["kirish", "asosiy"]) $(id).hidden = true;
    for (const d of document.querySelectorAll("dialog[open]")) d.close();
    $("t-matn").textContent = matn;
    $("t-izoh").textContent = izoh;
    $("t-xato").textContent = xato;
    $("t-xato").hidden = !xato;
    $("t-jarayon").hidden = ulush === null;
    $("t-jarayon").firstElementChild.style.width = `${Math.round((ulush ?? 0) * 100)}%`;
    for (const [id, nom, f] of [["t-tugma", tugma, ish], ["t-ikkinchi", ikkinchi, ikkinchiIsh]]) {
      $(id).hidden = !nom;
      $(id).textContent = nom ?? "";
      $(id).onclick = f ?? null;
    }
  }

  async function ornatishniTaklifQil() {
    const joylash = desktop?.install, holat = await joylash?.state().catch(() => null);
    if (holat === "available") ekran({
      matn: "Windows kompyuteringizga alohida dastur bo'lib o'rnatiladi, o'z oynasi va belgisi bilan.",
      izoh: "Tugmani bosganingizda Claude tasdiqlash oynasini ko'rsatadi.",
      tugma: "Kompyuterga o'rnatish", ish: () => joylash.request().then(r => r === "installed"
        ? ekran({ matn: "O'rnatildi. Dasturni Windows'ning Boshlash (Пуск) menyusidan yoki shu yerdan oching.", tugma: joylash.open && "Dasturni ochish", ish: () => joylash.open() })
        : r === "cancelled" || xabarBer("O'rnatib bo'lmadi. Claude ilovasini yangilab, qayta urinib ko'ring.", true), xatoBer) });
    else if (holat === "installed") ekran({ matn: "Bu kompyuterga o'rnatilgan.", tugma: joylash.open && "Dasturni ochish", ish: () => joylash.open().catch(xatoBer) });
    else ekran({ matn: "O'rnatish uchun shu sahifani Windows kompyuteringizdagi Claude ilovasida oching. Brauzer va telefonda dastur ishlamaydi." });
  }

  function belgiRasmi() {
    const c = el("canvas", { width: 256, height: 256 }), g = c.getContext("2d");
    g.scale(4, 4);
    g.fillStyle = "#0b6b5d"; g.beginPath(); g.roundRect(0, 0, 64, 64, 15); g.fill();
    g.fillStyle = "#fff"; g.fill(new Path2D("M24.5 13.5v21L43 24z"));
    g.strokeStyle = "#ffc46b"; g.lineWidth = 5.5; g.lineCap = "round"; g.stroke(new Path2D("M15 41v6.5a4 4 0 0 0 4 4h26a4 4 0 0 0 4-4V41"));
    return c.toDataURL("image/png");
  }

  /* ---------- Claude'dagi nusxa ---------- */
  async function qayta(ish) {
    for (let n = 0; ; n++) {
      try { return await ish(); } catch (e) {
        /* Tez-tez so'ralgan bo'lsa sekinlashadi; vaqtincha nosozlikda bir marta qayta uriniladi */
        if (n >= ({ resource_exhausted: 6, unavailable: 1, store_unavailable: 1 }[e.code] ?? 0)) throw e;
        await kut(1000 * 2 ** n);
      }
    }
  }
  const muddat = (ish, s = 20) => Promise.race([ish, kut(s * 1000).then(() => { throw Object.assign(new Error("Claude xotirasi javob bermadi."), { code: "unavailable" }); })]);

  class Xotira {
    men = crypto.randomUUID();          // shu oyna: boshqa kompyuter ham yozayotganini bilish uchun
    bor = new Set();                    // Claude'da turgan bo'laklar
    egasi = null;

    constructor(db, kim) { this.bosh = db.doc(`data/users/${kim}/katalog`); this.qism = id => db.doc(`data/users/${kim}/katalog/qismlar/${id}`); }

    async royxat() {
      for (let n = 0; n < 6; n++) {
        const s = await qayta(() => muddat(this.bosh.get()));
        if (!s.metadata?.fromCache) return s.exists ? s.data() : null;
        await kut(500 * (n + 1));       // bu eski nusxa bo'lishi mumkin: Claude'ning o'zidan kelgani kerak
      }
      throw new Error("Claude xotirasi hali ochilmadi. Internetni tekshiring.");
    }

    /** Saqlangan bo'laklarni birma-bir beradi. Hech narsa saqlanmagan bo'lsa, hech narsa bermaydi. */
    async oqi(har) {
      const r = await this.royxat();
      this.egasi = r?.yozuvchi ?? null;
      const navbat = [...r?.qismlar ?? []], jami = navbat.length;
      this.bor = new Set(navbat.map(q => q.id));
      let bitdi = 0;
      await Promise.all(Array.from({ length: 4 }, async () => {
        for (let q; (q = navbat.shift());) {
          const s = await qayta(() => muddat(this.qism(q.id).get()));
          if (!s.exists) throw new Error("Claude'dagi ro'yxatning bir qismi topilmadi.");
          await har(q.nom, JSON.parse(s.data().json), ++bitdi / jami);
        }
      }));
    }

    /** Faqat o'zgargan bo'laklarni yozadi. Ro'yxat eng oxirida almashadi: yarim yozilgan nusxa hech qachon ko'rinmaydi. */
    async saqla(amal) {
      const { n, belgilar } = await amal("nusxa_royxati");
      const qismlar = Object.entries(belgilar).map(([nom, b]) => ({ nom, id: `${nom}-${b}` }));
      const hozir = await this.royxat();
      if ((hozir?.yozuvchi ?? null) !== this.egasi) this.bor = new Set((hozir?.qismlar ?? []).map(q => q.id));
      for (const { nom, id } of qismlar) {
        if (this.bor.has(id)) continue;
        const { hujjat } = await amal("nusxa_bolagi", { nom });
        await qayta(() => this.qism(id).set({ json: JSON.stringify(hujjat) }));
      }
      await qayta(() => this.bosh.set({ qismlar, yozuvchi: this.men, vaqt: Date.now() }));
      this.egasi = this.men;
      const kerak = new Set(qismlar.map(q => q.id)), eski = [...this.bor].filter(id => !kerak.has(id));
      this.bor = kerak;
      const qoldi = (await amal("nusxa_saqlandi", { n })).saqlanmagan;
      for (const id of eski) await this.qism(id).delete().catch(() => { });
      return qoldi;
    }
  }

  const xotiraXatosi = e => /^quota/.test(e.code)
    ? "Claude xotirasida joy tugadi. Keraksiz videolarni o'chiring."
    : e.code === "rate_limited" ? "Claude juda tez-tez saqlashga ruxsat bermadi. Birozdan keyin qayta urinib ko'ring."
    : `Claude'ga saqlanmadi: ${e.message}`;

  let saqlashVaqti = 0, saqlanmoqda = false, oxirgiTayyor = 0;
  function saqlashniRejala(h) {
    if (!h.saqlanmagan) { if (!saqlanmoqda) $("claude-holat").textContent = "Claude'da saqlangan"; return; }
    if (!saqlanmoqda) $("claude-holat").textContent = "Claude'ga yozilmoqda…";
    const tayyor = h.sanoq.tayyor ?? 0, shoshilinch = tayyor !== oxirgiTayyor;
    oxirgiTayyor = tayyor;
    if (saqlanmoqda || (saqlashVaqti && !shoshilinch)) return;
    clearTimeout(saqlashVaqti);
    const oqilmoqda = h.umumiy || Object.keys(h.oqish).length;
    saqlashVaqti = setTimeout(saqla, shoshilinch ? 500 : oqilmoqda ? 20_000 : 3000);
  }

  async function saqla() {
    saqlanmoqda = true;
    let keyin = 0;
    try {
      if (await xotira.saqla(amal)) keyin = 5000;
      else $("claude-holat").textContent = "Claude'da saqlangan";
    } catch (e) {
      $("claude-holat").textContent = "Claude'ga yozilmadi";
      $("claude-holat").title = xotiraXatosi(e);
      keyin = 30_000;
    }
    saqlanmoqda = false;
    saqlashVaqti = keyin && kopruk ? setTimeout(saqla, keyin) : 0;
  }

  /* ---------- kompyuterdagi dastur bilan aloqa ---------- */
  class Kopruk {
    constructor(jarayon, { holat, bulut, uzildi }) {
      Object.assign(this, { jarayon, n: 0, kutmoqda: new Map(), navbat: Promise.resolve(), sabab: "" });
      let qoldiq = "", xatolar = "";
      jarayon.stdout.on("data", b => {
        const q = (qoldiq + b).split("\n");
        qoldiq = q.pop();
        for (const s of q) if (s.trim()) {
          const x = JSON.parse(s);
          if (x.holat) holat(x.holat);
          else if (x.bulut) bulut(x.bulut);
          else if (x.toxtadi) this.sabab = x.toxtadi;
          else if (x.id) {
            const k = this.kutmoqda.get(x.id);
            this.kutmoqda.delete(x.id);
            "xato" in x ? k?.rad(new Error(x.xato)) : k?.ha(x.ok);
          }
        }
      });
      jarayon.stderr.on("data", b => { xatolar = (xatolar + b).slice(-2000); });
      const tugadi = e => {
        if (this.yopiq) return;
        this.yopiq = true;
        const sabab = this.sabab || (e instanceof Error ? e.message : xatolar.trim().split("\n").pop()) || "Sababi noma'lum. Qayta urinib ko'ring.";
        for (const k of this.kutmoqda.values()) k.rad(new Error("Dastur javob bermadi."));
        uzildi(sabab);
      };
      jarayon.on("exit", tugadi);
      jarayon.on("error", tugadi);
    }

    sora(nom, qiymat = {}) {
      if (this.yopiq) return Promise.reject(new Error("Dastur javob bermadi."));
      return new Promise((ha, rad) => {
        const id = ++this.n;
        this.kutmoqda.set(id, { ha, rad });
        /* Faqat ASCII: Windows'ning belgi kodlashiga bog'liq bo'lib qolmaydi. Uzun xabar bo'lib-bo'lib yoziladi. */
        const s = JSON.stringify({ id, nom, qiymat }).replace(/[^\x20-\x7e]/g, b => "\\u" + b.charCodeAt(0).toString(16).padStart(4, "0")) + "\n";
        this.navbat = this.navbat.then(async () => {
          for (let i = 0; i < s.length; i += 65536) await this.jarayon.stdin.write(s.slice(i, i + 65536));
        }).catch(e => { this.kutmoqda.delete(id); rad(e); });
      });
    }
  }

  async function amal(nom, qiymat, signal) {
    if (!kopruk) throw new Error("Dastur javob bermadi.");
    const ish = kopruk.sora(nom, qiymat);
    if (!signal) return ish;
    return Promise.race([ish, new Promise((_, rad) => {
      const bekor = () => rad(new DOMException("bekor", "AbortError"));
      signal.aborted ? bekor() : signal.addEventListener("abort", bekor, { once: true });
    })]);
  }

  /** Python Telegram'dan olgan videoni bo'laklab beradi; oyna uni Claude'ga bitta fayl qilib saqlaydi. */
  const yigilayotgan = new Map();
  async function bulut({ s, bolak, tugadi, bekor }) {
    if (bekor) return void yigilayotgan.delete(s);
    let qiymat = {};
    if (bolak) {
      if (!yigilayotgan.has(s)) yigilayotgan.set(s, []);
      yigilayotgan.get(s).push(Uint8Array.from(atob(bolak), b => b.charCodeAt(0)));
    } else {
      const fayl = new Blob(yigilayotgan.get(s) ?? [], { type: tugadi });
      yigilayotgan.delete(s);
      try { qiymat = { raqam: (await qayta(() => assets.upload(fayl, { type: tugadi }))).id }; } catch (e) { qiymat = { xato: xotiraXatosi(e) }; }
    }
    amal("bulut_javobi", { s, qiymat }).catch(() => { });
  }

  /* ---------- ishga tushirish ---------- */
  const qaytaTugma = (matn, xato, ish) => ekran({ matn, xato, tugma: "Qayta urinish", ish });

  async function ishgaTushir() {
    try {
      ekran({ matn: "Ruxsat kutilmoqda…", izoh: "Claude oynasida ruxsat so'ralsa, «Allow» ni bosing." });
      const ruxsat = (await desktop.permissions.request(["full-access"]))["full-access"];
      if (ruxsat !== "granted") return ekran({
        xato: "Ruxsatsiz dastur kompyuterda ishlay olmaydi: u Telegram'ga ulanish va videolarni olish uchun kerak.",
        tugma: "Ruxsatlarni ochish", ish: () => desktop.permissions.manage().then(ishgaTushir, xatoBer) });

      const [db, user] = await Promise.all([claude.use("db"), claude.use("user")]);
      assets = await claude.use("assets");
      const kim = await user?.id();
      if (!db || !assets || !kim) return qaytaTugma("", "Claude xotirasi ochilmadi. Claude ilovasida hisobingizga kirganingizni tekshiring.", ishgaTushir);

      const programma = await fetch("programma.json").then(j => j.json());
      const { papka, buyruq } = await ORNATISH.ornat(desktop, programma, (matn, ulush) => ekran({ matn, ulush, izoh: "Bu faqat birinchi ochilishda va yangilanganda bo'ladi." }));
      await och(papka, buyruq, new Xotira(db, kim));
    } catch (e) { qaytaTugma("", e.message, ishgaTushir); }
  }

  async function och(papka, buyruq, yangiXotira, nusxasiz = false) {
    ekran({ matn: "Claude'dagi ro'yxat ochilmoqda…", ulush: 0 });
    xotira = yangiXotira;
    const k = new Kopruk(desktop.childProcess.spawn(buyruq, ["-m", "dastur.kopruk"], { cwd: papka }), {
      bulut,
      holat: h => { if (kopruk !== k) return; $("tayyorlash").hidden = true; holatKeldi(h); saqlashniRejala(h); },
      uzildi: sabab => {
        if (kopruk !== k && kopruk) return;
        kopruk = null;
        clearTimeout(saqlashVaqti);
        saqlashVaqti = 0;
        qaytaTugma("Dastur to'xtadi.", sabab, ishgaTushir);
      } });
    try {
      if (nusxasiz) xotira.egasi = "";
      else await xotira.oqi((nom, hujjat, ulush) => { ekran({ matn: "Claude'dagi ro'yxat ochilmoqda…", ulush }); return k.sora("tikla", { nom, hujjat }); });
      kopruk = k;
      await k.sora("boshla");
    } catch (e) {
      if (k.yopiq) return;
      k.yopiq = true;
      kopruk = null;
      k.jarayon.kill().catch(() => { });
      ekran({ xato: e.message, tugma: "Qayta urinish", ish: ishgaTushir,
        izoh: "Bo'sh ro'yxat bilan boshlasangiz, kanallar Telegram'dan qayta o'qiladi.",
        ikkinchi: "Bo'sh ro'yxat bilan boshlash", ikkinchiIsh: () => och(papka, buyruq, yangiXotira, true) });
    }
  }

  async function boshla(qabul) {
    holatKeldi = qabul;
    desktop = await claude.use("desktop").catch(() => null);
    if (!desktop?.fs) return ornatishniTaklifQil();
    if (await desktop.os.platform() !== "win32") return ekran({ matn: "Bu dastur hozircha faqat Windows'da ishlaydi." });
    desktop.app.dock.setIcon(belgiRasmi()).catch(console.warn);
    await desktop.window.setOptions({ width: 1280, height: 840, minWidth: 720, minHeight: 540 }).catch(console.warn);
    if (await desktop.permissions.state("full-access").catch(() => "") === "granted") return ishgaTushir();
    ekran({
      matn: "Boshlash uchun Claude bitta ruxsat so'raydi: dasturni shu kompyuterda ishga tushirish. «Allow» ni bosing.",
      izoh: "Birinchi marta internetdan rasmiy Python va Telegram kutubxonalari yuklanadi (taxminan 16 MB). Ular AppData\\Local\\VideoYuklagichClaude papkasiga joylanadi.",
      tugma: "Boshlash", ish: ishgaTushir });
  }

  /* ---------- oyna uchun ---------- */
  return {
    boshla, amal,
    rasm: async doc => { const { jpg } = await amal("rasm", { doc }); return jpg && `data:image/jpeg;base64,${jpg}`; },
    video: id => `/_blob/${encodeURIComponent(id)}`,
    ochir: async idlar => { for (const id of idlar) await qayta(() => assets.delete(id)); },
    xotira: async () => { const r = await assets.list(); return { band: r.usage.bytes, jami: r.usage.maxBytes, fayllar: r.assets.map(a => a.id) }; },
  };
})();
