# Proba agentnog tima (ručno, interaktivno)

Agentni timovi rade samo u interaktivnoj sesiji (ne sa `claude -p`), pa se ova proba radi ručno. Traje oko
10 minuta i troši znatno više limita od subagenata: raditi je jednom.

## Priprema

```bash
cd NSI-LS
git switch ii-4-subagenti
git switch -c proba-tim
source .venv/bin/activate
```

Promenljiva se postavlja samo za ovu jednu sesiju, ne trajno. Dok je uključena, i obično delegiranje
subagentu pokreće člana tima, pa je ne ostavljati uključenu za demonstraciju sa subagentima.

```bash
CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1 claude
```

## Prompt

```text
Napravi agentni tim od tri člana za pregled ovog servisa iz tri ugla: jedan proverava ispravnost i HTTP statuse u app/main.py, jedan validaciju ulaza u app/models.py i app/storage.py, a jedan traži slučajeve koje testovi u tests/test_tasks.py ne pokrivaju. Neka razmene nalaze međusobno i neka se ne slažu ako misle drugačije. Kod ne menjajte. Na kraju mi daj zajednički izveštaj sa fajl:linija.
```

Ako umesto tima pokrene obične subagente, ponoviti: „Hoću agentni tim, ne subagente.“

## Šta posmatrati i zapisati

- Da li je napravio tim ili subagente iz prvog puta.
- Panel sa članovima: strelice gore/dole, Enter otvara člana, Esc izlazi. Ctrl+T prikazuje listu zadataka.
- Da li su članovi zaista slali poruke jedni drugima (vidi se u njihovim prepiskama).
- Da li je neko našao grešku sa `PATCH /tasks/{id}` i vrednošću `null` (vidi README, Rezultati).
- Koliko je trajalo i koliko je limita otišlo (`/usage` pre i posle).
- Šta nije radilo: sporo gašenje, zaglavljen zadatak, član koji ne odgovara.

Zapisano ide u README, odeljak „Ograničenja“, i na slajd 12.

## Kraj

```text
Ugasi sve članove tima.
```

```bash
git switch ii-4-subagenti
git branch -D proba-tim
```
