// Pravi ii-4/prezentacija/subagenti.pptx i ii-4/prezentacija/beleske.md iz istog izvora.
//
// Pokretanje (potreban je Node.js i paket pptxgenjs):
//   NODE_PATH=/putanja/do/node_modules APPLY_THEME=/putanja/do/apply_theme.js node ii-4/prezentacija/izvor/napravi.js
// Brojevi sa slajda „Rezultati“ čitaju se iz rezultati.json pored ove skripte.
// APPLY_THEME je pomoćna skripta alata kojim je prezentacija pravljena; upisuje boje teme u fajl.

const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const IZLAZ = path.join(__dirname, "..", "subagenti.pptx");
const BELESKE = path.join(__dirname, "..", "beleske.md");
const R = JSON.parse(fs.readFileSync(path.join(__dirname, "rezultati.json"), "utf8"));

const THEME = {
  name: "Delegiranje",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: "17252E", // tekst
    lt1: "FFFFFF",
    dk2: "1F3340", // tamna pozadina
    lt2: "EDF1F3", // svetla kartica
    accent1: "E9A23B", // glavni naglasak: glavni agent
    accent2: "2A9D8F", // subagenti, prolazi
    accent3: "C8553D", // problem, greška
    accent4: "5F6F79", // prigušen tekst
    accent5: "D6E7E4", // svetla tirkizna
    accent6: "F6E3C4", // svetla narandžasta
    hlink: "2A9D8F",
    folHlink: "5F6F79",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Aleksandar Filipović";
pres.title = "II-4. Subagenti i agentni timovi";
const C = pres.SchemeColor;
const notes = [];

// ---------- rasporedi (layouts) ----------
pres.defineSlideMaster({
  title: "NASLOVNI_TAMNI",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.5, w: 8.8, h: 1.2,
      fontSize: 40, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.8, w: 8.8, h: 0.6,
      fontSize: 20, color: C.accent1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SADRZAJ",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75,
      fontSize: 28, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.1, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});

function tekst(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, fontSize: 14, color: C.text1, valign: "top" }, o));
}
function kartica(slide, ime, x, y, w, h, boja) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: ime, x, y, w, h, rectRadius: 0.12,
    fill: { color: boja }, line: { color: boja } });
}
function strelica(slide, ime, x, y, w, h, boja, obrnuto) {
  const o = { objectName: ime, x, y, w, h, line: { color: boja, width: 2 } };
  if (obrnuto) o.line.beginArrowType = "triangle"; else o.line.endArrowType = "triangle";
  slide.addShape(pres.shapes.LINE, o);
}
function sadrzaj(naslov, sekcija) {
  const s = pres.addSlide({ masterName: "SADRZAJ", sectionTitle: sekcija });
  s.addText(naslov, { placeholder: "title" });
  return s;
}
function beleska(slide, naslov, t) {
  slide.addNotes(t);
  notes.push(`## ${notes.length + 1}. ${naslov}\n\n${t}\n`);
}

// ---------- 1. Naslov ----------
pres.addSection({ title: "Uvod" });
let s = pres.addSlide({ masterName: "NASLOVNI_TAMNI", sectionTitle: "Uvod" });
s.addText("Subagenti i agentni timovi", { placeholder: "title" });
s.addText("Paralelni rad u Claude Code-u", { placeholder: "body" });
tekst(s, "II-4  ·  Aleksandar Filipović, 2444  ·  23.12.2026.", { x: 0.6, y: 4.6, w: 6, h: 0.4, fontSize: 14, color: C.accent6 });
// motiv: glavni agent i dva subagenta
kartica(s, "motiv-glavni", 7.2, 0.6, 1.0, 0.5, C.accent1);
kartica(s, "motiv-sub1", 8.5, 0.25, 0.9, 0.42, C.accent2);
kartica(s, "motiv-sub2", 8.5, 1.0, 0.9, 0.42, C.accent2);
beleska(s, "Naslov", "Dobar dan. Ja sam Aleksandar Filipović i govorim o subagentima i agentnim timovima u Claude Code-u: kako glavni agent deli posao na specijalizovane pomoćnike i šta se time dobija.");

// ---------- 2. Mesto u grupi ----------
s = sadrzaj("Gde je ova tema u grupi II", "Uvod");
const teme = [["II-1", "tok rada"], ["II-2", "dozvole"], ["II-3", "veštine"], ["II-4", "subagenti"],
  ["II-5", "hooks"], ["II-6", "plugins"], ["II-7", "Agent SDK"]];
teme.forEach(([oz, opis], i) => {
  const x = 0.5 + i * 1.3, ova = oz === "II-4";
  kartica(s, `tema-${oz}`, x, 1.6, 1.15, 1.3, ova ? C.accent1 : C.background2);
  tekst(s, oz, { x, y: 1.75, w: 1.15, h: 0.45, fontSize: 20, bold: true, align: "center", color: ova ? C.background1 : C.text1 });
  tekst(s, opis, { x, y: 2.3, w: 1.15, h: 0.4, fontSize: 12, align: "center", color: ova ? C.background1 : C.accent4 });
});
tekst(s, "Isti repozitorijum za celu grupu: REST servis za zadatke (FastAPI + pytest, 12 testova). Svaka tema radi na svojoj grani; ova na grani ii-4-subagenti.",
  { x: 0.5, y: 3.4, w: 9.0, h: 0.8, fontSize: 16 });
tekst(s, "II-1 pokazuje jednog agenta kroz ceo tok rada. Ovde isti posao delimo na više agenata.",
  { x: 0.5, y: 4.3, w: 9.0, h: 0.5, fontSize: 14, color: C.accent4, italic: true });
beleska(s, "Mesto u grupi II", "Sve teme grupe II rade na istom malom REST servisu. Luka je u II-1 pokazao osnovni tok rada sa jednim agentom. Ja pokazujem šta se dešava kad se taj posao podeli: pregled koda i testovi idu posebnim agentima. Veštine iz II-3 su srodna tema; razliku ću pokazati za par minuta.");

// ---------- 3. Problem ----------
pres.addSection({ title: "Problem" });
s = sadrzaj("Jedan agent, jedan kontekst, tri uloge", "Problem");
tekst(s, "kontekst glavnog agenta", { x: 0.5, y: 1.2, w: 2.6, h: 0.3, fontSize: 12, color: C.accent4 });
const delovi = [["uputstva i projekat", 0.55, C.background2], ["pročitan kod", 0.6, C.background2], ["diff", 0.5, C.accent6],
  ["ceo ispis testova", 0.8, C.accent6], ["razmišljanje o pregledu", 0.7, C.accent6]];
let y = 4.85;
delovi.forEach(([ime, h, boja], i) => {
  y -= h;
  s.addShape(pres.shapes.RECTANGLE, { objectName: `kontekst-${i}`, x: 0.5, y, w: 2.6, h: h - 0.05, fill: { color: boja }, line: { color: boja } });
  tekst(s, ime, { x: 0.65, y, w: 2.4, h: h - 0.05, fontSize: 12, valign: "middle" });
});
s.addShape(pres.shapes.RECTANGLE, { objectName: "kontekst-okvir", x: 0.45, y: 1.5, w: 2.7, h: 3.4, fill: { type: "none" }, line: { color: C.accent4, width: 1, dashType: "dash" } });
kartica(s, "uloge-okvir", 3.8, 1.5, 5.7, 1.9, C.background2);
tekst(s, "isti agent", { x: 4.0, y: 1.6, w: 3, h: 0.3, fontSize: 12, color: C.accent4 });
[["piše kod", C.accent1], ["pregleda", C.accent3], ["testira", C.accent3]].forEach(([u, b], i) => {
  kartica(s, `uloga-${i}`, 4.0 + i * 1.8, 2.1, 1.6, 0.8, b);
  tekst(s, u, { x: 4.0 + i * 1.8, y: 2.1, w: 1.6, h: 0.8, fontSize: 16, bold: true, align: "center", valign: "middle", color: C.background1 });
});
tekst(s, [
  { text: "Kontekst se puni detaljima koji glavnom poslu ne trebaju.", options: { bullet: true, breakLine: true } },
  { text: "Autor pregleda sopstveni kod: vidi ono što je hteo da napiše.", options: { bullet: true, breakLine: true } },
  { text: "Uputstva za tri uloge se mešaju.", options: { bullet: true } },
], { x: 3.8, y: 3.65, w: 5.7, h: 1.3, fontSize: 15, paraSpaceAfter: 6 });
beleska(s, "Problem", "Kad jedan agent radi sve, sve završava u jednom kontekstu: kod koji je pročitao, diff, ceo ispis testova, razmišljanje o pregledu. Kontekst je ograničen; što je puniji, model lošije prati bitno i sesija se ranije sažima. Drugi problem su uloge: isti agent piše kod, pregleda ga i testira. To je kao da programer sam sebi radi code review.");

// ---------- 4. Rešenje ----------
pres.addSection({ title: "Rešenje" });
s = sadrzaj("Subagent: svoj kontekst, nazad samo sažetak", "Rešenje");
kartica(s, "glavni", 0.5, 2.0, 2.6, 1.5, C.accent1);
tekst(s, "glavni agent", { x: 0.5, y: 2.15, w: 2.6, h: 0.4, fontSize: 18, bold: true, align: "center", color: C.background1 });
tekst(s, "piše kod, odlučuje, dobija izveštaje", { x: 0.65, y: 2.6, w: 2.3, h: 0.7, fontSize: 13, align: "center", color: C.background1 });
[["code-reviewer", "čita diff, pokreće testove, ne menja ništa", 1.25], ["test-writer", "piše testove u tests/, pokreće ih", 3.25]].forEach(([ime, opis, yy], i) => {
  kartica(s, `sub-${i}`, 6.4, yy, 3.1, 1.15, C.accent2);
  tekst(s, ime, { x: 6.55, y: yy + 0.12, w: 2.8, h: 0.35, fontSize: 16, bold: true, color: C.background1 });
  tekst(s, opis, { x: 6.55, y: yy + 0.5, w: 2.8, h: 0.55, fontSize: 12, color: C.background1 });
  strelica(s, `zadatak-${i}`, 3.2, yy + 0.35, 3.1, 0, C.accent4, false);
  strelica(s, `sazetak-${i}`, 3.2, yy + 0.8, 3.1, 0, C.accent2, true);
});
tekst(s, "zadatak", { x: 4.1, y: 1.3, w: 1.4, h: 0.25, fontSize: 11, color: C.accent4, align: "center" });
tekst(s, "sažetak", { x: 4.1, y: 2.1, w: 1.4, h: 0.25, fontSize: 11, color: C.accent2, bold: true, align: "center" });
tekst(s, "Sve što subagent pročita i pokrene ostaje u njegovom kontekstu. Može ih raditi više paralelno, u pozadini.",
  { x: 0.5, y: 4.65, w: 9.0, h: 0.5, fontSize: 14, color: C.accent4 });
beleska(s, "Rešenje", "Subagent je poseban agent sa svojim kontekstom, svojim uputstvom i ograničenim alatima. Glavni agent mu napiše zadatak; subagent radi i vraća samo sažetak. Diff, ispis testova i fajlovi koje je čitao ostaju kod njega. Glavni agent ostaje čist za ono što je njegov posao.");

// ---------- 5. Fajl subagenta ----------
s = sadrzaj("Ceo subagent je jedan Markdown fajl", "Rešenje");
kartica(s, "kod", 0.5, 1.3, 5.0, 3.0, C.text2);
s.addText([
  { text: "---", options: { breakLine: true } },
  { text: "name: code-reviewer", options: { breakLine: true } },
  { text: "description: Pregleda upravo izmenjen", options: { breakLine: true } },
  { text: "  kod ... Koristi ga PROAKTIVNO", options: { breakLine: true } },
  { text: "  odmah posle svake izmene koda.", options: { breakLine: true } },
  { text: "tools: Read, Grep, Glob, Bash", options: { breakLine: true } },
  { text: "model: sonnet", options: { breakLine: true } },
  { text: "---", options: { breakLine: true } },
  { text: "Ti si iskusan revizor koda ...", options: { color: C.accent6 } },
], { isTextBox: true, x: 0.75, y: 1.5, w: 4.6, h: 3.2, fontFace: "Courier New", fontSize: 13, color: C.background1, valign: "top", margin: 0 });
tekst(s, ".claude/agents/code-reviewer.md", { x: 0.5, y: 4.4, w: 5.0, h: 0.3, fontSize: 11, color: C.accent4 });
[["description", "kada ga glavni agent poziva"], ["tools", "šta sme: bez Edit i Write"], ["model", "koliko košta: jeftiniji model"]].forEach(([pol, opis], i) => {
  const yy = 1.35 + i * 1.2;
  s.addShape(pres.shapes.OVAL, { objectName: `tacka-${i}`, x: 5.9, y: yy + 0.1, w: 0.35, h: 0.35, fill: { color: C.accent2 }, line: { color: C.accent2 } });
  tekst(s, pol, { x: 6.4, y: yy, w: 3.1, h: 0.4, fontSize: 18, bold: true, fontFace: "Courier New" });
  tekst(s, opis, { x: 6.4, y: yy + 0.45, w: 3.1, h: 0.5, fontSize: 14, color: C.accent4 });
});
beleska(s, "Fajl subagenta", "Ovo je ceo subagent: zaglavlje i obično uputstvo. Tri polja su bitna. Description čita glavni agent da odluči kada da ga pozove; reč PROAKTIVNO ga podstiče da to radi sam. Tools: revizor nema Edit ni Write, pa ne može da menja kod koji pregleda. Model: rutinski pregled radi Sonnet, jeftiniji model. Fajl je u .claude/agents, pa ga dobija svako ko klonira repozitorijum.");

// ---------- 6. Kada da, kada ne ----------
s = sadrzaj("Kada subagent ima smisla, a kada ne", "Rešenje");
[["Ima smisla", C.accent5, C.accent2, ["mnogo izlaza koji glavnom ne treba (testovi, pretraga)", "drugačije dozvole (revizor bez pisanja)", "samostalan zadatak, rezultat je sažetak", "više nezavisnih poslova paralelno"]],
 ["Nema smisla", C.accent6, C.accent3, ["brza, mala izmena", "često pitanje-odgovor sa programerom", "koraci koji dele mnogo konteksta", "kada je trošak tokena bitniji od čistog konteksta"]]].forEach(([nasl, pozadina, akcenat, stavke], i) => {
  const x = 0.5 + i * 4.65;
  kartica(s, `kolona-${i}`, x, 1.3, 4.35, 3.6, pozadina);
  tekst(s, nasl, { x: x + 0.3, y: 1.5, w: 3.8, h: 0.45, fontSize: 20, bold: true, color: akcenat });
  tekst(s, stavke.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < stavke.length - 1 } })),
    { x: x + 0.3, y: 2.1, w: 3.8, h: 2.6, fontSize: 15, paraSpaceAfter: 8 });
});
beleska(s, "Kada da, kada ne", "Subagent počinje od nule: ne vidi razgovor, pa mu sve mora pisati u zadatku. Zato se isplati za samostalan posao koji proizvodi mnogo izlaza, kao testovi ili pregled, ili za posao sa drugačijim dozvolama. Za brzu izmenu ili česta pitanja sa programerom samo usporava i troši tokene.");

// ---------- 7. Subagent ili veština ----------
s = sadrzaj("Subagent ili veština (II-3)?", "Rešenje");
[["Veština (skill)", "uputstvo koje se učitava u ISTI kontekst glavnog agenta", "znanje: „kako kod nas izgleda endpoint“", C.accent1],
 ["Subagent", "DRUGI agent, sa svojim kontekstom i alatima", "izdvojen posao: „pregledaj i javi“", C.accent2]].forEach(([nasl, sta, primer, b], i) => {
  const x = 0.5 + i * 4.65;
  kartica(s, `poredjenje-${i}`, x, 1.3, 4.35, 2.7, C.background2);
  s.addShape(pres.shapes.OVAL, { objectName: `ikona-${i}`, x: x + 0.3, y: 1.55, w: 0.45, h: 0.45, fill: { color: b }, line: { color: b } });
  tekst(s, nasl, { x: x + 0.9, y: 1.55, w: 3.2, h: 0.45, fontSize: 20, bold: true, valign: "middle" });
  tekst(s, sta, { x: x + 0.3, y: 2.25, w: 3.8, h: 0.8, fontSize: 15 });
  tekst(s, primer, { x: x + 0.3, y: 3.15, w: 3.8, h: 0.6, fontSize: 14, italic: true, color: C.accent4 });
});
tekst(s, "Pravilo: treba znanje → veština. Treba posao sa sažetkom → subagent.", { x: 0.5, y: 4.35, w: 9.0, h: 0.5, fontSize: 18, bold: true });
beleska(s, "Subagent ili veština", "Nikola je u II-3 pokazao veštine. Razlika: veština se učitava u isti kontekst glavnog agenta, kao dodatno uputstvo. Subagent je drugi agent sa svojim kontekstom. Ako agentu treba znanje, to je veština. Ako treba da neko drugi uradi posao i javi rezultat, to je subagent. Mogu i zajedno: subagent može da učita veštinu.");

// ---------- 8. Demonstracija ----------
pres.addSection({ title: "Demonstracija" });
s = pres.addSlide({ masterName: "NASLOVNI_TAMNI", sectionTitle: "Demonstracija" });
s.addText("Demonstracija", { placeholder: "title" });
s.addText("GET /tasks/stats: glavni agent piše, code-reviewer pregleda, test-writer testira", { placeholder: "body" });
tekst(s, "Na kraju: /context, zauzeće konteksta glavnog agenta", { x: 0.6, y: 4.3, w: 8.8, h: 0.4, fontSize: 16, color: C.accent6 });
beleska(s, "Demonstracija", "Prelazim u terminal. Prompt je u ii-4/demo/promptovi.md. Tražim novi endpoint sa brojem zadataka i kažem da pregled radi code-reviewer, a testove test-writer. Dok radi, pokazujem kako se pojavljuju dva subagenta i šta glavni agent od njih dobija. Na kraju /context. Ako demonstracija ne uspe, puštam snimak.");

// ---------- 9. Rezultati ----------
pres.addSection({ title: "Rezultati" });
const fmt = (n) => (typeof n === "number" ? n.toLocaleString("de-DE") : String(n));
s = sadrzaj(R.naslov, "Rezultati");
// tabela: dva zadatka, bez i sa subagentima
const zaglavlje = ["", "mali, bez", "mali, sa", "veći, bez", "veći, sa"];
const tab = [zaglavlje].concat(R.redovi.map((r) => [r[0], fmt(r[1]), fmt(r[2]), fmt(r[3]), fmt(r[4])]));
s.addTable(tab.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, fontSize: 12,
  color: i === 0 ? C.background1 : C.text1,
  fill: { color: i === 0 ? (j === 0 ? C.text2 : (j % 2 === 1 ? C.accent3 : C.accent2)) : (i === 1 ? C.accent6 : C.background1) } } }))),
  { x: 0.5, y: 1.25, w: 6.0, colW: [2.2, 0.95, 0.95, 0.95, 0.95], rowH: 0.36, border: { type: "solid", pt: 0.5, color: "D5DCE0" } });
kartica(s, "stat", 6.8, 1.25, 2.7, 2.3, C.background2);
tekst(s, R.stat, { x: 6.8, y: 1.4, w: 2.7, h: 1.0, fontSize: 48, bold: true, align: "center", valign: "middle", color: C.accent2 });
tekst(s, R.statOpis, { x: 6.95, y: 2.45, w: 2.4, h: 1.0, fontSize: 13, align: "center", color: C.text1 });
tekst(s, R.napomena, { x: 0.5, y: 3.95, w: 9.0, h: 1.15, fontSize: 12, color: C.accent4 });
beleska(s, "Rezultati", R.beleska);

// ---------- 10. Agentni timovi ----------
pres.addSection({ title: "Agentni timovi" });
s = sadrzaj("Agentni timovi: članovi razgovaraju međusobno", "Agentni timovi");
const tim = [["", "Subagenti", "Agentni tim"], ["komunikacija", "rezultat samo glavnom", "poruke jedni drugima"],
  ["koordinacija", "glavni agent vodi sve", "zajednička lista zadataka"], ["trošak tokena", "manji", "znatno veći"], ["status", "stabilno", "eksperimentalno"]];
s.addTable(tim.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, fontSize: 14,
  color: i === 0 ? C.background1 : C.text1, fill: { color: i === 0 ? (j === 2 ? C.accent1 : j === 1 ? C.accent2 : C.text2) : C.background1 } } }))),
  { x: 0.5, y: 1.3, w: 9.0, colW: [2.2, 3.4, 3.4], rowH: 0.48, border: { type: "solid", pt: 0.5, color: "D5DCE0" } });
kartica(s, "env", 0.5, 4.0, 9.0, 0.55, C.text2);
tekst(s, "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1   ·   samo interaktivna sesija", { x: 0.7, y: 4.0, w: 8.6, h: 0.55, fontSize: 14, fontFace: "Courier New", color: C.background1, valign: "middle" });
tekst(s, "Za istraživanje iz više uglova i nezavisne module. Za sekvencijalan posao i isti fajl: subagenti.", { x: 0.5, y: 4.7, w: 9.0, h: 0.4, fontSize: 13, color: C.accent4 });
beleska(s, "Agentni timovi", "Agentni tim je korak dalje: više punih Claude Code sesija, jedna je vođa. Članovi šalju poruke jedni drugima i uzimaju zadatke sa zajedničke liste. Funkcija je eksperimentalna i uključuje se promenljivom okruženja, radi samo u interaktivnoj sesiji i troši znatno više tokena. Dokumentacija je preporučuje za istraživanje iz više uglova i nezavisne module; za ovakav sekvencijalan posao bolji su subagenti.");

// ---------- 11. Podela posla u timu ----------
s = sadrzaj("Isto kao u timu ljudi", "Agentni timovi");
[["programer piše funkcionalnost", "glavni agent"], ["kolega radi code review", "code-reviewer, bez prava da menja kod"],
 ["tester piše testove", "test-writer, menja samo testove"], ["pregled se vraća kao kratak komentar", "subagent vraća sažetak"]].forEach(([ljudi, agenti], i) => {
  const yy = 1.3 + i * 0.9;
  kartica(s, `ljudi-${i}`, 0.5, yy, 3.9, 0.7, C.accent6);
  tekst(s, ljudi, { x: 0.7, y: yy, w: 3.6, h: 0.7, fontSize: 15, valign: "middle" });
  strelica(s, `veza-${i}`, 4.5, yy + 0.35, 0.9, 0, C.accent4, false);
  kartica(s, `agenti-${i}`, 5.5, yy, 4.0, 0.7, C.accent5);
  tekst(s, agenti, { x: 5.7, y: yy, w: 3.7, h: 0.7, fontSize: 15, valign: "middle" });
});
tekst(s, "Agentni tim je tim koji se sam organizuje oko table sa zadacima, sa istim problemima: koordinacija, čekanje, trošak.",
  { x: 0.5, y: 4.95, w: 8.5, h: 0.4, fontSize: 12, color: C.accent4, italic: true });
beleska(s, "Podela posla u timu", "Tema traži vezu sa podelom posla u timu, i ona je direktna. Subagenti preslikavaju uloge koje tim ljudi već ima: neko piše, neko pregleda, neko testira, i svako ima svoja prava. Agentni tim liči na tim koji se sam organizuje oko table sa zadacima, pa ima i iste probleme kao ljudi.");

// ---------- 12. Ograničenja ----------
pres.addSection({ title: "Zaključak" });
s = sadrzaj("Šta nije radilo i na šta paziti", "Zaključak");
R.ogranicenja.forEach(([nasl, opis], i) => {
  const x = 0.5 + (i % 2) * 4.65, yy = 1.3 + Math.floor(i / 2) * 1.85;
  kartica(s, `ogr-${i}`, x, yy, 4.35, 1.65, C.background2);
  s.addShape(pres.shapes.OVAL, { objectName: `ogr-ikona-${i}`, x: x + 0.25, y: yy + 0.25, w: 0.3, h: 0.3, fill: { color: C.accent3 }, line: { color: C.accent3 } });
  tekst(s, nasl, { x: x + 0.7, y: yy + 0.18, w: 3.5, h: 0.45, fontSize: 16, bold: true, valign: "middle" });
  tekst(s, opis, { x: x + 0.7, y: yy + 0.7, w: 3.5, h: 0.85, fontSize: 13, color: C.accent4 });
});
beleska(s, "Ograničenja", R.ogranicenjaBeleska);

// ---------- 13. Zaključak ----------
s = pres.addSlide({ masterName: "NASLOVNI_TAMNI", sectionTitle: "Zaključak" });
s.addText("Podeli posao, ne kontekst", { placeholder: "title" });
s.addText("Subagent = svoj kontekst, svoja pravila, nazad samo sažetak", { placeholder: "body" });
tekst(s, R.repo, { x: 0.6, y: 4.3, w: 8.8, h: 0.4, fontSize: 14, color: C.accent6 });
beleska(s, "Zaključak", "Zaključak u jednoj rečenici: podeli posao, ne kontekst. Subagent dobija svoj kontekst i svoja pravila, a glavnom agentu vraća samo sažetak. Sve što sam pokazao, sa uputstvom za ponavljanje i izmerenim brojevima, je u repozitorijumu. Hvala; pitanja?");

(async () => {
  await pres.writeFile({ fileName: IZLAZ });
  if (process.env.APPLY_THEME) {
    const { applyTheme } = require(process.env.APPLY_THEME);
    await applyTheme(IZLAZ, THEME);
  }
  fs.writeFileSync(BELESKE, "# Beleške za govor (II-4)\n\nIsti tekst je u beleškama slajdova u subagenti.pptx.\n\n" + notes.join("\n"));
  console.log("napravljeno:", IZLAZ);
})();
