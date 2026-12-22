# Claude Agent SDK: sopstveni agent na bazi Claude Code-a

Tutorijal **II-7** za predmet Napredno softversko inženjerstvo (tema: softversko inženjerstvo u eri veštačke
inteligencije). Miljan Mitić, 2389. Odbrana: 23.12.2026.

Pomoću Claude Agent SDK-a pravim **Log detektiva**, agenta koji čita logove REST servisa grupe II, nalazi uzrok
problema i piše izveštaj. Agent koristi istu agentnu petlju kao Claude Code, ali je pokreće moj Python program,
koji sam bira alate, dozvole i pravila. Ovaj dokument je zamena za seminarski rad i uputstvo po kom svako
može da ponovi rezultate.

Ovo je grana `ii-7-agent-sdk` zajedničkog repozitorijuma grupe II (Claude Code). Servis i osnovni rad sa
Claude Code-om opisani su u README-u teme II-1 na grani `main`.

Sadržaj: [Problem](#problem) · [Rešenje](#rešenje-claude-agent-sdk) · [Kako radi Log detektiv](#kako-radi-log-detektiv) ·
[Poređenje](#poređenje) · [Mesto u grupi II](#mesto-teme-u-grupi-ii) · [Preduslovi i troškovi](#preduslovi-i-troškovi) ·
[Reprodukovanje](#reprodukovanje-korak-po-korak) · [Rezultati](#rezultati) · [Ograničenja](#ograničenja) ·
[Upotreba AI-ja](#upotreba-ai-ja) · [Bezbednost](#bezbednost) · [Struktura](#struktura) · [Literatura](#literatura)

## Problem

Claude Code je odličan agent, ali je napravljen za jedan način rada: programer sedi za terminalom, zadaje
zadatke i odobrava korake. Mnogi poslovi u kojima bi agent pomogao ne izgledaju tako:

- **Nema čoveka za tastaturom.** Analiza logova posle pada servisa, noćna provera ili obrada prijava treba da
  se pokrenu iz programa, skripte ili rasporeda, a ne iz ćaskanja.
- **Zadatak nije programiranje.** Agentu ne treba „sve“: ne treba mu da menja fajlove ni da pokreće komande,
  nego da čita, broji i zaključuje.
- **Treba kontrola, ne poverenje.** Ako agent radi sam, program mora unapred da odredi šta sme, koliko sme da
  potroši i gde rezultat završava.

Pisati sopstvenu agentnu petlju od nule (poziv modela, opis alata, izvršavanje, ponavljanje, upravljanje
kontekstom, dozvole) je dosta posla i lako se pogreši. Tu petlju je Anthropic već napisao i proverio u
Claude Code-u.

## Rešenje: Claude Agent SDK

Claude Agent SDK je biblioteka (Python i TypeScript) koja u sopstveni program ugrađuje **istu agentnu petlju
koju koristi Claude Code**. Python paket `claude-agent-sdk` u sebi nosi i sam Claude Code (verzija 0.2.198 nosi
Claude Code 2.1.351), pa ga ne treba posebno instalirati.

Karakteristike koje ga čine rešenjem gornjeg problema, i gde se koriste u ovom projektu:

| Karakteristika | Šta rešava | U ovom projektu |
| --- | --- | --- |
| `query()`: agentna petlja kao poziv funkcije | agent se pokreće iz programa; poruke stižu kako agent radi | `analiziraj()` u `log_detektiv.py` |
| Ugrađeni alati Claude Code-a (Read, Grep, Glob, Edit, Bash…) | čitanje i pretraga fajlova bez pisanja sopstvenih alata | dozvoljeni samo `Read`, `Grep`, `Glob` (opcija `tools`) |
| Sopstveni alati (`@tool` + `create_sdk_mcp_server`) | domensko znanje u obliku funkcije koju model poziva | `sazetak_loga`, `greske_iz_loga` |
| Dozvole (`allowed_tools`, `permission_mode`) | program odlučuje šta prolazi bez pitanja, a šta se odbija | `dontAsk`: sve što nije odobreno odbija se |
| Hooks (npr. `PreToolUse`) | provera u kodu pre svakog poziva alata, nezavisno od modela | `proveri_putanju`: brani `.env`, `.git`, `.venv` i sve van repozitorijuma |
| Izolacija od ličnih podešavanja (`setting_sources=[]`) | ponašanje zavisi samo od programa, ne od CLAUDE.md na računaru | uključeno |
| Ograničenja (`max_turns`, `max_budget_usd`) | agent ne može da radi ni troši beskonačno | 25 koraka, 0,50 USD |
| Rezultat sa cenom i tokenima (`ResultMessage`) | trošak se meri, ne pogađa | upisuje se u svaki izveštaj |

SDK ima i opcije koje ovde ne koristim, a odgovaraju temama kolega: `agents` (subagenti, II-4), `skills`
(II-3), `plugins` (II-6), `sandbox` (izolovano izvršavanje komandi) i nastavak sesije (`resume`). Proverio
sam da postoje u instaliranoj verziji 0.2.198.

## Kako radi Log detektiv

```mermaid
flowchart LR
    P["log_detektiv.py<br/>(moj program)"] -- "prompt + opcije" --> L
    subgraph L["Agentna petlja (Agent SDK = Claude Code)"]
        M["model<br/>claude-sonnet-5-5"] -- "poziv alata" --> H{"hook<br/>proveri_putanju"}
        H -- dozvoljeno --> T["alati:<br/>sazetak_loga, greske_iz_loga<br/>Read, Grep, Glob"]
        H -- odbijeno --> M
        T -- rezultat --> M
    end
    T -. čita .-> F[("agent/logovi/*.log<br/>app/*.py")]
    L -- "izveštaj + cena" --> P
    P -- upisuje --> R[("agent/izvestaji/*.md")]
```

1. Program šalje prompt „Analiziraj log fajl … i napiši izveštaj“ i opcije: sistemski prompt sa postupkom,
   alate, dozvole, hook i budžet.
2. Model sam bira alate. Uobičajen tok je: sažetak loga → greške (500, pa 400) → čitanje fajla na koji
   pokazuje traceback.
3. Pre svakog `Read`/`Grep`/`Glob` poziva SDK zove hook. Hook je obična Python funkcija: model je ne može
   ubediti da propusti `.env`.
4. Kada model završi, program upisuje izveštaj u `agent/izvestaji/`. **Agent sam ništa ne upisuje**: alate za
   pisanje uopšte nema.

### Zašto sopstveni alati

Log ima stotine redova, a svaki traceback desetine. Model bi mogao sve da pročita alatom `Read`, ali bi to
koštalo mnogo tokena i lako bi prevideo bitno. Funkcije u `alati_za_logove.py` u Pythonu, besplatno i uvek
isto, prebroje zahteve po statusu, endpoint-u i klijentu, izdvoje greške sa krajem traceback-a i podele log
na intervale da bi se video **trend trajanja**. Model dobija kratak tekst i rasuđuje nad njim. Ove funkcije ne
znaju ništa o SDK-u, pa se testiraju običnim pytest-om, bez API ključa.

### Servis, logovi i kvarovi

Zajednički servis grupe (FastAPI, tema II-1) nije imao logove, pa sam na svojoj grani dodao:

- `app/logovanje.py`: middleware koji svaki zahtev upisuje kao jedan JSON red (vreme, ID zahteva, metod,
  putanja, status, trajanje, klijent, a kod greške i traceback);
- `app/kvarovi.py`: dva kvara koji se uključuju promenljivom okruženja `NSI_KVAR` i **podrazumevano su
  isključeni**, pa testovi teme II-1 prolaze bez izmena;
- `app/sat.py`: sat koji generator logova može da zameni lažnim.

`agent/generisi_logove.py` pravi tri loga kroz pravi middleware, ali bez pokretanja servera, sa lažnim satom
(15 minuta saobraćaja za sekundu) i fiksnim semenom (isti rezultat svaki put):

| Log | Šta se desilo | Gde je uzrok |
| --- | --- | --- |
| `pad.log` | od 09:06 `PATCH` obrisanog zadatka vraća 500 umesto 404 | servis: `self._tasks[task_id]` umesto `.get()` u `app/storage.py` |
| `usporenje.log` | `GET /tasks` raste od nekoliko ms do 13 s; sve ostalo je brzo | servis: čekanje koje raste sa kvadratom broja zadataka |
| `los_klijent.log` | talas odgovora 422 i 404 | **klijent** `import-skripta/0.9`; servis je ispravan |

Treći scenario je tu namerno: proverava da li agent razlikuje grešku servisa od greške klijenta ili „po
šablonu“ traži grešku u kodu.

## Poređenje

Poređenje je sa temama kolega, u dogovoru sa njima:

| Pristup | Ko piše petlju | Kada je pravi izbor |
| --- | --- | --- |
| Claude Code interaktivno (II-1 do II-6) | Anthropic | programer radi sa agentom i odobrava korake |
| Mini-agent od ~200 linija (I-5) | ja, sve | učenje kako agent radi iznutra; potpuna kontrola, ali sve se piše i održava ručno |
| `claude -p` u CI/CD (VIII-3) | Anthropic | jedan zadatak iz komandne linije ili GitHub Action-a, bez sopstvenog koda |
| **Agent SDK (ova tema)** | Anthropic; ja biram alate, dozvole, hooks | agent kao deo sopstvenog programa, sa sopstvenim alatima i obradom rezultata |
| Analiza logova sa MCP pristupom (VIII-7) | zavisi od alata | ista vrsta zadatka; tamo je fokus na održavanju i incidentima, ovde na tome kako se agent pravi |

Druge biblioteke za pravljenje agenata (npr. OpenAI Agents SDK, LangGraph) nisam isprobao, pa ih ne poredim.

## Mesto teme u grupi II

Ovo je poslednja tema u grupi: sve što su kolege pokazale u Claude Code-u ovde se koristi iz programa.

| Tema | Šta pokriva | Kako se pojavljuje ovde |
| --- | --- | --- |
| II-1 | Claude Code, tok rada | isti servis; ista petlja, ali bez terminala |
| II-2 | podešavanja i dozvole | `tools`, `allowed_tools`, `permission_mode="dontAsk"`, `setting_sources=[]` |
| II-3 | Agent Skills | opcija `skills` postoji; ovde nije korišćena |
| II-4 | Subagents | opcija `agents` postoji; ovde nije korišćena |
| II-5 | Hooks | `PreToolUse` hook `proveri_putanju`, napisan kao Python funkcija |
| II-6 | Plugins | opcija `plugins` postoji; ovde nije korišćena |
| **II-7 (ova)** | Agent SDK | sopstveni agent za analizu logova |

## Preduslovi i troškovi

**Datum provere uslova i cena: 18.12.2026.**

| Šta | Potrebno |
| --- | --- |
| Računar | Windows, macOS ili Linux; običan laptop; internet |
| Softver | Python 3.10 ili noviji (korišćen 3.11.0 na Windows-u), git |
| Nalog | Claude Console nalog (platform.claude.com) sa **API ključem i kreditom** |

**Claude Pro pretplata nije dovoljna.** Dokumentacija Agent SDK-a traži prijavu API ključem; pretplatu sam
koristio samo za razvoj. Besplatna varijanta ne postoji.

API se plaća unapred kupljenim kreditom: kredit traje godinu dana od kupovine i ne vraća se. Cena modela
`claude-sonnet-5-5` na dan provere: 2 USD na milion ulaznih tokena, 10 USD na milion izlaznih, 2,50 USD za
upis u keš (5 minuta) i 0,10 USD za čitanje iz keša (zvanična stranica sa cenama).

Izmereni troškovi (cena koju SDK vrati, upisana u podnožje svakog izveštaja):

| Pokretanje | Koraka | Trajanje | Cena |
| --- | --- | --- | --- |
| `pad.log` | 6 | 17 s | 0,0445 USD |
| `usporenje.log` | 8 | 23 s | 0,0478 USD |
| `los_klijent.log` | 4 | 18 s | 0,0257 USD |
| `usporenje.log`, sa trendom trajanja | 8 | 22 s | 0,0493 USD |
| **Ukupno (4 pokretanja)** | | | **0,168 USD** |

Procenjeni trošak ponavljanja: oko **0,04 USD po pokretanju**, pa kredit od 5 USD dostaje za oko sto
pokretanja. Testovi (`pytest`) ne zovu model i ne koštaju ništa. Svako pokretanje je ograničeno na 0,50 USD
(`--budzet`).

## Reprodukovanje korak po korak

Komande su za PowerShell na Windows-u, iz korena repozitorijuma; na macOS/Linux-u umesto
`.venv\Scripts\Activate.ps1` ide `source .venv/bin/activate`.

### 1. Kod i paketi

```powershell
git clone https://github.com/Stosic7/NSI-LS.git
cd NSI-LS
git switch ii-7-agent-sdk
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r agent\requirements.txt
```

Ako PowerShell odbije `Activate.ps1`: `Set-ExecutionPolicy -Scope Process RemoteSigned`, pa ponovo.

### 2. Testovi (besplatno, bez ključa)

```powershell
pytest -q
```

Očekivano: `40 passed` (12 testova teme II-1, 8 za logovanje i generator, 20 za agenta). Jedno upozorenje
dolazi iz paketa FastAPI (`opentelemetry._logs`) i nije u vezi sa ovim kodom.

### 3. API ključ

Na platform.claude.com kupiti kredit i napraviti API ključ. Zatim:

```powershell
Copy-Item agent\.env.example .env
notepad .env
```

U `.env` upisati ključ posle `ANTHROPIC_API_KEY=`. Fajl `.env` je u `.gitignore`; ključ se nikad ne upisuje u
`.env.example`.

### 4. Agent

```powershell
python -m agent.log_detektiv agent/logovi/pad.log
python -m agent.log_detektiv agent/logovi/usporenje.log
python -m agent.log_detektiv agent/logovi/los_klijent.log
```

Na ekranu se vidi svaki korak agenta, npr.:

```
 → sazetak_loga agent/logovi/pad.log
 → greske_iz_loga agent/logovi/pad.log (od 500)
 → Read app/storage.py
 → Read app/main.py
 → greske_iz_loga agent/logovi/pad.log (od 400)

Ishod: success · koraka 6 · cena 0.0445 USD
Izveštaj: agent\izvestaji\pad-20261218-112953.md
```

Opcije: `--model` (podrazumevano `claude-sonnet-5-5`) i `--budzet` u USD (podrazumevano 0,50).

### 5. Logovi ispočetka i pravi servis (nije obavezno)

```powershell
python -m agent.generisi_logove
```

ponovo pravi sva tri loga; zbog fiksnog semena isti su kao u repozitorijumu (osim putanja u traceback-u ako
se pokreće na drugom sistemu).

Servis se može pokrenuti i sa uključenim kvarom, pa agent čita njegov pravi log:

```powershell
$env:NSI_KVAR = "pad"
uvicorn app.main:app
# u drugom terminalu poslati nekoliko zahteva, npr. na http://127.0.0.1:8000/docs
python -m agent.log_detektiv logs/app.log
Remove-Item Env:NSI_KVAR
```

## Rezultati

Sva četiri izveštaja su u [agent/izvestaji/](agent/izvestaji/). Svaku brojku, vreme, ID zahteva i liniju koda iz njih
proverio sam u logovima i kodu.

| Log | Zaključak agenta | Tačno? |
| --- | --- | --- |
| `pad.log` | servis; `KeyError` u `app/storage.py:41`; isti zahtev je pre 09:06 vraćao 404 | da |
| `usporenje.log` | servis; `list_all()` u `app/storage.py`; „raste monotono kroz svih pet intervala“ | da |
| `los_klijent.log` | **klijent** `import-skripta/0.9`; „servis ne treba menjati“; kod nije ni otvarao | da |

Dva zapažanja:

- Agent je razlikovao šta zna od onoga što zaključuje: „sam log ne beleži kada je kvar uključen, pa je to
  zaključak iz koda i vremenskog redosleda“.
- Bolji alat daje jači dokaz. Pre dodavanja trenda trajanja agent je za usporenje napisao „nisam pregledao
  pojedinačne zahteve u sredini loga“; posle je isti model nad istim logom naveo tabelu po intervalima.

## Ograničenja

Šta nije uspelo ili ne treba prihvatiti bez provere. Stavke označene datumom su stvarni slučajevi.

- **Sitne netačnosti u izveštaju (18.12.).** Za `los_klijent.log` agent je napisao da je među pet
  najsporijih zahteva samo jedan neuspešan; alat mu je pokazao tri (još dva sa 404). Za `usporenje.log` je
  procenio „oko 80 zadataka“ (stvarno 82), uz napomenu da je to njegova procena. Izveštaj treba proveriti
  pre nego što se na osnovu njega nešto radi.
- **Kvarovi su obeleženi u kodu (18.12.).** Komentar „KVAR (tema II-7)“ i fajl `app/kvarovi.py` agent
  pročita, pa deo nalaza za `pad` i `usporenje` dolazi iz oznake, a ne samo iz istrage. Ostavljeno je tako
  da bi kod bio razumljiv na odbrani. Scenario „loš klijent“ i hronologija u scenariju „pad“ ne zavise od
  oznake.
- **Alat je ograničavao zaključke (18.12.).** Prvobitno je `greske_iz_loga` prikazivao 5 zapisa, pa je agent
  dva 404 morao da pogađa, a bez trenda je rast trajanja zaključivao posredno. Oba su ispravljena; agent
  vidi onoliko koliko mu alati pokažu.
- **Rezultat nije isti od pokretanja do pokretanja.** Model nije deterministički: redosled alata i tekst
  izveštaja se menjaju. Zato testovi proveravaju alate, hook i podešavanja, a ne tekst izveštaja. Koliko
  često se menja i sam zaključak nisam merio (po jedno pokretanje za `pad` i `los_klijent`, dva za
  `usporenje`).
- **Hook nije izolacija.** Hook proverava putanju koju alat dobije. `Grep` bez putanje pretražuje ceo
  repozitorijum; da li tada preskače `.env` zavisi od samog alata i to nisam proverio. Prava zaštita tajni je
  da se agent pokreće bez njih ili u izolovanom okruženju (opcija `sandbox`, kontejner).
- **Logovi su veštački.** Napravljeni su generatorom, sa tri jasna kvara. U pravom sistemu ima šuma,
  više istovremenih uzroka i logova iz više servisa.
- **Nije besplatno i zavisi od mreže.** Bez API kredita i interneta agent ne radi; zato postoji rezervni
  snimak demonstracije.
- **Alat se brzo menja.** Verzije paketa su zakucane (`agent/requirements.txt`), a cene i uslovi važe za datum
  provere.

## Upotreba AI-ja

| Šta | Čime | Moja uloga |
| --- | --- | --- |
| Plan projekta, izbor scenarija i ograničenja agenta | Claude (aplikacija Claude, model Claude Opus 5.5) | sve odluke: jezik, zadatak agenta, kvarovi, dozvole, struktura repozitorijuma |
| Kod: `app/logovanje.py`, `app/sat.py`, `app/kvarovi.py`, `agent/*.py` | isto | pregled, pokretanje na svom računaru, pitanja o svakom delu |
| Testovi (`tests/test_logovanje.py`, `tests/test_agent.py`) | isto | pokretanje na Windows-u (40/40) |
| Ovaj README i `STANJE.md` | isto | odluke o sadržaju; provera |
| Prezentacija (Claude Slides), scenario, beleške, pitanja i odgovori, uputstvo za snimak | isto | odluke o sadržaju i formatu; proba sa štopericom |
| Provera izveštaja agenta u odnosu na logove | isto (skriptom nad logovima) | čitanje izveštaja i rezultata provere |
| Analiza logova (sam agent) | Claude Agent SDK 0.2.198, model `claude-sonnet-5-5` | pokretanje, plaćanje API kredita |

Pravilo predmeta je „ne prihvataj kod koji ne razumeš“. Ceo kod je napisan da bude čitljiv: komentari su na
srpskom, a svaka odluka je objašnjena u kodu i u [STANJE.md](STANJE.md).

## Bezbednost

- **API ključ je samo u `.env`**, koji git ne prati. U repozitorijumu je samo šablon `agent/.env.example`.
- **Agent samo čita.** Nema alate za pisanje ni za pokretanje komandi; režim `dontAsk` odbija sve što nije
  unapred dozvoljeno; hook brani `.env`, `.git`, `.venv` i sve van repozitorijuma.
- **Sve što agent pročita odlazi modelu.** Pravi logovi mogu da sadrže lične podatke, tokene i lozinke; pre
  slanja ih treba očistiti. Ovde su logovi veštački.
- **Trošak je ograničen** budžetom po pokretanju (`max_budget_usd`) i brojem koraka (`max_turns`).

## Struktura

Grana `ii-7-agent-sdk`. Kod agenta je u `agent/`; izmene u `app/` su male i obeležene. Folderi `demo/`,
`prezentacija/`, `priprema/` i `snimak/` na ovoj grani sadrže materijal teme II-7 (materijal teme II-1 je na
grani `main`).

```
agent/
  log_detektiv.py      agent: opcije SDK-a, sopstveni alati, hook, izveštaj
  alati_za_logove.py   obične funkcije za čitanje logova (sažetak, greške, trend)
  generisi_logove.py   pravi tri primera loga
  logovi/              pad.log, usporenje.log, los_klijent.log
  izvestaji/           izveštaji agenta
  requirements.txt     paketi servisa + claude-agent-sdk, python-dotenv
  .env.example         šablon za API ključ
app/
  logovanje.py, sat.py, kvarovi.py   novo (tema II-7)
  main.py, storage.py                dve linije, odnosno grane sa kvarovima
tests/
  test_logovanje.py, test_agent.py   novo (tema II-7)
demo/            scenario demonstracije: raspored, komande, šta se kaže, šta ako ne uspe
prezentacija/    beleške za govor; slajdovi (.pdf i .pptx, izvoz iz Claude Slides)
priprema/        pitanja i odgovori za odbranu
snimak/          uputstvo za snimanje; rezervni snimak demonstracije
STANJE.md        dnevnik rada i odluke
```

## Literatura

- Claude Agent SDK, pregled: https://platform.claude.com/en/docs/agent-sdk/overview
- Claude Agent SDK, Python referenca: https://code.claude.com/docs/en/agent-sdk/python
- Claude Agent SDK, hooks i dozvole: https://code.claude.com/docs/en/agent-sdk/hooks,
  https://code.claude.com/docs/en/agent-sdk/permissions
- Claude Cookbooks: https://github.com/anthropics/claude-cookbooks
- Anthropic, „Building effective agents“: https://www.anthropic.com/engineering/building-effective-agents
- Cene API-ja: https://platform.claude.com/en/docs/about-claude/pricing
- Plaćanje API-ja (kredit): https://support.claude.com/en/articles/8977456
