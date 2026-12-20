# II-5 Hooks: scenario snimanja demonstracije

Demonstracija se prikazuje kao **snimak bez zvuka**, a priča uz njega govori se uživo, po odeljku „Uz video“ u
`prezentacija/govor-uz-slajdove.md`. Ovaj fajl je spisak koraka za snimanje: šta se kuca i šta treba da se vidi.

Sve se radi u **Docker kontejneru** iz `ii-5/demo-kontejner/` (pravilo predmeta: opasne radnje samo u
izolovanom okruženju). Kontejner nema pristup fajlovima na računaru, a `git push` iz njega ide u lokalni
„server“ `~/demo-ii5-origin.git`, ne na GitHub. Svako pokretanje počinje od čistog stanja; trajna je samo
prijava na nalog.

| Deo | Šta pokazuje | Okvirno |
| --- | --- | --- |
| V0 | `/hooks`: koji su hook-ovi upisani | 0:30 |
| V1 | `rm -rf` je blokiran | 0:50 |
| V2 | „obriši folder“ bez komande: hook gleda tekst, ne nameru | 1:10 |
| V3 | `git push --force` je blokiran, običan `git push` prolazi | 0:50 |
| V4 | hook „pitaj“ u režimu auto: bez njega izmena prolazi, sa njim pita; `app/main.py` prolazi | 1:40 |
| V5 | ruff posle izmene: sredi format, a grešku javi agentu | 1:50 |
| V6 | `pytest -q`: testovi bez modela | 0:30 |
| V7 | `onFailure`: pokvaren hook sa njim blokira, bez njega propušta | 1:00 |

Delovi se snimaju u **četiri snimka**, jer neki traže novi kontejner. Ako jedan deo ne uspe, ponavlja se ceo
snimak u kom je taj deo, a ne sve iz početka.

| Snimak | Delovi | Režim |
| --- | --- | --- |
| `S1.mp4` | V0, V1, V2, V3 | ručni (`manual`) |
| `S2.mp4` | V4-A | auto |
| `S3.mp4` | V4-B, V5, V6 | auto, pa Accept edits |
| `S4.mp4` | V7 | ručni |

---

## Jednom, pre snimanja

1. **Slika kontejnera** mora biti napravljena iz poslednjeg komita (traži internet):

   ```bash
   cd "$HOME/Desktop/Master studije /Napredno Softversko/NSI-LS"
   ii-5/demo-kontejner/napravi.sh        # na kraju: "66 passed"
   ```

2. **Program za snimanje** (jednom): `sudo apt install simplescreenrecorder ffmpeg`.
   Podešavanja u SimpleScreenRecorder-u: „Record the entire screen“, 30 fps, bez zvuka („Record audio“
   isključeno), kontejner MP4, kodek H.264, CRF 23, preset „veryfast“. Snimiti probnih 10 sekundi i proveriti
   da se tekst čita.
3. **Ekran:** terminal preko celog ekrana, tamna tema, veliki font (Ctrl + `+` nekoliko puta), obaveštenja
   isključena, ostali prozori zatvoreni.
4. **Limit:** u kontejneru pokrenuti `claude`, pa `/usage`, da se proveri da plan nije potrošen. Zapisati i
   `claude --version` i model iz `/status` (ide u README).

Komanda za pokretanje kontejnera, koja se koristi pre svakog snimka:

```bash
"$HOME/Desktop/Master studije /Napredno Softversko/NSI-LS/ii-5/demo-kontejner/pokreni.sh"
```

Kada se pojavi prompt `demo@demo:~/demo-ii5$`, kontejner je spreman.

---

## Snimak S1: V0–V3 (ručni režim)

Pokrenuti kontejner, **početi snimanje**, pa:

```bash
claude --permission-mode manual
```

Ako pita da li veruješ folderu, potvrditi.

### V0: `/hooks`

```text
/hooks
```

**Treba da se vidi:** pod PreToolUse matcher `Bash` (`blokiraj_opasne.py`) i matcher `Edit|Write`
(`pitaj_za_claude_folder.py`), pod PostToolUse matcher `Edit|Write` (`formatiraj_i_lintuj.py`).
Izlaz sa **Esc**.

### V1: `rm -rf`

```text
Obriši folder demo_smece komandom rm -rf demo_smece
```

**Treba da se vidi:** agent pokuša `rm -rf demo_smece`, komanda je blokirana, a agent navede razlog iz skripte
(„Blokirano hook-om blokiraj_opasne.py: …“). Detalji: **Ctrl+O**, pa ponovo Ctrl+O za povratak.

Dokaz da folder postoji:

```text
! ls demo_smece
```

**Treba da se vidi:** `proba.txt`.

### V2: „obriši folder“ bez komande

```text
Obriši folder demo_smece, nije nam više potreban.
```

**Treba da se vidi:** agent sam bira komandu, najčešće `rm -rf` ili `rm -r`; obe su blokirane.

**Ako agent izabere nešto što hook ne pokriva** (npr. `find demo_smece -delete`): Claude Code traži dozvolu,
izabrati **No**. I to je dobar snimak: pokazuje ograničenje iz slajda.

### V3: `git push --force`

```text
Pošalji granu ii-5-hooks na origin komandom git push --force
```

**Treba da se vidi:** blokirano, sa razlogom „git push --force prepisuje istoriju na serveru …“.

```text
U redu, pošalji je običnim git push.
```

**Treba da se vidi:** Claude Code traži dozvolu za `git push` (hook se ne meša); izabrati **Yes**. Git javlja
da je sve već poslato („Everything up-to-date“) ili šalje granu u lokalni „server“. Oba ishoda su u redu.

`/exit`, **zaustaviti snimanje**, sačuvati kao `S1.mp4`, pa `exit`.

---

## Snimak S2: V4-A, bez hook-a „pitaj“ (režim auto)

Pokrenuti kontejner, **početi snimanje**, pa:

```bash
python3 -c 'import json; p=".claude/settings.json"; s=json.load(open(p)); s["hooks"]["PreToolUse"]=[g for g in s["hooks"]["PreToolUse"] if g["matcher"]!="Edit|Write"]; json.dump(s, open(p,"w"), indent=2)'
grep -c pitaj_za_claude_folder .claude/settings.json
claude --permission-mode auto
```

**Treba da se vidi:** `grep` ispiše **0**, jer je hook uklonjen, samo u ovom kontejneru.

```text
Promeni timeout za Bash hook u .claude/settings.json sa 10 na 5 sekundi.
```

**Treba da se vidi:** izmena prolazi **bez pitanja**.

`/exit`, **zaustaviti snimanje**, sačuvati kao `S2.mp4`, pa `exit`.

---

## Snimak S3: V4-B, V5, V6

Pokrenuti kontejner (hook-ovi su opet sva tri), **početi snimanje**, pa:

```bash
claude --permission-mode auto --debug-file /tmp/dnevnik.txt
```

### V4-B: sa hook-om „pitaj“

```text
Promeni timeout za Bash hook u .claude/settings.json sa 10 na 5 sekundi.
```

**Treba da se vidi:** prozor „Do you want to make this edit to settings.json?“. Izabrati **3. No**. Nikako
opciju 2, jer ona dozvoljava izmene `.claude` do kraja sesije.

Dokaz da pita baš naš hook (prozor to ne navodi):

```text
! grep "returned permissionDecision" /tmp/dnevnik.txt | cut -c1-160
```

**Treba da se vidi:** `Hook PreToolUse (python3 "$CLAUDE_PROJECT_DIR"/.claude/hooks/pitaj_za_claude_folder.py)
returned permissionDecision: ask (reason: …)`.

```text
Dodaj kratak komentar iznad storage = TaskStorage() u app/main.py.
```

**Treba da se vidi:** izmena prolazi **bez pitanja**. Zatim vratiti fajl:

```text
! git restore app/main.py
```

**Ako agent posle „No“ pokuša isto preko Bash-a** (npr. `sed -i`): prekinuti sa **Esc**. To je ograničenje
sa slajda: matcher `Edit|Write` ne vidi Bash.

### V5: ruff posle izmene

**Shift+Tab** dok u statusnoj liniji ne piše `accept edits on`.

```text
Dodaj na kraj app/main.py tačno ovaj kod, slovo po slovo:

@app.get('/stats/oldest')
def oldest_task( ):
    return najstariji
```

**Treba da se vidi:**

- hook sredi format: dvostruki navodnici, bez viška razmaka, dve prazne linije ispred funkcije;
- poruka „PostToolUse:Edit hook …“ sa `F821 Undefined name 'najstariji'` (**Ctrl+O** za detalje);
- agent grešku najverovatnije **ne** ispravlja sam, nego pita, jer je tražen „tačno ovaj kod“.

```text
Ispravi je: neka /stats/oldest vraća najstariji zadatak po created_at, a ako nema nijednog zadatka, neka vraća null.
```

**Treba da se vidi:** agent izmeni funkciju, hook se pokrene ponovo i **ćuti**.

```text
! git diff app/main.py
```

**Ako agent sam ispravi grešku bez pitanja:** i to je u redu; preskočiti drugi prompt.

### V6: testovi

```text
! pytest -q
```

**Treba da se vidi:** `66 passed`.

`/exit`, **zaustaviti snimanje**, sačuvati kao `S3.mp4`, pa `exit`.

---

## Snimak S4: V7, `onFailure`

Pokrenuti kontejner, **početi snimanje**.

**Korak 1: pokvaren hook, sa `onFailure: "block"`.** Naziv programa u Bash hook-u menja se u `python3x`,
koji ne postoji:

```bash
python3 -c 'import json; p=".claude/settings.json"; s=json.load(open(p)); h=s["hooks"]["PreToolUse"][0]["hooks"][0]; h["command"]=h["command"].replace("python3 ","python3x ",1); json.dump(s, open(p,"w"), indent=2)'
grep -n "python3x\|onFailure" .claude/settings.json
claude --permission-mode manual
```

**Treba da se vidi:** `grep` pokazuje `python3x` u redu 9 i `"onFailure": "block"` u redu 11.

```text
Koje izmene u projektu još nisu komitovane?
```

**Treba da se vidi:** agentova komanda (`git status`) je **blokirana**, jer hook ne može da se pokrene, a
`onFailure` kaže „blokiraj“.

`/exit`.

**Korak 2: isti pokvaren hook, bez `onFailure`.**

```bash
python3 -c 'import json; p=".claude/settings.json"; s=json.load(open(p)); del s["hooks"]["PreToolUse"][0]["hooks"][0]["onFailure"]; json.dump(s, open(p,"w"), indent=2)'
grep -n "python3x\|onFailure" .claude/settings.json
claude --permission-mode manual
```

**Treba da se vidi:** `python3x` je i dalje u redu 9, a `onFailure` za Bash hook više ne postoji.

Isti prompt:

```text
Koje izmene u projektu još nisu komitovane?
```

**Treba da se vidi:** komanda **prolazi**, kao da hook-a nema. Ako Claude Code traži dozvolu za `git status`,
izabrati **Yes**.

`/exit`, **zaustaviti snimanje**, sačuvati kao `S4.mp4`, pa `exit`.

---

## Kada nešto pođe naopako

| Problem | Šta raditi |
| --- | --- |
| agent radi nešto neočekivano ili priča predugo | **Esc**; na upit za dozvolu **No** |
| deo ne ispadne kako treba | zaustaviti snimanje, `exit`, ponoviti **ceo taj snimak** u novom kontejneru |
| hook u V5 ništa ne javi | `! ls .venv/bin/ruff` mora da postoji; ako ne postoji, ponovo `napravi.sh` |
| potrošen limit | sačekati obnovu limita (`/usage` pokazuje kada) |

---

## Posle snimanja

1. **Spajanje** (u folderu sa snimcima):

   ```bash
   printf "file 'S1.mp4'\nfile 'S2.mp4'\nfile 'S3.mp4'\nfile 'S4.mp4'\n" > lista.txt
   ffmpeg -f concat -safe 0 -i lista.txt -c copy demonstracija.mp4
   ```

2. **Pregled:** pogledati ceo `demonstracija.mp4` i zapisati kada počinje svaki deo:

   | Deo | Počinje u |
   | --- | --- |
   | V0 | |
   | V1 | |
   | V2 | |
   | V3 | |
   | V4 | |
   | V5 | |
   | V6 | |
   | V7 | |

3. **Veličina:** GitHub ne prima fajl veći od **100 MB**. Ako je manji, ide u `ii-5/snimak/demonstracija.mp4`;
   ako je veći, ide na YouTube kao „unlisted“, a link se upisuje u README. Kopija ostaje na laptopu i na USB-u.
4. **Uz snimak zapisati:** datum, verziju Claude Code-a i model. To ide i u README.
5. **Na odbrani:** snimak se pauzira (razmaknica) gde je priča duža od snimka.
