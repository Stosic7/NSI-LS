# Rezervni snimak demonstracije

Snimak iste demonstracije koja se izvodi uživo. Pušta se ako uživo ne uspe (mreža, limit, nedostupan model).

> Snimak: [demonstracija.mp4](demonstracija.mp4), snimljen 21.12.2026. Samo ekran, bez zvuka: na odbrani ga
> komentarišem uživo. Isečeni su delovi u kojima se na ekranu ništa ne dešava (kopiranje promptova, čekanje
> na odobravanje) i upit o Chrome-u na početku, pa traje 4:23 umesto 7:30. Smanjen je na 1180×1080 i ima 9 MB.

## Šta se snima

Cela demonstracija iz [../demo/scenario.md](../demo/scenario.md), od unošenja prvog prompta do `git log` na
kraju, u jednom komadu, bez montaže. Cilj je 6 do 7 minuta. Govori se isto što i uživo, da snimak može da
se pusti sa tonom ili da se komentariše preko njega.

Snima se tek kad je scenario izmeren u probama uživo i više se ne menja.

## Priprema ekrana

- **Rezolucija ekrana:** 1920×1080 (System Settings → Displays). Veća rezolucija daje sitan tekst na projektoru.
- **VS Code:** veličina fonta terminala 18 (`terminal.integrated.fontSize`), editora 16. Uvećanje prozora
  Cmd + po potrebi. Tekst mora da se čita sa tri metra od laptopa.
- **Prozor:** VS Code preko celog ekrana; levo stablo fajlova, dole terminal preko pola visine.
- **Ugašeno:** obaveštenja (Focus → Do Not Disturb), drugi prozori, sve sa ličnim podacima.
- **Stanje projekta:** sveža grana `proba` od `main`, `pytest -q` ispisuje `12 passed`.

## Snimanje na macOS-u

Ugrađeni alat, bez instalacije:

1. Cmd+Shift+5.
2. „Record Entire Screen“.
3. Options → Microphone: ugrađeni mikrofon; Save to: Desktop.
4. „Record“. Kraj: dugme za zaustavljanje u gornjoj traci, ili Cmd+Control+Esc.

Dobija se `.mov` fajl na Desktop-u. Pogledati ga ceo pre nego što se bilo šta briše.

## Veličina fajla i GitHub

GitHub odbija fajl veći od 100 MB i upozorava za fajl veći od 50 MB. Snimak ekrana od 7 minuta može biti i
veći, pa prvo proveriti:

```bash
ls -lh ~/Desktop/*.mov
```

**Ako je do 50 MB:** ide pravo u repozitorijum.

```bash
cp ~/Desktop/IME-SNIMKA.mov snimak/demonstracija.mov
```

**Ako je veći:** smanjiti ugrađenim alatom na 1080p.

```bash
avconvert --source ~/Desktop/IME-SNIMKA.mov --preset Preset1920x1080 --output snimak/demonstracija.mov --progress
```

Ako je i dalje preko 50 MB, isto sa `--preset Preset1280x720`, pa proveriti da se tekst i dalje čita.

**Ako ni to nije dovoljno:** fajl se stavlja uz izdanje na GitHub-u (Releases prima fajlove do 2 GB), a u
README ide link. Fajl je i dalje „u repozitorijumu“ u smislu pravila, jer je javno dostupan na istoj adresi.

`ffmpeg` na ovom računaru trenutno ne radi (nedostaje mu biblioteka posle ažuriranja Homebrew-a), pa
uputstvo ne zavisi od njega. Popravlja se sa `brew reinstall ffmpeg`.

## Na dan odbrane

- Snimak mora da bude i **lokalno na laptopu**, ne samo na GitHub-u: ako nema mreže, nema ni GitHub-a.
- Otvoriti ga unapred u QuickTime Player-u, pauziranog na početku.
- Proveriti ton na zvučnicima učionice ili se pripremiti da se komentariše bez tona.
