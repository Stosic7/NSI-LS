# STANJE: tema II-7 (Claude Agent SDK)

Radni dnevnik teme **II-7. Claude Agent SDK: sopstveni agent na bazi Claude Code-a**. Služi da se posao
može nastaviti u bilo kom alatu (ovaj razgovor, Claude Code ili ručno). Čita se na početku rada, dopunjuje
na kraju.

Poslednja izmena: 17.12.2026.

## Rokovi

| Šta | Kada |
| --- | --- |
| Link ka javnom repozitorijumu (odgovor na Teams poruku sa rasporedom) | najkasnije uto 22.12.2026. u 9.15 |
| Odbrana (grupa II, II-7 je poslednja po redu) | sre 23.12.2026. od 9.15 (dolazak u 9.15, ostaje se do kraja) |

## Odluke

| Odluka | Razlog |
| --- | --- |
| Python 3.11, `claude-agent-sdk` 0.2.198 | Python je jezik projekta grupe; verzije zakucane radi ponovljivosti |
| Prijava preko API ključa (oko 5 USD kredita), ne preko Claude Pro | dokumentacija SDK-a traži API ključ; Pro se koristi samo za razvoj |
| Agent analizira logove zajedničkog servisa grupe (repo `NSI-LS`) | pravila traže isti primer u grupi II i zadatak van „čistog“ kodiranja |
| Grana `ii-7-agent-sdk`; `main` se ne dira | dogovor u grupi: svako na svojoj grani |
| Sav materijal teme u `agent/`, README u `agent/README.md` | koreni README pripada temi II-1 |
| Agent samo čita i piše izveštaj; ništa ne menja | bezbedno, i dobro pokazuje dozvole i hook |
| U servis dodato logovanje (JSON po redu) i tri kvara | servis nije imao logove; kvarovi se uključuju sa `NSI_KVAR`, podrazumevano isključeni |
| Kvarovi su u kodu obeleženi komentarom „KVAR (tema II-7)“ | kod mora biti razumljiv na odbrani; to je i ograničenje demonstracije (agent vidi oznaku) |
| Logovi za demo se generišu lažnim satom i fiksnim semenom | ne zavisi od pokretanja servera; isti rezultat svaki put |
| Prezentacija: Claude Slides, latinica | izbor studenta |

## Šta postoji (17.12.)

- `app/logovanje.py`, `app/sat.py`, `app/kvarovi.py`; dve linije u `app/main.py` i grane sa kvarovima u `app/storage.py`.
- `agent/generisi_logove.py` → `agent/logovi/pad.log` (208 zahteva, 5×500), `usporenje.log` (150, GET /tasks do ~13 s),
  `los_klijent.log` (188, 47×422 i 33×404 od `import-skripta/0.9`).
- `agent/alati_za_logove.py`: sažetak i izdvajanje grešaka (obične funkcije).
- `agent/log_detektiv.py`: agent (Read/Grep/Glob + 2 sopstvena alata, `dontAsk`, hook koji brani `.env`, `.git`, `.venv`
  i sve van repozitorijuma, budžet 0,50 USD, izveštaj u `agent/izvestaji/`).
- Testovi: `tests/test_logovanje.py` (8), `tests/test_agent.py` (17 slučajeva). Ukupno sa testovima II-1: 37/37 prolazi
  na Python 3.11 i 3.13 (provereno u Claude-ovom okruženju, Linux).

## Nije još provereno

- Pokretanje agenta sa pravim API ključem (nema ga u Claude-ovom okruženju). Prvo pokretanje radi student na Windows-u.
- Cena jednog pokretanja i trajanje: upisati posle prvih pokretanja (za README i slajd).
- Da li model u sva tri scenarija dolazi do tačnog uzroka (posebno „loš klijent“).
- Testovi na Windows-u.

## Sledi

| Dan | Posao |
| --- | --- |
| čet 17.12. | Kod i testovi (urađeno); student: grana, komit, `pytest`, uplata API kredita |
| pet 18.12. | Student pokreće agenta na tri loga; izveštaji i cene se beleže ovde; ispravke promptova |
| sub 19.12. | `agent/README.md` sa obaveznim odeljcima |
| ned 20.12. | Prezentacija (Claude Slides); ponovna provera cena i dokumentacije |
| pon 21.12. | Scenario demonstracije, proba sa štopericom, rezervni snimak |
| uto 22.12. pre 9.15 | Repozitorijum javan (dogovor sa vlasnikom, temom II-1), link na Teams |

## Otvorena pitanja

- Kada repozitorijum postaje javan (odlučuje vlasnik, II-1)?
- Da li `agent/STANJE.md` ostaje u javnom repozitorijumu.
