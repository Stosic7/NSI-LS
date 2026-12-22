# Rezervni snimak demonstracije (II-7)

Snimak iste demonstracije koja se izvodi uživo. Pušta se ako uživo ne uspe (mreža, API ključ, kredit,
nedostupan model).

> Stanje 22.12.2026: snimak je napravljen (`demonstracija.mp4`, 4 min 2 s, 1920×1080, 30 fps, oko 29 MB,
> **bez tona**: pušta se uz komentar uživo). Original sa Game Bar-a (68,7 MB, 60 fps, nemi zvučni zapis) je
> ponovo kodiran: uklonjen je prazan zvučni zapis i smanjen broj slika u sekundi, tekst je jednako oštar.
> Original je sačuvan lokalno kao `demonstracija-original.mp4` i git ga ne prati.

## Šta se snima

Koraci 1 do 5 iz [../demo/scenario.md](../demo/scenario.md), u jednom komadu, bez montaže: red loga,
pokretanje agenta nad `pad.log`, izveštaj u VS Code-u, testovi za hook i pokretanje nad `los_klijent.log`.
Cilj je 4 do 5 minuta. Govori se isto što i uživo, da snimak može da se pusti sa tonom ili da se
komentariše preko njega.

## Priprema ekrana

- **Rezolucija:** 1920×1080 (Podešavanja → Sistem → Ekran). Veća rezolucija daje sitan tekst na projektoru.
- **Terminal:** PowerShell preko celog ekrana, font 20 ili veći (Ctrl+točkić miša). Tekst mora da se čita sa
  tri metra.
- **VS Code:** uvećanje Ctrl+= dok se izveštaj ne čita lako.
- **Ugašeno:** obaveštenja (Fokus / Ne uznemiravaj), drugi prozori, sve sa ličnim podacima.
- **Nikad na ekranu:** sadržaj `.env` i stranica sa API ključevima.
- **Stanje projekta:** grana `ii-7-agent-sdk`, `.venv` aktiviran, `pytest -q` ispisuje `40 passed`.

## Snimanje na Windows-u

**Xbox Game Bar** (ugrađen, bez instalacije), snima jedan prozor:

1. Kliknuti u prozor terminala.
2. Win+Alt+R počinje snimanje; isto zaustavlja.
3. Snimak je u folderu Videos\Captures (Video\Snimci).

Game Bar snima samo prozor koji je u fokusu, pa prelazak u VS Code ne ulazi u isti snimak. Ako to smeta,
korak 3 (izveštaj) može da se pokaže u terminalu umesto u VS Code-u:

```powershell
Get-Content (Get-ChildItem agent\izvestaji\pad-*.md | Sort-Object LastWriteTime | Select-Object -Last 1).FullName
```

**OBS Studio** (besplatan, obsproject.com) snima ceo ekran, pa i prelaz između terminala i VS Code-a.
Izvor „Display Capture“, format snimka MP4.

Posle snimanja snimak pogledati ceo, sa tonom, pre nego što se bilo šta briše.

## Veličina fajla i GitHub

GitHub odbija fajl veći od 100 MB i upozorava za fajl veći od 50 MB.

```powershell
Get-ChildItem $HOME\Videos\Captures | Select-Object Name, @{n="MB";e={[math]::Round($_.Length/1MB,1)}}
```

**Do 50 MB:** ide pravo u repozitorijum, pod imenom `snimak/demonstracija.mp4`.

**Veći:** smanjiti na 1080p ili 720p, npr. u Clipchamp-u (ugrađen u Windows 11: Izvezi → 720p) ili sa
`ffmpeg`, ako je instaliran:

```powershell
ffmpeg -i ULAZ.mp4 -vf scale=-2:720 -c:v libx264 -preset veryfast -crf 28 -c:a aac snimak\demonstracija.mp4
```

Proveriti da se tekst i dalje čita.

**Ako ni to nije dovoljno:** fajl se stavlja uz izdanje (Releases) na GitHub-u, a u README ide link.

## Na dan odbrane

- Snimak mora da bude **lokalno na laptopu**, ne samo na GitHub-u: ako nema mreže, nema ni GitHub-a.
- Otvoriti ga unapred u plejeru, pauziranog na početku.
- Proveriti ton na zvučnicima učionice ili se pripremiti da se komentariše bez tona.
