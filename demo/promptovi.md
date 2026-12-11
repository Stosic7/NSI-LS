# Promptovi za demonstraciju

Tačan tekst koji se unosi u Claude Code, redom. Duge promptove nalepi odavde (kucanje bi potrošilo minut);
kratke otkucaj. Objašnjenje svakog koraka je u [scenario.md](scenario.md).

## 1. Istraži

```text
Objasni mi ukratko ovaj projekat: čemu služi svaki fajl u app/ i tests/ i kojom komandom se pokreću testovi. Ništa ne menjaj.
```

## 2. Isplaniraj

Prvo uključi režim planiranja: Shift+Tab dok u statusnoj liniji ne piše `plan mode on` (na verziji 2.1.197 dva
pritiska). Zatim nalepi:

```text
Hoću da GET /tasks dobije dva opciona query parametra:
- done (true ili false): vraća samo završene ili samo nezavršene zadatke;
- search (tekst): vraća zadatke čiji naslov sadrži taj tekst, bez razlike velikih i malih slova.
Parametri mogu da se kombinuju. Bez parametara ponašanje ostaje isto kao sada.
Filtriranje stavi u TaskStorage.list_all u app/storage.py, a u app/main.py samo prosledi parametre.
Testove dodaj u tests/test_tasks.py. Postojeće testove i README.md ne menjaj.
```

## 2a. Ispravka plana

Kad se plan pojavi, ne pritiskaj Enter (to bi izabralo „Yes, and use auto mode“). Pritisni taster 3,
„Tell Claude what to change“ (u novijim verzijama opcija se zove „No, keep planning“), pa nalepi:

```text
Dopuni plan sa dva testa: da neispravna vrednost, na primer done=mozda, vraća 422, i da pretraga ne gleda opis (description), samo naslov.
```

Rezervna ispravka, ako plan već sadrži oba testa:

```text
Dopuni plan: imena novih testova neka počinju sa test_filter_ ili test_search_, da se u izveštaju vide odvojeno od starih.
```

## 3. Implementiraj

Na pitanje o planu pritisni taster 2, „Yes, manually approve edits“. Svaku izmenu pročitaj u diff-u i prihvati
(Enter na „1. Yes“).
Kad agent završi, sam pokreni testove:

```text
! pytest -q
```

Zatim pregled svih izmena odjednom:

```text
/diff
```

## 4. Komituj

```text
Komituj ove izmene. Poruka neka bude na srpskom, latinicom sa slovima č, ć, š, ž, đ: u prvom redu šta je dodato, ispod toga jedna rečenica o tome kako radi.
```

Zatim istorija i razlika u odnosu na glavnu granu:

```text
! git log --oneline -3
```

```text
! git diff main --stat
```
