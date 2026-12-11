# Scenario demonstracije (7 minuta)

Šta radim, šta kucam i šta govorim. Tačan tekst promptova je u [promptovi.md](promptovi.md).

> Detaljna verzija za vežbanje, sa tačnim tasterima i prikazima ekrana, je
> [../priprema/vodic-za-nastup.pdf](../priprema/vodic-za-nastup.pdf) (provereno 11.12.2026. na verziji 2.1.197).
>
> Stanje: nacrt od 29.11.2026. Promptovi su jednom isprobani bez interaktivnog prikaza (vidi `STANJE.md`,
> odeljak „Ograničenja zabeležena u probama“): agent je radio oko 2 min 50 s, što ostavlja oko 4 minuta za
> govor, čitanje i odobravanje. Vremena i izgled ekrana još nisu izmereni uživo.

## Priprema pre izlaska (ne ulazi u 7 minuta)

```bash
cd ~/Faks/NSI-LS
git switch main
git switch -c proba
source .venv/bin/activate
pytest -q
```

Alat (`claude`) se pokreće uživo, na početku demonstracije. Ako pri pokretanju iskoči dijalog
„Try the new fullscreen renderer?“, zatvara se tasterom Esc.

- `pytest -q` mora da ispiše `12 passed`. Ako ne ispiše, ne počinji uživo; pusti snimak.
- VS Code: levo stablo fajlova, dole terminal preko pola ekrana, font terminala bar 18.
- U drugom jezičku otvoren `demo/promptovi.md`, za kopiranje dugih promptova.
- Zatvoreno sve što šalje obaveštenja. Wi-Fi proveren, telefon spreman kao rezervna mreža.

## Korak 1: Istraži (0:00 – 1:00)

**Radim:** nalepim prompt 1.

**Govorim:** „Pre nego što išta tražim, pustim ga da pročita projekat. Ne objašnjavam mu ja strukturu; on sam
otvara fajlove i čita ih. Gledajte koje fajlove otvara. Na kraju kaže i kako se pokreću testovi, što će mu
trebati da sam proveri svoj rad.“

**Publika vidi:** spisak fajlova koje čita i kratak opis projekta. Nijedan fajl nije izmenjen.

## Korak 2: Isplaniraj (1:00 – 3:00)

**Radim:** Shift+Tab dok ne piše `plan mode on` (na verziji 2.1.197 dva pritiska). Nalepim prompt 2; u terminalu
se prikazuje skraćeno, kao `[Pasted text #1 +5 lines]`, pa ceo tekst pokazujem u editoru.

**Govorim, dok menjam režim:** „Shift+Tab menja režim rada. U ovom režimu sme da čita i istražuje, ali ne sme
da menja kod. Prvo hoću plan.“

**Govorim, dok piše plan:** „Prompt je namerno precizan: koji parametri, koji fajl, gde idu testovi i šta ne
sme da dira. Što je zahtev precizniji, rezultat je predvidljiviji.“

**Radim, kad se plan pojavi:** ne pritiskam Enter (strelica je na „Yes, and use auto mode“) ni Shift+Tab (odobrava
plan). Pročitam plan naglas u dve rečenice, pritisnem taster 3, „Tell Claude what to change“, i nalepim prompt 2a.

**Govorim:** „Plan je dobar, ali fale mu dva granična slučaja: šta ako neko pošalje done=mozda, i da li
pretraga gleda opis. Plan je jeftino ispraviti. Kod je skuplje.“

**Publika vidi:** plan, moju ispravku i dopunjen plan sa dva dodatna testa.

## Korak 3: Implementiraj (3:00 – 5:30)

**Radim:** pritisnem taster 2, „Yes, manually approve edits“. Za svaku izmenu pogledam diff i prihvatim (Enter
na „1. Yes“). Isto za upit da pokrene `pytest`.

**Govorim, na izmeni u `app/storage.py`:** „Crveno je obrisano, zeleno dodato. Ovde gledam jednu stvar:
da piše `is not None`. Da piše samo `if done`, vrednost false bi značila ‚bez filtera‘ i dobio bih sve zadatke.“

**Govorim, na izmeni u testovima:** „Stari testovi nisu dirani, novi su dodati na kraj. Testovi su moj dokaz
da ovo radi, pa ih čitam pažljivije nego kod.“

**Radim, kad završi:** `! pytest -q`, pa `/diff`.

**Govorim:** „Testove je pokrenuo i on, ali ih pokrećem i sam. Uzvičnik izvršava komandu u terminalu bez
izlaska iz alata. Bilo je 12 testova, sada ih je više i svi prolaze.“

**Publika vidi:** tri izmene u diff-u, moje prihvatanje svake i `passed` na kraju.

## Korak 4: Komituj (5:30 – 7:00)

**Radim:** nalepim prompt 4. Kad pita za dozvolu da pokrene git komande, pročitam poruku komita i odobrim.
Zatim `! git log --oneline -3` i `! git diff main --stat`. U `git log` proverim da poruka ima naša slova
(u probi 29.11. ih je izgubio).

**Govorim:** „Komit je sačuvana izmena sa opisom. Poruku je napisao on, ali je ja čitam pre nego što odobrim,
jer će je čitati kolege za šest meseci. U istoriji se vidi nov komit, a razlika prema glavnoj grani pokazuje
tačno tri fajla: skladište, endpoint i testovi.“

**Završna rečenica:** „Četiri koraka: istraži, isplaniraj, implementiraj, komituj. On je pisao kod, ali sam ja
odlučivao šta se pravi, čitao svaku izmenu i proverio testovima.“

## Ako nešto krene naopako

| Šta se desi | Šta radim |
| --- | --- |
| Nema mreže ili alat javlja grešku pri pokretanju | Puštam rezervni snimak i komentarišem ga uživo |
| Agent krene da menja nešto što nisam tražio | Esc (prekida ga, urađeno ostaje), kažem publici šta je pokušao, odbijem izmenu i ponovim zahtev |
| Odbijem izmenu pa hoću da kažem šta da promeni | Na upitu biram „No“ i napišem ispravku |
| Testovi padnu | Jedan pokušaj: „Testovi padaju. Popravi kod, ne testove.“ Ako ne prođe za pola minuta, snimak |
| Plan već sadrži oba testa iz ispravke | Koristim rezervnu ispravku iz `promptovi.md` |
| Kasnim više od minut | Preskačem `/diff` i `git diff main --stat` |

Greška agenta pred publikom nije propast: to je primer za slajd o ograničenjima. Kažem šta se desilo i kako
sam to primetio.

## Posle demonstracije

```bash
git switch main
git branch -D proba
```

Ako je ostalo nekomitovanih izmena, pre toga `git restore .` i `git clean -fd`.

## Šta još treba proveriti u probama uživo

- Koliko upita za izmenu i za komande stiže u koracima 3 i 4.
- Da li plan može da se pomera, da se vidi i donji deo sa testovima.
- Prelaz Cmd+Tab iz prikaza slajdova u VS Code i nazad.
- Da li `/diff` izgleda čitljivo na projektoru.
- Da li agent pri istraživanju čita i `demo/`, `priprema/` i `STANJE.md`, i koliko to usporava prvi korak.
- Stvarno trajanje svakog koraka, sa štopericom.
