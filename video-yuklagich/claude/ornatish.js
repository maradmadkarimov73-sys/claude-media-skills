"use strict";
/* Dasturning o'zini kompyuterga joylaydi: rasmiy Python (NuGet) va ochiq kutubxonalar (PyPI).
   Har bir yuklangan fayl oldindan ma'lum izi (SHA) bilan solishtiriladi: mos kelmasa, ishlatilmaydi. */

window.ORNATISH = (() => {
  const JOY = "~/AppData/Local/VideoYuklagichClaude";
  const TIZIM = "%SystemRoot%\\System32\\";
  const kut = ms => new Promise(r => setTimeout(r, ms));

  /** Kerakli narsalar joyida bo'lsa tegmaydi; yo'q yoki eskilarini qo'yadi. Dasturni ishga tushirish yo'lini qaytaradi. */
  async function ornat(desktop, programma, xabar) {
    const { fs, childProcess, os } = desktop;
    const papka = `${(await os.homedir()).replace(/[\\/]+$/, "")}\\AppData\\Local\\VideoYuklagichClaude`;
    const tayyor = { papka, buyruq: `${papka}\\python\\pythonw.exe` };
    await fs.mkdir(JOY, { recursive: true });
    const iz = JSON.parse(await fs.readFile(`${JOY}/ornatilgan.json`, "utf8").catch(() => "{}"));
    const izniYoz = q => fs.writeFile(`${JOY}/ornatilgan.json`, JSON.stringify(Object.assign(iz, q)));

    async function buyruq(matn, xato) {
      const r = await childProcess.exec(matn, { cwd: papka, timeout: 900_000 });
      if (r.code !== 0) throw new Error(`${xato} (${(r.stderr || r.stdout || `kod ${r.code}`).trim().slice(0, 300)})`);
      return r.stdout;
    }

    async function yukla(manzil, fayl, hajm, dan, gacha) {
      let tugadi = false;
      (async () => {
        while (!tugadi) {
          const bor = await fs.stat(`${JOY}/${fayl}`).then(s => s.size, () => 0);
          if (!tugadi) xabar("Internetdan yuklanmoqda…", dan + (gacha - dan) * Math.min(1, bor / hajm));
          await kut(400);
        }
      })();
      const ish = q => buyruq(`${TIZIM}curl.exe -fsSL --retry 3 ${q}-o ${fayl.replaceAll("/", "\\")} ${manzil}`,
        "Internetdan yuklab bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.");
      try {
        /* Ba'zi tarmoqlarda sertifikat ro'yxatini tekshirib bo'lmaydi; faylning o'zi baribir izi bilan tekshiriladi */
        await ish("").catch(e => /35\b|revocation/i.test(e.message) ? ish("--ssl-no-revoke ") : Promise.reject(e));
      } finally { tugadi = true; }
    }

    if (iz.dastur !== programma.belgi) {
      xabar("Dastur fayllari joylanmoqda…", .02);
      for (const nom of new Set(Object.keys(programma.fayllar).map(f => f.replace(/\/[^/]+$/, "")))) await fs.mkdir(`${JOY}/${nom}`, { recursive: true });
      for (const [fayl, matn] of Object.entries(programma.fayllar)) await fs.writeFile(`${JOY}/${fayl}`, matn, "utf8");
      await izniYoz({ dastur: programma.belgi });
    }

    const p = programma.python;
    if (iz.python !== p.sha512 || !await fs.exists(`${JOY}/python/pythonw.exe`)) {
      await yukla(p.manzil, "python.nupkg", p.hajm, .04, .7);
      xabar("Yuklangan fayl tekshirilmoqda…", .72);
      const izi = await buyruq(`${TIZIM}certutil.exe -hashfile python.nupkg SHA512`, "Faylni tekshirib bo'lmadi.");
      if (!izi.toLowerCase().replace(/[^0-9a-f\r\n]/g, "").split(/[\r\n]+/).includes(p.sha512)) throw new Error("Yuklangan Python kutilgan fayl emas, shuning uchun ishlatilmadi. Qayta urinib ko'ring.");
      xabar("Python ochilmoqda…", .75);
      for (const eski of ["python-yangi", "python"]) await fs.rm(`${JOY}/${eski}`, { recursive: true, force: true });
      await fs.mkdir(`${JOY}/python-yangi`);
      await buyruq(`${TIZIM}tar.exe -xf python.nupkg -C python-yangi tools`, "Python'ni ochib bo'lmadi.");
      await fs.writeFile(`${JOY}/python-yangi/tools/python313._pth`, "Lib\r\nDLLs\r\n..\\kutubxona\r\n..\r\n");
      for (let n = 0; ; n++) {
        try { await fs.rename(`${JOY}/python-yangi/tools`, `${JOY}/python`); break; } catch (e) { if (n > 20) throw e; await kut(500); }   // antivirus
      }
      await fs.rm(`${JOY}/python-yangi`, { recursive: true, force: true });
      await fs.rm(`${JOY}/python.nupkg`, { force: true });
      await izniYoz({ python: p.sha512 });
    }

    const k = programma.kutubxonalar, kIzi = k.map(x => x.sha256).join();
    if (iz.kutubxona !== kIzi || !await fs.exists(`${JOY}/kutubxona/telethon`)) {
      await fs.mkdir(`${JOY}/yuklama`, { recursive: true });
      for (const [n, x] of k.entries()) await yukla(x.manzil, `yuklama/${x.fayl}`, x.hajm, .8 + .15 * n / k.length, .8 + .15 * (n + 1) / k.length);
      xabar("Kutubxonalar joylanmoqda…", .96);
      await fs.writeFile(`${JOY}/yuklama/royxat.json`, JSON.stringify(k));
      await buyruq("python\\python.exe -m dastur.ornat yuklama kutubxona yuklama\\royxat.json", "Kutubxonalarni joylab bo'lmadi.");
      await fs.rm(`${JOY}/yuklama`, { recursive: true, force: true });
      await izniYoz({ kutubxona: kIzi });
    }
    return tayyor;
  }

  return { ornat };
})();
