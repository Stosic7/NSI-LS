# Promptovi za demonstraciju II-4

Tačan tekst koji se unosi u Claude Code. Duge promptove nalepi odavde. Objašnjenje je u
[scenario.md](scenario.md).

Oba prompta traže isti posao; razlika je samo u tome ko radi pregled i testove.

## A. Bez subagenata (za poređenje)

```text
Dodaj endpoint GET /tasks/stats koji vraća broj zadataka u obliku {"total": 3, "done": 1, "open": 2}. Logiku stavi u TaskStorage u app/storage.py, a u app/main.py samo endpoint. README.md i postojeće testove ne menjaj. Ne komituj. Kad završiš implementaciju, sam pregledaj svoje izmene kao revizor koda (ispravnost, HTTP statusi, granični slučajevi), zatim napiši testove u tests/test_tasks.py (uobičajen slučaj, prazno skladište, bar jedan granični slučaj) i pokreni sve testove sa python -m pytest -q. Na kraju mi daj kratak izveštaj: šta je urađeno, šta je pregled našao, rezultat testova.
```

Varijanta A se radi bez fajlova u `.claude/agents/` (sveža grana od `main`), da glavni agent ne bi ipak
delegirao.

## B. Sa subagentima (uživo)

```text
Dodaj endpoint GET /tasks/stats koji vraća broj zadataka u obliku {"total": 3, "done": 1, "open": 2}. Logiku stavi u TaskStorage u app/storage.py, a u app/main.py samo endpoint. README.md i postojeće testove ne menjaj. Ne komituj. Kad završiš implementaciju, pregled izmena delegiraj subagentu code-reviewer, a pisanje i pokretanje testova subagentu test-writer. Ako neko od njih nađe grešku u kodu, ispravi je i ponovo pokreni testove sa python -m pytest -q. Na kraju mi daj kratak izveštaj: šta je urađeno, šta je pregled našao, rezultat testova.
```

## Posle oba

```text
/context
```

## Rezerva: ručni poziv subagenta

Ako glavni agent ne delegira sam:

```text
@agent-code-reviewer pregledaj izmene
```

```text
@agent-test-writer napiši i pokreni testove za GET /tasks/stats
```
