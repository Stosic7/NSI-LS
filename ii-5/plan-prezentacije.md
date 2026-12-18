# II-5 Hooks: plan prezentacije

Plan je dogovoren 18.12.2026, u skladu sa pravilima predmeta i beleškama iz `beleske-za-prezentaciju.md`.

## Okvir

- Ukupno 20 minuta (pravilo 1): oko 10 minuta slajdova i oko 10 minuta demonstracije.
- Demonstracija ide u jednom bloku, posle slajdova o rešenju, po `scenario-demonstracije.md`.
- Na početku su problem (pravilo 7) i veza sa temama kolega iz grupe II (pravilo 11).
- Slajdovi imaju malo teksta: kratke stavke, slike i isečke koda. Objašnjenje je u beleškama za govornika
  ispod svakog slajda.
- Alat je PowerPoint. U repozitorijum idu `.pptx` i PDF kopija (pravilo 5), uz rezervni snimak
  demonstracije (pravilo 4).

## Slajdovi

| # | Slajd | Sadržaj | Vreme |
| --- | --- | --- | --- |
| 1 | Naslov | Hooks: automatizacija i zaštitne ograde, tema II-5, ime, datum odbrane | 0:15 |
| 2 | Veza sa grupom II | II-1 daje projekat, II-2 dozvole, II-6 pakuje ove hook-ove u plugin; II-3, II-4 i II-7 ukratko | 0:30 |
| 3 | Problem | uputstvo u CLAUDE.md model može da „zaboravi“; neke radnje moraju da se dese uvek (formatiranje), a neke nikad (`rm -rf`, `git push --force`) | 1:00 |
| 4 | Rešenje: hooks | korisnički definisana shell komanda koja se pokreće na događaj; PreToolUse i PostToolUse; tri namene iz vodiča | 1:00 |
| 5 | Definisanje hook-a | isečak iz `.claude/settings.json` (unos za `blokiraj_opasne.py`) sa tezama za događaj, `matcher`, `type`, `command`, `timeout` i `onFailure`; na dnu ostali tipovi hook-ova (`http`, `mcp_tool`, `prompt`, `agent`) i napomena da `prompt` i `agent` nisu deterministički, jer odluku donosi model | 1:30 |
| 6 | Tok jednog hook-a | JSON na stdin, izlazni kod 0 ili 2; slika iz „How a hook resolves“ objašnjena na `blokiraj_opasne.py`, uz izvor (stranica *hooks*) | 1:30 |
| 7 | Poređenje | CLAUDE.md naspram hook-a; hook naspram veštine | 1:00 |
| 8 | Šta je napravljeno | tri hook-a (blokira, pita, sredi i javi) i 66 automatskih testova | 1:00 |
| 9 | Demonstracija | samo naslov, zatim terminal | ~10:00 |
| 10 | Ograničenja | četiri tačke iz literature (ispod) | 1:00 |
| 11 | Preduslovi, troškovi i upotreba AI-ja | plan Pro 20 USD mesečno, testovi rade bez naloga; za šta je korišćen AI i uloga autorke | 0:30 |
| 12 | Zaključak i pitanja | dve do tri rečenice (hook se uvek izvrši, ali je jedan sloj zaštite od više), link ka repozitorijumu, „Pitanja?“ | 0:30 |

## Ograničenja na slajdu 10 (iz literature)

1. Hook vidi samo alat za koji je prijavljen. Matcher `Edit|Write` se ne pokreće kada agent koristi Bash, pa
   agent zaštićene fajlove može da izmeni shell komandom [hooks-guide, „Filter hooks with matchers“].
2. PostToolUse ne može da poništi radnju, jer je alat već izvršen [hooks-guide, „Limitations“; hooks].
3. Pokvaren hook kod većine događaja podrazumevano propušta radnju; zato postoji `onFailure: "block"`
   [hooks, „Block the action when a hook fails“].
4. Za strogo dozvoljavanje i zabranu preporučuje se sistem dozvola, a za ograničenje upisa sandbox
   [hooks, „How `if` patterns match Bash commands“; hooks-guide]. Ovo je veza sa temom II-2.

Priče iz proba (zaobilaženje sa `rm -r`, A/B proba sa `onFailure`, agent koji nudi da „popravi“ sopstvenu
ogradu) govore se usmeno tokom demonstracije, ne na slajdu.

## Ne ulazi na slajdove (ostaje u README-u)

- tabela CLAUDE.md / dozvole / sandbox / hook;
- spisak svih događaja;
- JSON odluke allow, deny i ask;
- mesta na kojima hook može da se upiše;
- Stop hook (nije realizovan).

## Provereno u literaturi (18.12.2026)

Sve četiri tačke iz ograničenja potvrđene su doslovno na stranicama *hooks-guide* i *hooks*. Tačka 3 važi
„kod većine događaja“, a `onFailure` postoji samo za tipove `command`, `http` i `mcp_tool`.

Tipovi hook-ova za slajd 5 (*hooks*, odeljak „Hook handler fields“):

- `command` pokreće shell komandu, koja ulaz dobija kao JSON na stdin i odgovara izlaznim kodom i stdout-om;
- `http` šalje isti JSON kao POST zahtev na zadatu adresu i dobija odgovor u istom JSON obliku;
- `mcp_tool` poziva alat podešenog MCP servera;
- `prompt` šalje upit modelu, koji u jednom koraku vraća odluku kao JSON;
- `agent` pokreće pomoćnog agenta koji pre odluke može da koristi alate kao što su Read i Grep; ovaj tip je
  još eksperimentalan.

Za napomenu o determinizmu: vodič navodi da su `prompt` i `agent` hook-ovi namenjeni odlukama koje
zahtevaju procenu, a ne determinističkim pravilima, jer odluku donosi model (*hooks-guide*, uvod).
