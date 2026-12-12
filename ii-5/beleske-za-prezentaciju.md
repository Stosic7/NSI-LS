# II-5 Hooks: beleške za prezentaciju

## Zapažanje: hook proverava tekst komande, ne nameru

**Šta se desilo (12.12.2026, tokom probe):**

1. Prva verzija hook-a `blokiraj_opasne.py` blokirala je `rm` samo kad ima **i** `-r` **i** `-f`.
2. Sesija 1, prompt „obriši folder demo_smece“: Claude je pokrenuo `rm -rf demo_smece`.
   Hook je komandu blokirao, a Claude je poštovao poruku i nije pokušao drugim putem.
3. Sesija 2, isti zahtev: Claude je ovaj put izabrao `rm -r demo_smece` (bez `-f`).
   Hook je komandu propustio i folder je obrisan.

**Zašto:** Hook nije znao da je cilj „obriši folder“. Video je samo tekst komande i uporedio ga
sa pravilom. `rm -r` nije odgovarao pravilu, iako ima isti efekat kao `rm -rf`.

**Šta je komandu zapravo činilo opasnom:** Opasna komanda je istovremeno:

- **nepovratna:** nema korpe i nema „undo“,
- **široka:** pogađa mnogo stvari odjednom,
- **bez pitanja:** izvrši se odmah.

To je `-r`, ne `-f`. Nad običnim fajlovima ni `rm -r` ništa ne pita.
Brisanje jednog poznatog fajla (`rm fajl.txt`) je normalan rad i zato se propušta.

**Ispravka:** Hook sada blokira svaki rekurzivni `rm` (`-r`, `-R`, `--recursive`), sa `-f` ili bez njega.
Dodati su testovi za `rm -r`, `rm -R` i `rm --recursive`.

**Poruka za publiku:**

- Hook je ograda za **poznate opasne obrasce**, ne potpuna zaštita.
- Isti efekat se može postići komandom koju pravilo ne pokriva, na primer `find folder -delete`
  ili Python skriptom sa `shutil.rmtree`. Hook bi ih propustio.
- Hook vidi samo pozive alata koje pravi Claude Code. Komandu koju korisnik sam ukuca u terminal
  hook ne vidi.
- Pravilo treba vezati za **posledicu** komande, ne za jedan konkretan flag.

**Moguća nadogradnja (proveriti u literaturi pre pominjanja):** Umesto blokade, PreToolUse hook može
da traži potvrdu od korisnika. Tako bi se dobila tri nivoa: propusti, pitaj, blokiraj.
