# II-4. Subagenti i agentni timovi: paralelni rad

Tutorijal **II-4** za predmet Napredno softversko inženjerstvo (2026/27), grupa II: Claude Code.
Aleksandar Filipović, 2444. Odbrana: 23.12.2026, četvrta tema u terminu.

Na zajedničkom projektu grupe II (mali REST servis za listu zadataka, FastAPI + pytest) pokazujem kako glavni
agent prepušta pregled koda i pisanje testova dvama specijalizovanim subagentima, i merim koliko to utiče
na kontekst glavnog agenta. Ovaj dokument zamenjuje seminarski rad i služi kao uputstvo po kome svako može
da ponovi demonstraciju.

Sadržaj: [Problem](#problem) · [Rešenje](#rešenje-subagenti) · [Agentni timovi](#agentni-timovi) ·
[Podela posla u timu](#veza-sa-podelom-posla-u-timu) · [Poređenje](#poređenje-sa-drugim-rešenjima) ·
[Mesto u grupi II](#mesto-teme-u-grupi-ii) · [Preduslovi i troškovi](#preduslovi-i-troškovi) ·
[Reprodukovanje](#reprodukovanje-korak-po-korak) · [Rezultati](#rezultati-sa-i-bez-subagenata) ·
[Ograničenja](#ograničenja) · [Upotreba AI-ja](#upotreba-ai-ja) · [Literatura](#literatura)

## Problem

Kada jedan agent radi sve, sve završava u jednom kontekstnom prozoru: kod koji je pročitao, diff koji je
napravio, ceo ispis testova, razmišljanje o pregledu. Kontekst je ograničen, a što je pun, model lošije prati
ono što je bitno i sesija se ranije sažima (compact).

Drugi problem su uloge. Isti agent koji je napisao kod treba i da ga pregleda i da ga testira. To je kao da
programer sam sebi radi code review: vidi ono što je hteo da napiše, a ne ono što je napisao. Uputstva za
sve tri uloge stoje u istom kontekstu i mešaju se.

## Rešenje: subagenti

Subagent je poseban agent koga glavni agent poziva za jedan zadatak. Radi u **sopstvenom kontekstnom
prozoru**, sa sopstvenim uputstvom (system prompt) i ograničenim skupom alata. Glavnom agentu vraća **samo
sažetak** rezultata; sve što je subagent usput pročitao i pokrenuo ostaje u njegovom kontekstu.

| Karakteristika | Šta rešava |
| --- | --- |
| Izolovan kontekst | glavni agent ne nosi diff, ispis testova i čitanje fajlova svakog pomoćnog zadatka |
| Specijalizovano uputstvo | svaka uloga ima svoja pravila; ne mešaju se sa ostalima |
| Ograničeni alati (`tools`) | revizor nema `Edit` ni `Write`, pa ne može da „popravi“ ono što pregleda |
| Izbor modela (`model`) | rutinski posao može da radi jeftiniji model |
| Opis (`description`) | glavni agent sam odlučuje kada da delegira; „PROAKTIVNO“ u opisu to podstiče |
| Paralelno izvršavanje | više subagenata može da radi istovremeno, u pozadini |

Subagent je Markdown fajl sa YAML zaglavljem. Projektni subagenti su u `.claude/agents/`, lični u
`~/.claude/agents/`. Obavezna polja su samo `name` i `description`.

Subagenti u ovom tutorijalu:

| Fajl | Uloga | Alati | Šta sme |
| --- | --- | --- | --- |
| [`.claude/agents/code-reviewer.md`](../.claude/agents/code-reviewer.md) | revizor koda | Read, Grep, Glob, Bash | samo čita i prijavljuje |
| [`.claude/agents/test-writer.md`](../.claude/agents/test-writer.md) | pisac testova | Read, Grep, Glob, Edit, Write, Bash | menja samo `tests/`, kod aplikacije ne dira |

Oba koriste `model: sonnet`, da ne troše limit skupljeg modela glavnog agenta.

Kako se poziva:

- **Automatski.** Glavni agent čita `description` svih subagenata i sam delegira kad zadatak odgovara.
- **Imenom u promptu.** „Pregled delegiraj subagentu code-reviewer.“
- **@-pominjanjem.** `@agent-code-reviewer pregledaj izmene`.

### Kada subagenti imaju smisla, a kada ne

Imaju smisla za posao koji proizvodi mnogo izlaza koji glavnom agentu ne treba (pretraga, pokretanje testova,
pregled), za posao sa drugačijim dozvolama (revizor koji ne sme da menja fajlove) i za samostalne zadatke čiji
je rezultat sažetak.

Nemaju smisla za brze izmene, za česta pitanja i odgovore sa programerom i za korake koji dele mnogo
konteksta: subagent počinje od nule, ne vidi razgovor, pa mu glavni agent sve mora napisati u zadatku. Svaki
subagent troši i sopstvene tokene.

**Subagent ili veština (skill, tema II-3)?** Veština je uputstvo koje se učitava u **isti** kontekst glavnog
agenta kada zatreba. Subagent je **drugi** agent sa sopstvenim kontekstom. Ako treba znanje („kako kod nas
izgleda endpoint“), to je veština; ako treba izdvojen posao sa sažetkom („pregledaj i javi“), to je subagent.

## Agentni timovi

Agentni tim (agent teams) je više Claude Code instanci koje rade zajedno: jedna sesija je vođa tima (lead),
ostale su članovi (teammates). Za razliku od subagenata:

| | Subagenti | Agentni tim |
| --- | --- | --- |
| Komunikacija | rezultat se vraća samo glavnom agentu | članovi šalju poruke jedni drugima i vođi |
| Koordinacija | glavni agent upravlja svim poslom | zajednička lista zadataka, članovi sami uzimaju zadatke |
| Trošak tokena | manji | znatno veći; raste sa brojem članova |
| Status | stabilna funkcija | eksperimentalna, isključena podrazumevano |

Uključuje se promenljivom okruženja `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` i radi samo u interaktivnoj
sesiji (ne sa `claude -p`). Tim se pravi prirodnim jezikom, npr. „Napravi tim od tri člana: …“. Dokumentacija
ga preporučuje za istraživanje i pregled iz više uglova, nove nezavisne module i traženje greške sa više
hipoteza; za sekvencijalne zadatke i izmene istog fajla bolji su subagenti ili jedna sesija.

Agentni tim nisam uključio u merenja: radi samo u interaktivnoj sesiji, a merenja su rađena sa `claude -p`.
Uputstvo za ručnu probu na ovom projektu je u [demo/agentni-tim.md](demo/agentni-tim.md).

## Veza sa podelom posla u timu

Subagenti preslikavaju ono što tim ljudi već radi:

| U timu ljudi | Sa subagentima |
| --- | --- |
| Programer piše funkcionalnost | glavni agent |
| Drugi programer radi code review | `code-reviewer`, bez prava da menja kod |
| QA / tester piše testove | `test-writer`, menja samo testove |
| Pregled se šalje autoru kao kratak komentar | subagent vraća sažetak, ne ceo svoj rad |
| Odvojene odgovornosti, odvojene dozvole | `tools` i uputstvo svakog subagenta |

Agentni tim je bliži timu koji se sam organizuje oko table sa zadacima: članovi uzimaju zadatke i dogovaraju
se međusobno. To donosi i iste probleme kao kod ljudi: koordinaciju, čekanje i veći trošak.

## Poređenje sa drugim rešenjima

Najbliža alternativa unutar Claude Code-a je veština (II-3), opisana gore. Druga alternativa je ručna podela:
posebna sesija za pregled (`/clear`, pa nov prompt), što daje čist kontekst, ali bez automatskog delegiranja i
bez ograničenja alata. Druge agente (teme grupe III) nisam isprobao, pa ih ovde ne poredim.

## Mesto teme u grupi II

Sve teme grupe II rade na istom repozitorijumu, svaka na svojoj grani.

| Tema | Šta pokriva | Veza sa ovom temom |
| --- | --- | --- |
| II-1 | osnovni tok rada | subagenti se uklapaju u korake „implementiraj“ i „proveri“ |
| II-2 | CLAUDE.md, podešavanja, dozvole | subagent dobija CLAUDE.md projekta; dozvole glavne sesije važe i za njega |
| II-3 | veštine (skills) | veština radi u istom kontekstu, subagent u svom (vidi gore) |
| **II-4 (ova)** | subagenti i agentni timovi | |
| II-5 | hooks | hook može da proveri rad subagenta; agentni timovi imaju i svoje događaje |
| II-6 | plugins | plugin može da spakuje i subagente iz ove teme |
| II-7 | Agent SDK | ista petlja agenta, sa subagentima, u sopstvenoj aplikaciji |

## Preduslovi i troškovi

**Datum provere uslova: 22.12.2026.** (prva provera 13.12.2026)

| Šta | Potrebno |
| --- | --- |
| Računar | običan laptop; Linux, macOS ili Windows; internet |
| Softver | Python 3.10+, git, Claude Code (merenja na verziji 2.1.322; 22.12.2026 instalirana 2.1.355) |
| Nalog | Claude plan Pro ili viši, ili API ključ. Besplatan claude.ai plan ne uključuje Claude Code |

| Varijanta | Cena | Napomena |
| --- | --- | --- |
| Claude Pro | 20 USD mesečno | ovaj plan sam koristio; dovoljan za demonstraciju i četiri merenja |
| Claude Max | 100 USD mesečno | veći limiti |

Besplatna varijanta po pravilima predmeta za ovu temu nije realna: paralelni agenti brzo troše limit.
Procenjeni trošak ponavljanja: 20 USD za jedan mesec plana Pro, ili ništa ako plan već postoji. Jedno
izvođenje demonstracije troši tokene glavnog agenta i oba subagenta; izmereno u odeljku
[Rezultati](#rezultati-sa-i-bez-subagenata).

## Reprodukovanje korak po korak

### 1. Projekat

```bash
git clone https://github.com/Stosic7/NSI-LS.git
cd NSI-LS
git switch ii-4-subagenti
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Očekivano: `12 passed`. Instalacija Claude Code-a i prijava su opisane u README-u teme II-1 (grana `main`).

### 2. Provera da su subagenti tu

```bash
ls .claude/agents
```

Treba da ispiše `code-reviewer.md` i `test-writer.md`. U sesiji, `@agent-` ponudi oba imena.

### 3. Demonstracija

Privremena grana, da `ii-4-subagenti` ostane netaknuta:

```bash
git switch -c proba-ii4
claude
```

Prompt (isti je u [demo/promptovi.md](demo/promptovi.md)):

```text
Dodaj endpoint GET /tasks/stats koji vraća broj zadataka u obliku {"total": 3, "done": 1, "open": 2}. Logiku stavi u TaskStorage u app/storage.py, a u app/main.py samo endpoint. README.md i postojeće testove ne menjaj. Ne komituj. Kad završiš implementaciju, pregled izmena delegiraj subagentu code-reviewer, a pisanje i pokretanje testova subagentu test-writer. Ako neko od njih nađe grešku u kodu, ispravi je i ponovo pokreni testove sa python -m pytest -q. Na kraju mi daj kratak izveštaj: šta je urađeno, šta je pregled našao, rezultat testova.
```

Zatim:

```text
/context
```

Prikazuje koliki deo kontekstnog prozora glavnog agenta je zauzet. Za poređenje, isti zadatak bez
subagenata: nova sesija (`/clear`, ili nova grana i nov `claude`), prompt iz
[demo/promptovi.md](demo/promptovi.md) za varijantu bez subagenata, pa opet `/context`.

### 4. Vraćanje na početak

```bash
git restore . && git clean -fd app tests
git switch ii-4-subagenti
git branch -D proba-ii4
```

## Rezultati: sa i bez subagenata

**Merenje: 13.12.2026.** Claude Code 2.1.322 bez interaktivnog prikaza (`claude -p --output-format
stream-json`), plan Pro. Glavni agent Claude Opus 5.5, subagenti Claude Sonnet 5.5 (`model: sonnet`). Svako
izvođenje u svežoj kopiji grane `main`, po jedno izvođenje za svaku varijantu. Kontekst glavnog agenta je zbir
ulaznih tokena njegove poslednje poruke (nov ulaz + keš), isto što pokazuje `/context`.

Od 21.12.2026. podrazumevani model u Claude Code-u je Opus 5.6, a alias `sonnet` pokazuje na Sonnet 5.6.
Merenja su rađena pre toga, na verzijama 5.5. Za isto ponavljanje modeli se fiksiraju punim imenom
(`claude-opus-5-5`, `claude-sonnet-5-5`).

Dva zadatka:

- **Mali:** endpoint `GET /tasks/stats` sa pregledom i testovima (prompt iz
  [demo/promptovi.md](demo/promptovi.md)).
- **Veći:** pregled celog `app/` i testovi za granične slučajeve svih endpoint-a, bez izmene koda.

| Merenje | Mali, bez | Mali, sa | Veći, bez | Veći, sa |
| --- | --- | --- | --- | --- |
| Kontekst glavnog agenta na početku (tokeni) | 35.824 | 39.054 | 35.797 | 39.057 |
| **Kontekst glavnog agenta na kraju (tokeni)** | **52.097** | **55.369** | **63.194** | **63.227** |
| Izlazni tokeni, Opus (glavni agent) | 4.758 | 2.825 | 10.955 | 4.195 |
| Izlazni tokeni, Sonnet (subagenti) | 0 | 3.850 | 0 | 14.181 |
| Najveći kontekst jednog subagenta | | 15.004 | | 24.308 |
| Novi testovi | 5 | 8 | 44 | 66 |
| Testovi posle rada (prošlo) | 17 | 20 | 49 (+7 xfail) | 73 (+5 xfail) |
| Prijavljene greške u kodu | 1 | 0 | 3 | 5 |
| Cena prema cenovniku API-ja (USD) | 0,58 | 0,49 | 0,63 | 0,69 |

Cena je ono što alat sam prijavljuje po cenama API-ja; na planu Pro se ne plaća po tokenu, nego troši limit.

**Šta pokazuje:**

1. **Kontekst glavnog agenta nije manji.** Razlika je ispod jednog procenta. Početni kontekst sa subagentima je
   čak veći za oko 3.000 tokena, jer glavni agent dobija opise subagenata i alat za njihovo pozivanje.
2. **Zašto:** u zapisu varijante „veći, sa“ glavni agent je pre delegiranja sam pročitao ceo `app/`, da bi
   napisao dobar zadatak, u zadatku revizoru unapred naveo sumnju na `null` u PATCH-u, dobio dug izveštaj i na
   kraju sam ponovo pokrenuo `pytest -v`. Projekat ima oko 120 linija koda, pa ni ispis testova nije velik.
   Subagent štedi kontekst glavnog agenta tek kad glavni agent ne radi isti posao i kad je izlaz velik.
3. **Promenilo se ko radi.** Na većem zadatku skupi model (Opus) je napisao 62 % manje tokena; posao je radio
   Sonnet. Ukupna cena je ostala slična.
4. **Rezultat je bio bogatiji, ne i pouzdaniji.** Sa subagentima je bilo više testova (66 prema 44) i više
   prijavljenih problema (5 prema 3, od čega su tri ista u obe varijante). Na malom zadatku je, obrnuto, agent
   bez subagenata našao staru grešku koju revizor nije video, jer je revizor gledao samo diff.

Po jedno izvođenje nije statistika; drugo izvođenje istog prompta daje drugačiji broj testova i nalaza.

**Greška nađena usput (postoji na `main`):** `PATCH /tasks/{id}` sa `{"done": null}` (ili `title`, `description`)
vraća 200 i upisuje `null` u zadatak, iako model `Task` traži `bool` i `str`. Provereno ručno 13.12.2026.
Uzrok: `model_dump(exclude_unset=True)` zadržava eksplicitno poslat `null`, a `model_copy` ga ne proverava
(`app/storage.py`).

## Ograničenja

Iz mojih proba 13.12.2026. (odeljak [Rezultati](#rezultati-sa-i-bez-subagenata)):

- **Glavni agent je posao radio dvaput.** Pre delegiranja je sam pročitao sav kod, a na kraju sam ponovo
  pokrenuo testove. Zato kontekst nije bio manji.
- **Zadatak koji napiše glavni agent jači je od uputstva subagenta.** `test-writer` u svom uputstvu ima
  „dodaj testove na kraj `tests/test_tasks.py`“, ali mu je glavni agent u zadatku tražio nov fajl
  (`tests/test_stats.py`), i subagent je poslušao zadatak.
- **Revizor vidi samo ono što dobije.** Na malom zadatku je pregledao samo diff i nije video staru grešku sa
  `null` u PATCH-u; agent bez subagenata ju je našao.
- **Glavni agent može da „pokvari“ nezavisan pregled.** Na većem zadatku je u zadatku revizoru unapred naveo
  šta da traži, pa revizor nije nezavisno video tu grešku, nego ju je potvrdio.
- **Netačna tvrdnja bez subagenata.** Agent bez subagenata je za paket `httpx2` u `requirements.txt` napisao da
  liči na grešku u kucanju i da je `httpx` „već instaliran“. U okruženju postoji samo `httpx2` (zvanični
  naslednik, `github.com/pydantic/httpx2`), a `httpx` nije instaliran.
- **Delegiranje je bilo u pozadini.** Glavni agent je pokrenuo oba subagenta u pozadini i čekao njihove
  izveštaje; u interaktivnoj sesiji se to vidi kao dva pokrenuta agenta.

Opšta ograničenja:

- **Subagent ne vidi razgovor.** Počinje od nule; sve što treba da zna mora biti u zadatku koji mu glavni
  agent napiše ili u njegovom uputstvu.
- **Ukupno se troši više tokena,** iako glavni agent troši manje: svaki subagent čita projekat iznova.
- **„Samo čita“ je dogovor, ne brava.** Revizor ima `Bash`, a Bash može i da menja fajlove. Pravu zabranu daju
  dozvole (II-2) ili hook (II-5).
- **Agentni timovi su eksperimentalni**, ne rade bez interaktivne sesije i ne mogu da se nastave posle
  `/resume`.
- **Alat se brzo menja.** Na verziji 2.1.322 komanda `/agents` više ne otvara čarobnjak za pravljenje
  subagenata, nego samo podseća da se fajlovi uređuju ručno.

## Upotreba AI-ja

| Šta | Čime | Moja uloga |
| --- | --- | --- |
| Izbor teme, plan rada, prvi nacrt subagenata i README-a | Claude (claude.ai) | zadao sam temu i pravila |
| Prilagođavanje subagenata projektu, README, promptovi, slajdovi, merenja | Claude Code (desktop aplikacija) | odluke o sadržaju, provera |
| Demonstracija na času | Claude Code, uživo | ja zadajem promptove i čitam rezultate |

Sav kod i materijal u ovom folderu sam pregledao i razumem.

## Bezbednost

- U repozitorijumu nema tajni. `.gitignore` isključuje `.env` i lokalna podešavanja alata.
- Agentu ne treba slati poverljive podatke: sve što pročita odlazi modelu, a sa subagentima to radi više
  agenata.

## Struktura

```
.claude/agents/            code-reviewer.md i test-writer.md
ii-4/README.md             ovaj dokument
ii-4/demo/                 promptovi, scenario nastupa, uputstvo za probu agentnog tima
ii-4/merenje/              skripte kojima su dobijeni brojevi iz odeljka Rezultati
ii-4/prezentacija/         slajdovi (.pptx i .pdf), beleške za govor, skripta koja pravi slajdove
ii-4/snimak/               uputstvo za rezervni snimak (snimak još nije napravljen)
```

Merenje se ponavlja skriptom [merenje/pokreni.sh](merenje/pokreni.sh) (uputstvo je u zaglavlju skripte), a
brojevi se čitaju sa `python ii-4/merenje/analiziraj.py merenje-<varijanta>.jsonl`.

## Literatura

- Claude Code, Subagents: https://code.claude.com/docs/en/sub-agents
- Claude Code, Agent teams: https://code.claude.com/docs/en/agent-teams
- A. Osmani, *Beyond Vibe Coding: From Coder to AI-Era Developer*, O'Reilly, 2025, pogl. 10.
- F. P. Brooks, „No Silver Bullet: Essence and Accidents of Software Engineering“, IEEE Computer, 1987.
