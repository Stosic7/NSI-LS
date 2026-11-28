# STANJE

Radni dnevnik tutorijala **II-1. Claude Code: prvi koraci i osnovni tok rada** (NSI, Luka Stošić, 2374).
Čita se na početku svake sesije, ažurira na kraju.

Poslednja izmena: 28.11.2026.

## Rokovi

| Šta | Kada |
| --- | --- |
| Sve gotovo (cilj, nedelju dana ranije) | uto 15.12.2026. |
| Link ka javnom repozitorijumu na Teams-u (krajnji rok) | uto 22.12.2026. u 9.15 |
| Odbrana (grupa II, prva tema po redu) | sre 23.12.2026. u 9.15 |

## Urađeno

- 28.11. Repozitorijum `Stosic7/NSI-LS` kloniran u `~/Faks/NSI-LS`. Na GitHub-u je bio prazan
  (bez ijednog komita), pa je početni projekat napravljen iznova po opisu.
- 28.11. Početni projekat: `app/` (modeli, skladište, endpoint-i), `tests/` (12 testova), `requirements.txt`,
  `pytest.ini`, `.gitignore`, README sa uputstvom za pokretanje. Komit `8e20a65`, tag `pocetak`.
- 28.11. Provereno: instalacija iz `requirements.txt` u praznom okruženju, 12/12 testova prolazi
  (Python 3.14 i 3.12), servis se pokreće i odgovara (201, 422, 200, 204, 404).
- 28.11. README više ne predlaže `git reset --hard pocetak`; probe se rade na privremenoj grani `proba`.

- 28.11. Činjenice o Claude Code-u proverene u aktuelnoj dokumentaciji i upisane u
  `priprema/cinjenice-claude-code.md`, sa oznakom pouzdanosti za svaku (direktno pročitano, pročitao pomoćni
  agent, nepotvrđeno).

- 28.11. Referentno rešenje na grani `referentno-resenje` (komit `c9926ed`): parametri `done` i `search` u
  `GET /tasks`, 7 novih testova, ukupno 19/19. Provereno i obrnuto: bez rešenja 7 novih testova pada.
  Na `main` funkcionalnost ne postoji. Objašnjenje liniju po liniju još nije dato Luki.

- 28.11. PDF „Pravila i teme tutorijala 2026“ pročitan ceo (31 strana, `~/Downloads/Pravila_i_teme_tutorijala_2026.pdf`;
  ne ide u repozitorijum, to je profesorov dokument). Razlike u odnosu na prompt su u odeljku ispod.

## Šta PDF kaže, a u promptu nije bilo

Suprotnosti sa promptom nema. Dodatno:

1. **Svi koji izlažu u terminu dolaze u 9.15 i ostaju do kraja poslednje odbrane** (termin je do 12.00). Tačka 3.
2. **Link se postavlja kao odgovor na Teams poruku sa rasporedom odbrana**, ne kao nova poruka. Tačka 5.
3. **Poređenje sa konkurencijom je „gde ima smisla“.** Dogovor se traži sa kolegama iz iste grupe; konkurenti
   Claude Code-a su u grupi III, koja izlaže tek 13.1.2027. Usklađivanje sa grupom III je zato poželjno, ne obavezno. Tačka 8.
4. **„Ne šaljite modelima poverljive podatke“** stoji uz pravilo o tajnama. Ide u README i na slajd o ograničenjima. Tačka 13.
5. **Uslove i cene proveriti pri prijavi i ponovo pred odbranu.** Tabela u PDF-u kaže „Max 100–200 USD“;
   na stranici sa cenama 28.11. plan od 200 USD se zove Ultra. U README ide stanje sa stranice, sa datumom. Tačka 12.
6. **Rok za prijavu teme je 7 dana pre odbrane**, za grupu II do 16.12. Sastav grupe II možda neće biti poznat do tada.
7. **Grupa II: „isti primer repozitorijuma (npr. mali REST servis sa testovima)“.** Naš projekat je baš to.
   II-6 pakuje podešavanja iz II-3 i II-5, pa su kolege i međusobno vezane za isti repozitorijum.
8. **Grupa I (16.12.) dogovara zajedničku terminologiju** (token, kontekst, prompt, agent, alat, MCP) „koju će ostali
   koristiti“. I-7 obrađuje CLAUDE.md i AGENTS.md. Vredi otići 16.12. i čuti termine i pitanja profesora.
9. **Osnovna literatura za sve grupe:** A. Osmani, *Beyond Vibe Coding* (O'Reilly, 2025) i F. Brooks, *No Silver Bullet*.
   U promptu ih nije bilo. Verovatan izvor ispitnih pitanja i okvir za slajd „problem“. Knjigu nemam; ne citirati je napamet.
10. PDF je na ćirilici. Pismo za README i slajdove nije propisano; za sada latinica (Lukina odluka ako želi drugačije).

## Sastav grupa (spisak dodeljenih tema v4, nije konačan)

Izvor: `~/Downloads/Dodeljene_teme_2026_v4.pdf`. Imena i brojevi indeksa kolega se ne upisuju u repozitorijum,
jer on postaje javan; u README-u se kolege pominju samo oznakom teme.

- **Grupa II (23.12.):** dodeljene II-1 (Luka), II-2, II-3, II-5, II-7. Slobodne II-4 (subagents) i II-6 (plugins).
  II-6 po pravilima pakuje ono što naprave II-3 i II-5, pa ako ostane slobodna, ta veza otpada.
- **Grupa III (13.1.):** dodeljena samo III-1 (Codex). Copilot, Cursor i ostali još nemaju izlagača, pa se poređenje
  sa konkurencijom za sada može uskladiti samo za Codex.
- **Grupa I (16.12.):** svih sedam tema dodeljeno. Za nas su bitne I-7 (CLAUDE.md i AGENTS.md) i I-4 (kontekst).

Sledeće: Luka piše četvoro kolega iz grupe II i nudi repozitorijum kao zajednički primer (nacrt poruke dat 28.11.).

## Nalazi iz dokumentacije koji menjaju plan

- **Početni režim je sada `auto`** (od v2.1.283), ne ručno odobravanje. Za demonstraciju pregleda izmena kroz diff
  sesija mora biti u `default` (Manual) režimu ili se pri odobravanju plana bira „Yes, manually approve edits“.
- **Izraz „explore → plan → code → commit“ dolazi iz kursa Claude Code 101**, ne sa stranice best-practices
  (ona ga više ne sadrži). Na slajdu citirati kurs.
- **Plan od 200 USD se zove Ultra**; Max je 100 USD (5x Pro), Pro 20 USD, besplatan plan nema Claude Code.
- **Claude Code na ovom računaru je 2.1.197 (npm, Node 20)**, stariji od verzije koju opisuje dokumentacija.
  Ažurirati pre prve probe; u README upisati verziju na kojoj je demonstracija rađena.

## U toku

- Učenje, deo 1 (početni kod) završen 28.11. Slaba mesta za probnu odbranu: čemu služi autouse fixture
  (dva puta nije znao) i šta tačno radi `git reset --hard`. Sledi Lukino pitanje, pa objašnjenje referentnog rešenja.

## Sledi (plan po danima)

| Dan | Posao | Ko |
| --- | --- | --- |
| sub 28.11. | Početni projekat, STANJE.md, plan | Claude ✔ |
| ned 29.11. | Luka šalje PDF sa pravilima i javlja se grupi II (zajednički projekat). Analiza: šta se ocenjuje, šta fali. Učenje: postojeći kod + pitanja | oboje |
| pon 30.11. – uto 1.12. | Referentno rešenje (filter `done`, pretraga `search`) na grani `referentno-resenje`; objašnjenje liniju po liniju; pitanja | Claude, pa Luka |
| sre 2.12. – čet 3.12. | Scenario demonstracije sa tačnim promptovima; bar 3 probe pravim Claude Code-om sa štopericom; beleženje odstupanja za „Ograničenja“ | oboje |
| pet 4.12. – ned 6.12. | Prezentacija (10–12 slajdova) i beleške za govor | Claude, pa Luka |
| pon 7.12. – uto 8.12. | Kompletan README; prolaz uputstva od nule u praznom folderu | Claude |
| sre 9.12. | Kratko poređenje sa konkurencijom (grupa III izlaže tek 13.1, usklađivanje je poželjno, ne obavezno); pitanja profesora dopunjena | oboje |
| čet 10.12. | Uputstvo za snimak; Luka snima rezervni snimak (scenario je do tada zaključan) | Luka |
| pet 11.12. | Prva probna odbrana | oboje |
| sub 12.12. – ned 13.12. | Ispravke slabih mesta posle prve probe | oboje |
| pon 14.12. | Druga probna odbrana | oboje |
| uto 15.12. | Završna provera po kontrolnoj listi. **Sve gotovo.** | Claude |
| sre 16.12. | Odbrane grupe I u 9.15: otići, zapisati terminologiju i pitanja koja profesor postavlja. Istek roka za prijavu tema grupe II | Luka |
| 17.–20.12. | Probe na svaka dva dana; 20.12. ponovna provera dokumentacije i cena (alat se menja) | Luka |
| pon 21.12. | Repozitorijum javan (uz potvrdu); link kao odgovor na Teams poruku sa rasporedom, dan pre krajnjeg roka | Luka |
| sre 23.12. 9.15 | Odbrana | Luka |

Ispit (40 pitanja): plan učenja se pravi kad pitanja stignu.

## Predložena struktura repozitorijuma

```
app/            primer projekta (servis)
tests/          automatski testovi
demo/           scenario demonstracije i tačni promptovi
prezentacija/   slajdovi i beleške za govor
snimak/         uputstvo za snimanje i rezervni snimak (ili link ka njemu)
priprema/       pitanja koja profesor može da postavi, proverene činjenice o alatu
README.md       zamena za seminarski rad
STANJE.md       ovaj fajl
```

Grane: `main` (sve osim rešenja), `referentno-resenje` (rešenje za učenje i poređenje),
`proba` (privremena, briše se posle svake probe).

## Odluke (sa razlogom)

- **Prezentacija je u PowerPoint-u** (Lukina odluka, 28.11.). U `prezentacija/` ide `.pptx` sa beleškama za
  govor i izvezeni PDF, da se slajdovi vide i na GitHub-u.
- **Ponašanje referentnog rešenja:** pretraga je samo po naslovu, bez razlike velikih i malih slova; prazan
  `search` ne filtrira; `done` i `search` zajedno znače „i jedno i drugo“; neispravan `done` vraća 422
  (to radi FastAPI sam). Isto ponašanje treba tražiti u promptu na demonstraciji, da rezultat bude uporediv.
- **Učenje bez ponavljanja** (Lukina odluka, 28.11.): netačan odgovor se kratko ispravi i ide se dalje; nema
  drugog kruga pitanja o istom gradivu. Slaba mesta se beleže ovde i u `priprema/pitanja-profesora.md`.
- **Probe na privremenoj grani `proba`, ne `git reset --hard pocetak`.** Reset bi obrisao kasnije komitove
  (README, prezentaciju). Tag `pocetak` ostaje samo kao oznaka za pregled.
- **`httpx2` umesto `httpx`.** Starlette 1.10 uz `httpx` ispisuje upozorenje o zastarelosti pri svakom
  pokretanju testova. Upozorenje bi smetalo na projektoru i moglo bi da navede agenta da ga „popravlja“
  usred demonstracije. `httpx2` je zvanični naslednik (isti autor, organizacija pydantic).
- **Verzije u `requirements.txt` su zakucane (`==`).** Reprodukovanje mora da da isti rezultat i za mesec dana.
- **Autouse fixture za pražnjenje skladišta.** Važi za svaki test bez navođenja, pa ni testovi koje agent
  dopiše na času ne mogu da zavise od redosleda.
- **Bez `CLAUDE.md` u repozitorijumu za sada.** Memorija je tema II-2; kod mene se samo pominje.
  Preispitati ako grupa usvoji zajednički projekat koji ga ima.
- **Sastav 12 testova je moj izbor** (opis je tražio samo broj): health, create, prazan naslov, prazna lista,
  lista, get, get 404, patch done, patch čuva ostala polja, patch 404, delete, delete 404.

## Otvorena pitanja

Za Luku:
1. ~~PDF sa pravilima~~ stigao i pročitan 28.11.
   Novo: da li Luka ima knjigu *Beyond Vibe Coding* (osnovna literatura za sve grupe).
2. ~~Format prezentacije~~ rešeno: PowerPoint.
3. Da li projekat nudimo grupi II kao zajednički; da li grupa već ima svoj. (Kolege su sada poznate: II-2, II-3, II-5, II-7.)
4. Ime i vidljivost repozitorijuma: ostaje `NSI-LS`? Kada postaje javan?
5. Da li `STANJE.md` i `priprema/` (pitanja profesora) ostaju u javnom repozitorijumu.
6. ~~Prvo slanje na GitHub~~ urađeno 28.11. uz Lukinu potvrdu: `main` (do `187cf18`), `referentno-resenje`
   i tag `pocetak` su u privatnom repozitorijumu. Svako sledeće slanje traži novu potvrdu.
   Napomena: `git push` ovde nema podešen pristup za HTTPS; slanje radi preko postojeće `gh` prijave
   (`git -c 'credential.helper=!gh auth git-credential' push`), ili trajno posle `gh auth setup-git` (Lukina odluka).
7. Ažuriranje Claude Code-a na ovom računaru (prelazak na nativnu instalaciju) pre prve probe.

Tehnička (rešavaju se u probama):
- Privremena grana se pravi od `main`, pa agent pri istraživanju vidi i `demo/` sa promptovima,
  `prezentacija/` i ovaj fajl. Proveriti u probama da li to usporava ili remeti korak „istraži“; ako da,
  razmotriti da se proba pravi od taga `pocetak`.
- Lokalno je Python 3.14; README kaže 3.10+. Provereno na 3.12 i 3.14.
- `ollama` nije instaliran na ovom računaru; besplatna varijanta se može opisati, ali je treba i probati
  pre nego što se u README-u tvrdi da radi.

## Ograničenja zabeležena u probama

(Popunjava se od prve probe: datum, šta je traženo, šta je agent uradio drugačije.)
