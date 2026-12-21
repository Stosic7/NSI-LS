# II-5 Hooks: tekst za izlaganje uz slajdove

Ukupno oko 18 minuta i 35 sekundi, u dva dela:

- **slajdovi, oko 13 minuta: teorija.** Šta je hook, na koje događaje reaguje (pre i posle
  alata, na kraju rada), kako se upisuje, kako odlučuje, po čemu se razlikuje od uputstva i veštine i koja su
  mu ograničenja prema literaturi;
- **video, oko 5 minuta i 35 sekundi: šta sam isprobala.** Snimak traje 5:14, a na pauziranom poslednjem kadru
  pričam još oko 20 sekundi o testovima. Uz svaki deo snimka pričam šta sam u probama radila, šta se desilo i
  šta sam zbog toga promenila.

Tekst je odmeren za brzinu od oko 120 reči u minuti. Na kraju svakog slajda je **oslonac**: nekoliko reči
koje vraćaju nit ako se izgubi.

| # | Slajd | Vreme | Proteklo |
| --- | --- | --- | --- |
| 1 | Naslov | 0:30 | 0:30 |
| 2 | Mesto teme u grupi II | 0:50 | 1:20 |
| 3 | Problem: uputstvo nije obaveza | 1:10 | 2:30 |
| 4 | Rešenje: hooks | 1:30 | 4:00 |
| 5 | Kraj rada: Stop i SessionEnd | 0:50 | 4:50 |
| 6 | Definisanje hook-a | 1:40 | 6:30 |
| 7 | Tok jednog hook-a | 1:45 | 8:15 |
| 8 | Poređenje: ko odlučuje? | 1:10 | 9:25 |
| 9 | Šta sam napravila | 0:55 | 10:20 |
| 10 | Demonstracija (prelaz) | 0:15 | 10:35 |
| | **video** | **5:35** | 16:10 |
| 11 | Ograničenja hook-ova | 1:25 | 17:35 |
| 12 | Preduslovi, troškovi i upotreba AI-ja | 0:35 | 18:10 |
| 13 | Zaključak | 0:25 | 18:35 |

**Ako vreme ističe:** na slajdu 2 pomenuti samo II-2 i II-6, a na slajdu 6 izostaviti pasus o mestima na
kojima se hook upisuje. Tako se dobije oko 40 sekundi.

---

## 1. Naslov (0:30)

Dobar dan. Ja sam Sanja Simić, a tema mog rada je II-5: hooks u Claude Code-u, odnosno automatizacija i
zaštitne ograde. U prvom delu izlaganja objasniću šta su hook-ovi i kako rade, a zatim ću na snimku pokazati
šta sam sve isprobala. Desno je primer: agent je pokušao da obriše folder komandom `rm -rf`, a hook je tu
komandu zaustavio pre nego što se izvršila.

**Oslonac:** prvo teorija, pa snimak; primer `rm -rf`.

## 2. Mesto teme u grupi II (0:50)

Grupa II obrađuje Claude Code od prvih koraka do proširenja, i svi radimo u istom repozitorijumu, sa malim
REST servisom iz teme II-1.

Moja tema se najviše oslanja na II-2, memoriju i dozvole. Tamo se agentu granice postavljaju uputstvima,
dozvolama i sandbox-om, a hook je još jedan način da se to uradi, pa ću ih na kraju uporediti. Sa temom II-3
delim pitanje po čemu se hook razlikuje od veštine. Tema II-6 moje hook-ove pakuje u plugin, da bi mogli da
se prenesu u drugi projekat. U temama II-4 i II-7 isti hook-ovi postoje u subagentima i u Agent SDK-u.

**Oslonac:** II-2 glavno poređenje; II-3 veština; II-6 plugin.

## 3. Problem: uputstvo nije obaveza (1:10)

Agent u Claude Code-u samostalno čita fajlove, menja ih i pokreće komande u terminalu. Pravila mu obično
zadajemo rečima, na primer u fajlu CLAUDE.md, kao ova dva sa slajda: posle svake izmene pokreni formater i
nikada ne koristi `git push --force`.

Claude taj fajl tretira kao kontekst, a ne kao podešavanje koje se sprovodi. Model ga čita i najčešće ga
poštuje, ali može da ga preskoči ili da ga u dugom radu izgubi iz vida.

Za većinu stvari to je prihvatljivo, ali za dve vrste radnji nije. Prve moraju da se dese svaki put, kao
formatiranje i provera koda. Druge ne smeju da se dese nikad, kao `rm -rf` ili `git push --force`, jer se
njihove posledice ne mogu poništiti i jedna greška je dovoljna. Za takve radnje potreban je mehanizam koji
ne zavisi od odluke modela.

**Oslonac:** CLAUDE.md je kontekst; „uvek“ i „nikad“.

## 4. Rešenje: hooks (1:30)

Taj mehanizam su hook-ovi. Hook je korisnički definisana shell komanda koju Claude Code pokreće kada
nastane određeni događaj u radu agenta. Time se dobija deterministička kontrola: određene radnje se dešavaju
uvek, umesto da zavise od toga da li će model odlučiti da ih pokrene.

Događaja ima tridesetak i vezani su za različite trenutke rada. Neki nastaju jednom po sesiji, kao
SessionStart i SessionEnd. Neki jednom po zahtevu, kao UserPromptSubmit, kada korisnik pošalje prompt, i
Stop, kada agent završi odgovor. A neki pri svakoj upotrebi alata. Ja koristim dva iz te poslednje grupe,
označena na traci. PreToolUse nastaje pre nego što agent upotrebi alat, i tada hook još može da spreči
radnju. PostToolUse nastaje posle upotrebe alata, kada je radnja već izvršena, pa hook može samo da reaguje
na rezultat.

Vodič navodi tri namene hook-ova: sprovođenje pravila, automatizaciju i povezivanje sa alatima koje
projekat već koristi. Zajedničko im je da hook pokreće program, a ne model, pa isti ulaz uvek daje isti ishod.

**Oslonac:** deterministička kontrola; sesija, zahtev, alat; Pre sprečava, Post reaguje.

## 5. Kraj rada: Stop i SessionEnd (0:50)

Pored trenutaka pre i posle alata, hook može da reaguje i na kraj rada. Tu postoje dva događaja, sa bitnom
razlikom.

Stop nastaje kada agent završi odgovor, i hook tada može da ga zadrži. Odlukom `block` sa razlogom, ili
izlaznim kodom 2, agent dobija razlog i nastavlja rad. Tako se proverava da je posao zaista gotov, na primer
da testovi prolaze. Pri tome treba paziti da se agent ne vrti u krug: polje `stop_hook_active` pokazuje da
agent već nastavlja zbog Stop hook-a.

SessionEnd nastaje kada se sesija završi i ne može ništa da spreči. Služi za čišćenje, beleženje i čuvanje
stanja.

Stop hook nisam napravila, ali bi bio prirodna nadogradnja: agent ne bi mogao da završi dok ruff javlja
greške.

**Oslonac:** Stop zadržava, SessionEnd ne; `stop_hook_active`; nadogradnja sa ruff-om.

## 6. Definisanje hook-a u `.claude/settings.json` (1:40)

Hook se prijavljuje u podešavanjima, u JSON obliku. Ovo je prijava mog prvog hook-a.

Ključ PreToolUse je događaj. Matcher određuje na koje alate se hook odnosi. On se tumači kao regularni
izraz, pa `Bash` znači samo komande u terminalu, a `Edit|Write` bilo koju od te dve izmene fajla. Type
`command` znači da je hook shell komanda, a polje `command` kaže šta se pokreće, ovde Python skripta.
Promenljiva `CLAUDE_PROJECT_DIR` je putanja do korena projekta, pa se skripta pronalazi iz bilo kog foldera.
`timeout` ograničava trajanje, a `onFailure: block` određuje da se radnja zaustavi i kada sam hook ne uspe
da se izvrši.

Mesto upisa određuje i domet hook-a. U `~/.claude/settings.json` važi za sve projekte korisnika, u
`.claude/settings.json` za jedan projekat i deli se sa timom preko git-a, a u `settings.local.json` samo
lokalno. Hook može da dođe i iz podešavanja organizacije, iz plugin-a ili iz zaglavlja veštine i subagenta.
Ja sam izabrala projektna podešavanja, da ograde važe za svakoga ko radi na projektu.

Na dnu su tipovi hook-ova: pored `command` postoje `http`, `mcp_tool`, `prompt` i `agent`. Kod tipova
`prompt` i `agent` odluku donosi model, pa oni nisu deterministički.

**Oslonac:** događaj, matcher (regex), command; mesta upisa = domet; prompt i agent = model.

## 7. Tok jednog hook-a (1:45)

Kako hook i Claude Code razgovaraju? Hook na standardni ulaz dobija JSON. U njemu su zajednička polja, kao
identifikator sesije, radni folder i naziv događaja, a kod PreToolUse i naziv alata i njegovi argumenti, za
Bash to je sama komanda.

Slika iz dokumentacije prikazuje tok na primeru `rm -rf`. Nastaje događaj, matcher proverava da li je alat
Bash, a dodatni filter `if` da li komanda počinje sa `rm`. Tek tada se pokreće skripta, koja vraća odluku.

Odluka se vraća na jedan od dva načina. Prvi je izlazni kod. Kod 2 znači blokiraj, a ono što hook ispiše na
standardni izlaz za greške Claude dobija kao razlog. Kod 0 ne znači odobrenje, nego da hook ne odlučuje i da
važe uobičajene dozvole. Svaki drugi kod znači da je hook pao, i tada se radnja kod većine događaja ipak
izvršava. Drugi način je JSON na standardnom izlazu, sa poljem `permissionDecision`: allow, deny, ask ili
defer. Razlog za deny vidi agent, a za ask korisnik.

**Oslonac:** JSON na ulazu; kod 0, 2, ostalo; JSON odluka allow, deny, ask.

## 8. Poređenje: ko odlučuje? (1:10)

Uputstvo, veština i hook proširuju rad agenta i sva tri se zapisuju u fajlove projekta, pa ih je lako
pomešati. Zato tabela postavlja jedno pitanje: ko odlučuje.

Uputstvo u CLAUDE.md stalno je u kontekstu, ali ga primenjuje model. Veštinu, koju obrađuje tema II-3,
model učitava kada proceni da mu je potrebna, pa i tu odlučuje model. Hook se izvršava svaki put kada
nastane događaj, i o tome odlučuje sam Claude Code, kao program.

Odatle i razlika u onome što daju: uputstvo daje smernice, veština znanje kako se posao obavlja, a hook
garanciju da se radnja uvek desi ili da se nikad ne desi. Ovi mehanizmi se ne isključuju: hook može da stoji
i u zaglavlju veštine i tada važi dok je veština aktivna. Dozvole iz teme II-2 takođe sprovodi program, ali
one su zadati obrasci, dok hook izvršava sopstvenu logiku i može agentu da vrati povratnu informaciju.

**Oslonac:** model, model, program; smernice, znanje, garancija; dozvole = obrasci.

## 9. Šta sam napravila (0:55)

Na osnovu toga napravila sam tri hook-a, i svaki koristi drugi način odlučivanja.

Prvi, na događaj PreToolUse za Bash, blokira rekurzivno brisanje i `git push --force` izlaznim kodom 2.
Drugi, na PreToolUse za Edit i Write, pre izmene foldera `.claude` vraća JSON odluku ask, pa odlučuje
korisnik. Treći, na PostToolUse, posle svake izmene Python fajla pokreće ruff, koji sredi kod, a greške koje
ne ume sam da ispravi vraća agentu. To su tri nivoa: blokiraj, pitaj, sredi i javi.

Sva tri su provereni sa 54 automatska testa, koji skripti šalju isti JSON kao Claude Code, pa rade bez
modela. Kako su ovi hook-ovi nastali i kako se ponašaju u stvarnom radu, pokazaću na snimku.

**Oslonac:** kod 2, JSON ask, PostToolUse; tri nivoa; testovi bez modela.

## 10. Demonstracija (0:15)

Snimak je napravljen u Docker kontejneru, koji nema pristup fajlovima na mom računaru, a `git push` iz njega
ne ide na GitHub. Zato ni greška ne bi mogla da ošteti pravi projekat.

**Oslonac:** Docker kontejner.

---

## Uz video (5:35): šta sam isprobala

Uz svaki deo snimka ide kratka priča. Vreme pored naslova je okvirno trajanje priče, a ne snimka. Ako je priča
duža od tog dela snimka, snimak se pauzira.

### V0, `/hooks` (0:15)

Komandom `/hooks` Claude Code prikazuje koji su hook-ovi upisani i odakle dolaze. Ovo nisu uputstva modelu,
nego skripte koje sam program pokreće pre svake komande i pre svake izmene fajla.

### V1, `rm -rf` (0:25)

Prvo sam proverila najjednostavniji slučaj: tražila sam da agent obriše folder komandom `rm -rf`. Hook je
komandu blokirao, a agent je dobio razlog koji ispisuje moja skripta. U probi je agent poštovao tu poruku i
nije pokušao da folder obriše na drugi način. Folder je ostao netaknut.

### V2, „obriši folder“ (0:55)

Zatim sam isti zahtev postavila bez navođenja komande. Ovde se desio najvažniji nalaz iz proba. Prva verzija
hook-a blokirala je `rm` samo kada ima i `-r` i `-f`. U drugoj sesiji agent je sam izabrao `rm -r`, bez
`-f`, i folder je obrisan. Hook ne zna šta agent namerava, nego vidi samo tekst komande. Zaključila sam da
opasnost čini rekurzivno brisanje, a ne opcija `-f`, pa sada hook blokira svaki rekurzivni `rm` i za to
postoje testovi. Komande kao `find` sa opcijom `-delete` ili `bash -c` sa brisanjem unutar navodnika i dalje
prolaze kroz hook. Njih nisam jurila u kodu, nego sam ih upisala u ograničenja.

### V3, `git push --force` (0:20)

`git push --force` je blokiran, a običan `git push` posle toga prolazi i šalje granu u lokalni „server“.
Prolazi i `--force-with-lease`, koji odbija slanje ako je neko u međuvremenu poslao nove komitove. Ograda
dakle ne smeta normalnom radu.

### V4, izmena `.claude/settings.json` (0:50)

Ovaj hook je nastao iz jedne probe. Kada je prvi hook blokirao komandu, agent je sam otvorio
`settings.json` i ponudio da ga „popravi“. Nameru je imao dobru, ali to znači da agent može da menja ogradu
koja njega ograničava. Zato sam dodala drugi hook, koji pre izmene foldera `.claude` traži potvrdu. Nisam
izabrala blokadu, jer korisnik mora moći da menja svoja podešavanja.

Na snimku se vidi režim auto. Običan fajl, `app/main.py`, agent menja bez pitanja, a za svoja podešavanja
mora da pita mene. U probi bez ovog hook-a ista izmena podešavanja prošla je bez pitanja.

### V5, ruff posle izmene (1:25)

Treći hook pokreće ruff posle svake izmene. Pri izradi sam primetila da je redosled bitan: prvo ispravka,
pa formatiranje, jer bi u obrnutom redosledu posle brisanja importa ostao višak praznog reda. U projektu sam
zapisala i ciljnu verziju Python-a, jer hook sam menja kod, a bez toga bi ruff uveo izmene koje ne rade na
Python-u 3.10.

Na snimku prvo tražim da agent unese neuredan kod slovo po slovo, a u fajlu je kod ipak sređen. To nije
uradio agent, nego hook, odmah posle izmene. Zatim unosim kod sa nedefinisanom promenljivom. Tu grešku ruff
ne ume sam da ispravi, pa je hook vraća agentu, a agent je ispravlja. U ranijoj probi, sa istim zahtevom,
agent je umesto toga pitao mene. Pouka je da hook garantuje da će agent dobiti informaciju, ali ne i šta će
sa njom uraditi. U jednoj ranijoj probi agent je primetio i da dodata ruta uopšte ne bi radila, iako ruff
nije prijavio ništa. Formater i linter ne proveravaju logiku programa: za to su potrebni testovi.

### V6, testovi (0:20; nije na snimku, priča se na pauziranom poslednjem kadru)

Na kraju, testovi, koji nisu na snimku. Ukupno ih je 66, od toga 54 za hook-ove. Test šalje skripti isti JSON kao Claude Code i
proverava izlaz, pa radi bez modela i bez pretplate i uvek daje isti rezultat.

---

## 11. Ograničenja hook-ova (1:25)

Na kraju, četiri ograničenja koja navodi literatura.

Prvo, hook vidi samo alat za koji je prijavljen. Hook sa matcher-om `Edit|Write` ne pokreće se kada agent
isti fajl izmeni shell komandom. Isto tako, hook proverava tekst komande, a ne njenu posledicu, pa ista
posledica može da se postigne komandom koju pravilo ne pokriva.

Drugo, PostToolUse dolazi posle izvršenog alata. Hook tada ne može da poništi radnju, nego samo da reaguje
na rezultat.

Treće, kod većine događaja radnja se izvršava i kada hook padne ili mu istekne vreme. Zato postoji polje
`onFailure` sa vrednošću `block`, za tipove `command`, `http` i `mcp_tool`. To sam i proverila: kada sam namerno
pokvarila hook, bez tog polja komanda je prošla kao da hook-a nema, a sa njim je bila blokirana.

Četvrto, filter `if` radi samo približno. Za strogo dozvoljavanje i zabranu dokumentacija preporučuje
sistem dozvola, a za ograničenje upisa sandbox, što obrađuje tema II-2. Hook je zato jedan sloj zaštite, a
ne jedini.

**Oslonac:** samo svoj alat; Post ne poništava; pad propušta; dozvole i sandbox.

## 12. Preduslovi, troškovi i upotreba AI-ja (0:35)

Koristila sam Claude Code, uglavnom sa modelom Opus 5.5, na planu Pro od 20 dolara mesečno. Za ponavljanje
rada potrebna je verzija 2.1.295 ili novija, zbog polja `onFailure`, a testovi hook-ova rade i bez naloga.

Claude Code je, uz moje instrukcije, implementirao hook-ove, napravio prezentaciju, napisao README i spojio
snimke demonstracije. Moj posao je bio da ga usmeravam, da proveravam ono što je uradio i da donosim odluke.

**Oslonac:** Opus 5.5; hook-ovi, prezentacija, README, snimak; usmeravam, proveravam, odlučujem.

## 13. Zaključak (0:25)

Za kraj, tri poruke. Hook pokreće program, a ne model, pa pravilo ne može da se zaboravi. PreToolUse može da
spreči radnju, a PostToolUse da sredi rezultat i javi grešku. I hook ima zaobilaznice, pa je on jedan sloj
zaštite, uz dozvole i sandbox. Kod, testovi i uputstvo nalaze se na grani `ii-5-hooks`. Hvala na pažnji,
izvolite pitanja.

**Oslonac:** program, ne model; sprečava i sređuje; jedan sloj.

---

## Rezerva: V7, `onFailure`

Ne ulazi u izlaganje. Snimak se pušta samo ako neko pita šta se dešava kada hook padne; traje oko 1:00.

Poslednje sam proverila šta se dešava kada hook padne. Prvi pokušaj je bio pogrešno postavljen: pokvarila sam
ime skripte, ali Python se tada završava baš izlaznim kodom 2, pa bi komanda bila blokirana i bez
`onFailure`. Takva proba ništa ne dokazuje. Zato sam pokvarila naziv samog programa, u `python3x`, kada ljuska
vraća kod 127. Sa `onFailure: block` komanda je blokirana, a bez njega je prošla kao da hook-a nema. Tek ta
razlika dokazuje da blokadu pravi `onFailure`.
