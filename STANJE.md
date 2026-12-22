# STANJE: tema II-7 (Claude Agent SDK)

Radni dnevnik teme **II-7. Claude Agent SDK: sopstveni agent na bazi Claude Code-a**. Služi da se posao
može nastaviti u bilo kom alatu (ovaj razgovor, Claude Code ili ručno). Čita se na početku rada, dopunjuje
na kraju.

Poslednja izmena: 18.12.2026.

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
| ~~Sav materijal teme u `agent/`, README u `agent/README.md`~~ → 18.12.: README i STANJE.md u korenu grane; Lukini `demo/`, `prezentacija/`, `priprema/`, `snimak/` na ovoj grani zamenjeni materijalom II-7 | konvencija grupe (grana `ii-5-hooks` takođe menja koreni README); na `main` sve ostaje |
| Agent samo čita i piše izveštaj; ništa ne menja | bezbedno, i dobro pokazuje dozvole i hook |
| U servis dodato logovanje (JSON po redu) i tri kvara | servis nije imao logove; kvarovi se uključuju sa `NSI_KVAR`, podrazumevano isključeni |
| Kvarovi su u kodu obeleženi komentarom „KVAR (tema II-7)“ | kod mora biti razumljiv na odbrani; to je i ograničenje demonstracije (agent vidi oznaku) |
| Logovi za demo se generišu lažnim satom i fiksnim semenom | ne zavisi od pokretanja servera; isti rezultat svaki put |
| Prezentacija: Claude Slides, latinica; izvoz u `prezentacija/` kao PDF i PPTX | izbor studenta |
| Materijal za odbranu: scenario (`demo/`), beleške za govor (`prezentacija/`), pitanja i odgovori (`priprema/`), uputstvo za snimak (`snimak/`) | po uzoru na II-1 |

## Šta postoji (17.12.)

- `app/logovanje.py`, `app/sat.py`, `app/kvarovi.py`; dve linije u `app/main.py` i grane sa kvarovima u `app/storage.py`.
- `agent/generisi_logove.py` → `agent/logovi/pad.log` (208 zahteva, 5×500), `usporenje.log` (150, GET /tasks do ~13 s),
  `los_klijent.log` (188, 47×422 i 33×404 od `import-skripta/0.9`).
- `agent/alati_za_logove.py`: sažetak i izdvajanje grešaka (obične funkcije).
- `agent/log_detektiv.py`: agent (Read/Grep/Glob + 2 sopstvena alata, `dontAsk`, hook koji brani `.env`, `.git`, `.venv`
  i sve van repozitorijuma, budžet 0,50 USD, izveštaj u `agent/izvestaji/`).
- Testovi: `tests/test_logovanje.py` (8), `tests/test_agent.py` (20 slučajeva). Ukupno sa testovima II-1: 40/40 prolazi
  na Python 3.11 i 3.13 (Linux). Na Windows-u (Python 3.11.0) 18.12. prošlo 40/40 (jedino upozorenje dolazi iz paketa FastAPI, ne iz našeg koda).
- Komitovi na grani `ii-7-agent-sdk`: `a7181b0` (kod), `6328f12` (prva tri izveštaja i ispravke), `28cb1f7` (trend), poslati na GitHub 18.12.
- `README.md` (koren grane): prva verzija 18.12. popodne; premešten iz `agent/` istog dana. Komit `df6b637`.
- 21.12.: prezentacija u Claude Slides (17 slajdova, beleške uz svaki slajd), `demo/scenario.md`, `prezentacija/beleske.md`, `snimak/UPUTSTVO.md`. Izvoz slajdova (PDF, PPTX) i snimak radi student.
- 18.12. popodne: `sazetak_loga` dobio trend trajanja (log podeljen na 5 intervala, samo za endpoint-e sporije od 1000 ms).

## Pokretanja agenta

| Datum | Log | Model | Ishod | Koraka | Trajanje | Cena | Tačan uzrok? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 18.12. 11:29 | pad | claude-sonnet-5-5 | success | 6 | 17 s | 0,0445 USD | Da: `app/storage.py:41`, sva vremena i ID-jevi zahteva provereni u logu |
| 18.12. 11:48 | usporenje | claude-sonnet-5-5 | success | 8 | 23 s | 0,0478 USD | Da: `list_all()` u `app/storage.py:28–31`; brojke tačne; „oko 80 zadataka“ je njegova procena (stvarno 82), sam je naveo da je procena |
| 18.12. 11:49 | los_klijent | claude-sonnet-5-5 | success | 4 | 18 s | 0,0257 USD | Da: „uzrok je kod klijenta, servis ne treba menjati“; nije čitao kod jer nema traceback-a |
| 18.12. 13:06 | usporenje (sa trendom) | claude-sonnet-5-5 | success | 8 | 22 s | 0,0493 USD | Da; trend iz alata preuzet tačno kao dokaz („raste monotono kroz svih pet intervala“), linije `app/storage.py:27–32` tačne |

Ukupno za četiri pokretanja: 0,168 USD (prosek oko 0,04 USD po pokretanju).

Uočene sitne netačnosti (za odeljak „Ograničenja“):
- los_klijent: tvrdi da je među pet najsporijih zahteva samo jedan neuspešan (12872361), a alat je prikazao tri (još 3480525d i eb9919a5, oba 404).
- usporenje: rast trajanja zaključuje samo iz proseka i pet najsporijih zahteva; alat ne prikazuje trend kroz vreme (agent je to sam naveo). → dodat trend trajanja u `sazetak_loga`; u ponovljenom pokretanju (13:06) agent trend navodi kao dokaz.
- usporenje i pad: agent čita komentar „KVAR (tema II-7)“ i `app/kvarovi.py`, pa deo nalaza dolazi iz oznake, ne samo iz istrage.

Zapažanja posle prvog pokretanja (ispravljeno 18.12.):
- alat `greske_iz_loga` prikazivao je najviše 5 zapisa, pa je agent dva 404 morao da pogađa → sada 10;
- u podnožju izveštaja nedostajali su tokeni upisani u keš → dodato;
- na ekranu su se ispisivale pune Windows putanje → skraćene na deo u repozitorijumu.

## Nije još provereno

- Ponovljivost: isti log, više pokretanja (odgovori modela nisu uvek isti).

## Sledi

| Dan | Posao |
| --- | --- |
| čet 17.12. | Kod i testovi (urađeno) |
| pet 18.12. | Grana, komit, `pytest` na Windows-u, sva tri scenarija sa pravim modelom (urađeno) |
| sub 19.12. | `README.md` sa obaveznim odeljcima (prva verzija napisana 18.12.; cene proverene na zvaničnoj stranici 18.12.) |
| ned 20.12. | Prezentacija (Claude Slides); ponovna provera cena i dokumentacije |
| pon 21.12. | Prezentacija i materijal za odbranu (urađeno); izvoz slajdova (PDF, PPTX, komit `80c2213`) |
| uto 22.12. noću | Rezervni snimak (4 min, bez tona), smanjen sa 68,7 na 29 MB; pokretanja u snimku 01:35: pad 6 koraka 0,0459 USD, loš klijent 4 koraka 0,0248 USD, oba tačna |
| uto 22.12. pre 9.15 | Repozitorijum javan (dogovor sa vlasnikom, temom II-1), link na Teams |

## Otvorena pitanja

- Kada repozitorijum postaje javan (odlučuje vlasnik, II-1)?
- Da li `STANJE.md` ostaje u javnom repozitorijumu (Luka ga je na `main` ostavio).
