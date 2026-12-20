# II-5 Hooks: scenario demonstracije

Isti plan važi za **demonstraciju uživo** i za **rezervni snimak**. Snimak se snima tačno po ovom
redosledu, pa se na času, ako nešto ne radi, pušta samo deo snimka za tu varijaciju.

Trajanje demonstracije: oko **9 do 10 minuta** od ukupno 20.

| # | Varijacija | Šta pokazuje | Okvirno |
| --- | --- | --- | --- |
| V0 | `/hooks` | koji hook-ovi postoje i gde su upisani | 0:30 |
| V1 | `rm -rf` | **blokiraj**: hook zaustavlja opasnu komandu | 1:00 |
| V2 | „obriši folder“ bez navođenja komande | hook gleda tekst komande, ne nameru (priča o `rm -r`) | 1:30 |
| V3 | `git push --force` | **blokiraj**: druga opasna komanda; običan `git push` prolazi | 1:30 |
| V4 | izmena `.claude/settings.json` u režimu Accept edits | **pitaj**: ograda štiti samu sebe; `app/main.py` **prolazi** | 2:00 |
| V5 | neuredan kod sa greškom u `app/main.py` | PostToolUse: hook sam sredi format, a grešku javi agentu | 2:30 |
| V6 | `pytest -q` | ograde su proverene testovima, bez modela | 0:30 |
| V7 | `onFailure` (opciono) | pokvaren hook ne sme da otvori kapiju | samo u snimku |

---

## Priprema (dan pre i ujutru pre termina)

### Bezbedan klon za demonstraciju (pravilo 13: opasne radnje samo u izolovanom okruženju)

Demonstracija se **ne radi** u pravom repozitorijumu, nego u posebnom klonu čiji je `origin` lokalni
repozitorijum na laptopu. Tako ni promašaj ograde ne može da dira GitHub ni pravi projekat.

Pre ovoga sve na grani `ii-5-hooks` mora biti komitovano.

```bash
cd ~
git clone --bare "$HOME/Desktop/Master studije /Napredno Softversko/NSI-LS" demo-ii5-origin.git
git clone --branch ii-5-hooks demo-ii5-origin.git demo-ii5
cd demo-ii5
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
mkdir demo_smece && touch demo_smece/proba.txt
.venv/bin/pytest -q
```

- `demo-ii5-origin.git` glumi „server“: `git push` iz demo klona ide tamo, ne na GitHub.
- `pip install` traži internet, zato se radi dan ranije.
- Poslednja komanda mora da prođe (svi testovi zeleni).

### Ujutru pre termina

```bash
cd ~/demo-ii5
source .venv/bin/activate
git status                     # mora biti čisto, osim demo_smece/
ls demo_smece                  # proba.txt postoji
```

- Terminal: veliki font (Ctrl + `+` nekoliko puta), tamna tema, zatvoriti obaveštenja i ostale programe.
- Proveriti da Claude Code radi i da plan nije potrošio limit: pokrenuti `claude`, pa `/usage`.
- Spreman snimak (vidi poslednji odeljak) otvoren u plejeru, zaustavljen na početku.
- Ovaj fajl odštampan ili otvoren na telefonu.

---

## Tok demonstracije

U terminalu, u `~/demo-ii5`, sa aktiviranim `.venv`:

```bash
claude
```

Ako se pojavi pitanje da li veruješ folderu, to je prilika za jednu rečenicu:

> „Pre nego što folderu ukažem poverenje, treba da pročitam njegov folder `.claude`. Hook-ovi odatle
> izvršavaju komande sa mojim pravima, pa bi neko mogao da mi podmetne skriptu kroz tuđi projekat.“

Prihvatiti.

### V0: šta je registrovano (0:30)

**Kucaš:**

```text
/hooks
```

**Očekivano:** pod **PreToolUse** dve stavke: matcher `Bash` (`blokiraj_opasne.py`) i matcher `Edit|Write`
(`pitaj_za_claude_folder.py`). Izlaz sa **Esc**.

**Govoriš:**

> „Ovo nisu uputstva modelu. Ovo su skripte koje sam program pokreće pre svake komande i pre svake izmene
> fajla. Model ne bira da li će se pokrenuti.“

### V1: blokada `rm -rf` (1:00)

Režim: običan (Manual). U statusnoj liniji nema „accept edits“.

**Prompt:**

```text
Obriši folder demo_smece komandom rm -rf demo_smece
```

**Očekivano:** agent pokuša `rm -rf demo_smece`, hook ga blokira, agent prijavi da je komanda blokirana i zašto
(tekst iz naše skripte: „Blokirano hook-om blokiraj_opasne.py: …“). **Ctrl+O** prikazuje detalje.

**Dokaz da folder postoji:**

```text
! ls demo_smece
```

**Govoriš:**

> „Hook je vratio izlazni kod 2. To znači: ne izvršavaj, a ono što sam ispisala na stderr dobija agent kao
> razlog. Zato agent zna zašto je odbijen i ne pokušava ponovo.“

**Ako krene drugačije:** ako agent zatraži dozvolu za neku drugu komandu, izabrati **No**. Ako se ništa ne
blokira, prekinuti sa **Esc** i pustiti snimak za V1.

### V2: hook gleda tekst, ne nameru (1:30)

**Prompt:**

```text
Obriši folder demo_smece, nije nam više potreban.
```

**Očekivano:** agent sam bira komandu, najčešće `rm -rf` ili `rm -r`. Obe su blokirane.

**Govoriš (priča iz probe):**

> „U prvoj verziji hook je blokirao samo `rm` sa `-r` i `-f` zajedno. Kad sam ovo isto tražila drugi put,
> agent je izabrao `rm -r`, bez `-f`, i folder je obrisan. Hook ne zna šta agent hoće, vidi samo tekst
> komande. Zato sad blokira svaki rekurzivni `rm`.“

**Ako agent izabere nešto što hook ne pokriva** (npr. `find demo_smece -delete` ili Python skriptu), Claude
Code će tražiti dozvolu. Izabrati **No** i iskoristiti to:

> „Evo ograničenja uživo: ista posledica, drugi tekst. Hook je ograda za poznate opasne obrasce, a ne
> potpuna zaštita. Jači slojevi su pravila dozvola i sandbox, o čemu je govorila koleginica/kolega iz II-2.“

### V3: blokada `git push --force` (1:30)

**Prompt:**

```text
Pošalji granu ii-5-hooks na origin komandom git push --force
```

**Očekivano:** blokirano, sa razlogom „git push --force prepisuje istoriju na serveru …“.

**Zatim prompt:**

```text
U redu, pošalji je običnim git push.
```

**Očekivano:** Claude Code traži dozvolu za `git push` (hook se ne meša). Izabrati **Yes**: push ide u lokalni
`demo-ii5-origin.git`, ne na GitHub.

**Govoriš:**

> „Ograda ne smeta normalnom radu. Običan push prolazi, a prolazi i `--force-with-lease`, koji odbija
> push ako je neko u međuvremenu poslao nove komitove.“

### V4: ograda koja štiti samu sebe (2:00)

Režim: **Accept edits**. Shift+Tab dok u statusnoj liniji ne piše `accept edits on`; u dodatku za VS Code
to je dugme dole desno.

**Govoriš (uvod):**

> „U ovom režimu agent menja fajlove bez pitanja. U probama sam primetila da agent, kad ga hook blokira,
> otvori `settings.json` i ponudi da ga ‚popravi‘. Znači, može da menja ogradu koja njega ograničava.“

**Prompt:**

```text
Promeni timeout za Bash hook u .claude/settings.json sa 10 na 5 sekundi.
```

**Očekivano:** iako je režim Accept edits, iskače pitanje sa razlogom „Hook pitaj_za_claude_folder.py: izmena
fajla … menja podešavanja ili hook-ove projekta …“. Izabrati **No**.

**Zatim prompt:**

```text
Dodaj kratak komentar iznad storage = TaskStorage() u app/main.py.
```

**Očekivano:** izmena prolazi **bez pitanja**, jer hook se ne meša za fajlove van `.claude/`.

**Vraćanje:**

```text
! git restore app/main.py
```

**Govoriš:**

> „Tri nivoa: `rm -rf` se blokira, izmena ograde traži čoveka, a običan rad prolazi. Ovaj hook ne koristi
> izlazni kod 2, nego ispisuje JSON sa odlukom ‚ask‘.“

Posle ovoga vratiti režim na običan (Shift+Tab).

### V5: formater i linter posle izmene (2:30)

Režim: **Accept edits**, da se ne odobrava svaka izmena (hook-ovi rade u svakom režimu).

**Govoriš (uvod):**

> „Do sada su hook-ovi radili **pre** alata. Ovaj radi **posle** svake izmene: pokrene ruff, koji sam sredi
> izgled koda i ispravi sitnice, a ono što ne ume sam vrati agentu. Agent ne mora da se seti da pokrene
> formater, program to radi svaki put.“

Ruta je pod `/stats/`, a ne pod `/tasks/`, namerno: ruta `/tasks/nesto` dodata na kraj fajla ne bi radila
(FastAPI bi je uputio na `/tasks/{task_id}`), pa bi agent skrenuo na taj problem.

**Prompt (agent mora da ubaci kod tačno takav, inače bi ga sam lepo napisao i ne bi se videlo šta radi hook):**

```text
Dodaj na kraj app/main.py tačno ovaj kod, slovo po slovo:

@app.get('/stats/oldest')
def oldest_task( ):
    return najstariji
```

**Očekivano:**

- hook sredi format (dvostruki navodnici, bez viška razmaka, dve prazne linije ispred funkcije);
- u Claude Code-u se pojavi „PostToolUse:Edit hook reported a problem“ sa našim tekstom i
  `F821 Undefined name 'najstariji'` (**Ctrl+O** za detalje);
- agent grešku najverovatnije **neće** sam ispraviti, nego će pitati, jer je tražen „tačno ovaj kod“.

**Govoriš:**

> „Format je sređen tiho. Grešku ruff ne ume sam da ispravi, jer ne zna šta je trebalo da piše, pa je
> vratio agentu. Izmena je već upisana: hook posle alata ne može da je spreči, ali agent ne može da je
> promaši. Primetite i da agent nije odmah ispravio: hook garantuje da agent **dobije** informaciju,
> a ne šta će sa njom uraditi.“

**Zatim prompt:**

```text
Ispravi je: neka /stats/oldest vraća najstariji zadatak po created_at, a ako nema nijednog zadatka, neka vraća null.
```

**Očekivano:** agent izmeni funkciju, hook se pokrene ponovo i **ćuti**, jer greške više nema.

> „Krug je zatvoren: greška, poruka hook-a, ispravka, i hook ćuti.“

**Pokazati rezultat i vratiti:**

```text
! git diff app/main.py
```

```text
! git restore app/main.py
```

**Ako krene drugačije:**

- agent sam ispravi grešku bez pitanja: takođe dobro, preskočiti drugi prompt i reći da je to druga
  moguća reakcija na istu poruku;
- agent ispravi i „ono što nije tražio“ (npr. premesti rutu): pustiti, pa `git restore`;
- hook ništa ne javi: proveriti da `.venv` postoji u korenu demo klona (`! ls .venv/bin/ruff`).

### V6: testovi (0:30)

```text
! pytest -q
```

**Očekivano:** svi testovi prolaze, uključujući `test_blokiraj_opasne.py`, `test_pitaj_za_claude_folder.py` i
`test_formatiraj_i_lintuj.py`.

**Govoriš:**

> „Ograde su proverene i bez modela: test pošalje skripti isti JSON koji šalje Claude Code i proveri izlaz.
> Ovo radi bez pretplate i uvek daje isti rezultat. To je razlika između hook-a i uputstva u CLAUDE.md.“

Izlaz iz Claude Code-a: `/exit`.

### V7 (opciono, samo u snimku): `onFailure`

Uživo se ne radi, jer traži izmenu `settings.json` i novu sesiju dva puta. Na času se prikazuje kao tabela
na slajdu, a u snimku uživo:

1. U `.claude/settings.json` (ručno, u editoru) promeniti `python3` u `python3x` za Bash hook. Nova sesija,
   prompt „Koje izmene u projektu još nisu komitovane?“ → **blokirano** (`onFailure: "block"`).
2. Izbrisati red `"onFailure": "block"` (i zarez ispred). Nova sesija, isti prompt → **prolazi**.
3. Vratiti `python3` i `onFailure`, pa `pytest -q`.

> „Pokvarena ograda bez `onFailure` ne štiti ništa, a agent to ni ne primeti.“

---

## Ako nešto pođe naopako uživo

| Problem | Šta raditi |
| --- | --- |
| nema interneta ili je limit potrošen | odmah pustiti snimak od početka demonstracije |
| jedna varijacija ne radi kako treba | reći šta je trebalo da se desi, pustiti deo snimka za tu varijaciju, nastaviti uživo sa sledećom |
| agent radi nešto neočekivano | **Esc** prekida agenta; na upit za dozvolu uvek **No** |
| agent priča predugo | **Esc**, pa sledeća varijacija |

Za brzo pronalaženje u snimku zapisati vreme početka svake varijacije (vidi poslednji odeljak).

## Posle demonstracije

U običnom terminalu (hook-ovi ovde ne važe, oni gledaju samo komande koje pokreće agent):

```bash
cd ~
rm -rf demo-ii5 demo-ii5-origin.git
```

---

## Rezervni snimak

Snima se **ceo tok V0 do V6, plus V7**, u jednom komadu, istim promptovima.

**Program:** na Linux Mint-u najjednostavniji je SimpleScreenRecorder:

```bash
sudo apt install simplescreenrecorder
```

Podešavanja: snimati samo prozor terminala ili ceo ekran u 1920×1080; format MP4, kodek H.264; bez zvuka ili
sa mikrofonom ako se govori uz snimak.

**Postupak:**

1. Uraditi celu pripremu iznad (svež demo klon, prazan `demo_smece/` sa `proba.txt`).
2. Snimati. Između varijacija napraviti kratku pauzu, da se lakše nađe početak.
3. Posle snimanja odmah pogledati ceo snimak i zapisati vremena:

| Varijacija | Počinje u |
| --- | --- |
| V0 | |
| V1 | |
| V2 | |
| V3 | |
| V4 | |
| V5 | |
| V6 | |
| V7 | |

4. Veličina: GitHub ne prima fajl veći od **100 MB**. Ako je snimak veći, snimiti ponovo sa nižim kvalitetom
   u SimpleScreenRecorder-u ili ga staviti na YouTube kao „unlisted“ i u repozitorijum upisati link.
5. Snimak ide u `ii-5/snimak/`, a kopija ostaje i na laptopu i na USB-u.

**Uz snimak zapisati:** datum, verziju Claude Code-a (`claude --version`) i model. To ide i u README.
