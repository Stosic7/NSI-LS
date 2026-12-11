# Claude Code: prvi koraci i osnovni tok rada

Tutorijal **II-1** za predmet Napredno softversko inženjerstvo (tema: softversko inženjerstvo u eri veštačke
inteligencije). Luka Stošić, 2374. Odbrana: 23.12.2026.

Na malom REST servisu za listu zadataka pokazujem kako se Claude Code instalira i kako se sa njim radi u četiri
koraka: **istraži → isplaniraj → implementiraj → komituj**. Ovaj dokument je zamena za seminarski rad i
uputstvo po kom svako može da ponovi demonstraciju.

Sadržaj: [Problem](#problem) · [Rešenje](#rešenje-claude-code) · [Poređenje](#kratko-poređenje-sa-konkurencijom) ·
[Mesto u grupi II](#mesto-teme-u-grupi-ii) · [Preduslovi i troškovi](#preduslovi-i-troškovi) ·
[Reprodukovanje](#reprodukovanje-korak-po-korak) · [Komande i režimi](#osnovne-komande-i-režimi-rada) ·
[Ograničenja](#ograničenja) · [Upotreba AI-ja](#upotreba-ai-ja) · [Bezbednost](#bezbednost) ·
[Literatura](#literatura)

## Problem

AI asistenti danas pišu kod brzo, ali pisanje koda nikad nije bilo najteži deo posla. Najteže je odlučiti šta
tačno treba napraviti i obezbediti da je napravljeno ispravno, bezbedno i održivo.

Asistent u prozoru za ćaskanje tu pomaže samo delimično:

- **Ne vidi projekat.** Zna samo ono što mu nalepiš, pa predlaže kod koji se ne uklapa u postojeći.
- **Ne može ništa da proveri.** Ne pokreće testove, pa ne zna da li njegov predlog radi.
- **Sav prenos radiš ručno.** Kopiraš kod tamo i poruke o greškama nazad.

Agent koji sam čita fajlove, menja ih i pokreće komande rešava ta tri problema, ali otvara četvrti: ako mu
se sve prepusti, nastaje kod koji niko nije pročitao ni razumeo. Zato alat mora da pruži i kontrolu: da se
izmena vidi pre nego što se prihvati i da se uvek može vratiti.

## Rešenje: Claude Code

Claude Code je agent za programiranje koji radi u terminalu, u folderu projekta. Čita fajlove, menja ih i
pokreće komande, a programer odlučuje šta mu je dozvoljeno. Postoji i kao dodatak za VS Code i JetBrains,
kao desktop aplikacija i u pregledaču.

Karakteristike koje ga čine rešenjem gornjeg problema:

| Karakteristika | Šta rešava |
| --- | --- |
| Sam čita projekat i pretražuje ga | ne mora mu se ništa lepiti; predlozi se uklapaju u postojeći kod |
| Pokreće komande (testove, git) | može sam da proveri svoj rad |
| Režim planiranja | prvo napiše plan i ne dira kod dok plan nije odobren |
| Režimi dozvola | programer bira da li se pita za svaku izmenu ili ne |
| Prikaz izmene (diff) pre prihvatanja | svaka izmena se vidi i može da se odbije |
| Kontrolne tačke i git | urađeno se može vratiti |

Tok rada u četiri koraka koristi te karakteristike redom:

1. **Istraži.** Agent pročita projekat i objasni ga. Ništa se ne menja.
2. **Isplaniraj.** U režimu planiranja agent napiše šta će uraditi. Plan se čita i ispravlja.
3. **Implementiraj.** Agent menja fajlove; svaka izmena se pregleda. Testovi su dokaz da radi.
4. **Komituj.** Izmena se čuva u istoriji projekta sa porukom koja kaže šta je urađeno.

Naziv toka je iz kursa Claude Code 101 („explore → plan → code → commit“).

## Kratko poređenje sa konkurencijom

Ostali agenti su teme kolega iz grupe III, pa je ovde samo pregled dostupnosti. Podaci su iz tabele u
pravilima tutorijala (stanje novembar 2026); za Claude Code sam ih proverio na zvaničnoj stranici 28.11.2026.

| Alat | Besplatno | Plaćeno | Tema |
| --- | --- | --- | --- |
| **Claude Code** | ne; alat je besplatan, ali traži plan ili API ključ | Pro 20 USD mesečno i više | II-1 do II-7 |
| OpenAI Codex | ograničeno, uz besplatan ChatGPT nalog | ChatGPT Plus oko 20 USD mesečno | III-1 |
| GitHub Copilot | Copilot Student za studente; Copilot Free sa malim limitom | Copilot Pro i više | III-2 |
| Cursor | besplatan nivo sa ograničenjima | Pro i više | III-3 |
| Google Antigravity | individualni plan sa nedeljnim limitom | Google AI Pro / Ultra | III-4 |

Šta ova tema ističe kod Claude Code-a: režim planiranja u kom agent ne menja kod, više režima dozvola između
kojih se prelazi jednom prečicom, i isti alat u terminalu i u editoru. Da li i kako to rade drugi alati
pokazuju teme III-1 do III-4, a poređenje po kvalitetu rezultata na istom zadatku je tema III-6. Ovde tih
poređenja nema, jer druge alate nisam isprobao.

## Mesto teme u grupi II

Ovo je prva tema u grupi i pokriva osnovu na koju se ostale nadovezuju. Ostale teme se ovde samo pominju:

| Tema | Šta pokriva | Veza sa ovom temom |
| --- | --- | --- |
| **II-1 (ova)** | instalacija, prijava, komande, režimi, tok rada u četiri koraka | |
| II-2 | CLAUDE.md, podešavanja i dozvole | ovde se režimi dozvola samo prikazuju; kako se trajno podešavaju je II-2 |
| II-3 | Agent Skills | uputstva koja agent učitava po potrebi |
| II-4 | Subagents | podela posla na više agenata |
| II-5 | Hooks | automatske radnje pre i posle izmena |
| II-6 | Plugins | pakovanje svega navedenog za deljenje |
| II-7 | Agent SDK | ista petlja agenta u sopstvenoj aplikaciji |

Projekat u ovom repozitorijumu je mali REST servis sa testovima, kakav pravila predlažu kao zajednički primer
grupe II.

## Preduslovi i troškovi

**Datum provere uslova i cena: 28.11.2026.** Izvori: `code.claude.com/docs/en/setup` i `claude.com/pricing`.

| Šta | Potrebno |
| --- | --- |
| Računar | macOS 13.0+, Windows 10 (1809+) ili Linux; 4 GB RAM; internet |
| Softver | Python 3.10 ili noviji, git |
| Nalog | Claude nalog sa planom Pro, Max, Ultra, Team ili Enterprise, ili API ključ |

Besplatan claude.ai plan **ne uključuje** Claude Code.

| Varijanta | Cena | Napomena |
| --- | --- | --- |
| Claude Pro | 20 USD mesečno | preporučena; dovoljna za ovu demonstraciju |
| Claude Max | 100 USD mesečno | ovu sam koristio; veći limiti, isti alat |
| Claude Ultra | 200 USD mesečno | nije potrebna |
| `ollama launch claude` sa besplatnim Ollama Cloud modelom | 0 USD | **nisam isprobao**; vidi napomenu ispod |

Procenjeni trošak ponavljanja: **20 USD** za jedan mesec plana Pro, ili ništa ako plan već postoji. Jedno
izvođenje demonstracije je mali zadatak: agent radi oko tri minuta. Koliki je to deo limita na planu Pro
nisam merio, jer sam koristio Max.

**Besplatna varijanta.** Prema Ollama dokumentaciji, komanda `ollama launch claude` pokreće Claude Code nad
modelom koji nije Anthropic-ov, lokalnim ili iz Ollama Cloud-a (potreban je Ollama 0.15+ i model koji podržava
alate, sa kontekstom od bar 64 hiljade tokena). Prema pravilima tutorijala, osnovni tok rada se tako može
prikazati, ali uz slabiji kvalitet i limite. Ovu varijantu nisam isprobao, pa ne tvrdim da demonstracija
sa njom prolazi isto.

## Reprodukovanje korak po korak

### 1. Instalacija Claude Code-a

macOS, Linux ili WSL:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Provera (otvoriti nov prozor terminala):

```bash
claude --version
```

Ispisuje broj verzije. Demonstracija je isprobana na verziji 2.1.197.

Prva prijava: pokrenuti `claude` u bilo kom folderu i pratiti uputstva u pregledaču. Za VS Code: u
Extensions potražiti „Claude Code“ (izdavač Anthropic).

### 2. Pokretanje projekta

```bash
git clone https://github.com/Stosic7/NSI-LS.git
cd NSI-LS
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

Očekivan ispis: `12 passed`. Komande su za macOS i Linux; na Windows-u se okruženje aktivira sa
`.venv\Scripts\activate`.

Servis se pokreće ovako:

```bash
uvicorn app.main:app --reload
```

Radi na http://127.0.0.1:8000, a dokumentacija koju pravi FastAPI je na http://127.0.0.1:8000/docs.

| Metod | Putanja | Opis | Odgovor |
| --- | --- | --- | --- |
| GET | `/health` | provera da servis radi | 200 |
| POST | `/tasks` | pravi zadatak | 201; 422 za prazan naslov |
| GET | `/tasks` | vraća sve zadatke | 200 |
| GET | `/tasks/{id}` | vraća jedan zadatak | 200; 404 ako ne postoji |
| PATCH | `/tasks/{id}` | menja poslata polja zadatka | 200; 404 ako ne postoji |
| DELETE | `/tasks/{id}` | briše zadatak | 204; 404 ako ne postoji |

### 3. Demonstracija

Cilj: dodati u `GET /tasks` filtriranje po statusu (`?done=true|false`) i pretragu po naslovu
(`?search=tekst`), sa testovima. Te funkcionalnosti na grani `main` namerno nema; dodaje je agent.

Priprema: privremena grana, da glavna ostane netaknuta.

```bash
git switch main
git switch -c proba
claude
```

Promptovi su i u [demo/promptovi.md](demo/promptovi.md), a šta se pri tom govori u
[demo/scenario.md](demo/scenario.md). Slajdovi su u
[prezentacija/claude-code-prvi-koraci.pdf](prezentacija/claude-code-prvi-koraci.pdf), a rezervni snimak
demonstracije biće u [snimak/](snimak/UPUTSTVO.md).

**Korak 1: istraži**

```text
Objasni mi ukratko ovaj projekat: čemu služi svaki fajl u app/ i tests/ i kojom komandom se pokreću testovi. Ništa ne menjaj.
```

**Korak 2: isplaniraj.** Pritiskati Shift+Tab dok u statusnoj liniji ne piše `plan mode on` (broj pritisaka
zavisi od verzije), pa uneti:

```text
Hoću da GET /tasks dobije dva opciona query parametra:
- done (true ili false): vraća samo završene ili samo nezavršene zadatke;
- search (tekst): vraća zadatke čiji naslov sadrži taj tekst, bez razlike velikih i malih slova.
Parametri mogu da se kombinuju. Bez parametara ponašanje ostaje isto kao sada.
Filtriranje stavi u TaskStorage.list_all u app/storage.py, a u app/main.py samo prosledi parametre.
Testove dodaj u tests/test_tasks.py. Postojeće testove i README.md ne menjaj.
```

Kad se plan pojavi, ne pritiskati Enter (prva opcija odobrava plan u režimu Auto). Izabrati opciju za izmenu
plana, „No, keep planning“ (u verziji 2.1.197 zove se „Tell Claude what to change“), i ispraviti ga:

```text
Dopuni plan sa dva testa: da neispravna vrednost, na primer done=mozda, vraća 422, i da pretraga ne gleda opis (description), samo naslov.
```

**Korak 3: implementiraj.** Izabrati „Yes, manually approve edits“. Svaku izmenu pročitati i prihvatiti.
Zatim samostalno pokrenuti testove i pogledati sve izmene:

```text
! pytest -q
```

```text
/diff
```

Očekivano: tri izmenjena fajla (`app/storage.py`, `app/main.py`, `tests/test_tasks.py`) i oko 20 testova
koji prolaze. Tačan broj novih testova se razlikuje od izvođenja do izvođenja.

**Korak 4: komituj**

```text
Komituj ove izmene. Poruka neka bude na srpskom, latinicom sa slovima č, ć, š, ž, đ: u prvom redu šta je dodato, ispod toga jedna rečenica o tome kako radi.
```

```text
! git log --oneline -3
```

```text
! git diff main --stat
```

### 4. Poređenje sa referentnim rešenjem

Na grani `referentno-resenje` je isto rešenje, unapred urađeno radi poređenja:

```bash
git diff main origin/referentno-resenje -- app tests
```

Rezultat agenta ne mora biti isti od slova do slova. Bitno je tri stvari: da u `list_all` stoji
`if done is not None` (inače `done=false` ne filtrira), da pretraga gleda samo naslov i da stari testovi
nisu menjani.

### 5. Vraćanje na početak

```bash
git switch main
git branch -D proba
```

Ako je na grani `proba` ostalo nekomitovanih izmena, pre toga `git restore .` i `git clean -fd`.

Tag `pocetak` označava stanje projekta pre ikakvog rada sa agentom i služi samo za pregled
(`git show pocetak`). Ne koristiti `git reset --hard pocetak`: to bi sa glavne grane obrisalo sve kasnije
komitove.

## Osnovne komande i režimi rada

Provereno u dokumentaciji 28.11.2026. Potpun spisak sa izvorima je u
[priprema/cinjenice-claude-code.md](priprema/cinjenice-claude-code.md).

| Iz terminala | Šta radi |
| --- | --- |
| `claude` | pokreće sesiju u tekućem folderu |
| `claude "pitanje"` | sesija sa početnim pitanjem |
| `claude -p "pitanje"` | jedan odgovor, pa izlaz (za skripte) |
| `claude -c` | nastavlja poslednji razgovor u ovom folderu |
| `claude --permission-mode plan` | sesija počinje u režimu planiranja |

| U sesiji | Šta radi |
| --- | --- |
| `/help` | spisak komandi |
| `/clear` | nov razgovor, prazan kontekst |
| `/plan` | režim planiranja |
| `/diff` | pregled izmena |
| `/rewind` | vraća kod i razgovor na raniju tačku |
| `/model` | bira model |
| `! komanda` | izvršava komandu u terminalu bez izlaska iz alata |
| `@fajl` | ubacuje fajl u poruku |
| Shift+Tab | menja režim dozvola |
| Esc | prekida agenta; urađeno ostaje |

| Režim dozvola | Šta agent radi bez pitanja |
| --- | --- |
| Manual (`default`) | samo čita |
| Accept edits | čita i menja fajlove |
| Plan | čita i istražuje; kod ne menja |
| Auto | sve, uz pozadinsku proveru bezbednosti |

Od verzije 2.1.283 sesija počinje u režimu Auto. Za pregled svake izmene, kao u ovoj demonstraciji, treba
preći u Manual ili pri odobravanju plana izabrati „Yes, manually approve edits“.

## Ograničenja

Šta alat nije uradio kako treba u mojim probama. Svaka stavka je stvarni slučaj.

**Proba 29.11.2026.** (Claude Code 2.1.197, model Claude Opus 4.8, bez interaktivnog prikaza):

- **Pogrešno je prebrojao testove.** Tri puta je napisao da projekat ima 13 testova. Ima ih 12.
- **Izgubio je naša slova u poruci komita.** U odgovoru je poruku prikazao ispravno, a u stvarni komit
  upisao „zavrsene“, „vraca“, „sadrzi“. Vidi se tek u `git log`. Zato prompt sada izričito traži ta slova.
- **Usred rada je prešao na engleski**, iako su svi promptovi bili na srpskom.
- **Rezultat nije isti od probe do probe.** Napisao je 8 testova sa drugačijim imenima, a referentno rešenje
  ima 7. Kod je ispravan, ali ko očekuje identičan ishod, neće ga dobiti.
- **Prvi plan nije imao granične slučajeve** (neispravan `done`, pretraga po opisu) dok ih nisam tražio.
  Plan je onoliko potpun koliko je zahtev precizan.

Šta je uradio dobro, a moglo je da krene naopako: kada nije dobio dozvolu da pokrene testove, to je i
napisao, umesto da tvrdi da prolaze.

Opšta ograničenja:

- **Nije besplatan.** Bez plana ili API ključa ne radi; besplatna varijanta ide preko drugog modela i nisam
  je isprobao.
- **Zavisi od mreže i limita.** Zato postoji rezervni snimak demonstracije.
- **Kontrolne tačke nisu zamena za git.** Vraćaju izmene koje je agent napravio u fajlovima, ali ne i ono
  što je uradio komandama u terminalu.
- **Alat se brzo menja.** Početni režim rada zavisi od verzije, a tabela cena u pravilima predmeta i zvanična
  stranica već se razlikuju u nazivu plana od 200 USD. Sve tvrdnje ovde važe za datum provere.
- **Odgovornost ostaje na programeru.** Agent ne zna šta je tačno trebalo napraviti; to proverava onaj ko
  čita plan, diff i testove.

## Upotreba AI-ja

Upotreba AI-ja je u ovom tutorijalu i tema i alat. Tačno šta je čime rađeno:

| Šta | Čime | Moja uloga |
| --- | --- | --- |
| Početni projekat (`app/`, `tests/`) | Claude Code (desktop aplikacija, model Claude Fable 5.2) | zadao sam opis servisa i testova |
| Referentno rešenje (grana `referentno-resenje`) | isto | zadao sam funkcionalnost |
| Ovaj README, scenario i promptovi | isto | odluke o sadržaju i formatu |
| Prezentacija i beleške za govor | isto; slajdove pravi skripta `prezentacija/izvor/napravi.js` | izbor formata (PowerPoint) |
| Provera činjenica u dokumentaciji | isto, čitanjem zvaničnih stranica | |
| Proba promptova 29.11. | Claude Code 2.1.197 (model Claude Opus 4.8) | |
| Demonstracija na času | Claude Code, uživo | ja zadajem promptove, čitam plan i izmene |

Kod koji nastaje na demonstraciji agent piše pred publikom; ništa nije pripremljeno unapred na grani na
kojoj se radi. Referentno rešenje stoji na posebnoj grani i služi samo za poređenje.

Pravilo predmeta je „ne prihvataj kod koji ne razumeš“. Pitanja o kodu i alatu kroz koja sam prolazio, sa
odgovorima, su u [priprema/pitanja-profesora.md](priprema/pitanja-profesora.md).

## Bezbednost

- U repozitorijumu nema tajni. Projektu nije potreban nijedan ključ; `.gitignore` ipak isključuje `.env` i
  lokalna podešavanja alata.
- Agentu ne treba slati poverljive podatke: sve što pročita odlazi modelu.
- Agent izvršava komande na računaru. U režimu Manual pita za svaku; opasnije režime koristiti samo u
  projektu koji je pod git-om.

## Struktura repozitorijuma

```
app/            servis: modeli, skladište u memoriji, endpoint-i
tests/          automatski testovi
demo/           scenario demonstracije i tačni promptovi
priprema/       proverene činjenice o alatu, pitanja i odgovori
prezentacija/   slajdovi (.pptx i .pdf), beleške za govor, skripta kojom su slajdovi napravljeni
snimak/         uputstvo za snimanje; rezervni snimak demonstracije (još nije snimljen)
STANJE.md       dnevnik rada
```

Grane: `main` (sve osim rešenja), `referentno-resenje` (rešenje za poređenje).

## Literatura

- Anthropic Academy, Claude Code 101: https://academy.claude.com/courses/claude-code-101
- Claude Code, Quickstart: https://code.claude.com/docs/en/quickstart
- Claude Code, Best practices: https://www.anthropic.com/engineering/claude-code-best-practices
- Claude Code, dokumentacija: https://code.claude.com/docs/en/overview
- Ollama, Claude Code integracija: https://docs.ollama.com/integrations/claude-code
- A. Osmani, *Beyond Vibe Coding: From Coder to AI-Era Developer*, O'Reilly, 2025.
- F. P. Brooks, „No Silver Bullet: Essence and Accidents of Software Engineering“, IEEE Computer, 1987.
