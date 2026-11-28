# Pitanja koja profesor može da postavi

Kratki odgovori, mojim rečima. Dopunjava se posle svakog dela. Tvrdnje označene sa (ogled) proverene su
pokretanjem koda 28.11.2026, ne po sećanju.

## O kodu

**Zašto tri modela (`TaskCreate`, `TaskUpdate`, `Task`), a ne jedan?**
Klijent ne šalje isto što servis vraća. `TaskCreate` nema `id` ni `created_at`, jer ih dodeljuje servis, pa
klijent ne može da ih podmetne. `TaskUpdate` ima sva polja opciona, jer se menja samo deo. `Task` je potpun
zadatak koji se čuva i vraća.

**Zašto prazan naslov vraća 422, a ne 400?**
Zahtev je ispravan JSON, ali sadržaj ne prolazi pravilo `min_length=1`. FastAPI za neuspelu proveru modela
sam vraća 422 (Unprocessable Content). 400 bi značio da je sam zahtev neispravno sastavljen.

**Zašto PATCH, a ne PUT?**
PATCH menja samo poslata polja. PUT zamenjuje ceo resurs, pa bi klijent morao da pošalje i naslov i opis i
status svaki put.

**Čemu služi `exclude_unset=True` u `storage.update`?**
`model_dump()` bez toga vraća sva tri polja, a neposlata imaju vrednost `None`. Tada bi `PATCH /tasks/1` sa
`{"done": true}` upisao `title=None` i `description=None`: odgovor je 200, ali je naslov izgubljen (ogled).
Sa `exclude_unset=True` u rečniku ostaje samo `done`. Grešku hvata test `test_update_task_keeps_other_fields`.

**Čemu služi fixture `prazno_skladiste`?**
Skladište je jedan objekat u memoriji koji dele svi testovi. Fixture ga prazni pre svakog testa, pa svaki
test kreće od praznog stanja i `id` kreće od 1. Bez njega padaju 4 testa (ogled): `test_list_tasks_empty`
(lista nije prazna), `test_list_tasks`, `test_get_task` i `test_update_task_keeps_other_fields` (zadatak sa
`id` 1 je ostatak iz ranijeg testa). `autouse=True` znači da važi za svaki test bez navođenja.

**Zašto nema baze podataka?**
Primer treba da bude „Hello World“: instalacija u jednoj komandi, bez spoljnih servisa. Cena je da podaci
nestaju kad se servis ugasi.

**Zašto nepostojeći zadatak vraća 404, a brisanje 204?**
404 znači da resurs na toj adresi ne postoji. 204 znači da je zahtev uspeo i da odgovor nema sadržaj.

## O git-u

**Šta je tag `pocetak` i zašto se ne koristi `git reset --hard pocetak`?**
Tag je trajna oznaka jednog komita. `reset --hard` pomera granu `main` nazad na taj komit: svi kasniji komitovi
(README, prezentacija) nestaju sa grane, a nekomitovane izmene se brišu zauvek. Zato se proba radi na
privremenoj grani `proba`; njenim brisanjem nestaje samo ono što je urađeno u probi, `main` se ne menja.

**Šta je grana?**
Pokazivač na komit koji se pomera sa svakim novim komitom. Nova grana ne kopira fajlove, samo dodaje još
jedan pokazivač.

## O alatu

(Dopunjava se uz scenario i prezentaciju. Izvor činjenica: `cinjenice-claude-code.md`.)

## O temi predmeta

(Dopunjava se. Okvir iz pravila: testovi su „najpouzdaniji dokaz da nešto radi“; „ne prihvataj kod koji ne razumeš“.)
