# Scenario demonstracije (II-7)

Ukupno 20 minuta: oko 13 minuta slajdova, oko 5 minuta demonstracije uživo i 2 minuta rezerve. Demonstracija
ide posle slajda 10 („Tri scenarija za agenta“), na slajdu 11 („Demonstracija uživo“).

## Raspored

| Deo | Slajdovi | Vreme |
| --- | --- | --- |
| Uvod i problem | 1–3 | 2 min |
| Rešenje: Agent SDK i kontrola | 4–5 | 2 min |
| Log detektiv: arhitektura, kod, alat, hook, scenariji | 6–10 | 5 min |
| **Demonstracija uživo** | 11 | 5 min |
| Rezultati i trend | 12–13 | 2 min |
| Troškovi, poređenje, ograničenja, zaključak | 14–17 | 3 min |
| Rezerva (pitanja ili spora mreža) | | 1 min |

## Pre časa (kod kuće, dan ranije)

- [ ] `git switch ii-7-agent-sdk` i `git pull`; nema necommitovanih izmena (`git status`).
- [ ] `.venv` postoji i u njemu su paketi (`pip install -r agent\requirements.txt`).
- [ ] `.env` u korenu sa ključem; na platform.claude.com ima bar 1 USD kredita.
- [ ] `pytest -q` → `40 passed`.
- [ ] Jedno probno pokretanje: `python -m agent.log_detektiv agent/logovi/pad.log` prolazi.
- [ ] Rezervni snimak je na laptopu (ne samo na GitHub-u) i otvara se (vidi `snimak/UPUTSTVO.md`).
- [ ] Prezentacija je izvezena u `prezentacija/` (PDF) i otvara se bez interneta.

## U učionici, pre početka

1. Laptop na punjaču, ekran 1920×1080, obaveštenja isključena.
2. Otvoriti PowerShell u folderu NSI-LS, font terminala 20 ili veći (Ctrl+točkić miša), prozor preko celog ekrana.
3. Aktivirati okruženje i proveriti mrežu:

   ```powershell
   .venv\Scripts\Activate.ps1
   pytest -q
   ```

   Ako `pytest` kaže `40 passed`, okruženje je u redu.
4. Otvoriti VS Code na folderu NSI-LS (`code .`) za prikaz izveštaja.
5. Rezervni snimak otvoriti u plejeru i pauzirati na početku.

## Demonstracija uživo (oko 5 minuta)

### Korak 1: šta agent čita (30 s)

```powershell
Get-Content agent\logovi\pad.log -TotalCount 1
```

**Kažem:** „Ovo je jedan red loga: jedan zahtev kao JSON. Vreme, metod, putanja, status, trajanje, klijent.
Log ima 208 takvih redova.“

### Korak 2: agent istražuje pad (1 min, od toga oko 20 s čekanja)

```powershell
python -m agent.log_detektiv agent/logovi/pad.log
```

**Dok radi, kažem:** „Svaka strelica je jedan poziv alata koji je model sam izabrao. Prvo sažetak, pa greške.
Videćete da posle grešaka sam otvara fajl na koji pokazuje traceback.“

**Na kraju pokažem:** red `Ishod: success · koraka … · cena … USD`. „Ovo pokretanje je koštalo oko četiri
centa. Cenu vraća SDK.“

### Korak 3: izveštaj (1,5 min)

```powershell
code (Get-ChildItem agent\izvestaji\pad-*.md | Sort-Object LastWriteTime | Select-Object -Last 1).FullName
```

U VS Code-u pritisnuti Ctrl+Shift+V za prikaz. **Pokažem:** „Uzrok“ (fajl i linija) i „Dokazi iz loga“
(vremena i ID-jevi zahteva). **Kažem:** „Tekst se razlikuje od pokretanja do pokretanja, ali uzrok je bio
isti u svakoj probi. Zato testovi proveravaju alate, a ne tekst.“

### Korak 4: hook i testovi bez modela (45 s)

```powershell
pytest -q tests/test_agent.py -k "hook or putanja"
```

**Kažem:** „Ovi testovi pozivaju hook direktno, bez modela i bez troška: `.env`, `.git` i sve van
repozitorijuma se odbija, kod i logovi prolaze.“

### Korak 5 (ako ima vremena): loš klijent (1 min)

```powershell
python -m agent.log_detektiv agent/logovi/los_klijent.log
```

**Kažem:** „Ovde servis nije kriv. Pogledajte: agent ne otvara nijedan fajl koda, jer nema traceback-a.“

## Ako nešto ne uspe

| Šta | Šta radim |
| --- | --- |
| `Agent nije uspeo: …` (mreža, ključ, kredit) | kažem šta piše u poruci, puštam rezervni snimak od koraka 2 |
| agent radi duže od 60 s | sačekam još 30 s, pa Ctrl+C i snimak |
| izveštaj ima drugačiji tekst | to je očekivano; pokažem da je uzrok isti |
| izveštaj ima pogrešan uzrok | kažem to otvoreno: to je ograničenje sa slajda 16; pokažem tačan izveštaj iz `agent/izvestaji/` |
| `pytest` ne prolazi | nisam aktivirao `.venv`: `.venv\Scripts\Activate.ps1` |

## Posle časa

Novi izveštaji iz demonstracije ostaju u `agent/izvestaji/`. Mogu da se komituju kao još jedan dokaz
(`git add agent/izvestaji`) ili da se obrišu.
