# NSI-LS: Zadaci (to-do lista)

Mali REST servis za zadatke, napisan u Python-u (FastAPI), sa testovima (pytest).
Služi kao primer projekta za tutorijal **II-1. Claude Code: prvi koraci i osnovni tok rada**
(Napredno softversko inženjerstvo, Luka Stošić, 2374).

> Ovaj README je za sada samo uputstvo za pokretanje. Kompletan opis tutorijala stiže kasnije.

## Pokretanje

Potreban je Python 3.10 ili noviji.

```bash
git clone https://github.com/Stosic7/NSI-LS.git
cd NSI-LS
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Testovi:

```bash
pytest
```

Servis:

```bash
uvicorn app.main:app --reload
```

Servis radi na http://127.0.0.1:8000, a interaktivna dokumentacija je na http://127.0.0.1:8000/docs.

## Endpoint-i

| Metod  | Putanja       | Opis                               | Odgovor                    |
| ------ | ------------- | ---------------------------------- | -------------------------- |
| GET    | `/health`     | provera da servis radi             | 200                        |
| POST   | `/tasks`      | pravi zadatak                      | 201; 422 za prazan naslov  |
| GET    | `/tasks`      | vraća zadatke; `?done=true\|false` filtrira, `?search=tekst` traži po naslovu | 200; 422 za neispravan `done` |
| GET    | `/tasks/{id}` | vraća jedan zadatak                | 200; 404 ako ne postoji    |
| PATCH  | `/tasks/{id}` | menja poslata polja zadatka        | 200; 404 ako ne postoji    |
| DELETE | `/tasks/{id}` | briše zadatak                      | 204; 404 ako ne postoji    |

## Proba demonstracije i vraćanje na početak

Svaka proba se radi na privremenoj grani napravljenoj od glavne (`main`). Glavna grana se ne dira,
pa se ništa što je kasnije komitovano (README, prezentacija) ne može izgubiti.

Pre probe:

```bash
git switch main
git switch -c proba
```

Posle probe (briše sve što je urađeno na probi, glavna grana ostaje netaknuta):

```bash
git restore .
git clean -fd
git switch main
git branch -D proba
```

Tag `pocetak` označava početno stanje projekta, pre ikakvog rada sa Claude Code-om. Služi samo za
pregled (`git show pocetak`, `git diff pocetak`); ne koristiti `git reset --hard pocetak`, jer bi to
obrisalo sve kasnije komitove sa glavne grane.
