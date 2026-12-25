"use strict";
/* Oyna mantig'i. Telegram'dan kelgan matn sahifaga faqat textContent orqali qo'yiladi. */

const $ = id => document.getElementById(id);

/* Claude ilovasiga o'rnatilgan oynada muhit.js shu obyektni beradi: dastur bilan aloqa va Claude xotirasi. */
const MUHIT = window.MUHIT;
for (const e of document.querySelectorAll("[data-faqat]")) e.hidden = (e.dataset.faqat === "claude") !== !!MUHIT;

function el(teg, xossa = {}, ...bolalar) {
  const e = document.createElement(teg);
  for (const [k, v] of Object.entries(xossa)) {
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k.includes("-") || k === "role") e.setAttribute(k, v);
    else e[k] = v;
  }
  e.append(...bolalar.filter(b => b != null));
  return e;
}

function belgi(nom) {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const u = document.createElementNS("http://www.w3.org/2000/svg", "use");
  u.setAttribute("href", "#i-" + nom);
  s.setAttribute("aria-hidden", "true");
  s.append(u);
  return s;
}

const belgiTugma = (nom, izoh, onclick) =>
  el("button", { type: "button", className: "belgi", title: izoh, "aria-label": izoh, onclick }, belgi(nom));

/* --- matnlar --- */
const OYLAR = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"];
const son = n => String(n).replace(/\B(?=(\d{3})+$)/g, " ");
const sana = s => { const d = new Date(s * 1000); return `${d.getDate()}-${OYLAR[d.getMonth()]} ${d.getFullYear()}`; };

function hajm(b) {
  if (b >= 2 ** 30) return (b / 2 ** 30).toFixed(1) + " GB";
  const mb = b / 2 ** 20;
  return mb >= 10 || mb === 0 ? Math.round(mb) + " MB" : Math.max(mb, 0.1).toFixed(1) + " MB";
}

function davomi(s) {
  const q = [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60];
  if (!q[0]) q.shift();
  return q.map((x, i) => i ? String(x).padStart(2, "0") : x).join(":");
}

function qolgan(s) {
  if (!isFinite(s)) return "";
  if (s < 60) return "1 daqiqadan kam qoldi";
  const d = Math.round(s / 60);
  return d < 90 ? `${d} daqiqa qoldi` : `${Math.round(d / 60)} soat qoldi`;
}

/* --- dastur bilan aloqa --- */
async function amal(nom, qiymat = {}, signal) {
  if (MUHIT) return MUHIT.amal(nom, qiymat, signal);
  let j;
  try {
    j = await fetch("/api/" + nom, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(qiymat), signal });
  } catch (e) {
    if (e.name === "AbortError") throw e;
    throw new Error("Dastur javob bermadi.");
  }
  const natija = await j.json().catch(() => null);
  if (!j.ok || !natija) throw new Error(natija?.xato ?? "Dastur javob bermadi.");
  return natija;
}

function xabarBer(matn, xato = false) {
  const p = el("p", { className: xato ? "xato" : "", textContent: matn });
  $("xabarlar").append(p);
  while ($("xabarlar").children.length > 3) $("xabarlar").firstChild.remove();
  if ($("xabarlar").matches(":popover-open")) $("xabarlar").hidePopover();
  $("xabarlar").showPopover();                          // ochiq oynachalar ustida ham ko'rinsin
  setTimeout(() => { p.remove(); if (!$("xabarlar").children.length) $("xabarlar").hidePopover(); }, xato ? 9000 : 5000);
}

const xatoBer = e => { if (e.name !== "AbortError") xabarBer(e.message, true); };

/** Tugma bosilganda ish tugaguncha uni qayta bosib bo'lmaydi. */
async function tugmaBilan(tugma, ish) {
  tugma.disabled = true;
  try { return await ish(); } catch (e) { xatoBer(e); } finally { tugma.disabled = false; }
}

function savol({ nom, matn, ha }) {
  const d = $("savol");
  $("savol-nom").textContent = nom;
  $("savol-matn").textContent = matn;
  $("savol-ha").textContent = ha;
  d.returnValue = "";
  d.showModal();
  return new Promise(tayyor => {
    $("savol-ha").onclick = () => d.close("ha");
    d.onclose = () => tayyor(d.returnValue === "ha");
  });
}

/* --- umumiy holat --- */
let h = null;                       // dasturdan kelgan oxirgi holat
let kanallar = [];
let kanal = null;                   // tanlangan kanal; null: barcha kanallar
let royxat = { jami: 0, hajm: 0, tuzatildi: null };
let videolar = [];
const kartalar = new Map();         // "kanal/post" -> karta
const tanlangan = new Map();
let oxirgiTanlov = null;
const kalit = v => `${v.kanal}/${v.post}`;

/* --- kirish oynalari --- */
function kirishniKorsat(eski) {
  const b = h.bosqich;
  for (const nom of ["kalit", "ulanish", "qr", "telefon", "kod", "parol"]) $("b-" + nom).hidden = nom !== b;
  $("kirish-xabar").hidden = !h.xabar;
  $("kirish-xabar").textContent = h.xabar;
  if (b === "ulanish") $("ulanish-izoh").textContent = h.ulangan ? "" : "Internet aloqasi kutilmoqda. Ulanish bo'lishi bilan o'zi davom etadi.";
  if (b === "qr") $("qr").src = h.qr;
  if (eski?.bosqich !== b) {
    for (const f of document.querySelectorAll("#kirish form")) if (f.id !== "b-" + b) f.reset();
    $("b-" + b)?.querySelector("input")?.focus();
  }
}

for (const nom of ["kalit", "telefon", "kod", "parol"]) {
  $("b-" + nom).addEventListener("submit", e => {
    e.preventDefault();
    const f = e.target;
    tugmaBilan(f.querySelector(".asosiy"), () => amal(nom, Object.fromEntries(new FormData(f))));
  });
}
for (const t of document.querySelectorAll("[data-amal]")) t.addEventListener("click", () => tugmaBilan(t, () => amal(t.dataset.amal)));
for (const t of document.querySelectorAll("[data-yop]")) t.addEventListener("click", () => t.closest("dialog").close());

/* --- kanallar --- */
async function kanallarniOl() {
  kanallar = (await amal("kanallar")).kanallar;
  if (kanal !== null && !kanallar.some(k => k.id === kanal)) kanal = null;
  kanallarniChiz();
}

function kanalTugmasi(k) {
  const oqilmoqda = h.oqish[k.id];
  return el("button", {
    type: "button", title: k.nom, "aria-current": String(kanal === k.id), onclick: () => kanalniOch(k.id) },
    el("span", { className: "ichki-nom", textContent: k.nom }),
    k.himoya ? belgi("qulf") : null,
    el("span", { className: "miqdor", textContent: oqilmoqda !== undefined ? `${son(oqilmoqda)}…` : k.oqilgan ? son(k.soni) : "" }));
}

function kanallarniChiz() {
  const joy = $("kanallar"), tepa = joy.scrollTop;
  const soz = $("kanal-qidir").value.trim().toLowerCase();
  const mos = kanallar.filter(k => k.nom.toLowerCase().includes(soz));
  const yopiq = mos.filter(k => !k.ochiq), ochiq = $("ochiqlari").checked || soz ? mos.filter(k => k.ochiq) : [];
  const bola = [];
  if (!soz) bola.push(el("button", { type: "button", "aria-current": String(kanal === null), onclick: () => kanalniOch(null) },
    el("span", { className: "ichki-nom", textContent: "Barcha kanallar" }),
    el("span", { className: "miqdor", textContent: son(kanallar.reduce((s, k) => s + k.soni, 0)) })));
  if (yopiq.length) bola.push(el("h2", { textContent: "Yopiq kanallar" }), ...yopiq.map(kanalTugmasi));
  if (ochiq.length) bola.push(el("h2", { textContent: "Ochiq kanallar" }), ...ochiq.map(kanalTugmasi));
  if (soz && !mos.length) bola.push(el("h2", { textContent: "Bunday kanal topilmadi" }));
  joy.replaceChildren(...bola);
  joy.scrollTop = tepa;
  sarlavhaniChiz();
}

const oxirgiOqish = new Map();
let oqishBekor = null;

function kanalniOch(id) {
  kanal = id;
  $("qidir").value = "";
  tanlovniTozala();
  kanallarniChiz();
  royxatniBoshla();
  if (id !== null && Date.now() - (oxirgiOqish.get(id) ?? 0) > 60_000) kanalniOqi();
}

async function kanalniOqi(toliq = false) {
  const id = kanal;
  oqishBekor?.abort();                  // javobni kutmaymiz; o'qish dasturda baribir davom etadi
  oqishBekor = new AbortController();
  try {
    await amal("oqi", { kanal: id, toliq }, oqishBekor.signal);
    oxirgiOqish.set(id, Date.now());
  } catch (e) { xatoBer(e); }
}

$("kanal-qidir").addEventListener("input", kanallarniChiz);
$("ochiqlari").addEventListener("change", kanallarniChiz);
$("kanal-yangila").addEventListener("click", e => tugmaBilan(e.currentTarget, () => amal("kanallarni_yangila")));

/* --- sarlavha --- */
const qidiruvi = () => ({ kanal, sorov: $("qidir").value.trim(), holat: $("holat-tanla").value || null });

function sarlavhaniChiz() {
  if (!h) return;
  const k = kanallar.find(k => k.id === kanal);
  $("kanal-nomi").textContent = k ? k.nom : "Barcha kanallar";
  const qism = [`${son(royxat.jami)} ta video`];
  if (royxat.hajm) qism.push(hajm(royxat.hajm));
  if (royxat.tuzatildi) qism.push("aynan shunday so'z yo'q, o'xshashi topildi");
  if (k?.himoya) qism.push("egasi saqlashni taqiqlagan, videolar Telegram'da ochiladi");
  $("kanal-izoh").textContent = qism.join(" · ");
  const oqilmoqda = k ? h.oqish[k.id] !== undefined : !!h.umumiy;
  $("oqish").disabled = oqilmoqda || h.bosqich !== "tayyor";
  $("oqish").textContent = oqilmoqda ? "O'qilmoqda…" : k ? "Yangi videolarni tekshirish" : "Hamma kanallarni o'qish";
  $("hammasini").hidden = !royxat.jami || !!k?.himoya || $("holat-tanla").value === "yuklangan";
  $("hammasini").textContent = $("qidir").value.trim() ? "Topilganlarni yuklash" : "Hammasini yuklash";
}

$("oqish").addEventListener("click", () => kanal === null ? amal("hammasini_oqi").catch(xatoBer) : kanalniOqi());

$("hammasini").addEventListener("click", async () => {
  const q = { kanal, sorov: royxat.tuzatildi ?? $("qidir").value.trim() };
  try {
    const r = await amal("yuklash_hisobi", q);
    if (!r.soni) return xabarBer("Bu yerda yuklanadigan yangi video qolmagan.");
    if (r.kompyuter) {                  // Claude'ga sig'maydiganlari haqida alohida so'raladi
      r.soni -= r.kompyuter.soni;
      r.hajm -= r.kompyuter.hajm;
      if (!r.soni) return navbatgaQosh("hammasini_yukla", q);
    }
    const ha = await savol({
      nom: `${son(r.soni)} ta video yuklansinmi?`, ha: "Yuklash",
      matn: `${MUHIT ? "Claude xotirangizda" : "Diskda"} ${hajm(r.hajm)} joy kerak bo'ladi. Juda ko'p video birdaniga yuklansa, Telegram vaqtincha kutishni so'rashi mumkin; dastur o'zi kutib, davom ettiradi.` });
    if (ha) await navbatgaQosh("hammasini_yukla", q);
  } catch (e) { xatoBer(e); }
});

/* --- videolar ro'yxati --- */
let talab = 0, olinmoqda = false;

async function sahifaOl(dan, soni) {
  return amal("videolar", { ...qidiruvi(), tartib: $("tartib").value, dan, soni });
}

async function royxatniBoshla() {
  const t = ++talab;
  olinmoqda = true;
  try {
    const r = await sahifaOl(0, 60);
    if (t !== talab) return;
    videolar = r.videolar;
    $("royxat").scrollTop = 0;
    royxatniChiz(r);
  } catch (e) { xatoBer(e); } finally { if (t === talab) olinmoqda = false; }
  if (t === talab) davomiKerakmi();
}

async function davominiOl() {
  if (olinmoqda || videolar.length >= royxat.jami) return;
  const t = talab;
  olinmoqda = true;
  try {
    const r = await sahifaOl(videolar.length, 60);
    if (t !== talab) return;
    const bor = new Set(videolar.map(kalit));
    videolar.push(...r.videolar.filter(v => !bor.has(kalit(v))));
    royxatniChiz(r);
    if (!r.videolar.length) return;
  } catch (e) { return xatoBer(e); } finally { if (t === talab) olinmoqda = false; }
  davomiKerakmi();
}

/** Katalog yoki yuklash holati o'zgarganda ekrandagi ro'yxatni joyida yangilaydi. */
async function royxatniYangila() {
  if (olinmoqda) return keyinroqYangila();
  const t = talab, soni = Math.max(60, videolar.length);
  try {
    const yangi = [];
    let r;
    do {
      r = await sahifaOl(yangi.length, Math.min(600, soni - yangi.length));
      if (t !== talab || olinmoqda) return keyinroqYangila();
      yangi.push(...r.videolar);
    } while (r.videolar.length && yangi.length < Math.min(soni, r.jami));
    videolar = yangi;
    royxatniChiz(r);
  } catch (e) { xatoBer(e); }
  davomiKerakmi();
}

let yangilashVaqti = 0;
function keyinroqYangila() {
  yangilashVaqti ||= setTimeout(() => { yangilashVaqti = 0; royxatniYangila(); }, 500);
}

function davomiKerakmi() {
  const r = $("royxat");
  if (r.scrollTop + r.clientHeight * 2 > $("oxiri").offsetTop) davominiOl();
}
$("royxat").addEventListener("scroll", davomiKerakmi, { passive: true });
addEventListener("resize", davomiKerakmi);

function royxatniChiz(r) {
  royxat = { jami: r.jami, hajm: r.hajm, tuzatildi: r.tuzatildi };
  const kerak = new Set(videolar.map(kalit));
  for (const [k, c] of kartalar) if (!kerak.has(k)) { kuzatuvchi.unobserve(c.e); c.e.remove(); kartalar.delete(k); }
  let oldingi = null;
  for (const v of videolar) {
    let c = kartalar.get(kalit(v));
    if (!c) kartalar.set(kalit(v), c = kartaYasa(v));
    kartaniYangila(c, v);
    const joy = oldingi ? oldingi.nextSibling : $("kartalar").firstChild;
    if (joy !== c.e) $("kartalar").insertBefore(c.e, joy);
    oldingi = c.e;
  }
  sarlavhaniChiz();
  boshniChiz();
  if (korilayotgan) pleyerTugmalari();
}

function boshniChiz() {
  const b = $("bosh"), k = kanallar.find(k => k.id === kanal);
  b.hidden = royxat.jami > 0;
  if (!b.hidden) {
    const suzgich = $("qidir").value.trim() || $("holat-tanla").value;
    const oqilmoqda = k ? h.oqish[k.id] !== undefined : !!h.umumiy;
    const [nom, matn] =
      suzgich ? ["Hech narsa topilmadi", "Boshqacha yozib ko'ring yoki filtrni «Hammasi» ga qaytaring."]
      : oqilmoqda ? ["Videolar qidirilmoqda", "Topilganlari shu yerda paydo bo'ladi."]
      : k?.oqilgan ? ["Bu kanalda video yo'q", "Yangi video chiqsa, tekshirish tugmasini bosing."]
      : k ? ["Bu kanal hali o'qilmagan", "Videolarni ko'rish uchun yuqoridagi tekshirish tugmasini bosing."]
      : !kanallar.length ? ["Kanallar topilmadi", "Bu hisob hech qaysi kanalga a'zo emas yoki ro'yxat hali kelmadi."]
      : ["Kanalni tanlang", "Chapdagi ro'yxatdan kanalni bosing yoki yuqoridagi tugma bilan yopiq kanallarning hammasini o'qing."];
    b.replaceChildren(el("h2", { textContent: nom }), el("p", { textContent: matn }));
  }
}

let qidiruvVaqti;
$("qidir").addEventListener("input", () => { clearTimeout(qidiruvVaqti); qidiruvVaqti = setTimeout(royxatniBoshla, 220); });
$("holat-tanla").addEventListener("change", royxatniBoshla);
$("tartib").addEventListener("change", royxatniBoshla);

/* --- karta --- */
function kartaYasa(v) {
  const c = {};
  c.chiqar = el("span", { className: "chiqar" });
  c.och = el("button", { type: "button", onclick: () => kartaBosildi(c) }, c.chiqar);
  c.tanla = el("input", { type: "checkbox", onclick: e => tanla(c, e.target.checked, e.shiftKey) });
  c.tanlaJoyi = el("label", { className: "tanla" }, c.tanla);
  c.davomi = el("span", { className: "davomi" });
  c.chizgi = el("div");
  c.chizgich = el("div", { className: "chizgich", hidden: true }, c.chizgi);
  c.rasm = el("div", { className: "rasm" }, c.och, c.davomi, c.chizgich, c.tanlaJoyi);
  c.nom = el("h3");
  c.malumot = el("span", { className: "mayda" });
  c.tugma = el("span");
  c.e = el("article", { className: "karta" }, c.rasm, c.nom, el("div", { className: "pasti" }, c.malumot, c.tugma));
  c.e.dataset.kalit = kalit(v);
  kuzatuvchi.observe(c.e);
  return c;
}

function rasmniQoy(c, v) {
  const manba = v.rasm ? "/rasm/" + v.doc : v.xira;
  if (!manba || c.manba === manba) return;
  c.manba = manba;
  if (!v.rasm || !MUHIT) return rasmniAlmashtir(c, manba, !v.rasm);
  MUHIT.rasm(v.doc).then(m => { if (m && c.manba === manba) rasmniAlmashtir(c, m, false); }).catch(() => { });
}

function rasmniAlmashtir(c, manba, xira) {
  const eski = c.och.querySelector("img");
  const img = el("img", { alt: "", src: manba, className: xira ? "xira" : "" });
  img.addEventListener("load", () => eski?.remove());
  c.och.prepend(img);
  if (eski) c.och.prepend(eski);
}

function kartaniYangila(c, v) {
  c.v = v;
  c.nom.textContent = c.nom.title = v.nom;
  c.och.setAttribute("aria-label", v.himoya ? `Telegram'da ochish: ${v.nom}` : `Ko'rish: ${v.nom}`);
  c.och.title = v.himoya ? "Egasi saqlashni taqiqlagan. Telegram'da ochiladi" : "";
  c.tanla.setAttribute("aria-label", `Tanlash: ${v.nom}`);
  c.rasm.classList.toggle("himoyali", v.himoya);
  if (c.himoya !== v.himoya) c.chiqar.replaceChildren(belgi(v.himoya ? "qulf" : "davom"));
  c.himoya = v.himoya;
  c.davomi.textContent = davomi(v.davomi);
  c.davomi.hidden = !v.davomi;
  c.malumot.textContent = [hajm(v.hajm), sana(v.sana), kanal === null ? v.kanal_nomi : null].filter(Boolean).join(" · ");
  c.malumot.title = c.malumot.textContent;
  c.tanlaJoyi.hidden = v.himoya || v.holat === "tayyor";
  if (c.tanlaJoyi.hidden && tanlangan.delete(kalit(v))) tanlovniChiz();
  c.tanla.checked = tanlangan.has(kalit(v));
  c.e.classList.toggle("tanlangan", c.tanla.checked);
  rasmniQoy(c, v);
  const holat = v.himoya ? "himoya" : v.claude ? "claude" : v.holat ?? "yoq";
  if (c.holat !== holat) {
    c.holat = holat;
    c.tugma.replaceChildren(...{
      himoya: () => [belgiTugma("telegram", "Telegram'da ochish", () => amal("telegramda", { kanal: c.v.kanal, post: c.v.post }).catch(xatoBer))],
      claude: () => [el("span", { className: "mayda tayyor", textContent: "Claude'da" })],
      yoq: () => [belgiTugma("yukla", MUHIT ? "Claude'ga saqlash" : "Yuklab olish", () => yukla([c.v]))],
      navbat: () => [el("span", { className: "mayda", textContent: "Navbatda" })],
      yuklanmoqda: () => [el("span", { className: "mayda foiz", textContent: "0%" })],
      toxtatildi: () => [belgiTugma("davom", "Yuklashni davom ettirish", () => amal("davom", { idlar: [c.v.yuklash] }).catch(xatoBer))],
      xato: () => [belgiTugma("yangila", "Yuklanmadi. Qayta urinish", () => amal("davom", { idlar: [c.v.yuklash] }).catch(xatoBer))],
      tayyor: () => [belgiTugma("papka", "Yuklangan. Papkada ko'rsatish", () => amal("papkada", { kanal: c.v.kanal, post: c.v.post }).catch(xatoBer))],
    }[holat]());
  }
  jarayonniChiz(c);
}

function jarayonniChiz(c) {
  const f = c.v.holat === "yuklanmoqda" && h.faol[c.v.yuklash];
  c.chizgich.hidden = !f;
  if (!f) return;
  const foiz = Math.floor(f.done * 100 / Math.max(1, f.size));
  c.chizgi.style.width = foiz + "%";
  const joy = c.tugma.querySelector(".foiz");
  if (joy) joy.textContent = foiz + "%";
}

function kartaBosildi(c) {
  if (tanlangan.size && !c.tanlaJoyi.hidden) return tanla(c, !c.tanla.checked);
  if (c.v.himoya) return amal("telegramda", { kanal: c.v.kanal, post: c.v.post }).catch(xatoBer);
  pleyerniOch(c.v);
}

/* Faqat ko'rinib turgan kartalarning rasmlari so'raladi */
const rasmNavbati = new Map(), rasmSoralgan = new Set();
let rasmVaqti = 0;
const kuzatuvchi = new IntersectionObserver(yozuvlar => {
  for (const y of yozuvlar) {
    const v = kartalar.get(y.target.dataset.kalit)?.v;
    if (!v) continue;
    if (y.isIntersecting && !v.rasm && !v.himoya && !rasmSoralgan.has(v.doc)) rasmNavbati.set(kalit(v), v);
    else rasmNavbati.delete(kalit(v));
  }
  if (rasmNavbati.size) rasmVaqti ||= setTimeout(rasmlarniSora, 150);
}, { root: $("royxat"), rootMargin: "300px" });

function rasmlarniSora() {
  rasmVaqti = 0;
  if (h.bosqich !== "tayyor" || !rasmNavbati.size) return;
  const navbat = [...rasmNavbati.values()];
  rasmNavbati.clear();
  navbat.forEach(v => rasmSoralgan.add(v.doc));
  amal("rasmlar", { juftlar: navbat.map(v => [v.kanal, v.post]) }).catch(() => navbat.forEach(v => rasmSoralgan.delete(v.doc)));
}

/* --- tanlash --- */
function tanla(c, ha, oraliq = false) {
  let nishon = [c];
  if (oraliq && oxirgiTanlov) {
    const bir = videolar.findIndex(v => kalit(v) === oxirgiTanlov), ikki = videolar.indexOf(c.v);
    if (bir >= 0) nishon = videolar.slice(Math.min(bir, ikki), Math.max(bir, ikki) + 1).map(v => kartalar.get(kalit(v)));
  }
  for (const x of nishon) {
    if (x.tanlaJoyi.hidden) continue;
    ha ? tanlangan.set(kalit(x.v), x.v) : tanlangan.delete(kalit(x.v));
    x.tanla.checked = ha;
    x.e.classList.toggle("tanlangan", ha);
  }
  oxirgiTanlov = kalit(c.v);
  tanlovniChiz();
}

function tanlovniChiz() {
  $("tanlov").hidden = !tanlangan.size;
  $("kartalar").classList.toggle("tanlash", tanlangan.size > 0);
  $("tanlov-soni").textContent = `${tanlangan.size} ta tanlandi · ${hajm([...tanlangan.values()].reduce((s, v) => s + v.hajm, 0))}`;
}

function tanlovniTozala() {
  tanlangan.clear();
  oxirgiTanlov = null;
  for (const c of kartalar.values()) { c.tanla.checked = false; c.e.classList.remove("tanlangan"); }
  tanlovniChiz();
}

$("tanlov-bekor").addEventListener("click", tanlovniTozala);
$("tanlov-yukla").addEventListener("click", () => { yukla([...tanlangan.values()]); tanlovniTozala(); });

/* --- yuklash --- */
function yuklashNatijasi({ qoshildi, himoyalangan, kompyuter }) {
  const qism = [];
  if (qoshildi) qism.push(`${son(qoshildi)} ta video navbatga qo'shildi.`);
  if (himoyalangan) qism.push(`${son(himoyalangan)} tasini egasi saqlashni taqiqlagan, ular yuklanmaydi.`);
  if (!qism.length && kompyuter?.soni) return;
  if (qoshildi !== 1 || himoyalangan) xabarBer(qism.join(" ") || "Bular allaqachon navbatda yoki yuklangan.");
}

async function navbatgaQosh(nom, q) {
  const r = await amal(nom, q), k = r.kompyuter;
  yuklashNatijasi(r);
  if (k?.soni && await savol({
    nom: k.soni === 1 ? "Kompyuterga yuklansinmi?" : `${son(k.soni)} ta video kompyuterga yuklansinmi?`, ha: "Kompyuterga yuklash",
    matn: `${k.soni === 1 ? "Bu video" : "Bu videolar"} Claude xotirasiga sig'maydi: Claude bitta fayl uchun ko'pi bilan 32 MB joy beradi va faqat MP4 yoki WebM videoni oladi. Kompyuterda ${hajm(k.hajm)} joy kerak bo'ladi. Yuklamasdan, shunchaki ko'rish ham mumkin.` }))
    yuklashNatijasi(await amal(nom, { ...q, kompyuterga: true }));
}

const yukla = vs => navbatgaQosh("yukla", { juftlar: vs.map(v => [v.kanal, v.post]) }).catch(xatoBer);

const YUK = new Map();
let yuklarOlinmoqda = false, yuklarEski = false, yukSoni = 100;

async function yuklarniOl() {
  if ($("yuklashlar").hidden) return;
  if (yuklarOlinmoqda) { yuklarEski = true; return; }
  yuklarOlinmoqda = true;
  try {
    const hammasi = [];
    let r;
    do {
      r = (await amal("yuklashlar", { dan: hammasi.length })).yuklashlar;
      hammasi.push(...r);
    } while (r.length === 100 && hammasi.length < yukSoni);
    yuklarniChiz(hammasi, r.length === 100);
  } catch (e) { xatoBer(e); }
  yuklarOlinmoqda = false;
  if (yuklarEski) { yuklarEski = false; setTimeout(yuklarniOl, 300); }
}

function yuklarniChiz(yuklar, yanaBor) {
  YUK.clear();
  const bola = yuklar.map(y => {
    const c = { y, malumot: el("p", { className: "mayda" }), chizgi: el("div") };
    const id = { idlar: [y.id] }, joy = { kanal: y.kanal, post: y.post };
    const t = (nom, izoh, a, q) => belgiTugma(nom, izoh, () => amal(a, q).catch(xatoBer));
    const tugmalar = {
      yuklanmoqda: [["pauza", "To'xtatib turish", "toxtat", id], ["yop", "Bekor qilish", "bekor", id]],
      navbat: [["pauza", "To'xtatib turish", "toxtat", id], ["yop", "Bekor qilish", "bekor", id]],
      toxtatildi: [["davom", "Davom ettirish", "davom", id], ["yop", "Bekor qilish", "bekor", id]],
      xato: [["yangila", "Qayta urinish", "davom", id], ["yop", "Ro'yxatdan olish", "bekor", id]],
      tayyor: [["davom", "Videoni ochish", "och", joy], ["papka", "Papkada ko'rsatish", "papkada", joy]],
    }[y.holat].map(q => t(...q));
    if (y.claude) tugmalar.splice(0, 2,
      belgiTugma("davom", "Videoni ko'rish", () => amal("video", joy).then(r => pleyerniOch(r.video)).catch(xatoBer)),
      belgiTugma("yop", "Claude'dan o'chirish", () => claudedanOchir({ ...y, yuklash: y.id })));
    c.e = el("div", { className: "yuk" },
      el("div", { className: "tepa" }, el("b", { textContent: y.nom, title: y.nom }), ...tugmalar),
      y.holat === "tayyor" ? null : el("div", { className: "chizgich" }, c.chizgi), c.malumot,
      y.xato ? el("p", { className: "xato", textContent: y.xato }) : null);
    YUK.set(y.id, c);
    yukniChiz(c);
    return c.e;
  });
  if (!yuklar.length) bola.push(el("p", { className: "mayda", textContent: "Hozircha hech narsa yo'q. Video ostidagi yuklash belgisini bosing." }));
  if (yanaBor) bola.push(el("button", { type: "button", className: "matnli", textContent: "Yana ko'rsatish", onclick: () => { yukSoni += 100; yuklarniOl(); } }));
  $("yuklash-royxat").replaceChildren(...bola);
}

function yukniChiz({ y, malumot, chizgi }) {
  const f = h.faol[y.id];
  const foiz = f ? Math.floor(f.done * 100 / Math.max(1, f.size)) : y.foiz;
  chizgi.style.width = foiz + "%";
  malumot.textContent = {
    yuklanmoqda: f ? [`${foiz}%`, f.tezlik ? `${hajm(f.tezlik)}/s` : "Boshlanmoqda", qolgan((f.size - f.done) / f.tezlik)].filter(Boolean).join(" · ") : `${foiz}%`,
    navbat: `Navbatda · ${hajm(y.hajm)}`, toxtatildi: `To'xtatilgan · ${foiz}%`, xato: "Yuklanmadi",
    tayyor: `${y.claude ? "Claude'da" : "Tayyor"} · ${hajm(y.hajm)} · ${y.kanal_nomi}`,
  }[y.holat];
}

function yuklashPaneli(ochiq) {
  $("yuklashlar").hidden = !ochiq;
  $("yuklash-och").setAttribute("aria-expanded", String(ochiq));
  yuklarniOl();
}
$("yuklash-och").addEventListener("click", () => yuklashPaneli($("yuklashlar").hidden));
$("yuklash-yop").addEventListener("click", () => yuklashPaneli(false));
$("hamma-toxtat").addEventListener("click", e => tugmaBilan(e.currentTarget, () => amal("toxtat")));
$("hamma-davom").addEventListener("click", e => tugmaBilan(e.currentTarget, () => amal("davom")));

/* --- pleyer --- */
let korilayotgan = null;

function pleyerniOch(v) {
  if (MUHIT && !v.claude) {
    xabarBer("Video alohida oynada ochilmoqda. U ko'rilgani bilan hech qayerga saqlanmaydi.");
    return amal("pleyer", { kanal: v.kanal, post: v.post }).catch(xatoBer);
  }
  korilayotgan = v;
  const video = $("video");
  $("video-xato").hidden = true;
  $("pleyer-nom").textContent = v.nom;
  $("pleyer-izoh").textContent = (v.izoh.startsWith(v.nom) ? v.izoh.slice(v.nom.length) : v.izoh).trim();
  $("pleyer-malumot").textContent = [v.kanal_nomi, sana(v.sana), hajm(v.hajm)].join(" · ");
  if (!$("pleyer").open) $("pleyer").showModal();
  $("pleyer").scrollTop = 0;
  video.src = v.claude ? MUHIT.video(v.claude) : `/video/${v.kanal}/${v.post}`;
  video.play().catch(() => { });
  pleyerTugmalari();
}

function pleyerTugmalari() {
  const v = korilayotgan, joy = { kanal: v.kanal, post: v.post };
  const holat = kartalar.get(kalit(v))?.v.holat ?? v.holat;
  const [matn, ish] = v.claude ? ["Claude'dan o'chirish", () => claudedanOchir(v)] : holat === "tayyor" ? ["Papkada ko'rsatish", () => amal("papkada", joy).catch(xatoBer)]
    : holat === "navbat" || holat === "yuklanmoqda" ? ["Yuklanmoqda", null] : ["Yuklab olish", () => yukla([v])];
  if ($("pleyer-tugmalar").dataset.holat === kalit(v) + matn) return;
  $("pleyer-tugmalar").dataset.holat = kalit(v) + matn;
  $("pleyer-tugmalar").replaceChildren(
    el("button", { type: "button", className: "asosiy", textContent: matn, disabled: !ish, onclick: ish ?? (() => { }) }),
    el("button", { type: "button", textContent: "Telegram'da ochish", onclick: () => amal("telegramda", joy).catch(xatoBer) }));
}

function qoshni(yon) {
  const i = videolar.findIndex(v => kalit(v) === kalit(korilayotgan));
  for (let n = i + yon; i >= 0 && n >= 0 && n < videolar.length; n += yon) if (MUHIT ? videolar[n].claude : !videolar[n].himoya) return videolar[n];
}

async function claudedanOchir(v) {
  if (!await savol({ nom: "Claude'dan o'chirilsinmi?", ha: "O'chirish", matn: `«${v.nom}» Claude xotirangizdan o'chadi. Kanalda tursa, uni keyin yana saqlash mumkin.` })) return;
  try {
    await MUHIT.ochir([v.claude]);
    await amal("bekor", { idlar: [v.yuklash] });
    $("pleyer").close();
  } catch (e) { xatoBer(e); }
}

for (const [id, yon] of [["oldingi", -1], ["keyingi", 1]]) {
  $(id).addEventListener("click", () => { const v = qoshni(yon); v ? pleyerniOch(v) : xabarBer("Ro'yxatda boshqa video yo'q."); });
}

$("video").addEventListener("error", async () => {
  const v = korilayotgan;
  if (!v || !$("pleyer").open) return;
  let matn = "Bu video turini oyna ko'rsata olmaydi. Uni yuklab oling, keyin VLC kabi pleyerda oching.";
  if (v.claude) matn = "Video ochilmadi: u Claude xotirasidan o'chirilgan yoki oyna bu turdagi videoni ko'rsata olmaydi.";
  else try {
    const j = await fetch(`/video/${v.kanal}/${v.post}`, { headers: { Range: "bytes=0-0" } });
    if (!j.ok) matn = await j.text() || matn;
  } catch { matn = "Dastur javob bermadi."; }
  if (v !== korilayotgan) return;
  $("video-xato").textContent = matn;
  $("video-xato").hidden = false;
});

$("pleyer").addEventListener("close", () => {
  korilayotgan = null;
  $("video").removeAttribute("src");
  $("video").load();
});

/* --- havola --- */
$("havola-och").addEventListener("click", () => {
  $("havola").querySelector("form").reset();
  $("havola-xato").hidden = true;
  $("havola").showModal();
});
$("havola").querySelector("form").addEventListener("submit", async e => {
  e.preventDefault();
  const f = e.target, t = f.querySelector(".asosiy");
  t.disabled = true;
  $("havola-xato").hidden = true;
  try {
    const r = await amal("havola", { matn: f.matn.value });
    $("havola").close();
    if (kanallar.find(k => k.id === r.kanal)?.ochiq) $("ochiqlari").checked = true;
    await kanallarniOl();
    kanalniOch(r.kanal);
    if (r.post) {
      const v = (await amal("video", { kanal: r.kanal, post: r.post })).video;
      if (v.himoya) xabarBer("Bu videoni egasi saqlashni taqiqlagan. Uni Telegram'da oching.");
      else pleyerniOch(v);
    }
  } catch (x) {
    $("havola-xato").textContent = x.message;
    $("havola-xato").hidden = false;
    if (!$("havola").open) xatoBer(x);
  } finally { t.disabled = false; }
});

/* --- sozlamalar --- */
const sozlamaniChiz = s => { $("papka").textContent = s.papka; $("versiya").textContent = `Video yuklagich ${s.versiya}`; };
$("sozlama-och").addEventListener("click", async () => {
  try { sozlamaniChiz(await amal("sozlamalar")); $("sozlamalar").showModal(); MUHIT && claudeniChiz(); } catch (e) { xatoBer(e); }
});

/** Claude xotirasida qancha joy band; ro'yxatda yo'q fayllar qolgan bo'lsa, ularni o'chirishni taklif qiladi. */
async function claudeniChiz() {
  $("claude-joy").textContent = "Hisoblanmoqda…";
  $("claude-ortiqcha").hidden = true;
  try {
    const x = await MUHIT.xotira(), kerak = new Set((await amal("claudedagilar")).raqamlar);
    $("claude-joy").textContent = `${son(kerak.size)} ta video saqlangan. ${hajm(x.band)} band, jami joy ${hajm(x.jami)}.`;
    const ortiqcha = x.fayllar.filter(id => !kerak.has(id));
    if (!ortiqcha.length || h.sanoq.yuklanmoqda) return;
    $("claude-ortiqcha").hidden = false;
    $("claude-ortiqcha").textContent = `Ro'yxatda yo'q ${son(ortiqcha.length)} ta videoni o'chirish`;
    $("claude-ortiqcha").onclick = e => tugmaBilan(e.currentTarget, async () => {
      if (!await savol({ nom: `${son(ortiqcha.length)} ta video o'chirilsinmi?`, ha: "O'chirish", matn: "Ular Claude xotirangizda turibdi, lekin dastur ro'yxatida yo'q. O'chirilganini qaytarib bo'lmaydi." })) return;
      await MUHIT.ochir(ortiqcha);
      await claudeniChiz();
    });
  } catch (e) { $("claude-joy").textContent = `Claude xotirasi javob bermadi. ${e.message}`; }
}

$("papka-tanla").addEventListener("click", e => tugmaBilan(e.currentTarget, async () => sozlamaniChiz(await amal("papka_tanla"))));
$("yorliq").addEventListener("click", e => tugmaBilan(e.currentTarget, async () => { await amal("yorliq"); xabarBer("Yorliq ish stoliga qo'yildi."); }));
$("chiqish").addEventListener("click", async e => {
  const t = e.currentTarget;
  if (!await savol({ nom: "Hisobdan chiqasizmi?", ha: "Chiqish", matn: MUHIT
    ? "Kanallar ro'yxati va Claude'ga saqlangan videolar o'chadi. Kompyuterga yuklanganlari papkada qoladi."
    : "Kanallar ro'yxati va tugamagan yuklashlar o'chadi. Yuklab bo'lingan videolar papkada qoladi." })) return;
  await tugmaBilan(t, async () => {
    const saqlangan = MUHIT ? (await amal("claudedagilar")).raqamlar : [];
    await amal("chiqish");
    if (saqlangan.length) await MUHIT.ochir(saqlangan);
  });
  $("sozlamalar").close();
});
$("dastur-yop").addEventListener("click", async () => {
  const band = (h.sanoq.yuklanmoqda ?? 0) + (h.sanoq.navbat ?? 0);
  if (band && !await savol({ nom: "Dastur yopilsinmi?", ha: "Yopish", matn: `${band} ta video hali yuklanmagan. Dasturni keyin ochsangiz, qolgan joyidan davom etadi.` })) return;
  amal("dasturni_yop").then(() => { $("uzildi").hidden = false; window.close(); }, xatoBer);
});

/* --- ogohlantirishlar --- */
function ogohlarniChiz() {
  const qator = [];
  const kutish = Math.ceil(h.kutish - Date.now() / 1000);
  if (h.bosqich !== "tayyor" || !h.ulangan) qator.push(["Telegram bilan aloqa yo'q. Ulanish bo'lishi bilan o'zi davom etadi."]);
  else if (kutish > 0) qator.push([`Telegram biroz kutishni so'radi: ${kutish < 90 ? kutish + " soniya" : Math.round(kutish / 60) + " daqiqa"} qoldi. Dastur o'zi davom ettiradi.`]);
  if (h.umumiy) qator.push([`Kanallar o'qilmoqda: ${h.umumiy[0] + 1} / ${h.umumiy[1]}`, "To'xtatish", "oqishni_toxtat"]);
  const kalit = JSON.stringify(qator);
  if ($("ogohlar").dataset.kalit === kalit) return;
  $("ogohlar").dataset.kalit = kalit;
  $("ogohlar").replaceChildren(...qator.map(([matn, tugma, nom]) => el("div", { className: "ogoh" },
    el("span", { textContent: matn }),
    tugma ? el("button", { type: "button", textContent: tugma, onclick: () => amal(nom).catch(xatoBer) }) : null)));
}
setInterval(() => { if (h && !$("asosiy").hidden) ogohlarniChiz(); }, 1000);

/* --- jonli holat --- */
let kanalVaqti = 0;
function holatKeldi(yangi) {
  const eski = h;
  h = yangi;
  const ichkarida = h.bosqich === "tayyor" || (h.bosqich === "ulanish" && h.hisob);
  const oldin = !$("asosiy").hidden;
  $("kirish").hidden = ichkarida;
  $("asosiy").hidden = !ichkarida;
  if (!ichkarida) {
    if (oldin) for (const d of document.querySelectorAll("dialog[open]")) d.close();
    return kirishniKorsat(eski);
  }
  $("ism").textContent = h.ism || "Video yuklagich";
  const band = (h.sanoq.yuklanmoqda ?? 0) + (h.sanoq.navbat ?? 0);
  $("yuklash-soni").textContent = son(band);
  $("yuklash-soni").hidden = !band;
  ogohlarniChiz();
  if (!oldin) {
    for (const f of document.querySelectorAll("#kirish form")) f.reset();       // parol va kod sahifada qolmasin
    kanal = null;
    kanallarniOl().then(royxatniBoshla).catch(xatoBer);
    yuklarniOl();
  } else {
    const oqishOzgardi = JSON.stringify(eski.oqish) !== JSON.stringify(h.oqish) || !eski.umumiy !== !h.umumiy;
    if (eski.katalog !== h.katalog) kanalVaqti ||= setTimeout(() => { kanalVaqti = 0; kanallarniOl().then(boshniChiz).catch(xatoBer); }, 400);
    if (oqishOzgardi) { kanallarniChiz(); boshniChiz(); } else if (eski.bosqich !== h.bosqich) sarlavhaniChiz();
    if (eski.katalog !== h.katalog || eski.yuklash !== h.yuklash) keyinroqYangila();
    if (eski.yuklash !== h.yuklash) yuklarniOl();
  }
  for (const [k, p] of h.rasmlar) {
    const c = kartalar.get(`${k}/${p}`);
    if (c) { c.v.rasm = true; rasmniQoy(c, c.v); }
  }
  for (const c of kartalar.values()) if (c.v.holat === "yuklanmoqda") jarayonniChiz(c);
  for (const id in h.faol) if (YUK.has(+id)) yukniChiz(YUK.get(+id));
  if (korilayotgan) pleyerTugmalari();
}

if (MUHIT) MUHIT.boshla(holatKeldi);
else {
  let uzilishVaqti = 0;
  const oqim = new EventSource("/holat");
  oqim.onmessage = e => holatKeldi(JSON.parse(e.data));
  oqim.onopen = () => { clearTimeout(uzilishVaqti); uzilishVaqti = 0; $("uzildi").hidden = true; };
  oqim.onerror = () => { uzilishVaqti ||= setTimeout(() => { $("uzildi").hidden = false; }, 5000); };
}
