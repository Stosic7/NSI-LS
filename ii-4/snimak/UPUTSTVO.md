# Rezervni snimak demonstracije II-4

Snimak iste demonstracije koja se izvodi uživo ([../demo/scenario.md](../demo/scenario.md), deo
„Demonstracija“). Pušta se ako uživo ne uspe.

> Stanje 13.12.2026: snimak još nije napravljen.

## Šta se snima

Od prikaza `code-reviewer.md` do `/context` na kraju, u jednom komadu, bez montaže. Cilj je 6 do 7 minuta.
Snima se tek kad je scenario isproban uživo i više se ne menja.

## Priprema ekrana

- Rezolucija 1920×1080; veći tekst se bolje čita na projektoru.
- Terminal: font bar 18.
- Ugašena obaveštenja i svi prozori sa ličnim podacima.
- Stanje projekta: sveža grana `proba-ii4` od `ii-4-subagenti`, `python -m pytest -q` ispisuje `12 passed`.

## Snimanje na Linuxu (GNOME)

Ugrađeni alat, bez instalacije:

1. Ctrl+Shift+Alt+R pokreće i zaustavlja snimanje celog ekrana (ili taster Print Screen, pa „Screencast“).
2. Snimak se čuva u `~/Videos/Screencasts/` kao `.webm`.

Ugrađeni alat ne snima mikrofon. Ako treba i glas, koristiti OBS Studio (`sudo apt install obs-studio`).

## Veličina fajla i GitHub

GitHub odbija fajl veći od 100 MB. Provera i smanjivanje:

```bash
ls -lh snimak.webm
ffmpeg -i snimak.webm -vf scale=1280:-2 -c:v libx264 -crf 28 -preset slow -c:a aac snimak.mp4
```

Ako je i dalje preveliki, snimak ide na YouTube (neizlistan) ili Google Drive, a ovde ostaje link. Kopiju
čuvati i lokalno na laptopu koji se nosi na odbranu.
