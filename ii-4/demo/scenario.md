# Scenario nastupa II-4 (20 minuta)

> Stanje 13.12.2026: nacrt. Vremena nisu izmerena uživo. Promeniti posle prve probe.

| Vreme | Deo | Šta |
| --- | --- | --- |
| 0:00 – 1:30 | Uvod | tema, veza sa II-1 do II-3 (isti projekat, isti tok rada) |
| 1:30 – 4:00 | Problem | jedan agent, jedan kontekst, sve uloge izmešane |
| 4:00 – 8:00 | Rešenje | šta je subagent, fajl subagenta, kada da, kada ne, subagent ili veština |
| 8:00 – 15:00 | Demonstracija | uživo, varijanta B; rezultati varijante A sa slajda |
| 15:00 – 17:00 | Agentni timovi | razlika od subagenata, kada imaju smisla, uputstvo za ručnu probu |
| 17:00 – 19:00 | Rezultati i ograničenja | tabela, šta nije radilo |
| 19:00 – 20:00 | Zaključak | veza sa podelom posla u timu, link ka repozitorijumu |

## Priprema pre izlaska (ne ulazi u 20 minuta)

```bash
cd NSI-LS
git switch ii-4-subagenti
git switch -c proba-ii4
source .venv/bin/activate
python -m pytest -q
```

- Mora da ispiše `12 passed`. Ako ne ispiše, ne počinji uživo; pusti snimak.
- Terminal sa velikim fontom (bar 18), editor sa otvorenim `.claude/agents/code-reviewer.md`.
- U drugom jezičku otvoren [promptovi.md](promptovi.md).
- Ugašena obaveštenja. Proverena mreža; telefon kao rezervna mreža.

## Demonstracija (8:00 – 15:00)

**1. Fajl subagenta (1 min).** Pokažem `code-reviewer.md` u editoru.

Govorim: „Ovo je ceo subagent: obično uputstvo i zaglavlje. Bitna su tri polja. `description` čita glavni
agent da odluči kada da ga pozove. `tools` nema Edit ni Write, pa revizor ne može da menja kod. `model: sonnet`
znači da rutinski pregled radi jeftiniji model.“

**2. Pokretanje i prompt (1 min).** `claude`, pa nalepim prompt B.

Govorim: „Tražim isti posao kao bez subagenata, samo kažem ko radi pregled, a ko testove.“

**3. Rad (3 do 4 min).** Glavni agent piše kod, pa pokreće dva subagenta.

Govorim dok radi: „Vidite da se pojavljuju dva subagenta. Oni čitaju fajlove i pokreću testove u svom
kontekstu. Glavni agent od njih dobija samo izveštaj, ovo što sad vidite.“

Ako revizor ili pisac testova nađe grešku, pokazati kako glavni agent ispravlja kod i ponovo pokreće testove.

**4. `/context` (1 min).**

Govorim: „Ovo je zauzeće konteksta glavnog agenta. Očekivao sam da će biti mnogo manje nego bez subagenata.
U mojim merenjima nije bilo: 55 hiljada tokena sa subagentima, 52 bez. Pogledajte šta je glavni agent radio
pre delegiranja: sam je pročitao kod. Subagent štedi kontekst samo ako glavni agent ne radi isti posao. Ono
što se jeste promenilo vidi se na sledećem slajdu: skupi model je radio manje.“

**Ako agent ne delegira sam:** nalepim rezervne promptove `@agent-code-reviewer` i `@agent-test-writer`
iz [promptovi.md](promptovi.md) i to kažem naglas: „Automatsko delegiranje nije zagarantovano; zato postoji i
ručni poziv.“

**Ako demonstracija ne uspe** (mreža, limit): pustim rezervni snimak od istog mesta.

## Posle nastupa

```bash
git restore . && git clean -fd app tests
git switch ii-4-subagenti
git branch -D proba-ii4
```
