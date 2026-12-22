// Pravi prezentacija/claude-code-prvi-koraci.pptx i prezentacija/beleske.md iz istog izvora.
//
// Pokretanje (potreban je Node.js i paket pptxgenjs):
//   APPLY_THEME=prezentacija/izvor/apply_theme.js node prezentacija/izvor/napravi.js
// apply_theme.js upisuje boje i fontove teme u fajl. Bez njega slajdovi dobijaju podrazumevane boje.
// PDF se izvozi iz samog PowerPoint-a (File → Export → PDF).
// Za samo korišćenje prezentacije ova skripta nije potrebna.

const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const IZLAZ = path.join(__dirname, "..", "claude-code-prvi-koraci.pptx");
const BELESKE = path.join(__dirname, "..", "beleske.md");

const THEME = {
  name: "Terminal",
  headFontFace: "Times New Roman",
  bodyFontFace: "Times New Roman",
  colors: {
    dk1: "1F2328", // tekst, tamna pozadina
    lt1: "FFFFFF",
    dk2: "30363D", // tamna kartica
    lt2: "F1F3F5", // svetla kartica
    accent1: "D9623B", // glavni naglasak
    accent2: "2E7D5B", // dodato, prolazi
    accent3: "B4232C", // obrisano, greška
    accent4: "6B7280", // prigušen tekst
    accent5: "E8A33D",
    accent6: "9AA4AF",
    hlink: "D9623B",
    folHlink: "6B7280",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "Claude Code: prvi koraci i osnovni tok rada";
pres.author = "Luka Stošić";
pres.subject = "Napredno softversko inženjerstvo, tutorijal II-1";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const MONO = "Times New Roman"; // ceo dokument mora biti u Times New Roman-u, i komande
const PODNOZJE = "II-1 · Claude Code: prvi koraci i osnovni tok rada";

// ---------- okviri slajdova ----------
pres.defineSlideMaster({
  title: "Naslov",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.0, w: 8.8, h: 1.7, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.85, w: 8.8, h: 0.5, fontSize: 18, color: C.accent6, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Sadrzaj",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.85, fontSize: 32, bold: true, color: C.text1, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { text: { text: PODNOZJE, options: { x: 0.5, y: 5.2, w: 7.0, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
  title: "Tamni",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.85, fontSize: 32, bold: true, color: C.background1, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { text: { text: PODNOZJE, options: { x: 0.5, y: 5.2, w: 7.0, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
});

// ---------- pomoćne funkcije ----------
let br = 0;
const ime = (p) => `${p}-${++br}`;
const beleske = [];

function slajd(okvir, sekcija, naslov, minuti, govor) {
  const s = pres.addSlide({ masterName: okvir, sectionTitle: sekcija });
  s.addText(naslov, { placeholder: "title" });
  s.addNotes(`[${minuti}]\n\n${govor}`);
  beleske.push({ naslov, minuti, govor });
  return s;
}
function kartica(s, x, y, w, h, boja = C.background2, providnost = 0) {
  s.addShape(pres.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.08, fill: { color: boja, transparency: providnost }, line: { type: "none" }, objectName: ime("kartica") });
}
function tekst(s, t, x, y, w, h, o = {}) {
  s.addText(t, { x, y, w, h, margin: 0, fontSize: 16, color: C.text1, valign: "top", isTextBox: true, objectName: ime("tekst"), ...o });
}
function kod(s, t, x, y, w, h, o = {}) {
  s.addText(t, { x, y, w, h, shape: pres.ShapeType.roundRect, rectRadius: 0.06, fill: { color: C.text1 }, line: { type: "none" }, color: C.background1, fontFace: MONO, fontSize: 14, valign: "middle", margin: 7, isTextBox: true, objectName: ime("kod"), ...o });
}
function krug(s, t, x, y, d, boja = C.accent1, velicina = 18) {
  s.addText(t, { x, y, w: d, h: d, shape: pres.ShapeType.ellipse, fill: { color: boja }, line: { type: "none" }, color: C.background1, bold: true, fontSize: velicina, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: ime("krug") });
}

// ================= 1. Naslov =================
pres.addSection({ title: "Uvod" });
{
  const s = pres.addSlide({ masterName: "Naslov", sectionTitle: "Uvod" });
  const govor =
    "Dobar dan. Ja sam Luka Stošić i otvaram grupu o Claude Code-u. Moja tema je osnova: kako se alat instalira, kako se prijaviš, koje su osnovne komande i kako izgleda normalan rad u četiri koraka.\n\n" +
    "Na dnu vidite celu grupu. Ja pokazujem osnovni tok rada na malom REST servisu. Kolege posle mene na isti alat dodaju svoje: memoriju i dozvole, skills, subagente, hooks, plugins i na kraju SDK. Sve što danas samo pomenem u jednoj rečenici, neko od njih obrađuje detaljno.\n\n" +
    "Plan: desetak minuta priče, sedam minuta demonstracije uživo, pa ograničenja i zaključak.";
  s.addText("Claude Code:\nprvi koraci i osnovni tok rada", { placeholder: "title" });
  s.addText("Luka Stošić, 2374 · Napredno softversko inženjerstvo · tema II-1 · 23.12.2026.", { placeholder: "body" });
  s.addNotes(`[1 min]\n\n${govor}`);
  beleske.push({ naslov: "Claude Code: prvi koraci i osnovni tok rada", minuti: "1 min", govor });
  const teme = [["II-1", "osnove"], ["II-2", "memorija"], ["II-3", "skills"], ["II-4", "subagents"], ["II-5", "hooks"], ["II-6", "plugins"], ["II-7", "SDK"]];
  tekst(s, "Grupa II: Claude Code", 0.6, 3.75, 8.8, 0.3, { fontSize: 12, color: C.accent6 });
  teme.forEach(([oznaka, opis], i) => {
    const x = 0.6 + i * 1.275;
    s.addText(
      [
        { text: oznaka, options: { bold: true, fontSize: 16, breakLine: true } },
        { text: opis, options: { fontSize: 12 } },
      ],
      { x, y: 4.1, w: 1.15, h: 0.8, shape: pres.ShapeType.roundRect, rectRadius: 0.08, fill: { color: i === 0 ? C.accent1 : C.text2 }, line: { type: "none" }, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: ime("tema") }
    );
  });
}

// ================= 2. Problem =================
{
  const s = slajd("Sadrzaj", "Uvod", "Pisanje koda nikad nije bilo najteži deo", "1,5 min",
    "Zašto ovaj alat uopšte postoji? AI danas piše kod brzo. Ali pisanje koda nikad nije bilo najteži deo posla. Najteže je odlučiti šta tačno treba napraviti i biti siguran da to što je napravljeno radi.\n\n" +
    "Asistent u prozoru za ćaskanje tu pomaže samo donekle. Prvo, ne vidi projekat: zna samo ono što mu nalepim. Drugo, ne može ništa da proveri: ne pokreće testove. Treće, sve prenosim ručno: kod tamo, greške nazad.\n\n" +
    "Agent koji sam čita fajlove i pokreće komande rešava sva tri. Ali otvara četvrti problem: ako mu sve prepustim, dobijam kod koji niko nije pročitao. Zato dobar alat mora da da i kontrolu. O tome je ostatak priče.");
  tekst(s, "Asistent u prozoru za ćaskanje:", 0.5, 1.25, 9, 0.3, { fontSize: 15, color: C.accent4 });
  const stavke = [
    ["Ne vidi projekat", "Zna samo ono što mu nalepiš."],
    ["Ne može da proveri", "Ne pokreće testove, pa ne zna da li radi."],
    ["Sve prenosiš ručno", "Kod tamo, poruke o greškama nazad."],
  ];
  stavke.forEach(([n, o], i) => {
    const x = 0.5 + i * 3.1;
    kartica(s, x, 1.65, 2.8, 1.6);
    tekst(s, n, x + 0.2, 1.8, 2.4, 0.4, { fontSize: 20, bold: true });
    tekst(s, o, x + 0.2, 2.3, 2.4, 0.8, { fontSize: 15, color: C.text2 });
  });
  kartica(s, 0.5, 3.55, 9.0, 1.35, C.text1);
  tekst(s, "Agent rešava sva tri, ali otvara četvrti", 0.75, 3.7, 8.5, 0.4, { fontSize: 20, bold: true, color: C.accent5 });
  tekst(s, "Kod koji niko nije pročitao ni razumeo. Zato alat mora da pruži i kontrolu.", 0.75, 4.2, 8.5, 0.5, { fontSize: 16, color: C.background1 });
}

// ================= 3. Rešenje =================
pres.addSection({ title: "Alat" });
{
  const s = slajd("Sadrzaj", "Alat", "Agent u terminalu, kontrola kod tebe", "1 min",
    "Claude Code je agent koji radi u terminalu, u folderu projekta. Postoji i kao dodatak za VS Code, ali je ispod isti alat.\n\n" +
    "Leva strana je ono što radi sam: čita i pretražuje projekat, menja fajlove, pokreće testove i git. Time rešava ona tri problema.\n\n" +
    "Desna strana je ono što ostaje kod mene, i to rešava četvrti. Mogu da tražim plan pre koda. Biram šta sme bez pitanja. Svaku izmenu vidim pre nego što je prihvatim. I sve mogu da vratim.");
  const kol = [
    { x: 0.5, naslov: "Radi sam", boja: C.accent1, st: ["Čita i objašnjava projekat", "Menja fajlove", "Pokreće testove", "Radi sa git-om"] },
    { x: 5.15, naslov: "Odlučuješ ti", boja: C.accent2, st: ["Plan pre koda", "Dozvole: šta sme bez pitanja", "Diff pre prihvatanja", "Vraćanje: /rewind i git"] },
  ];
  kol.forEach((k) => {
    kartica(s, k.x, 1.45, 4.35, 3.5);
    tekst(s, k.naslov, k.x + 0.3, 1.65, 3.8, 0.45, { fontSize: 24, bold: true, color: k.boja });
    k.st.forEach((t, i) => {
      const y = 2.35 + i * 0.6;
      s.addShape(pres.ShapeType.ellipse, { x: k.x + 0.3, y: y + 0.08, w: 0.2, h: 0.2, fill: { color: k.boja }, line: { type: "none" }, objectName: ime("tacka") });
      tekst(s, t, k.x + 0.65, y, 3.5, 0.4, { fontSize: 18, valign: "middle" });
    });
  });
}

// ================= 4. Poređenje =================
{
  const s = slajd("Sadrzaj", "Alat", "Isti posao, drugi alati: grupa III", "1 min",
    "Claude Code nije jedini takav alat. Codex, Copilot, Cursor i Antigravity rade sličan posao, i svaki od njih je posebna tema u grupi III, u januaru.\n\n" +
    "Zato ovde poredim samo ono što mogu da tvrdim: koliko košta i da li postoji besplatna varijanta. Claude Code nema besplatan plan; najjeftinije je dvadeset dolara mesečno. Copilot je za studente besplatan.\n\n" +
    "Koji je bolji na istom zadatku, to je tema III-6. Ja druge alate nisam isprobao, pa o tome ne govorim.");
  const zag = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 } } });
  const jak = (t) => ({ text: t, options: { bold: true, fill: { color: C.background2 } } });
  const red = (a) => a.map((t) => ({ text: t, options: {} }));
  s.addTable(
    [
      [zag("Alat"), zag("Besplatno"), zag("Plaćeno"), zag("Tema")],
      [jak("Claude Code"), jak("ne; traži plan ili API ključ"), jak("Pro 20 USD mesečno"), jak("II")],
      red(["OpenAI Codex", "ograničeno, uz ChatGPT nalog", "Plus oko 20 USD mesečno", "III-1"]),
      red(["GitHub Copilot", "Student i Free", "Pro i više", "III-2"]),
      red(["Cursor", "nivo sa ograničenjima", "Pro i više", "III-3"]),
      red(["Google Antigravity", "nedeljni limit", "AI Pro / Ultra", "III-4"]),
    ],
    { x: 0.5, y: 1.45, w: 9.0, colW: [2.3, 3.2, 2.5, 1.0], rowH: 0.5, fontSize: 15, color: C.text1, valign: "middle", border: { type: "solid", pt: 0.75, color: "D0D7DE" }, objectName: "poredjenje" }
  );
  tekst(s, "Izvor: pravila tutorijala, novembar 2026. Claude Code provereno na zvaničnoj stranici 28.11.2026.", 0.5, 4.65, 9.0, 0.3, { fontSize: 11, color: C.accent4 });
}

// ================= 5. Instalacija =================
{
  const s = slajd("Sadrzaj", "Alat", "Instalacija i prijava: tri komande", "1,5 min",
    "Instalacija je jedna komanda u terminalu. Preporučena je ova, sa zvaničnog sajta; alat se posle sam ažurira. Postoje i Homebrew i npm, ali ova je preporučena.\n\n" +
    "Druga komanda proverava da radi i ispisuje verziju. Treća pokreće alat. Prvi put otvori pregledač i traži da se prijavim Claude nalogom.\n\n" +
    "Tu dolazimo do cene. Besplatan Claude nalog ne uključuje Claude Code. Treba plan Pro, dvadeset dolara mesečno; to je dovoljno za sve što danas pokazujem. Ja koristim veći plan, ali alat je isti.\n\n" +
    "Postoji i besplatan put: komanda ollama launch claude pokreće isti alat nad drugim, otvorenim modelom. Pravila kažu da su rezultati slabiji. Tu varijantu nisam isprobao.");
  const koraci = [
    ["Instaliraj", "curl -fsSL https://claude.ai/install.sh | bash"],
    ["Proveri", "claude --version"],
    ["Pokreni i prijavi se u pregledaču", "claude"],
  ];
  koraci.forEach(([n, k], i) => {
    const y = 1.45 + i * 1.15;
    krug(s, String(i + 1), 0.5, y, 0.45);
    tekst(s, n, 1.1, y, 4.9, 0.45, { fontSize: 18, bold: true, valign: "middle" });
    kod(s, k, 1.1, y + 0.5, i === 0 ? 5.1 : 2.4, 0.45, { fontSize: i === 0 ? 12 : 13 });
  });
  const cene = [["20 USD", "mesečno, Claude Pro", C.accent1], ["0 USD", "ollama launch claude, slabiji rezultati", C.accent2]];
  cene.forEach(([v, o, b], i) => {
    const y = 1.45 + i * 1.6;
    kartica(s, 6.5, y, 3.0, 1.4);
    tekst(s, v, 6.7, y + 0.12, 2.6, 0.65, { fontSize: 36, bold: true, color: b, valign: "middle" });
    tekst(s, o, 6.7, y + 0.8, 2.6, 0.5, { fontSize: 14, color: C.text2 });
  });
  tekst(s, "Besplatan claude.ai plan nema Claude Code.", 6.5, 4.65, 3.0, 0.3, { fontSize: 11, color: C.accent4 });
}

// ================= 6. Komande =================
{
  const s = slajd("Sadrzaj", "Alat", "Osnovne komande", "1,25 min",
    "Ne treba pamtiti mnogo. Ovih devet pokriva svakodnevni rad.\n\n" +
    "Gornji red se kuca u običnom terminalu. claude pokreće sesiju u folderu u kom sam. Sa crta c nastavljam poslednji razgovor. Sa crta p dobijam jedan odgovor i izlaz, što služi za skripte.\n\n" +
    "Srednji red su komande unutar sesije i počinju kosom crtom. plan uključuje režim planiranja. diff pokazuje sve što je izmenjeno. rewind vraća kod i razgovor na raniju tačku.\n\n" +
    "Donji red su tri prečice. Uzvičnik izvršava komandu u terminalu bez izlaska iz alata. Znak et ubacuje fajl u poruku. A Escape prekida agenta kad krene pogrešno; ono što je do tada uradio ostaje.");
  const k = [
    ["claude", "pokreće sesiju u folderu"],
    ["claude -c", "nastavlja poslednji razgovor"],
    ['claude -p "..."', "jedan odgovor, za skripte"],
    ["/plan", "režim planiranja"],
    ["/diff", "pregled svih izmena"],
    ["/rewind", "vraća kod i razgovor"],
    ["! pytest -q", "komanda bez izlaska iz alata"],
    ["@app/main.py", "ubacuje fajl u poruku"],
    ["Esc", "prekida agenta"],
  ];
  k.forEach(([c, o], i) => {
    const x = 0.5 + (i % 3) * 3.1;
    const y = 1.45 + Math.floor(i / 3) * 1.2;
    kartica(s, x, y, 2.8, 1.05);
    tekst(s, c, x + 0.2, y + 0.12, 2.4, 0.4, { fontFace: MONO, fontSize: 17, bold: true, color: C.accent1, valign: "middle" });
    tekst(s, o, x + 0.2, y + 0.55, 2.4, 0.4, { fontSize: 14, color: C.text2 });
  });
}

// ================= 7. Režimi =================
{
  const s = slajd("Sadrzaj", "Alat", "Režimi rada: Shift+Tab", "1,25 min",
    "Najvažnija prečica je Shift+Tab. Ona menja režim rada, to jest koliko agent sme da uradi bez pitanja.\n\n" +
    "U režimu Manual pita za svaku izmenu i svaku komandu. U režimu Accept edits fajlove menja bez pitanja. U režimu Plan samo čita i planira, a kod ne dira; njega ćete videti u demonstraciji. U režimu Auto radi sam, a u pozadini se proverava da li je radnja bezbedna.\n\n" +
    "Jedna stvar koja se nedavno promenila: novije verzije počinju u režimu Auto. Ako hoću da vidim i odobrim svaku izmenu, kao danas, moram da pređem u Manual.\n\n" +
    "Kako se ove dozvole trajno podešavaju za projekat, to je sledeća tema, II-2.");
  const r = [
    ["Manual", "Pita za svaku izmenu i komandu", "manual mode on", false],
    ["Accept edits", "Fajlove menja bez pitanja", "accept edits on", false],
    ["Plan", "Čita i planira, kod ne dira", "plan mode on", true],
    ["Auto", "Radi sam, uz proveru bezbednosti", "auto mode on", false],
  ];
  r.forEach(([n, o, st, glavni], i) => {
    const x = 0.5 + i * 2.3;
    kartica(s, x, 1.45, 2.1, 2.45, glavni ? C.accent1 : C.background2);
    const boja = glavni ? C.background1 : C.text1;
    tekst(s, n, x + 0.2, 1.65, 1.7, 0.45, { fontSize: 22, bold: true, color: boja });
    tekst(s, o, x + 0.2, 2.2, 1.7, 0.95, { fontSize: 15, color: glavni ? C.background1 : C.text2 });
    tekst(s, st, x + 0.2, 3.35, 1.7, 0.35, { fontFace: MONO, fontSize: 11, color: glavni ? C.background1 : C.accent4, valign: "middle" });
  });
  kartica(s, 0.5, 4.15, 9.0, 0.8, C.text1);
  tekst(s, "Od verzije 2.1.283 sesija počinje u režimu Auto. Za pregled svake izmene: Manual.", 0.75, 4.15, 8.5, 0.8, { fontSize: 16, color: C.background1, valign: "middle" });
}

// ================= 8. Tok rada =================
pres.addSection({ title: "Tok rada i demonstracija" });
{
  const s = slajd("Sadrzaj", "Tok rada i demonstracija", "Tok rada u četiri koraka", "1,5 min",
    "Sada sve to spajam u jedan postupak. Četiri koraka, uvek istim redom.\n\n" +
    "Istraži: pustim agenta da pročita projekat i objasni mi ga. Ništa se ne menja.\n\n" +
    "Isplaniraj: u režimu planiranja tražim da napiše šta će uraditi. Plan čitam i ispravljam. Ispraviti plan je jeftino; ispraviti kod je skupo.\n\n" +
    "Implementiraj: agent menja fajlove, a ja svaku izmenu pregledam. Na kraju testovi moraju da prođu. Testovi su dokaz da radi, ne njegova reč.\n\n" +
    "Komituj: izmenu čuvam u istoriju projekta, sa porukom koja kaže šta je urađeno.\n\n" +
    "Ovaj redosled nije moj. Tako ga uči zvanični kurs Claude Code 101. Sada ga pokazujem uživo.");
  const k = [
    ["Istraži", "čita projekat, ništa ne menja"],
    ["Isplaniraj", "plan pre koda, ispravka plana"],
    ["Implementiraj", "diff za svaku izmenu, testovi"],
    ["Komituj", "poruka koja kaže šta je urađeno"],
  ];
  k.forEach(([n, o], i) => {
    const cx = 1.4 + i * 2.4;
    krug(s, String(i + 1), cx - 0.55, 1.6, 1.1, i === 1 ? C.accent1 : C.text1, 36);
    if (i < 3) s.addShape(pres.ShapeType.line, { x: cx + 0.7, y: 2.15, w: 1.0, h: 0, line: { color: C.accent4, width: 2, endArrowType: "triangle" }, objectName: ime("strelica") });
    tekst(s, n, cx - 1.1, 2.95, 2.2, 0.45, { fontSize: 20, bold: true, align: "center" });
    tekst(s, o, cx - 1.0, 3.45, 2.0, 0.8, { fontSize: 14, color: C.text2, align: "center" });
  });
  tekst(s, "Naziv iz kursa Claude Code 101: explore → plan → code → commit", 0.5, 4.65, 9.0, 0.3, { fontSize: 11, color: C.accent4 });
}

// ================= 9. Demonstracija =================
{
  const s = slajd("Tamni", "Tok rada i demonstracija", "Uživo: filtriranje i pretraga zadataka", "7 min",
    "Projekat je mali REST servis za listu zadataka, sa dvanaest testova. Sada može samo da vrati sve zadatke. Hoću da doda dva parametra: done, da vrati samo završene ili nezavršene, i search, da traži po naslovu.\n\n" +
    "Radim na privremenoj grani, pa glavna ostaje netaknuta. Kod koji ćete videti nastaje sada; ništa nije pripremljeno unapred.\n\n" +
    "Prelazim u terminal. (Dalje po fajlu demo/scenario.md: istraži, isplaniraj i ispravi plan, implementiraj uz čitanje diff-a, komituj.)\n\n" +
    "Ako uživo ne uspe zbog mreže ili limita: puštam rezervni snimak iste demonstracije i komentarišem ga.");
  tekst(s, "Zadatak", 0.5, 1.4, 4.4, 0.3, { fontSize: 13, color: C.accent6 });
  kod(s, "GET /tasks?done=true&search=hleb", 0.5, 1.75, 4.4, 0.6, { fill: { color: C.text2 }, fontSize: 15 });
  tekst(s, "Mali REST servis, 12 testova. Agent dodaje dva parametra i testove za njih.", 0.5, 2.6, 4.4, 0.9, { fontSize: 16, color: C.background1 });
  tekst(s, "Radim na privremenoj grani. Ništa nije pripremljeno unapred.", 0.5, 3.7, 4.4, 0.8, { fontSize: 14, color: C.accent6 });
  const k = [["Istraži", "1 min"], ["Isplaniraj i ispravi plan", "2 min"], ["Implementiraj i čitaj diff", "2,5 min"], ["Komituj", "1,5 min"]];
  k.forEach(([n, t], i) => {
    const y = 1.45 + i * 0.85;
    krug(s, String(i + 1), 5.4, y, 0.55);
    tekst(s, n, 6.15, y, 2.5, 0.55, { fontSize: 18, bold: true, color: C.background1, valign: "middle" });
    tekst(s, t, 8.5, y, 1.0, 0.55, { fontSize: 14, color: C.accent6, valign: "middle", align: "right" });
  });
}

// ================= 10. Gde se čuvaju sesije =================
{
  const s = slajd("Sadrzaj", "Tok rada i demonstracija", "Gde Claude Code čuva sesije", "0,75 min",
    "Jedna stvar koju malo ko zna: sve što ste videli ostaje zapisano na mom računaru. Claude Code čuva svaku sesiju lokalno, u skrivenom folderu .claude u mom korisničkom folderu. Za svaki projekat postoji poseban folder, čije je ime putanja projekta sa crticama umesto kosih crta. U njemu je po jedan fajl za svaku sesiju, u formatu JSONL: svaka linija je jedan zapis, poruka, poziv alata ili rezultat. Na slajdu je fajl sesije iz demonstracije; kad sam izašao iz alata, ispisao je komandu za nastavak sa istim ID-om.\n\n" +
    "Zato claude --continue nastavlja poslednju sesiju u tom folderu, a /resume nudi spisak starih.\n\n" +
    "Dve stvari treba znati. Posle 30 dana stare sesije se same brišu; to menja podešavanje cleanupPeriodDays. I fajlovi nisu šifrovani: ako agent pročita .env ili komanda ispiše lozinku, to ostaje zapisano u fajlu sesije.");
  tekst(s, "Sesija iz demonstracije, na mom računaru:", 0.5, 1.25, 9, 0.3, { fontSize: 13, color: C.accent4 });
  kod(s, "~/.claude/projects/-Users-lukastosic-Faks-NSI-LS/b2fbbfb4-0eca-41ec-b1ec-8b61bf3a4bce.jsonl", 0.5, 1.6, 9.0, 0.55, { fontSize: 15 });
  tekst(s, "Skriven folder (tačka na početku) · po jedan folder za svaki projekat · po jedan .jsonl fajl za svaku sesiju: svaka linija je poruka, poziv alata ili rezultat", 0.5, 2.3, 9.0, 0.6, { fontSize: 15, color: C.text2 });
  const v = [
    { n: "claude --continue", f: MONO, o: "Nastavlja poslednju sesiju u folderu; /resume bira bilo koju", b: C.accent1 },
    { n: "30 dana", o: "Posle toga se sesija sama briše (cleanupPeriodDays)", b: C.accent2 },
    { n: "Nije šifrovano", o: "Ako agent pročita .env, ključ ostaje zapisan u fajlu sesije", b: C.accent3 },
  ];
  v.forEach((k, i) => {
    const x = 0.5 + i * 3.1;
    kartica(s, x, 3.05, 2.8, 1.45);
    tekst(s, k.n, x + 0.2, 3.17, 2.4, 0.45, { fontSize: 20, bold: true, color: k.b, valign: "middle", ...(k.f ? { fontFace: k.f } : {}) });
    tekst(s, k.o, x + 0.2, 3.68, 2.4, 0.75, { fontSize: 14, color: C.text2 });
  });
  tekst(s, "Pored sesija: file-history/ (fajlovi pre izmene, za vraćanje) i history.jsonl (otkucani promptovi). Izvor: code.claude.com/docs/en/sessions, 22.12.2026.", 0.5, 4.65, 9.0, 0.4, { fontSize: 11, color: C.accent4 });
}

// ================= 11. Ograničenja =================
pres.addSection({ title: "Zaključak" });
{
  const s = slajd("Sadrzaj", "Zaključak", "Ograničenja", "1,25 min",
    "Alat ima i mane, i treba ih reći.\n\n" +
    "Prva je iz moje probe: usred rada prešao je na engleski, iako sam sve pisao na srpskom.\n\n" +
    "Druga je funkcija ultracode. Uključuje se komandom /effort ultracode, i tada Claude svaki ozbiljniji zadatak pretvara u workflow: skriptu koja pokreće više agenata odjednom, podrazumevano do šesnaest istovremeno. Zvuči kao jača verzija, ali zvanična dokumentacija sama navodi cenu, i to je citat na slajdu: svaki zahtev troši više tokena i traje duže nego isti zahtev bez workflow-a, i to važi za svaki zadatak u sesiji. Na pretplati to znači da se ranije stiže do limita za sesiju ili za nedelju. " +
    "Uz to, alat inače upozori kad workflow pređe 25 agenata ili milion i po tokena, ali dok je ultracode uključen, to upozorenje se ne prikazuje. Dokumentacija kaže da workflow ima smisla kad je zadatak veći nego što jedan agent može da drži u kontekstu. Naš zadatak to nije, pa bi ultracode ovde samo trošio. Isključuje se sa /effort ultracode off.\n\n" +
    "Opšta ograničenja su u donjem redu: nije besplatan, zavisi od mreže, rezultat nije isti svaki put, i ne treba mu slati poverljive podatke.");
  tekst(s, "Iz moje probe i iz zvanične dokumentacije", 0.5, 1.25, 9, 0.3, { fontSize: 13, color: C.accent4 });
  kartica(s, 0.5, 1.65, 2.6, 2.5);
  tekst(s, "EN", 0.7, 1.8, 2.2, 0.75, { fontSize: 30, bold: true, color: C.accent3, valign: "middle" });
  tekst(s, "Usred rada prešao na engleski", 0.7, 2.65, 2.2, 0.6, { fontSize: 15, color: C.text2 });
  tekst(s, "Proba 29.11.2026.", 0.7, 3.75, 2.2, 0.25, { fontSize: 11, color: C.accent4 });
  kartica(s, 3.3, 1.65, 6.2, 2.5);
  tekst(s, [
    { text: "ultracode", options: { fontFace: MONO, bold: true, color: C.accent3 } },
    { text: "   /effort ultracode", options: { fontSize: 14, color: C.accent4 } },
  ], 3.5, 1.75, 5.8, 0.45, { fontSize: 22, valign: "middle" });
  tekst(s, "Svaki zadatak postaje workflow sa više agenata (do 16 istovremeno)", 3.5, 2.22, 5.8, 0.3, { fontSize: 14, color: C.text2 });
  tekst(s, "„each request uses more tokens and takes longer than the same request without a workflow“", 3.5, 2.58, 5.8, 0.5, { fontSize: 14, italic: true, color: C.text1 });
  tekst(s, [
    { text: "Na pretplati se limit za sesiju ili nedelju troši brže", options: { bullet: { indent: 12 }, breakLine: true } },
    { text: "Upozorenje za veliki workflow (više od 25 agenata ili 1,5 miliona tokena) tada se ne prikazuje", options: { bullet: { indent: 12 } } },
  ], 3.5, 3.12, 5.8, 0.62, { fontSize: 13, color: C.text2 });
  tekst(s, "Izvor: code.claude.com/docs/en/workflows, 22.12.2026.", 3.5, 3.8, 5.8, 0.22, { fontSize: 10, color: C.accent4 });
  kartica(s, 0.5, 4.3, 9.0, 0.7, C.text1);
  tekst(s, "Nije besplatan · zavisi od mreže · nije isti svaki put · ne šalji poverljive podatke", 0.75, 4.3, 8.5, 0.7, { fontSize: 16, color: C.background1, valign: "middle" });
}

// ================= 12. Zaključak =================
{
  const s = slajd("Tamni", "Zaključak", "Agent piše kod. Inženjer odlučuje i proverava", "0,5 min",
    "Da zaključim. Agent je pisao kod, ali sam ja odlučio šta se pravi, ispravio plan, pročitao svaku izmenu i proverio testovima. To su tri navike koje nosite odavde: plan pre koda, diff pre prihvatanja, testovi kao dokaz.\n\n" +
    "Sve što ste videli možete da ponovite: repozitorijum je javan, a u README-u su tačne komande i promptovi.\n\n" +
    "Kako agentu trajno reći pravila projekta i šta sme bez pitanja, to je sledeća tema, II-2. Hvala. Pitanja?");
  const n = [["Plan", "pre koda"], ["Diff", "pre prihvatanja"], ["Testovi", "kao dokaz"]];
  n.forEach(([a, b], i) => {
    const x = 0.5 + i * 3.1;
    kartica(s, x, 1.55, 2.8, 1.6, C.text2);
    tekst(s, a, x + 0.25, 1.7, 2.3, 0.7, { fontSize: 32, bold: true, color: C.accent5, valign: "middle" });
    tekst(s, b, x + 0.25, 2.45, 2.3, 0.5, { fontSize: 18, color: C.background1 });
  });
  tekst(s, "Sve se može ponoviti:", 0.5, 3.55, 9.0, 0.3, { fontSize: 13, color: C.accent6 });
  kod(s, "github.com/Stosic7/NSI-LS", 0.5, 3.9, 3.9, 0.55, { fill: { color: C.text2 }, fontSize: 15 });
  tekst(s, "Sledi II-2: memorija, podešavanja i dozvole", 4.9, 3.9, 4.6, 0.55, { fontSize: 16, color: C.background1, valign: "middle" });
}

// ---------- izlaz ----------
(async () => {
  await pres.writeFile({ fileName: IZLAZ });
  if (process.env.APPLY_THEME) {
    const { applyTheme } = require(path.resolve(process.env.APPLY_THEME));
    await applyTheme(IZLAZ, THEME);
  } else {
    console.warn("APPLY_THEME nije zadat: boje teme nisu upisane u fajl.");
  }
  let md = "# Beleške za govor\n\nIsti tekst je u beleškama svakog slajda u PowerPoint-u. Pravi se skriptom `izvor/napravi.js`.\n\n";
  md += "| Slajd | Naslov | Trajanje |\n| --- | --- | --- |\n";
  beleske.forEach((b, i) => (md += `| ${i + 1} | ${b.naslov} | ${b.minuti} |\n`));
  md += "\nUkupno: oko 12,5 minuta govora i 7 minuta demonstracije, uz pola minuta rezerve.\n";
  beleske.forEach((b, i) => (md += `\n## ${i + 1}. ${b.naslov} (${b.minuti})\n\n${b.govor}\n`));
  fs.writeFileSync(BELESKE, md);
  console.log("Napravljeno:", path.basename(IZLAZ), "i", path.basename(BELESKE), "· slajdova:", beleske.length);
})();
