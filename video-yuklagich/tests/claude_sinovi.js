// Claude ilovasidagi oynaning o'rnini bosadi: sahifa haqiqiy brauzerda, claude.use(...) esa shu faylda.
// Buyruqlar chindan bajariladi (Windows buyruqlari shu yerdagi teng kuchlisiga o'giriladi). test_claude.py ishga tushiradi.
const { chromium } = require("playwright");
const assert = require("assert/strict");
const { spawn, spawnSync } = require("child_process");
const { createHash, randomBytes } = require("crypto");
const fs = require("fs");
const path = require("path");
const javoblar = require("readline").createInterface({ input: process.stdin })[Symbol.asyncIterator]();
const py = async buyruq => { console.log("> " + buyruq); return JSON.parse((await javoblar.next()).value); };
const [, , nom, sozlama] = process.argv;
const { sahifa, uy, python, kopruk, rasmlar } = JSON.parse(sozlama);
const UY = "C:\\Users\\Умид";

async function kut(shart, nima, marta = 200) {
  for (let i = 0; i < marta; i++) { if (await shart()) return; await new Promise(r => setTimeout(r, 80)); }
  throw new Error("kutilgan holat bo'lmadi: " + nima);
}

/* --- Claude platformasi --- */
const P = { ruxsat: "prompt", javob: "granted", oyna: true, ornatilgan: "available", db: new Map(), fayllar: new Map(), jarayonlar: new Map(), dbXato: null, yozildi: 0, buyruqlar: [] };
const xato = (code, message) => { throw new Error(JSON.stringify({ code, message })); };
const yol = p => path.join(uy, p.replace(UY, "~").replace(/^~[\\/]?/, "").replaceAll("\\", "/"));
const ruxsatKerak = () => { if (P.ruxsat !== "granted") xato(undefined, "EPERM: ruxsat yo'q"); };
const hujjatYoli = p => { if (p.split("/").length % 2 || !p.split("/").every(b => /^[\w\-.~:@+]{1,200}$/.test(b))) xato("invalid_argument", "yo'l: " + p); return p; };

const amallar = {
  "ruxsat.holat": () => ({ "full-access": P.ruxsat }),
  "ruxsat.sora": () => { if (P.ruxsat === "prompt") P.ruxsat = P.javob; return { "full-access": P.ruxsat }; },
  "ruxsat.boshqar": () => { P.ruxsat = "granted"; },
  "joylash.holat": () => P.ornatilgan,
  "joylash.sora": () => (P.ornatilgan = "installed"),
  "fs.readFile": async p => { ruxsatKerak(); try { return fs.readFileSync(yol(p), "utf8"); } catch (e) { xato(undefined, `${e.code}: ${p}`); } },
  "fs.writeFile": async (p, d) => { ruxsatKerak(); fs.writeFileSync(yol(p), d); },
  "fs.exists": async p => fs.existsSync(yol(p)),
  "fs.stat": async p => { if (!fs.existsSync(yol(p))) xato(undefined, "ENOENT"); return { size: fs.statSync(yol(p)).size }; },
  "fs.mkdir": async (p, o) => { ruxsatKerak(); fs.mkdirSync(yol(p), o); },
  "fs.rm": async (p, o) => fs.rmSync(yol(p), o),
  "fs.rename": async (a, b) => fs.renameSync(yol(a), yol(b)),
  exec: async (buyruq, { cwd }) => {
    ruxsatKerak();
    P.buyruqlar.push(buyruq);
    const [b, ...a] = buyruq.replace("%SystemRoot%\\System32\\", "").replaceAll("\\", "/").split(" "), ish = { cwd: yol(cwd), encoding: "utf8" };
    if (b === "curl.exe") { const r = spawnSync("curl", a, ish); return { code: r.status, stdout: r.stdout, stderr: r.stderr }; }
    if (b === "certutil.exe") return { code: 0, stderr: "", stdout: `SHA512 hash of ${a[1]}:\r\n${createHash("sha512").update(fs.readFileSync(path.join(ish.cwd, a[1]))).digest("hex")}\r\nCertUtil: -hashfile command completed successfully.\r\n` };
    if (b === "tar.exe") { const r = kopruk.tar ? spawnSync(kopruk.tar, a, ish) : spawnSync(python, ["-m", "zipfile", "-e", a[1], a[3]], ish); return { code: r.status, stdout: r.stdout, stderr: r.stderr }; }
    if (b === "python/python.exe") { const r = spawnSync(kopruk.ornat[0], [...kopruk.ornat.slice(1), ...a], { ...ish, env: { ...process.env, ...kopruk.muhit } }); return { code: r.status, stdout: r.stdout, stderr: r.stderr }; }
    throw new Error("noma'lum buyruq " + buyruq);
  },
  spawn: async (id, buyruq, a, { cwd }) => {
    ruxsatKerak();
    assert.equal(buyruq, `${UY}\\AppData\\Local\\VideoYuklagichClaude\\python\\pythonw.exe`);
    assert.deepEqual(a, ["-m", "dastur.kopruk"]);
    const j = spawn(kopruk.ish[0], kopruk.ish.slice(1), { cwd: yol(cwd), env: { ...process.env, ...kopruk.muhit }, detached: true });
    P.jarayonlar.set(id, j);
    for (const q of ["stdout", "stderr"]) { j[q].setEncoding("utf8"); j[q].on("data", s => hodisa(id, q, s)); }
    j.on("exit", kod => { P.jarayonlar.delete(id); hodisa(id, "exit", kod); });
  },
  yoz: async (id, s) => { assert(s.length <= 65536 && /^[\x0a\x20-\x7e]*$/.test(s)); P.jarayonlar.get(id)?.stdin.write(s); },
  oldir: async id => oldir(P.jarayonlar.get(id)),
  "db.get": async p => { hujjatYoli(p); if (P.dbXato) xato("unavailable", P.dbXato); return { exists: P.db.has(p), json: P.db.get(p), metadata: { fromCache: false } }; },
  "db.set": async (p, json) => {
    hujjatYoli(p);
    if (P.dbXato) xato("unavailable", P.dbXato);
    if (Buffer.byteLength(json) > 256 * 1024) xato("invalid_argument", "hujjat katta");
    P.yozildi++;
    P.db.set(p, json);
  },
  "db.delete": async p => { P.db.delete(hujjatYoli(p)); },
  "assets.upload": async (b64, type) => {
    const b = Buffer.from(b64, "base64"), id = randomBytes(16).toString("hex");
    if (P.faylXato) xato(...P.faylXato);
    if (b.length > 32 * 2 ** 20) xato("too_large", "katta");
    if (!["video/mp4", "video/webm"].includes(type)) xato("unsupported_type", type);
    P.fayllar.set(id, { b, type });
    return { id, url: "/_blob/" + id };
  },
  "assets.list": async () => ({ assets: [...P.fayllar.keys()].map(id => ({ id })), usage: { files: P.fayllar.size, bytes: [...P.fayllar.values()].reduce((s, f) => s + f.b.length, 0), maxFiles: 1000, maxBytes: 2 ** 30 } }),
  "assets.delete": async id => ({ deleted: P.fayllar.delete(id) }),
};
const oldir = j => { if (j) try { process.kill(-j.pid, "SIGKILL"); } catch { } };
let p;
const hodisa = (id, tur, s) => p.evaluate(([id, tur, s]) => window.__hodisa(id, tur, s), [id, tur, s]).catch(() => { });

function sahifadagiClaude() {
  const a = async (nom, ...q) => { const r = JSON.parse(await window.__claude(JSON.stringify([nom, q]))); if (r.xato) { let e; try { e = JSON.parse(r.xato); } catch { e = { message: r.xato }; } throw Object.assign(new Error(e.message), { code: e.code }); } return r.ok; };
  const tinglovchi = new Map();
  window.__hodisa = (id, tur, s) => tinglovchi.get(id + tur)?.(s);
  const ol = nom => (...q) => a(nom, ...q);
  const doc = p => ({
    get: async () => { const s = await a("db.get", p); return Object.freeze({ exists: s.exists, metadata: s.metadata, data: () => s.exists ? JSON.parse(s.json) : undefined }); },
    set: d => a("db.set", p, JSON.stringify(d)), delete: () => a("db.delete", p) });
  const install = { state: ol("joylash.holat"), request: ol("joylash.sora"), open: async () => "opened" };
  const desktop = {
    install, fs: Object.fromEntries(["readFile", "writeFile", "exists", "stat", "mkdir", "rm", "rename"].map(n => [n, ol("fs." + n)])),
    permissions: { state: async n => (await a("ruxsat.holat"))[n], request: ol("ruxsat.sora"), manage: ol("ruxsat.boshqar") },
    os: { platform: async () => "win32", homedir: async () => "C:\\Users\\Умид" },
    app: { dock: { setIcon: async d => { window.__belgi = d; return { written: true }; } } },
    window: { setOptions: async o => { window.__oyna = o; return { applied: "now" }; } },
    childProcess: {
      exec: ol("exec"),
      spawn: (b, q, o) => {
        const id = Math.random().toString(36), on = (q, f) => tinglovchi.set(id + q, f);
        const boshlandi = a("spawn", id, b, q, o).catch(e => tinglovchi.get(id + "error")?.(e));
        return { stdout: { on: (_, f) => on("stdout", f) }, stderr: { on: (_, f) => on("stderr", f) }, on,
          stdin: { write: async s => { await boshlandi; return a("yoz", id, s); } }, kill: () => a("oldir", id) };
      } } };
  const b64 = async blob => { const b = new Uint8Array(await blob.arrayBuffer()); let s = ""; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768)); return btoa(s); };
  const bor = { db: { doc }, user: { id: async () => "u-1" }, desktop,
    assets: { upload: async (blob, o) => a("assets.upload", await b64(blob), o?.type ?? blob.type), list: ol("assets.list"), delete: ol("assets.delete") } };
  window.claude = { use: async n => n === "desktop" && !await window.__oynami() ? { install } : bor[n] ?? null };
}

/* --- sahifani beradigan server: Claude'dagidek cheklovlar bilan --- */
const CSP = "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; connect-src 'self'";
const TUR = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".json": "application/json" };
const server = require("http").createServer((s, j) => {
  const f = P.fayllar.get(s.url.replace("/_blob/", ""));
  if (f) {
    const m = /bytes=(\d+)-(\d*)/.exec(s.headers.range ?? "bytes=0-"), a = +m[1], b = m[2] ? +m[2] : f.b.length - 1;
    j.writeHead(206, { "Content-Type": f.type, "Accept-Ranges": "bytes", "Content-Range": `bytes ${a}-${b}/${f.b.length}`, "Content-Length": b - a + 1 });
    return j.end(f.b.subarray(a, b + 1));
  }
  const y = path.join(sahifa, "a/v1/x/.." === s.url ? "" : s.url.replace(/^\/a\/v1\//, "").split(/[?#]/)[0] || "index.html");
  if (!s.url.startsWith("/a/v1/") || !fs.existsSync(y)) { j.writeHead(404); return j.end(); }
  j.writeHead(200, { "Content-Type": TUR[path.extname(y)] + "; charset=utf-8", "Content-Security-Policy": CSP });
  j.end(fs.readFileSync(y));
});

const uxla = ms => new Promise(r => setTimeout(r, ms));
const holat = () => p.evaluate(() => { const v = document.getElementById("video"); return { vaqt: v.currentTime, eni: v.videoWidth, manba: v.src, xato: v.error?.message }; });
async function kirish() {
  await p.click("#t-tugma:has-text('Boshlash')");
  await p.waitForSelector("#b-kalit:not([hidden])", { timeout: 40000 });
  await p.fill("[name=api_id]", String(await py("st.API_ID")));
  await p.fill("[name=api_hash]", await py("st.API_HASH"));
  await p.click("#b-kalit .asosiy");
  await p.waitForSelector("#b-qr:not([hidden])");
  await py("tg.skanerla(tg.oxirgi_token)");
  await p.waitForSelector("#kanallar >> text=Python kursi");
}
const saqlandi = () => p.waitForSelector("#claude-holat:text-is(\"Claude'da saqlangan\")", { timeout: 40000 });
const ochildi = () => py("yozuv.read_text('utf-8').splitlines()");

const sinovlar = {
  async taklif(foto) {
    P.oyna = false;
    await ochish();
    await p.waitForSelector("#t-tugma:has-text(\"Kompyuterga o'rnatish\")");
    await kut(() => p.evaluate(() => document.querySelector("figure img").naturalWidth > 0), "namuna rasmi");
    await foto("taklif");
    await p.setViewportSize({ width: 400, height: 800 });
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    await foto("taklif-telefon");
    await p.click("#t-tugma");
    await p.waitForSelector("#t-matn:has-text(\"O'rnatildi\")");
    P.ornatilgan = "unavailable";
    await ochish();
    await p.waitForSelector("#t-matn:has-text('Windows kompyuteringizdagi Claude ilovasida')");
    assert.equal(await p.locator("#t-tugma").isVisible(), false);
  },

  async toliq(foto) {
    await ochish();
    await p.waitForSelector("#t-tugma:has-text('Boshlash')");
    assert.equal(P.buyruqlar.length, 0);                    // bosilmaguncha kompyuterda hech narsa qilinmaydi
    await foto("boshlash");
    await kirish();
    assert.match(await p.evaluate(() => window.__belgi), /^data:image\/png/);
    await foto("ichkarida");
    await p.click("#kanallar >> text=Python kursi");
    await p.waitForSelector(".karta >> nth=59");
    await kut(() => p.evaluate(() => document.querySelectorAll('.karta img[src^="data:image/jpeg"]:not(.xira)').length > 7), "rasmlar");
    // Claude'ga saqlash
    await p.click(".karta:has-text('75-dars') .pasti button");
    await p.waitForSelector(".karta:has-text('75-dars') .tayyor:text-is(\"Claude'da\")");
    assert.equal(P.fayllar.size, 1);
    await saqlandi();
    await p.click(".karta:has-text('75-dars') .rasm > button");
    await kut(async () => (await holat()).vaqt > 0.4, "Claude'dagi video");
    assert.match((await holat()).manba, /\/_blob\/[0-9a-f]{32}$/);
    assert.equal((await holat()).eni, 640);
    await foto("pleyer");
    await p.keyboard.press("Escape");
    // saqlanmagan video alohida oynada, saqlamasdan
    await p.click(".karta:has-text('74-dars') .rasm > button");
    await kut(async () => (await ochildi()).some(q => /^OYNA http:\/\/127.0.0.1:\d+\/\?k=.+&v=\d+\/\d+$/.test(q)), "pleyer oynasi");
    // sahifa qayta ochilganda hammasi Claude'dan qaytadi
    const soni = await py("tg.soni('messages.Search') if hasattr(tg, 'soni') else 0");
    await ochish();
    await p.waitForSelector("#kanallar >> text=Python kursi", { timeout: 40000 });
    await p.click("#kanallar >> text=Barcha kanallar");
    await p.waitForSelector(".karta:has-text('75-dars') .tayyor");
    assert.match(await p.textContent("#kanal-izoh"), /^78 ta video/);
    await saqlandi();
    // Claude'ga yozilgan narsalarda kirish kaliti yo'q; kompyuterda esa kanal va videolar yo'q
    const hammasi = [...P.db.values()].join();
    assert(hammasi.includes("75-dars") && !hammasi.includes(await py("st.API_HASH")));
    assert.equal(await py("izlar(b'75-dars')"), 0);
    // Claude'ga sig'maydigan video faqat rozi bo'linsa kompyuterga tushadi
    await py("kurs.video(hajm=33 * 2**20, matn='Juda katta dars') and None");
    await p.click("#kanallar >> text=Python kursi");
    await p.click("#oqish").catch(() => { });
    await p.click(".karta:has-text('Juda katta') .pasti button");
    await p.waitForSelector("#savol[open] >> text=32 MB");
    await foto("katta");
    await p.click("#savol [data-yop]");
    await uxla(300);
    assert.equal(await py("len(list(videolar.rglob('*.*')))"), 0);
    await p.click(".karta:has-text('Juda katta') .pasti button");
    await p.click("#savol-ha");
    await p.waitForSelector(".karta:has-text('Juda katta') [aria-label*=\"Papkada\"]");
    assert.equal(await py("len(list(videolar.rglob('*Juda katta dars.mp4')))"), 1);
    // sozlamalar, o'chirish, hisobdan chiqish
    await p.click("#yuklash-och");
    await p.waitForSelector(".yuk:has-text('75-dars')");
    await foto("panel");
    await p.click("#sozlama-och");
    await p.waitForSelector("#claude-joy:has-text('1 ta video saqlangan')");
    assert.equal(await p.locator("#yorliq").isVisible(), false);
    await foto("sozlamalar");
    await p.click("#sozlamalar [data-yop]");
    await p.click(".yuk:has-text('75-dars') >> [aria-label=\"Claude'dan o'chirish\"]");
    await p.click("#savol-ha");
    await kut(() => P.fayllar.size === 0, "Claude'dan o'chirish");
    await p.waitForSelector(".karta:has-text('75-dars') [aria-label=\"Claude'ga saqlash\"]");
    await p.click(".karta:has-text('75-dars') .pasti button");
    await p.waitForSelector(".karta:has-text('75-dars') .tayyor");
    await p.click("#sozlama-och");
    await p.click("#chiqish");
    await p.click("#savol-ha");
    await p.waitForSelector("#b-qr:not([hidden])");
    await kut(() => P.fayllar.size === 0 && ![...P.db.values()].join().includes("75-dars"), "chiqishda tozalash", 400);
  },

  async xatolar(foto) {
    P.javob = "denied";
    await ochish();
    await p.click("#t-tugma");
    await p.waitForSelector("#t-xato:has-text('Ruxsatsiz')");
    await foto("ruxsatsiz");
    await py("buz(True)");
    await p.click("#t-tugma");                                  // endi ruxsat berildi, lekin yuklangan Python boshqa fayl
    await p.waitForSelector("#t-xato:has-text('kutilgan fayl emas')");
    assert.equal(await py("ornatilgan('python')"), false);
    await py("buz(False)");
    P.dbXato = "baza vaqtincha yo'q";
    await p.click("#t-tugma");
    await p.waitForSelector("#t-xato:has-text('baza vaqtincha')", { timeout: 40000 });
    assert.equal(P.yozildi, 0);
    await kut(() => P.jarayonlar.size === 0, "ortda jarayon qolmasligi");
    P.dbXato = null;
    await p.click("#t-tugma");
    await p.waitForSelector("#b-kalit:not([hidden])");
    // dastur to'satdan to'xtasa
    for (const j of P.jarayonlar.values()) oldir(j);
    await p.waitForSelector("#t-matn:has-text(\"Dastur to'xtadi\")");
    assert.doesNotMatch(await p.textContent("#t-xato"), /to'xta/);          // bir gap ikki marta aytilmaydi
    await foto("toxtadi");
    await p.click("#t-tugma");
    await p.waitForSelector("#b-kalit:not([hidden])");
    await p.fill("[name=api_id]", String(await py("st.API_ID")));
    await p.fill("[name=api_hash]", await py("st.API_HASH"));
    await p.click("#b-kalit .asosiy");
    await p.waitForSelector("#b-qr:not([hidden])");
    await py("tg.skanerla(tg.oxirgi_token)");
    await p.click("#kanallar >> text=Python kursi");
    // Claude joyi tugaganda sababi ko'rinadi, joy ochilgach qayta urinib bo'ladi
    P.faylXato = ["quota_or_state", "quota"];
    await p.click("#yuklash-och");
    await p.click(".karta:has-text('75-dars') .pasti button");
    await p.waitForSelector(".yuk .xato:has-text('joy tugadi')");
    P.faylXato = null;
    await p.click(".yuk >> [aria-label='Qayta urinish']");
    await p.waitForSelector(".karta:has-text('75-dars') .tayyor");
    // shu orada boshqa kompyuter ham yozgan bo'lsa ham nusxa butun qoladi
    await saqlandi();
    const bosh = "data/users/u-1/katalog";
    for (const k of [...P.db.keys()]) P.db.delete(k);
    P.db.set(bosh, JSON.stringify({ yozuvchi: "boshqa", qismlar: [] }));
    await p.click(".karta:has-text('74-dars') .pasti button");
    await kut(() => JSON.parse(P.db.get(bosh)).yozuvchi !== "boshqa", "qayta yozish");
    assert(JSON.parse(P.db.get(bosh)).qismlar.every(q => P.db.has(`${bosh}/qismlar/${q.id}`)));
  },
};

async function ochish() {
  for (const j of P.jarayonlar.values()) oldir(j);              // Claude ilovasi sahifa yangilanganda jarayonlarni tugatadi
  await p.goto(`http://127.0.0.1:${server.address().port}/a/v1/index.html`);
}

(async () => {
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  const b = await chromium.launch();
  p = await b.newPage({ viewport: { width: 1280, height: 820 }, deviceScaleFactor: rasmlar ? 2 : 1 });
  p.setDefaultTimeout(15000);
  await p.exposeFunction("__claude", async s => { const [nom, q] = JSON.parse(s); try { return JSON.stringify({ ok: await amallar[nom](...q) }); } catch (e) { return JSON.stringify({ xato: e.message }); } });
  await p.exposeFunction("__oynami", () => P.oyna);
  await p.addInitScript(sahifadagiClaude);
  const xatolar = [];
  p.on("pageerror", e => xatolar.push(e.stack));
  p.on("console", m => { if (/Content Security|Refused/.test(m.text())) xatolar.push(m.text()); });
  const foto = n => rasmlar && p.screenshot({ path: `${rasmlar}/claude-${n}.png` });
  try {
    await sinovlar[nom](foto);
    assert.deepEqual(xatolar, []);
  } catch (e) {
    console.log("XATO " + e.stack + "\n" + xatolar.join("\n") + "\n" + await p.innerText("body").catch(() => ""));
    await foto("xato");
    process.exitCode = 1;
  }
  for (const j of P.jarayonlar.values()) oldir(j);
  await b.close();
  process.exit();
})();
