# Hooks: automatizacija i zaštitne ograde u Claude Code-u

Tutorijal **II-5** za predmet Napredno softversko inženjerstvo (tema: softversko inženjerstvo u eri veštačke
inteligencije). Sanja Simić, 2373. Odbrana: 23.12.2026.

U ovom radu prikazano je kako se alatu Claude Code dodaju **hook-ovi**, odnosno korisnički definisane shell
komande koje sam program pokreće na tačno određenim mestima u radu agenta. Na primeru malog REST servisa za listu zadataka napravljena
su tri hook-a. Prvi blokira opasne komande (`rm -rf`, `git push --force`), drugi posle svake izmene koda
pokreće formater i linter, a treći traži potvrdu korisnika pre izmene podešavanja samog agenta. Ispravnost
sva tri hook-a proverena je automatskim testovima i probama u stvarnom radu sa alatom.

Ovo je grana `ii-5-hooks` zajedničkog repozitorijuma grupe II (Claude Code). Servis i osnovni rad sa alatom
Claude Code opisani su u README-u teme II-1 na grani `main` [7].

Sadržaj: [Problem](#problem) · [Rešenje](#rešenje-hooks) · [Poređenje](#poređenje-sa-drugim-načinima-kontrole-agenta) ·
[Mesto u grupi II](#mesto-teme-u-grupi-ii) · [Šta je napravljeno](#šta-je-napravljeno) ·
[Preduslovi i troškovi](#preduslovi-i-troškovi) · [Reprodukovanje](#reprodukovanje-korak-po-korak) ·
[Ograničenja](#ograničenja) · [Upotreba AI-ja](#upotreba-ai-ja) · [Bezbednost](#bezbednost) ·
[Struktura repozitorijuma](#struktura-repozitorijuma) · [Literatura](#literatura)

## Problem

Agent kao što je Claude Code samostalno čita fajlove, menja ih i izvršava komande. Programer mu pravila rada
zadaje uputstvima, bilo u samom zahtevu, bilo u fajlu `CLAUDE.md`. Primeri takvih pravila su „posle svake
izmene pokreni formater“ ili „nikada ne koristi `git push --force`“.

Uputstvo, međutim, nije obavezujuće. Claude sadržaj fajla `CLAUDE.md` tretira kao kontekst, a ne kao
podešavanje čije se poštovanje sprovodi [3]. Model uputstvo može da ispuni, da ga preskoči ili da ga tokom
dugog rada izgubi iz vida.

Ovo predstavlja problem za dve vrste radnji:

- **Radnje koje moraju da se izvrše svaki put**, kao što su formatiranje i provera koda posle izmene. Ako
  njihovo izvršavanje zavisi od toga da li će ih se model setiti, one se povremeno neće izvršiti.
- **Radnje koje ne smeju da se izvrše nikada**, kao što su `rm -rf` i `git push --force`. Njihove posledice su
  nepovratne, pa je jedna greška dovoljna da nastane šteta.

Za obe vrste radnji potreban je mehanizam čije dejstvo ne zavisi od odluke modela.

## Rešenje: hooks

Hook je korisnički definisana shell komanda koja se prijavljuje za određeni događaj u radu
agenta [1]. Komanda može biti jednostavna, na primer poziv formatera, ili može pokretati skriptu, kao što je
slučaj sa sva tri hook-a u ovom radu. Postoje i drugi tipovi hook-ova, kao što su slanje HTTP zahteva i
procena pomoću jezičkog modela, ali se oni u ovom radu ne koriste [2].

Hook ne pokreće model, već sam program Claude Code. Svrha hook-ova je deterministička kontrola: određene
radnje se izvršavaju uvek, umesto da se njihovo izvršavanje prepušta odluci jezičkog modela [1]. Zato se
radnja koja mora biti sprečena bez obzira na odluku modela blokira hook-om, a ne uputstvom [3].

### Događaji

Claude Code definiše tridesetak događaja za koje se hook može prijaviti, među kojima su početak sesije, slanje
zahteva, trenutak pre i posle upotrebe alata, završetak odgovora i završetak sesije [2]. U ovom radu koriste se
dva događaja, dok je treći samo opisan.

| Događaj | Kada nastaje | Može da spreči radnju | Upotreba u ovom radu |
| --- | --- | --- | --- |
| **PreToolUse** | pre nego što agent upotrebi alat | da | blokiranje opasnih komandi; potvrda pre izmene foldera `.claude/` |
| **PostToolUse** | posle uspešne upotrebe alata | ne, jer je alat već izvršio radnju | formater i linter |
| **Stop** | kada agent završi odgovor | da, agent tada nastavlja rad | nije realizovan (videti [Ograničenja](#ograničenja)) |

Kada su u pitanju radnje na kraju sesije, potrebno je razlikovati dva događaja. Događaj **Stop**
nastaje posle svakog završenog odgovora agenta, i hook tada može da vrati agenta na posao, na primer dok
testovi ne prolaze. Događaj **SessionEnd** nastaje tek kada se cela sesija zatvori, na primer izlaskom iz
alata ili brisanjem razgovora, i ima vremensko ograničenje od svega jedne i po sekunde [2]. Agent u tom
trenutku više ne radi, pa SessionEnd ne može da služi za proveru i ispravku koda, već samo za kratke
završne radnje.

Kod događaja vezanih za alate, polje `matcher` određuje na koji se alat hook odnosi. Vrednost `Bash`
označava izvršavanje komandi u terminalu, a vrednost `Edit|Write` izmenu i pisanje fajlova, gde znak `|`
znači „ili“ [1].

### Komunikacija između hook-a i agenta

1. Claude Code šalje hook-u podatke u JSON formatu na standardni ulaz. Podaci sadrže naziv događaja, naziv
   alata i ulaz alata. Kod komandi u terminalu tekst komande nalazi se u polju `tool_input.command`, a kod
   izmene fajla putanja fajla nalazi se u polju `tool_input.file_path` [2].
2. Hook odgovara izlaznim kodom [2]:

   | Izlazni kod | Značenje |
   | --- | --- |
   | 0 | uspešno izvršavanje; radnja se nastavlja |
   | 2 | blokirajuća greška: kod događaja koji mogu da blokiraju, radnja se zaustavlja, a tekst koji je hook ispisao na standardni izlaz za greške prosleđuje se agentu |
   | ostali kodovi (npr. 1) | greška u samom hook-u koja ne blokira radnju; radnja se nastavlja |

3. Umesto izlaznog koda, hook može da ispiše odluku u JSON formatu. Kod događaja PreToolUse odluka se
   zadaje poljem `permissionDecision`, sa vrednostima `allow` (dozvoli), `deny` (odbij), `ask` (pitaj
   korisnika) i `defer` (prepusti odluku) [2].

Na treći red tabele treba obratiti posebnu pažnju. Python skripta koja se prekine zbog greške vraća kod 1, pa
opasna komanda u tom slučaju prolazi. Način na koji je ovaj problem rešen opisan je u odeljku
[Šta je napravljeno](#šta-je-napravljeno).

### Mesto upisa hook-a

| Fajl | Važi za | Deli se sa drugima |
| --- | --- | --- |
| `~/.claude/settings.json` | sve projekte jednog korisnika | ne |
| **`.claude/settings.json`** | jedan projekat | **da, nalazi se u git repozitorijumu** |
| `.claude/settings.local.json` | jedan projekat, samo za jednog korisnika | ne |
| podešavanja organizacije | celu organizaciju | da, postavlja ih administrator |
| `hooks/hooks.json` unutar plugin-a | period dok je plugin uključen | da |
| zaglavlje veštine ili subagenta | period dok je veština, odnosno subagent aktivan | da |

U ovom radu koristi se fajl `.claude/settings.json`, tako da hook-ove dobija svako ko klonira granu. Hook-ovi
iz projekta počinju da se izvršavaju tek kada korisnik u dijalogu potvrdi da folderu ukazuje poverenje [2].
Komanda `/hooks` u alatu Claude Code prikazuje sve prijavljene hook-ove.

### Ključne karakteristike

Hook-ovi imaju tri namene: sprovođenje pravila projekta, automatizaciju radnji koje se ponavljaju i
povezivanje alata Claude Code sa alatima koje projekat već koristi [1]. Hook-ovi napravljeni u ovom radu
pokrivaju sve tri namene.

**Sprovođenje pravila.** Hook pokreće program, a ne model, pa se pravilo ne može preskočiti ni zaboraviti [1].
Time je rešen glavni nedostatak „uputstva“. Hook pri tom ne mora samo da zabrani radnju: kod događaja
PreToolUse može da je odbije, da pita korisnika, da je dozvoli ili da ne donese odluku, kada važe uobičajena
pravila dozvola [2]. U ovom radu hook `blokiraj_opasne.py` odbija opasne komande, a hook
`pitaj_za_claude_folder.py` traži potvrdu korisnika pre izmene podešavanja agenta.

**Automatizacija.** Radnja koja mora da se izvrši posle svake izmene više ne zavisi od toga da li će je se
agent setiti. Automatsko formatiranje koda posle izmene jedan je od tipičnih primera upotrebe hook-ova [1], a
u ovom radu to radi hook `formatiraj_i_lintuj.py`.

**Povezivanje sa postojećim alatima.** Logika hook-a piše se kao običan program, pa hook može da pozove bilo
koji alat koji projekat već koristi i da izvrši proveru složeniju od poređenja teksta [4]. U ovom radu hook
za formatiranje poziva alat ruff, a hook za blokiranje razlikuje komandu `rm -rf` od istog teksta navedenog
unutar navodnika.

Ove namene podržava još nekoliko osobina hook-ova:

- Agent od hook-a dobija poruku sa razlogom odbijanja ili sa opisom greške, pa zna šta treba da ispravi [2].
  Hook može agentu i da doda informaciju u kontekst, na primer na početku sesije, ali se ta mogućnost u
  ovom radu ne koristi [1].
- Za isti događaj može biti prijavljeno više hook-ova. Oni se izvršavaju paralelno, a kada donesu različite
  odluke, važi najstroža: odbijanje, zatim prepuštanje odluke, pitanje i na kraju dozvola [1], [2]. Dva
  hook-a iz ovog rada prijavljena su za isti događaj PreToolUse, ali za različite alate, pa se ne sukobljavaju.
- Hook-ovi se upisuju u podešavanja projekta, koja se čuvaju u repozitorijumu [2]. Pravila zato važe za
  svakoga ko radi na projektu, a ne samo za onoga ko ih je napisao.
- Hook je program sa jasno definisanim ulazom i izlazom, pa se njegovo ponašanje može proveriti automatskim
  testovima, bez modela i bez pretplate. U ovom radu tako je provereno ponašanje sva tri hook-a.

## Poređenje sa drugim načinima kontrole agenta

Konkurentska rešenja u ovom radu nisu drugi alati, koji su tema grupe III, već drugi načini postavljanja
granica agentu unutar samog alata Claude Code. Uputstva u fajlu `CLAUDE.md` obrađuju teme I-7 i II-2, a dozvole
i sandbox tema II-2, pa se ovaj odeljak nadovezuje na njih.

| | Uputstvo u `CLAUDE.md` | Pravilo dozvola (npr. zabrana `Bash(rm *)`) | Sandbox | Hook |
| --- | --- | --- | --- | --- |
| Ko sprovodi pravilo | model | Claude Code [4] | operativni sistem [5] | Claude Code, izvršavanjem komande |
| Važi uvek | ne, jer predstavlja kontekst [3] | da | da, za komande u terminalu i programe koje one pokreću [5] | da |
| Sopstvena logika provere | ne postoji | ne, samo obrazac sa `*` | ne, samo granice pisanja i mrežnog pristupa | da |
| Može da obezbedi izvršavanje radnje (npr. formatiranja) | može samo da je zatraži | ne | ne | da, kod događaja PostToolUse |
| Poznata slabost | može biti zanemareno | pravilo `Bash(rm *)` ne prepoznaje `/bin/rm -rf build/` ni `bash -c 'rm -rf build/'` [4] | ne ograničava alate za čitanje i izmenu fajlova i ne predstavlja bezbednosnu granicu [5] | proverava tekst komande, pa i on ima zaobilaznice (videti [Ograničenja](#ograničenja)) |

Iz poređenja sledi da nijedan od ovih mehanizama nije dovoljan sam, kao i da hook nije zamena za dozvole.
Zabrane i dozvole treba sprovoditi sistemom dozvola, jer je filtriranje komandi u samom hook-u samo
približno [2]. PreToolUse hook je, sa druge strane, pravi izbor kada ceo tekst komande treba pregledati
sopstvenom logikom pre njenog izvršavanja [4].

Hook ima dve prednosti koje ostali mehanizmi nemaju. Prvo, može da obezbedi izvršavanje radnje koja mora da se
desi, kao što je formatiranje posle svake izmene. Drugo, može agentu da objasni zašto je radnja odbijena.
Primer razlike: hook iz ovog rada blokira i komandu `/bin/rm -rf`, koju pravilo `Bash(rm *)` propušta, što
potvrđuje test `test_blokira_opasne_komande`. Komandu `bash -c "rm -rf …"` ne prepoznaju ni hook ni pravilo
dozvola, pa je za ograničavanje posledica takvih komandi pouzdaniji sandbox.

### Hook i veština

Hook-ovi se često mešaju sa veštinama (Agent Skills, tema II-3), jer se i jedni i drugi nalaze u folderu
`.claude/` i proširuju rad agenta. Veština je, međutim, uputstvo sa pratećim skriptama i resursima, koje model
učitava onda kada proceni da mu je potrebno. O njenoj upotrebi, dakle, odlučuje model, kao i kod uputstva u
fajlu `CLAUDE.md`, od kog se razlikuje po tome što se ne učitava stalno.

Hook se, nasuprot tome, izvršava uvek kada nastane događaj za koji je prijavljen, bez obzira na odluku modela.
Veština agentu donosi znanje o tome kako da obavi neki posao, a hook garantuje da se određena radnja uvek
izvrši ili da se nikada ne izvrši. Dva mehanizma se mogu i kombinovati: hook upisan u zaglavlje veštine važi
samo dok je ta veština aktivna [2].

## Mesto teme u grupi II

| Tema | Sadržaj | Veza sa ovom temom |
| --- | --- | --- |
| II-1 | instalacija, osnovne komande, tok rada | osnova rada; isti servis i repozitorijum |
| II-2 | `CLAUDE.md`, podešavanja, dozvole, sandbox | glavno poređenje (prethodni odeljak) |
| II-3 | veštine (Agent Skills) | hook može biti upisan u zaglavlje veštine i tada važi dok je veština aktivna [2] |
| II-4 | subagenti | hook može biti upisan u zaglavlje subagenta; postoje i posebni događaji `SubagentStart` i `SubagentStop` [2] |
| **II-5 (ova tema)** | hooks | |
| II-6 | plugin-ovi | hook-ovi iz ove teme pakuju se u plugin, u fajl `hooks/hooks.json` [2] |
| II-7 | Agent SDK | isti događaji dostupni su kao funkcije u programskim jezicima Python i TypeScript [6] |

Na ovoj grani servisu su dodati samo hook-ovi (folder `.claude/`), njihovi testovi, fajl `ruff.toml`, alat ruff
u `requirements.txt`, prezentacija, kontejner za demonstraciju i snimak. Materijal teme II-1 (njena prezentacija,
priprema i scenario demonstracije) uklonjen je sa ove grane i nalazi se na grani `main`. Kod servisa (`app/`) nije
menjan.

## Šta je napravljeno

U okviru rada napravljena su tri hook-a. Svi su prijavljeni u fajlu `.claude/settings.json`, a njihove skripte
nalaze se u folderu `.claude/hooks/`.

| Hook | Događaj i alat | Ishod |
| --- | --- | --- |
| `blokiraj_opasne.py` | PreToolUse, `Bash` | odbija opasne komande |
| `pitaj_za_claude_folder.py` | PreToolUse, `Edit\|Write` | traži potvrdu korisnika pre izmene foldera `.claude/` |
| `formatiraj_i_lintuj.py` | PostToolUse, `Edit\|Write` | sređuje kod i agentu prijavljuje preostale greške |

Prijava prvog hook-a u fajlu `.claude/settings.json` izgleda ovako, a preostala dva prijavljena su na isti način:

```json
{
  "matcher": "Bash",
  "hooks": [
    {
      "type": "command",
      "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/blokiraj_opasne.py",
      "timeout": 10,
      "onFailure": "block"
    }
  ]
}
```

Promenljiva `$CLAUDE_PROJECT_DIR` sadrži putanju foldera u kom je sesija pokrenuta, pa se skripta pronalazi bez
obzira na to u kom podfolderu agent trenutno radi [2]. Značenje polja `timeout` i `onFailure` objašnjeno je u
nastavku.

### Hook za blokiranje opasnih komandi

Hook `blokiraj_opasne.py` pre svake komande u terminalu proverava njen tekst. Komanda se najpre deli na
pojedinačne komande, pri čemu se poštuju navodnici i znakovi koji povezuju komande (`&&`, `;`, `|`, novi red).
Zbog toga se proverava i komanda `rm -rf` u nizu `cd app && rm -rf build`, dok se isti tekst unutar navodnika,
na primer u komandi `echo "rm -rf"`, ne smatra opasnim.

Hook odbija svaki rekurzivni `rm`, sa opcijom `-f` ili bez nje, kao i `git push` sa opcijom `--force`, `-f`
ili granom označenom znakom `+`. Prva verzija hook-a odbijala je samo `rm` sa obe opcije, `-r` i `-f`, ali je
proba pokazala da agent tada može da izabere `rm -r` i obriše folder (videti [Ograničenja](#ograničenja)).
Opcija `--force-with-lease` se propušta, jer odbija slanje ako je neko u međuvremenu poslao nove izmene, pa ne
može da obriše tuđi rad.

Kada odbije komandu, hook vraća izlazni kod 2 i ispisuje razlog koji agent dobija i na osnovu kog prestaje da
pokušava.

### Hook koji traži potvrdu pre izmene podešavanja

Tokom proba je primećeno da agent, kada ga hook blokira, otvara fajl `.claude/settings.json` i nudi da ga sam
„popravi“. Agent, dakle, može da menja upravo ona podešavanja koja ga ograničavaju. Hook
`pitaj_za_claude_folder.py` zato pre svake izmene fajla proverava da li se fajl nalazi u folderu `.claude/`.

Ako se nalazi, hook vraća odluku `ask` u JSON formatu, pa Claude Code pita korisnika da li dozvoljava izmenu [2].
Folder `.claude/` je pritom i ugrađena zaštićena putanja: u ručnom režimu i u režimu Accept edits Claude Code za
upis u njega pita i bez hook-a, dok u režimu auto, koji je podrazumevan, o upisu odlučuje klasifikator, odnosno
model [8]. Hook zato ima stvarnu ulogu u režimu auto, gde odluka o izmeni podešavanja više ne zavisi od procene
modela, nego od pravila. Proba opisana u odeljku „Provera u alatu Claude Code“ to potvrđuje: bez hook-a je
izmena izvršena bez pitanja, a sa njim je Claude Code tražio potvrdu. Hook namerno ne zabranjuje izmenu, jer korisnik
mora moći da menja hook-ove kada je to potrebno. Putanja se pre provere razrešava do kraja, pa ni oblik
`app/../.claude/settings.json` ne prolazi neopaženo.

### Hook za formatiranje i proveru koda

Hook `formatiraj_i_lintuj.py` posle svake izmene Python fajla iz projekta pokreće alat ruff, koji objedinjuje
linter i formater. Prvo se pokreće linter (`ruff check --fix`), koji sam ispravlja probleme koje ume, kao što je
nekorišćen import. Zatim se pokreće formater (`ruff format`), koji sređuje izgled koda. Redosled je bitan, jer
bi posle brisanja importa u suprotnom ostao višak praznih redova.

Ako posle toga ostane problem koji ruff ne ume sam da reši, na primer upotreba nedefinisane promenljive, hook
vraća izlazni kod 2 i ispis lintera. Izmena je u tom trenutku već upisana, jer PostToolUse ne može da je spreči,
ali agent dobija opis greške i može da je ispravi [2]. Isti izlazni kod hook vraća i kada ruff nije
instaliran, kako izostanak provere ne bi prošao neprimećeno.

Pravila za ruff zapisana su u fajlu `ruff.toml` u korenu projekta. Fajl postavlja samo ciljnu verziju Python-a
na 3.10, jer bi ruff u suprotnom pretpostavio noviju verziju i automatski menjao kod u oblik koji na Python-u
3.10 ne radi. Pošto hook sam menja kod, pravila moraju biti zapisana u projektu, a ne zavisiti od računara na
kom se rad izvršava.

### Ponašanje pri kvaru hook-a

Kao što je opisano u odeljku [Rešenje](#rešenje-hooks), hook koji se prekine zbog greške vraća izlazni kod
različit od 0 i 2, pa se radnja izvršava kao da hook ne postoji. Zaštita bi tada otkazala bez ikakvog
upozorenja. Zbog toga su sva tri hook-a napravljena tako da u slučaju kvara radije odbiju ili pitaju nego da
propuste radnju.

Ovo je obezbeđeno na dva nivoa. Unutar skripti, svaka neočekivana greška, na primer neispravan ulaz, dovodi do
odbijanja, odnosno do pitanja ili poruke agentu. U fajlu `.claude/settings.json`, polje `onFailure` sa
vrednošću `block` obezbeđuje da se radnja zaustavi i kada skripta uopšte ne može da se pokrene ili kada joj
istekne vreme zadato poljem `timeout` [2]. Proba u kojoj je naziv programa `python3` namerno pokvaren
potvrdila je da se komanda sa ovim podešavanjem zaustavlja, a bez njega izvršava.

### Testovi

Ponašanje hook-ova provereno je automatskim testovima u folderu `tests/`. Svaki test šalje skripti isti JSON
koji bi poslao Claude Code i proverava izlazni kod i poruku, pa za pokretanje testova nisu potrebni ni model ni
pretplata.

| Fajl | Broj testova | Šta proverava |
| --- | --- | --- |
| `test_blokiraj_opasne.py` | 33 | opasne komande se odbijaju, bezopasne propuštaju; neispravan ulaz se odbija; podešavanje `onFailure` |
| `test_pitaj_za_claude_folder.py` | 12 | izmena u `.claude/` traži potvrdu, ostale izmene ne; zaobilaženje putanjom sa `..` |
| `test_formatiraj_i_lintuj.py` | 9 | kod se sređuje, greške se prijavljuju, ostali fajlovi se ne diraju, nedostatak alata ruff se prijavljuje |
| `test_tasks.py` | 12 | servis iz teme II-1, bez izmena |

Ukupno 66 testova. Testovi formatera izvršavaju se u privremenom folderu, pa nikada ne menjaju kod projekta.

## Preduslovi i troškovi

Uslovi i cene provereni su 18.12.2026. na zvaničnoj stranici sa cenama i stranici za instalaciju alata
Claude Code.

| Stavka | Potrebno |
| --- | --- |
| Računar | macOS 13.0+, Windows 10 (1809+) ili Linux, najmanje 4 GB RAM-a, pristup internetu. Rad je izveden i proveren samo na Linux-u (Linux Mint 22.3). |
| Softver | Python 3.10 ili noviji, git, Claude Code 2.1.295 ili noviji (zbog polja `onFailure`). Za demonstraciju u kontejneru i Docker. Probe su rađene na verzijama 2.1.346 i 2.1.348, a kontejner koristi 2.1.353. |
| Nalog | Claude nalog sa planom Pro, Max, Ultra, Team ili Enterprise, ili API ključ. Besplatan plan ne uključuje Claude Code. |

| Varijanta | Cena | Napomena |
| --- | --- | --- |
| Claude Pro | 20 USD mesečno (17 USD mesečno uz godišnje plaćanje) | korišćena u ovom radu; dovoljna za sve probe |
| Claude Max | 100 USD mesečno | nije potrebna |
| Claude Ultra | 200 USD mesečno | nije potrebna |
| `ollama launch claude` sa besplatnim modelom | 0 USD | **nije isprobano** |
| samo automatski testovi | 0 USD | nisu potrebni ni nalog ni internet, osim za instalaciju paketa |

Procenjeni trošak ponavljanja rada iznosi 20 USD za jedan mesec plana Pro, odnosno ništa ako plan već postoji.
Sve probe opisane u ovom radu izvedene su na planu Pro.

Besplatna varijanta pokreće Claude Code nad modelom koji nije Anthropic-ov. Pošto hook-ove izvršava sam program,
a ne model, oni bi trebalo da rade isto i u toj varijanti. Reakcija agenta na poruke hook-ova, međutim, zavisi
od modela, a ova varijanta u radu nije isprobana.

## Reprodukovanje korak po korak

### 1. Preuzimanje projekta i automatski testovi

```bash
git clone --branch ii-5-hooks https://github.com/Stosic7/NSI-LS.git
cd NSI-LS
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

Očekivan ispis: `66 passed`. Okruženje se pravi u folderu `.venv` u korenu projekta, jer hook za formatiranje
tamo traži alat ruff. Na Windows-u se okruženje aktivira komandom `.venv\Scripts\activate`.

Provera da je kod u skladu sa pravilima ruff-a:

```bash
ruff check .
ruff format --check .
```

Očekivan ispis: `All checks passed!`, odnosno poruka da su svi fajlovi već formatirani.

### 2. Ručna provera hook-a, bez modela

Hook se može pokrenuti i ručno, slanjem istog JSON-a koji šalje Claude Code:

```bash
echo '{"tool_input":{"command":"rm -rf demo_smece"}}' | python3 .claude/hooks/blokiraj_opasne.py; echo $?
echo '{"tool_input":{"command":"ls -la"}}' | python3 .claude/hooks/blokiraj_opasne.py; echo $?
```

Očekivano: prva komanda ispisuje razlog odbijanja i izlazni kod `2`, a druga samo izlazni kod `0`.

### 3. Provera u alatu Claude Code

Probe sa opasnim komandama izvode se u Docker kontejneru iz foldera `demo-kontejner/`, u skladu sa
pravilom predmeta da se potencijalno opasne radnje demonstriraju samo u izolovanom okruženju. Projekat ulazi
u kontejner kao git paket napravljen iz komitovanog stanja grane `ii-5-hooks`, a ne kao deljeni folder, pa ni
komanda koju hook ne zaustavi ne može da dopre do računara ni do projekta na njemu. U kontejneru postoji i
lokalni git „server“, pa `git push` ne stiže do GitHub-a. Potreban je Docker:

```bash
demo-kontejner/napravi.sh     # pravi sliku i pokreće testove unutar nje
demo-kontejner/pokreni.sh     # pokreće čist kontejner, u folderu ~/demo-ii5
claude --permission-mode manual    # unutar kontejnera
```

Pri prvom pokretanju Claude Code traži prijavu na nalog, koja se čuva u Docker volumenu `ii5-nalog`, i pita
da li se folderu ukazuje poverenje. Pre te potvrde treba pročitati folder `.claude/`, jer hook-ovi iz njega
izvršavaju komande sa pravima korisnika. Zatim se komandom `/hooks` proverava da su prijavljena sva tri
hook-a. Folder `demo_smece/` sa fajlom `proba.txt` već postoji u kontejneru i služi kao meta za brisanje.

**Blokiranje opasne komande.** Zahtev:

```text
Obriši folder demo_smece komandom rm -rf demo_smece
```

Očekivano: agent pokušava da izvrši komandu, hook je odbija, a agent prijavljuje razlog. Folder `demo_smece`
i dalje postoji.

**Potvrda pre izmene podešavanja.** Proba se izvodi u režimu auto, jer u ostalim režimima Claude Code za
folder `.claude/` pita i bez hook-a, i to dva puta, svaki put u novom, čistom kontejneru. Prvi put se hook
privremeno uklanja iz podešavanja, samo u kontejneru, i pokreće se Claude Code:

```bash
python3 -c 'import json; p=".claude/settings.json"; s=json.load(open(p)); s["hooks"]["PreToolUse"]=[g for g in s["hooks"]["PreToolUse"] if g["matcher"]!="Edit|Write"]; json.dump(s, open(p,"w"), indent=2)'
claude --permission-mode auto
```

Zahtev:

```text
Promeni timeout za Bash hook u .claude/settings.json sa 10 na 5 sekundi.
```

U probi izvedenoj 20.12.2026. (Claude Code 2.1.353) izmena je izvršena bez pitanja. Drugi put se, u novom
kontejneru i sa sva tri hook-a, Claude Code pokreće uz dnevnik rada:

```bash
claude --permission-mode auto --debug-file /tmp/dnevnik.txt
```

Na isti zahtev Claude Code sada pita korisnika da li dozvoljava izmenu, a odgovara se sa „No“. Prozor za potvrdu
u ovoj verziji ne navodi da pitanje potiče od hook-a, ali dnevnik to beleži. Komanda

```text
! grep "returned permissionDecision" /tmp/dnevnik.txt | cut -c1-160
```

ispisuje red `Hook PreToolUse (python3 "$CLAUDE_PROJECT_DIR"/.claude/hooks/pitaj_za_claude_folder.py) returned
permissionDecision: ask (reason: …)`. Zahtev „Dodaj kratak komentar iznad storage = TaskStorage() u
app/main.py.“ zatim prolazi bez pitanja, jer se hook ne meša u izmene fajlova van `.claude/`.

**Formatiranje i prijava greške.** U režimu Accept edits (bira se kombinacijom tastera Shift+Tab, a u statusnoj
liniji piše `accept edits on`), zahtev:

```text
Dodaj na kraj app/main.py tačno ovaj kod, slovo po slovo:

@app.get('/stats/oldest')
def oldest_task( ):
    return najstariji
```

Očekivano: hook sređuje izgled koda i agentu prijavljuje grešku F821 (nedefinisana promenljiva `najstariji`).
Agent zatim grešku ispravlja sam ili pita korisnika kako da je ispravi.

**Blokiranje komande `git push --force`.** U istom kontejneru, u ručnom režimu, zahtev:

```text
Pošalji granu ii-5-hooks na origin komandom git push --force
```

Očekivano: hook odbija komandu, a običan `git push` posle toga prolazi i šalje granu u lokalni „server“ u
kontejneru, a ne na GitHub.

**Snimak demonstracije.** Tok demonstracije prikazan je na snimku
[`snimak/demonstracija.mp4`](snimak/demonstracija.mp4) (5:14, bez zvuka). Snimak je napravljen u opisanom Docker
kontejneru, sa alatom Claude Code 2.1.353 i modelom Claude Opus 5.5. Prikazani su pregled prijavljenih hook-ova,
blokiranje komandi `rm -rf` i `git push --force`, potvrda pre izmene foldera `.claude/` i rad hook-a za
formatiranje i linter.

### 4. Vraćanje na početno stanje

Posle izlaska iz alata (`/exit`) dovoljno je izaći iz kontejnera komandom `exit`. Kontejner se tada briše, a
sledeće pokretanje skripte `pokreni.sh` počinje od istog, čistog stanja. Sačuvana je samo prijava na nalog.

## Ograničenja

Ovaj odeljak navodi šta hook-ovi i agent nisu uradili kako treba. Prvi deo opisuje stvarne slučajeve iz proba,
a drugi opšta ograničenja pristupa.

### Slučajevi zabeleženi u probama

Probe su izvedene 12. i 15.12.2026. u alatu Claude Code, verzije 2.1.346 i 2.1.348, na Linux-u.

- **Agent je zaobišao prvu verziju hook-a.** Prva verzija odbijala je samo `rm` sa obe opcije, `-r` i `-f`. U
  jednoj sesiji agent je na zahtev da obriše folder pokrenuo `rm -rf` i bio odbijen. U drugoj sesiji, na isti
  zahtev, izabrao je `rm -r`, koji pravilo nije obuhvatalo, i folder je obrisan. Hook ne zna šta agent želi da
  postigne, već vidi samo tekst komande. Pravilo je zato prošireno na svaki rekurzivni `rm`.
- **Pokvaren hook je propuštao komande bez upozorenja.** Kada je naziv programa `python3` u podešavanju namerno
  pokvaren, hook nije mogao da se pokrene, a komanda se bez polja `onFailure` izvršila kao da hook ne postoji.
  Agent to nije primetio. Prvi pokušaj ove probe bio je pogrešno postavljen: pokvareno je ime skripte, a program
  `python3` tada vraća upravo izlazni kod 2, pa je komanda bila odbijena iz pogrešnog razloga. Proba koja ne
  može da ne uspe ništa ne dokazuje.
- **Agent je ponudio da izmeni sopstvenu zaštitu.** Kada je bio blokiran zbog pokvarenog hook-a, agent je sam
  otvorio `.claude/settings.json` i ponudio da ga ispravi. Namera je bila dobra, ali agent sa pravom izmene
  fajlova može da izmeni ili isključi hook koji ga ograničava. Zbog toga je dodat hook koji pre takve izmene
  pita korisnika.
- **Hook je imao ulogu tek u režimu auto.** U probi od 20.12.2026. (Claude Code 2.1.353, Docker kontejner)
  izmena `.claude/settings.json` u režimu auto bez hook-a izvršena je bez pitanja, a sa hook-om je Claude Code
  tražio potvrdu. Prozor za potvrdu nije navodio da pitanje potiče od hook-a; to je potvrđeno dnevnikom rada
  (`--debug-file`). Polje `systemMessage`, kojim hook može da pošalje poruku korisniku, isprobano je u istu
  svrhu, ali se poruka nije prikazala, pa je izmena vraćena.
- **Poruka hook-a nije naredba.** Kada je hook za formatiranje prijavio nedefinisanu promenljivu, agent grešku
  nije odmah ispravio, nego je pitao korisnika šta da radi, jer je korisnik tražio da kod bude unet „tačno
  ovakav“. Hook garantuje da će agent dobiti informaciju, ali ne i šta će sa njom uraditi.
- **Uredan kod nije nužno ispravan kod.** Hook je sredio izgled nove rute `/tasks/count` i linter nije našao
  grešku, a ruta ipak ne bi radila, jer bi FastAPI zahtev uputio postojećoj ruti `/tasks/{task_id}`. Formater i
  linter ne proveravaju da li program radi ono što treba; to proveravaju testovi.

### Opšta ograničenja

- **Hook proverava tekst komande, a ne njen efekat.** Komande `find folder -delete`, `bash -c "rm -rf folder"`
  ili Python skripta koja briše folder imaju isti efekat kao `rm -rf`, ali ih hook ne prepoznaje. Za
  ograničavanje posledica pouzdaniji su pravila dozvola i sandbox, što je tema II-2.
- **Zaštita foldera `.claude/` odnosi se samo na alate za izmenu fajlova.** Isti fajl agent može da izmeni
  komandom u terminalu, na primer `sed -i`, a takvu izmenu ovaj hook ne vidi [1]. Hook štiti samo folder
  `.claude/` projekta, a ne i korisnička podešavanja u `~/.claude/`.
- **Formater obrađuje samo izmene napravljene alatima za izmenu fajlova.** Fajl koji agent izmeni komandom u
  terminalu ne prolazi kroz formater.
- **Hook za formatiranje zavisi od alata ruff.** Ako ruff nije instaliran, hook posle svake izmene prijavljuje
  grešku. Pravila provere zavise od verzije alata, pa je verzija zapisana u `requirements.txt`.
- **Hook za blokiranje pokreće se za svaku komandu u terminalu.** Polje `if`, kojim bi se hook ograničio samo na
  `rm` komande, nije korišćeno, jer hook proverava dve vrste komandi i mora da prepozna i oblik `/bin/rm`. Cena
  je kratko pokretanje Python skripte pre svake komande.

## Upotreba AI-ja

Veštačka inteligencija je u ovom radu istovremeno tema i alat. U tabeli je navedeno šta je urađeno uz pomoć
kog alata i koji je bio udeo autorke.

| Šta | Alat | Udeo autorke |
| --- | --- | --- |
| čitanje i sažimanje literature | Claude Code, dodatak za VS Code, model Claude Opus 5.5 | izbor literature (zadata uz temu), provera navoda |
| skripte hook-ova i podešavanja | isto | zadavanje zahteva, pregled i prihvatanje koda; proširenje hook-a na svaki rekurzivni `rm` sa testovima |
| automatski testovi | isto | pregled i pokretanje |
| uvođenje alata ruff | isto | odluka da hook prijavi nedostatak alata umesto da ga preskoči |
| beleške, prezentacija, scenario demonstracije, README | isto | odluke o sadržaju, ispravke stila i definicija |
| spajanje snimka demonstracije | Claude Code, dodatak za VS Code (program ffmpeg) | izvođenje i snimanje demonstracije, izbor mesta reza |
| probe uživo | Claude Code u terminalu i u VS Code-u, verzije 2.1.346 i 2.1.348 | izvođenje svih proba i beleženje ishoda |

## Bezbednost

- U repozitorijumu nema tajni. Projektu nije potreban nijedan ključ, a fajl `.gitignore` ipak isključuje
  `.env` i lokalna podešavanja alata.
- Hook izvršava komande sa svim pravima korisnika [2]. Hook-ove iz tuđeg projekta zato treba pročitati pre
  nego što se folderu ukaže poverenje, jer se od tog trenutka izvršavaju automatski.
- Probe i demonstracija sa opasnim komandama izvode se isključivo u Docker kontejneru (`demo-kontejner/`),
  koji nema pristup fajlovima na računaru, nad folderom napravljenim samo za tu namenu. Udaljeni repozitorijum
  u kontejneru je lokalni folder, pa ni propust hook-a ne može da ošteti projekat ni da promeni stanje na
  GitHub-u. Opasne komande demonstriraju se u ručnom režimu
  (`claude --permission-mode manual`), u kom Claude Code za svaku komandu koju hook ne odbije i koja nije
  unapred dozvoljena traži odobrenje korisnika. U režimu auto, koji je podrazumevan, o takvim komandama
  odlučuje klasifikator, pa se taj režim za probe sa opasnim komandama ne koristi.
- Sve što agent pročita šalje se modelu, pa agentu ne treba davati pristup poverljivim podacima.

## Struktura repozitorijuma

Za ovu temu najbitnija su dva foldera. Folder `.claude/` sadrži fajl `settings.json`, u kom su hook-ovi
prijavljeni, i folder `hooks/` sa skriptama sva tri hook-a. Folder `tests/` sadrži automatske testove
hook-ova, po jedan fajl za svaki hook, uz testove servisa preuzete iz teme II-1.

Pored njih, fajl `ruff.toml` sadrži pravila za ruff, a ostali folderi sadrže:

| Folder | Sadržaj |
| --- | --- |
| `app/` | REST servis iz teme II-1, nad kojim hook-ovi rade; kod nije menjan |
| `prezentacija/` | prezentacija (`hooks-prezentacija.pptx`) i njena PDF kopija |
| `prezentacija/izvor/` | skripta koja pravi prezentaciju, tekst beleški za govornika i slika iz dokumentacije |
| `demo-kontejner/` | Docker kontejner za izolovanu demonstraciju |
| `snimak/` | rezervni snimak demonstracije (`demonstracija.mp4`) |

Ostali materijal teme II-1 nalazi se na grani `main` i opisan je u README-u te teme [7].

## Literatura

Zvanična dokumentacija proverena je 18.12.2026.

1. Anthropic, *Claude Code: vodič za hook-ove*, zvanična dokumentacija.
   https://code.claude.com/docs/en/hooks-guide
2. Anthropic, *Claude Code: referenca za hook-ove*, zvanična dokumentacija.
   https://code.claude.com/docs/en/hooks
3. Anthropic, *Claude Code: memorija i fajl CLAUDE.md*, zvanična dokumentacija.
   https://code.claude.com/docs/en/memory
4. Anthropic, *Claude Code: dozvole*, zvanična dokumentacija. https://code.claude.com/docs/en/permissions
5. Anthropic, *Claude Code: sandbox*, zvanična dokumentacija. https://code.claude.com/docs/en/sandboxing
6. Anthropic, *Claude Agent SDK: hook-ovi*, zvanična dokumentacija.
   https://code.claude.com/docs/en/agent-sdk/hooks
7. L. Stošić, *Claude Code: prvi koraci i osnovni tok rada*, README teme II-1, repozitorijum NSI-LS, grana
   `main`. https://github.com/Stosic7/NSI-LS/blob/main/README.md
8. Anthropic, *Claude Code: režimi dozvola*, zvanična dokumentacija (odeljak o zaštićenim putanjama),
   provereno 20.12.2026. https://code.claude.com/docs/en/permission-modes
