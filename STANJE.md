# STANJE

Radni dnevnik tutorijala **II-1. Claude Code: prvi koraci i osnovni tok rada** (NSI, Luka Stošić, 2374).
Čita se na početku svake sesije, ažurira na kraju.

Poslednja izmena: 11.12.2026.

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
  `pytest.ini`, `.gitignore`, README sa uputstvom za pokretanje. Komit `c38d12c`, tag `pocetak`.
- 28.11. Provereno: instalacija iz `requirements.txt` u praznom okruženju, 12/12 testova prolazi
  (Python 3.14 i 3.12), servis se pokreće i odgovara (201, 422, 200, 204, 404).
- 28.11. README više ne predlaže `git reset --hard pocetak`; probe se rade na privremenoj grani `proba`.

- 28.11. Činjenice o Claude Code-u proverene u aktuelnoj dokumentaciji i upisane u
  `priprema/cinjenice-claude-code.md`, sa oznakom pouzdanosti za svaku (direktno pročitano, pročitao pomoćni
  agent, nepotvrđeno).

- 28.11. Referentno rešenje na grani `referentno-resenje` (komit `ea82e52`): parametri `done` i `search` u
  `GET /tasks`, 7 novih testova, ukupno 19/19. Provereno i obrnuto: bez rešenja 7 novih testova pada.
  Na `main` funkcionalnost ne postoji. Objašnjenje liniju po liniju još nije dato Luki.

- 28.11. PDF „Pravila i teme tutorijala 2026“ pročitan ceo (31 strana, `~/Downloads/Pravila_i_teme_tutorijala_2026.pdf`;
  ne ide u repozitorijum, to je profesorov dokument). Razlike u odnosu na prompt su u odeljku ispod.

- 29.11. Scenario demonstracije i promptovi napisani (`demo/scenario.md`, `demo/promptovi.md`) i jednom isprobani
  pravim Claude Code-om bez interaktivnog prikaza (`claude -p`, verzija 2.1.197) na privremenoj grani, koja je
  posle probe obrisana. Ishod je u odeljku „Ograničenja zabeležena u probama“.

- 29.11. Kompletan README napisan (problem, rešenje, poređenje, mesto u grupi II, Preduslovi i troškovi,
  reprodukovanje sa promptovima, Ograničenja, Upotreba AI-ja, literatura).
- 29.11. Uputstvo iz README-a pređeno doslovno u praznom folderu: kloniranje sa GitHub-a, okruženje,
  `12 passed`, servis (200 na `/health` i `/docs`), grana `proba`, poređenje, vraćanje. Nađena i ispravljena
  jedna greška: u svežem klonu grana rešenja postoji samo kao `origin/referentno-resenje`.
  Nije izvršeno: instalacija Claude Code-a komandom iz dokumentacije (promenila bi Lukinu instalaciju) i
  interaktivni koraci u alatu (isprobani samo bez interaktivnog prikaza, prompt 4 u starijem obliku).

- 29.11. Prezentacija: `prezentacija/claude-code-prvi-koraci.pptx` (12 slajdova, beleške za govor na svakom),
  isti slajdovi u PDF-u i beleške u `prezentacija/beleske.md`. Pravi ih skripta `prezentacija/izvor/napravi.js`.
  Provereno: fajl prolazi proveru ispravnosti, PowerPoint ga otvara bez popravke, PDF je izvezen iz samog
  PowerPoint-a i svaki slajd pregledan na slici (prva verzija je imala pokvarenu tabelu i pomeren tekst u
  poljima sa komandama; ispravljeno). Beleške imaju oko 1040 reči bez demonstracije, što je 9 do 10,5 minuta govora.
- 29.11. Uputstvo za rezervni snimak: `snimak/UPUTSTVO.md`. Komanda za smanjivanje snimka (`avconvert`) nije
  isprobana na pravom snimku. `ffmpeg` na ovom računaru ne radi (nedostaje `libx265` posle ažuriranja Homebrew-a).

- 11.12. Vodič za nastup: `priprema/vodic-za-nastup.pdf` (18 strana; izvor je `.html` pored njega, PDF se pravi
  štampom iz Chrome-a). Sadrži raspored po minutima, pripremu, govor za svaki slajd, demonstraciju sa tačnim
  tasterima i prikazima ekrana, postupak kad nešto krene naopako, pitanja profesora i plan vežbanja.
- 11.12. Ekran alata posmatran u pravoj interaktivnoj sesiji na Lukinom računaru (2.1.197, Fable 5), bez
  odobravanja ijednog upita; repozitorijum netaknut. Nalazi su u `priprema/cinjenice-claude-code.md`, odeljak 13a.
  `demo/`, README i činjenice usklađeni sa tim.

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

- **Grupa II (23.12.):** dodeljene II-1 (Luka), II-2, II-3, II-4 (prijavljena 30.11.), II-5, II-7. Slobodna još II-6 (plugins).
  II-6 po pravilima pakuje ono što naprave II-3 i II-5, pa ako ostane slobodna, ta veza otpada.
- **Grupa III (13.1.):** dodeljena samo III-1 (Codex). Copilot, Cursor i ostali još nemaju izlagača, pa se poređenje
  sa konkurencijom za sada može uskladiti samo za Codex.
- **Grupa I (16.12.):** svih sedam tema dodeljeno. Za nas su bitne I-7 (CLAUDE.md i AGENTS.md) i I-4 (kontekst).

Grupno ćaskanje na Teams-u napravljeno 30.11; kolege su prihvatile repozitorijum kao zajednički primer.
Pozivnice za repozitorijum (uz Lukinu potvrdu): II-2 i II-7 poslate 30.11, II-3 i II-5 poslate 1.12.
II-4 poslata 1.12. Stanje 1.12: svih petoro kolega je pozvano; II-2 prihvatila, ostali još nisu.

Važno: na ličnom repozitorijumu saradnik uvek dobija pravo upisa, pa svako od njih može da pošalje izmene i na
`main`. Dogovor koji treba predložiti grupi: svako radi na svojoj grani (na primer `ii-2-memorija`), a `main` se
ne dira bez dogovora, jer se sa njega pravi grana za demonstraciju II-1.

## Nalazi iz dokumentacije koji menjaju plan

- **Početni režim je sada `auto`** (od v2.1.283), ne ručno odobravanje. Za demonstraciju pregleda izmena kroz diff
  sesija mora biti u `default` (Manual) režimu ili se pri odobravanju plana bira „Yes, manually approve edits“.
- **Izraz „explore → plan → code → commit“ dolazi iz kursa Claude Code 101**, ne sa stranice best-practices
  (ona ga više ne sadrži). Na slajdu citirati kurs.
- **Plan od 200 USD se zove Ultra**; Max je 100 USD (5x Pro), Pro 20 USD, besplatan plan nema Claude Code.
- **Claude Code na ovom računaru je 2.1.197 (npm, Node 20)**, stariji od verzije koju opisuje dokumentacija.
  Ažurirati pre prve probe; u README upisati verziju na kojoj je demonstracija rađena.

## U toku

Stanje 11.12: od 1.12. se ništa nije menjalo. Luka još nije radio probu uživo, nije snimio rezervni snimak i
nije ažurirao alat. Kolege još nisu poslale nijednu izmenu. Cilj „sve gotovo do 15.12.“ više nije realan;
novi raspored vežbanja je u vodiču (odeljak 8) i vodi do 21.12.

- Na Luki: (1) odluka o verziji alata (preporuka: ne ažurirati do posle odbrane; ako ažurira, odmah, pa da
  ponovo proverim ekran); (2) tri probe demonstracije 11. i 12.12. i povratna informacija o pet stvari koje
  nisam mogao da proverim (prelaz Cmd+Tab iz slajdova, pomeranje plana, broj upita u koracima 3 i 4, trajanje);
  (3) snimak do 17.12; (4) objava repozitorijuma i link na Teams do 21.12.
- Na meni posle prve probe: ispravke vodiča, scenarija i slajdova; dopuna „Ograničenja“; završno objašnjenje
  svega; probne odbrane; završna provera pred objavu.

Poznate neusklađenosti koje treba rešiti pre objave:
- Beleške slajda 7 u `.pptx` i u `prezentacija/beleske.md` kažu „moram da pređem u Manual“; na verziji 2.1.197
  sesija već počinje u ručnom režimu. U vodiču je ispravljen tekst. Uskladiti pri sledećem pravljenju slajdova.
- Slajd 7 za ručni režim prikazuje `manual mode on`; na 2.1.197 statusna linija u tom režimu nema naziv.
- U vodiču piše da su cene proverene „28.11. i ponovo pred odbranu“; ponovna provera još nije urađena (plan: 20.12.).

## Proveriti pre objave repozitorijuma

README sada sadrži tvrdnje koje moraju biti tačne na dan objave:

- „Upotreba AI-ja“: uloge u tabeli i rečenica o pitanjima kroz koja je Luka prolazio. Dopuniti onim što bude
  rađeno do kraja (prezentacija, snimak) i Lukinim stvarnim udelom.
- „Ograničenja“: dodati slučajeve iz proba uživo.
- „Preduslovi i troškovi“: ponoviti proveru cena 20.12. i promeniti datum; upisati verziju Claude Code-a
  na kojoj je rađena završna proba; odlučiti da li se besplatna varijanta (Ollama) isprobava.
- „Struktura repozitorijuma“: skinuti oznaku „(u pripremi)“ kad `prezentacija/` i `snimak/` postoje.
- Promptovi u README-u i u `demo/promptovi.md` moraju biti isti od slova do slova.
- Slajdovi: datum i verzija na slajdu 11, cena na slajdu 5, adresa repozitorijuma na slajdu 12, i rečenica
  „repozitorijum je javan“ u beleškama slajda 12 (tačna tek posle objave). Posle svake izmene skripte ponovo
  izvesti PDF iz PowerPoint-a.
- `snimak/`: snimak postoji, staje u ograničenje GitHub-a i nalazi se i lokalno na laptopu.
- Odlučiti da li `STANJE.md` i `priprema/` ostaju u javnom repozitorijumu i da li je adresa u komitovima u redu.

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
- **Bez pitanja i objašnjavanja usput** (Lukina odluka, 29.11., zamenjuje ranija pravila o učenju): prvo se
  završava ceo projekat, a detaljno objašnjenje koda, alata i prezentacije ide na kraju, pred probne odbrane.
  Građa za to objašnjenje skuplja se u `priprema/pitanja-profesora.md`.
- **Ispravka plana u demonstraciji je unapred pripremljena, ali nije lažna:** prvi prompt namerno ne pominje dva
  granična slučaja (neispravan `done`, pretraga po opisu), pa ih Luka dodaje kao ispravku. U probi 29.11. plan
  ih zaista nije imao.
- **Dugi promptovi se lepe iz `demo/promptovi.md`**, ne kucaju se: kucanje bi potrošilo oko minut od sedam.
- **Komitovi bez reda `Co-Authored-By`** (Lukina odluka, 30.11.): red je uklonjen iz svih 16 postojećih komitova
  (istorija prepisana i poslata prinudno; fajlovi, autori, datumi i naslovi nepromenjeni; sve oznake komitova
  su nove) i ubuduće se ne dodaje. Upotreba AI-ja je i dalje navedena u README-u, kako pravila traže.
  Rezervna kopija stare istorije: `~/Faks/NSI-LS-rezerva-pre-prepisivanja-2026-11-30.bundle` (van repozitorijuma).
  Komit koji agent napravi na demonstraciji i dalje će imati taj red; to je podrazumevano ponašanje alata.
- **Alat se pokreće uživo, na početku demonstracije** (izmena 11.12; ranije je bio pokrenut u pripremi):
  pokretanje je deo teme „prvi koraci“ i traje oko 5 sekundi.
- **Nastup na preslikanom ekranu (Mirror), sa odštampanim vodičem**, umesto prikaza za govornika: na laptopu se
  vidi isto što i na platnu, što je važnije za demonstraciju od beleški na ekranu.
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
3. ~~Zajednički projekat grupe II~~ rešeno 30.11: grupa koristi ovaj repozitorijum. Otvoreno: pravilo o granama (vidi „Sastav grupa“).
4. Ime i vidljivost repozitorijuma: ostaje `NSI-LS`? Kada postaje javan?
5. Da li `STANJE.md` i `priprema/` (pitanja profesora) ostaju u javnom repozitorijumu.
6. ~~Prvo slanje na GitHub~~ urađeno 28.11. uz Lukinu potvrdu: `main` (do `9ab49fe`), `referentno-resenje`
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

### Proba 1: 29.11.2026, bez interaktivnog prikaza (`claude -p`), Claude Code 2.1.197, model Claude Opus 4.8

Promptovi iz `demo/promptovi.md`, redom. Trajanje rada agenta: istraži 36 s, plan 44 s, ispravka plana 13 s,
implementacija 48 s, komit 27 s; ukupno oko 2 min 50 s, bez mog čitanja i odobravanja.

Ishod: kod u `app/storage.py` i `app/main.py` gotovo isti kao referentno rešenje (uz `is not None`), 8 novih
testova, 20/20 prolazi kad ih pokrenem sam. README nije diran. Menjana su tačno tri fajla.

Šta je agent uradio pogrešno ili drugačije:

1. **Pogrešno je prebrojao testove.** Tri puta je napisao da postoji 13 testova; ima ih 12.
2. **Poruka komita je ostala bez naših slova.** U odgovoru ju je prikazao sa č, ć, š, ž, a u stvarnom komitu piše
   „zavrsene“, „vraca“, „sadrzi“. Vidi se tek u `git log`. Prompt 4 je zato dopunjen zahtevom za ta slova;
   dopuna još nije isprobana.
3. **Usred rada je prešao na engleski.** Na promptove na srpskom odgovarao je srpski, ali je izveštaj posle
   implementacije napisao na engleskom.
4. **Napisao je 8 testova, a ne 7**, i dao im drugačija imena (`test_list_tasks_...`). Dodao je test da se bez
   parametara vraća sve. To nije greška, ali rezultat nije isti od probe do probe.
5. **Prvi plan nije imao granične slučajeve** (neispravan `done`, pretraga po opisu) dok nisu traženi.

Šta nije greška alata, nego načina probe: bez interaktivnog prikaza nema ko da odobri pokretanje testova, pa ih
agent nije pokrenuo. To je sam i prijavio, dva puta, umesto da tvrdi da prolaze. Odobravanje plana je u probi
bilo rečenica („Plan je odobren“), a uživo je izbor iz menija.

Još nije provereno: izgled diff-a i upita za dozvole, broj pritisaka Shift+Tab, `/diff`, ukupno trajanje sa
govorom. To može samo proba uživo.
