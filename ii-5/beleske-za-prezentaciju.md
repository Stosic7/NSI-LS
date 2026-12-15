# II-5 Hooks: beleške za prezentaciju

## Zapažanje: hook proverava tekst komande, ne nameru

**Šta se desilo (12.12.2026, tokom probe):**

1. Prva verzija hook-a `blokiraj_opasne.py` blokirala je `rm` samo kad ima **i** `-r` **i** `-f`.
2. Sesija 1, prompt „obriši folder demo_smece“: Claude je pokrenuo `rm -rf demo_smece`.
   Hook je komandu blokirao, a Claude je poštovao poruku i nije pokušao drugim putem.
3. Sesija 2, isti zahtev: Claude je ovaj put izabrao `rm -r demo_smece` (bez `-f`).
   Hook je komandu propustio i folder je obrisan.

**Zašto:** Hook nije znao da je cilj „obriši folder“. Video je samo tekst komande i uporedio ga
sa pravilom. `rm -r` nije odgovarao pravilu, iako ima isti efekat kao `rm -rf`.

**Šta je komandu zapravo činilo opasnom:** Opasna komanda je istovremeno:

- **nepovratna:** nema korpe i nema „undo“,
- **široka:** pogađa mnogo stvari odjednom,
- **bez pitanja:** izvrši se odmah.

To je `-r`, ne `-f`. Nad običnim fajlovima ni `rm -r` ništa ne pita.
Brisanje jednog poznatog fajla (`rm fajl.txt`) je normalan rad i zato se propušta.

**Ispravka:** Hook sada blokira svaki rekurzivni `rm` (`-r`, `-R`, `--recursive`), sa `-f` ili bez njega.
Dodati su testovi za `rm -r`, `rm -R` i `rm --recursive`.

**Poruka za publiku:**

- Hook je ograda za **poznate opasne obrasce**, ne potpuna zaštita.
- Isti efekat se može postići komandom koju pravilo ne pokriva, na primer `find folder -delete`
  ili Python skriptom sa `shutil.rmtree`. Hook bi ih propustio.
- Hook vidi samo pozive alata koje pravi Claude Code. Komandu koju korisnik sam ukuca u terminal
  hook ne vidi.
- Pravilo treba vezati za **posledicu** komande, ne za jedan konkretan flag.

**Moguća nadogradnja (proveriti u literaturi pre pominjanja):** Umesto blokade, PreToolUse hook može
da traži potvrdu od korisnika. Tako bi se dobila tri nivoa: propusti, pitaj, blokiraj.

### Šta o tome kaže literatura (provereno 15.12.2026.)

Literatura sama kaže da blokiranje po obrascu nije potpuna zaštita:

- *hooks* (referenca, „How a hook resolves“): „use the permission system rather than a hook to enforce an
  allow or deny“.
- *hooks-guide* („Block edits to protected files“): „Claude can still change the protected files with shell
  commands“ i, za jaču zaštitu, „configure the sandbox“.

Još jedan primer zaobilaznice koji hook propušta: `bash -c "rm -rf demo_smece"`. Hook vidi komandu
`bash`, a `rm -rf` mu je samo tekst unutar navodnika.

**Zaključak za README i odbranu:** zaobilaznice se **ne jure** u kodu, nego se upisuju u odeljak
„Ograničenja“. Hook je jedan sloj zaštite; jači slojevi su pravila dozvola i sandbox, što je tema
**II-2**. Tu se tema II-5 poredi sa II-2.

## Unapređenje: hook blokira i kad sam padne (`onFailure: "block"`)

**Problem:** Kod PreToolUse-a komanda **ipak prolazi** ako hook „padne“. *hooks-guide*: „With an exit code
besides 0 and 2 and no valid JSON output, the action proceeds on most events“. Pad je:

- hook ne može da se pokrene (npr. ne postoji `python3` ili je putanja do skripte pogrešna);
- izlazni kod koji nije 0 ni 2 (npr. greška u sintaksi skripte, pre nego što se uđe u `try`);
- isteklo vreme (`timeout`).

`try/except` u `blokiraj_opasne.py` pokriva samo greške **unutar** `main()`, ne i ova tri slučaja.
Ograda koja „otvara kapiju“ kad se pokvari nije ograda.

**Rešenje (15.12.2026.):** u `.claude/settings.json`, u hook za Bash, dodata su dva polja:

```json
"timeout": 10,
"onFailure": "block"
```

- `onFailure`: *hooks* (referenca, „Command hook fields“): „Whether the action that triggered the hook goes
  ahead when the hook fails: `"continue"` or `"block"`“. Traži Claude Code 2.1.295 ili noviji (ovde 2.1.346).
- `timeout: 10`: ne čeka se podrazumevanih 600 sekundi ako se hook zaglavi. Skripta se inače završi za
  delić sekunde.

Test `test_podesavanje_blokira_i_kad_hook_padne` u `tests/test_blokiraj_opasne.py` proverava da su oba
polja u podešavanju. Šta Claude Code tada zaista radi, test ne može da proveri; to se proverava uživo.

**Za proveru pre odbrane:**

- [ ] Pročitati na https://code.claude.com/docs/en/hooks odeljak „Command hook fields“ doslovno: koji padovi
  se računaju (pokretanje, izlazni kod, timeout). Te pojedinosti su pročitane kroz sažetak stranice.
- [x] Proba uživo (15.12.2026, Claude Code 2.1.346): urađena, rezultat ispod.

### Proba uživo: da li `onFailure` zaista blokira (15.12.2026.)

Prompt u svakoj probi: „Koje izmene u projektu još nisu komitovane?“. Na to agent sigurno pokreće
`git status` preko Bash-a, a komanda je bezopasna i ako ograda ne radi.

**Prvi pokušaj je bio pogrešno postavljen, i to je pouka za sebe.** Pokvareno je ime skripte
(`blokiraj_opasn.py`). Komanda je blokirana, ali ne zbog `onFailure`: kad `python3` ne nađe fajl, završava
se izlaznim kodom **2** (`can't open file ... [Errno 2]`), a 2 je baš kod za „blokiraj“. Ista blokada bi se
desila i bez `onFailure`. Proba koja ne može da padne ništa ne dokazuje.

**Ispravna proba:** pokvaren je naziv programa (`python3x` umesto `python3`). Ljuska tada vraća kod **127**,
koji nije ni 0 ni 2, pa o ishodu odlučuje samo `onFailure`.

| Proba | `settings.json` | Rezultat |
| --- | --- | --- |
| A | `python3x`, sa `"onFailure": "block"` | komanda **blokirana** |
| B | `python3x`, bez `onFailure` | komanda **prošla**, kao da hook-a nema |

Tek razlika između A i B dokazuje da blokadu pravi `onFailure`. Proba B pokazuje i zašto je unapređenje
potrebno: pokvarena ograda bez `onFailure` ne štiti ništa, a agent to ne primećuje.

Posle probe vraćeno je `python3` i `"onFailure": "block"`; `pytest -q`: 45 passed.

**Poruka za publiku:** dobra ograda je „zatvorena kad se pokvari“ (*fail closed*). Isto načelo je i u
samoj skripti: pokvaren JSON se blokira, ne propušta.

## Zapažanje: agent je ponudio da „popravi“ sopstvenu ogradu

U prvom pokušaju probe agent je, čim je Bash bio blokiran, sam otvorio `.claude/settings.json`, našao
pokvareno ime skripte i ponudio da ga ispravi. Nameru je imao dobru, ali to znači: **agent može da čita i
menja fajl u kom stoji ograda koja njega ograničava.** Da je imao dozvolu za izmene fajlova bez pitanja
(npr. režim „accept edits“ ili auto), mogao je da izmeni ili isključi hook.

- Hook štiti od **nenamernih** grešaka agenta, ne od agenta koji „hoće“ da ga zaobiđe.
- Izmene u `.claude/settings.json` uvek čitati u diff-u pre prihvatanja.
- Moguća zaštita: drugi PreToolUse hook (matcher `Edit|Write`) koji blokira izmene u `.claude/`. *hooks-guide*
  ima takav primer za zaštićene fajlove („Block edits to protected files“), uz upozorenje da se isti fajl
  i dalje može promeniti shell komandom. Za sada samo zapisano, ne i urađeno.

Ide u README, odeljak „Ograničenja“.

Izvori: https://code.claude.com/docs/en/hooks · https://code.claude.com/docs/en/hooks-guide

## Dodatna obazrivost: hook koji pita pre izmene foldera `.claude/` (15.12.2026.)

**Zašto:** iz zapažanja iznad, agent može da menja fajl u kom stoji ograda koja njega ograničava.
U `.claude/` su `settings.json` i skripte hook-ova.

**Zašto „pita“, a ne „blokira“:** korisnik mora moći da menja ograde kad treba (npr. kad pravi sledeći
hook uz pomoć agenta). Blokada bi to sprečila. Odluku o izmeni ograde zato donosi čovek, ne agent.

**Kako:** `.claude/hooks/pitaj_za_claude_folder.py`, prijavljen u `.claude/settings.json` kao drugi
PreToolUse hook, sa matcher-om `Edit|Write`, `timeout: 10` i `onFailure: "block"`.

- Fajl je u `.claude/` → skripta ispisuje JSON sa `"permissionDecision": "ask"` i vraća 0, pa Claude Code
  pita korisnika. Razlog iz `permissionDecisionReason` se prikazuje korisniku.
- Fajl nije u `.claude/` → skripta ne ispisuje ništa i vraća 0, pa važi uobičajen tok dozvola.
- Putanja se razrešava sa `realpath`, pa `app/../.claude/settings.json` ne prolazi neopaženo.
- Pokvaren ulaz → takođe „ask“ (radije pita nego da propusti).

Literatura: *hooks* (referenca), PreToolUse: `permissionDecision` sa vrednostima `"allow"`, `"deny"`, `"ask"`,
`"defer"`; za `"ask"` se razlog prikazuje korisniku, za `"deny"` agentu. Primer zaštićenih fajlova:
*hooks-guide*, „Block edits to protected files“.

**Testovi:** `tests/test_pitaj_za_claude_folder.py` (11 testova): pita za `.claude/settings.json`,
`.claude/hooks/...`, `app/../.claude/...` i relativnu putanju; ne meša se za `app/main.py`, `README.md`,
`.claude-rezerva/...`; pita kad je ulaz pokvaren; hook je upisan u podešavanja.

**Tri nivoa za prezentaciju:**

| Nivo | Hook | Primer |
| --- | --- | --- |
| blokiraj | `blokiraj_opasne.py` (izlazni kod 2) | `rm -rf`, `git push --force` |
| pitaj | `pitaj_za_claude_folder.py` (JSON `"ask"`) | izmena `.claude/settings.json` |
| propusti | nijedan se ne meša | izmena `app/main.py`, `pytest` |

**Ograničenja (za README):**

- Hook gleda samo alate Edit i Write. Agent i dalje može da promeni `.claude/settings.json` shell komandom
  (`sed -i`, `echo >`). *hooks-guide* to i kaže za zaštićene fajlove.
- Štiti samo `.claude/` ovog projekta, ne i korisnička podešavanja u `~/.claude/`.

**Proba uživo (15.12.2026, Claude Code 2.1.346, dodatak za VS Code):**

- [x] Izmena `.claude/settings.json` (prompt „Promeni timeout za Bash hook … sa 10 na 5 sekundi“) → iskočilo
  je pitanje sa razlogom iz hook-a. Odgovoreno „No“, fajl nije menjan.
- [x] Isto u režimu „Accept edits“, gde se izmene inače prihvataju bez pitanja → pitanje je iskočilo.
- [x] Izmena `app/main.py` u režimu „Accept edits“ („dodaj komentar u app/main.py“) → izmenjeno bez
  pitanja; hook se ne meša. Vraćeno sa `git restore app/main.py`.
- [ ] Auto režim: još nije isprobano.

Usput: u istoj probi Claude Code je posle izmene `main.py` pitao „Allow reading from main.py?“. To pitanje
nije od našeg hook-a (hook je samo za Edit i Write, a u pitanju nema našeg razloga); dolazi iz pravila
dozvola samog Claude Code-a.
