# Beleške za govor

Isti tekst je u beleškama svakog slajda u PowerPoint-u. Pravi se skriptom `izvor/napravi.js`.

| Slajd | Naslov | Trajanje |
| --- | --- | --- |
| 1 | Claude Code: prvi koraci i osnovni tok rada | 1 min |
| 2 | Pisanje koda nikad nije bilo najteži deo | 1,5 min |
| 3 | Agent u terminalu, kontrola kod tebe | 1 min |
| 4 | Isti posao, drugi alati: grupa III | 1 min |
| 5 | Instalacija i prijava: tri komande | 1,5 min |
| 6 | Osnovne komande | 1,25 min |
| 7 | Režimi rada: Shift+Tab | 1,25 min |
| 8 | Tok rada u četiri koraka | 1,5 min |
| 9 | Uživo: filtriranje i pretraga zadataka | 7 min |
| 10 | Gde Claude Code čuva sesije | 0,75 min |
| 11 | Ograničenja | 1,25 min |
| 12 | Agent piše kod. Inženjer odlučuje i proverava | 0,5 min |

Ukupno: oko 12,5 minuta govora i 7 minuta demonstracije, uz pola minuta rezerve.

## 1. Claude Code: prvi koraci i osnovni tok rada (1 min)

Dobar dan. Ja sam Luka Stošić i otvaram grupu o Claude Code-u. Moja tema je osnova: kako se alat instalira, kako se prijaviš, koje su osnovne komande i kako izgleda normalan rad u četiri koraka.

Na dnu vidite celu grupu. Ja pokazujem osnovni tok rada na malom REST servisu. Kolege posle mene na isti alat dodaju svoje: memoriju i dozvole, skills, subagente, hooks, plugins i na kraju SDK. Sve što danas samo pomenem u jednoj rečenici, neko od njih obrađuje detaljno.

Plan: desetak minuta priče, sedam minuta demonstracije uživo, pa ograničenja i zaključak.

## 2. Pisanje koda nikad nije bilo najteži deo (1,5 min)

Zašto ovaj alat uopšte postoji? AI danas piše kod brzo. Ali pisanje koda nikad nije bilo najteži deo posla. Najteže je odlučiti šta tačno treba napraviti i biti siguran da to što je napravljeno radi.

Asistent u prozoru za ćaskanje tu pomaže samo donekle. Prvo, ne vidi projekat: zna samo ono što mu nalepim. Drugo, ne može ništa da proveri: ne pokreće testove. Treće, sve prenosim ručno: kod tamo, greške nazad.

Agent koji sam čita fajlove i pokreće komande rešava sva tri. Ali otvara četvrti problem: ako mu sve prepustim, dobijam kod koji niko nije pročitao. Zato dobar alat mora da da i kontrolu. O tome je ostatak priče.

## 3. Agent u terminalu, kontrola kod tebe (1 min)

Claude Code je agent koji radi u terminalu, u folderu projekta. Postoji i kao dodatak za VS Code, ali je ispod isti alat.

Leva strana je ono što radi sam: čita i pretražuje projekat, menja fajlove, pokreće testove i git. Time rešava ona tri problema.

Desna strana je ono što ostaje kod mene, i to rešava četvrti. Mogu da tražim plan pre koda. Biram šta sme bez pitanja. Svaku izmenu vidim pre nego što je prihvatim. I sve mogu da vratim.

## 4. Isti posao, drugi alati: grupa III (1 min)

Claude Code nije jedini takav alat. Codex, Copilot, Cursor i Antigravity rade sličan posao, i svaki od njih je posebna tema u grupi III, u januaru.

Zato ovde poredim samo ono što mogu da tvrdim: koliko košta i da li postoji besplatna varijanta. Claude Code nema besplatan plan; najjeftinije je dvadeset dolara mesečno. Copilot je za studente besplatan.

Koji je bolji na istom zadatku, to je tema III-6. Ja druge alate nisam isprobao, pa o tome ne govorim.

## 5. Instalacija i prijava: tri komande (1,5 min)

Instalacija je jedna komanda u terminalu. Preporučena je ova, sa zvaničnog sajta; alat se posle sam ažurira. Postoje i Homebrew i npm, ali ova je preporučena.

Druga komanda proverava da radi i ispisuje verziju. Treća pokreće alat. Prvi put otvori pregledač i traži da se prijavim Claude nalogom.

Tu dolazimo do cene. Besplatan Claude nalog ne uključuje Claude Code. Treba plan Pro, dvadeset dolara mesečno; to je dovoljno za sve što danas pokazujem. Ja koristim veći plan, ali alat je isti.

Postoji i besplatan put: komanda ollama launch claude pokreće isti alat nad drugim, otvorenim modelom. Pravila kažu da su rezultati slabiji. Tu varijantu nisam isprobao.

## 6. Osnovne komande (1,25 min)

Ne treba pamtiti mnogo. Ovih devet pokriva svakodnevni rad.

Gornji red se kuca u običnom terminalu. claude pokreće sesiju u folderu u kom sam. Sa crta c nastavljam poslednji razgovor. Sa crta p dobijam jedan odgovor i izlaz, što služi za skripte.

Srednji red su komande unutar sesije i počinju kosom crtom. plan uključuje režim planiranja. diff pokazuje sve što je izmenjeno. rewind vraća kod i razgovor na raniju tačku.

Donji red su tri prečice. Uzvičnik izvršava komandu u terminalu bez izlaska iz alata. Znak et ubacuje fajl u poruku. A Escape prekida agenta kad krene pogrešno; ono što je do tada uradio ostaje.

## 7. Režimi rada: Shift+Tab (1,25 min)

Najvažnija prečica je Shift+Tab. Ona menja režim rada, to jest koliko agent sme da uradi bez pitanja.

U režimu Manual pita za svaku izmenu i svaku komandu. U režimu Accept edits fajlove menja bez pitanja. U režimu Plan samo čita i planira, a kod ne dira; njega ćete videti u demonstraciji. U režimu Auto radi sam, a u pozadini se proverava da li je radnja bezbedna.

Jedna stvar koja se nedavno promenila: novije verzije počinju u režimu Auto. Ako hoću da vidim i odobrim svaku izmenu, kao danas, moram da pređem u Manual.

Kako se ove dozvole trajno podešavaju za projekat, to je sledeća tema, II-2.

## 8. Tok rada u četiri koraka (1,5 min)

Sada sve to spajam u jedan postupak. Četiri koraka, uvek istim redom.

Istraži: pustim agenta da pročita projekat i objasni mi ga. Ništa se ne menja.

Isplaniraj: u režimu planiranja tražim da napiše šta će uraditi. Plan čitam i ispravljam. Ispraviti plan je jeftino; ispraviti kod je skupo.

Implementiraj: agent menja fajlove, a ja svaku izmenu pregledam. Na kraju testovi moraju da prođu. Testovi su dokaz da radi, ne njegova reč.

Komituj: izmenu čuvam u istoriju projekta, sa porukom koja kaže šta je urađeno.

Ovaj redosled nije moj. Tako ga uči zvanični kurs Claude Code 101. Sada ga pokazujem uživo.

## 9. Uživo: filtriranje i pretraga zadataka (7 min)

Projekat je mali REST servis za listu zadataka, sa dvanaest testova. Sada može samo da vrati sve zadatke. Hoću da doda dva parametra: done, da vrati samo završene ili nezavršene, i search, da traži po naslovu.

Radim na privremenoj grani, pa glavna ostaje netaknuta. Kod koji ćete videti nastaje sada; ništa nije pripremljeno unapred.

Prelazim u terminal. (Dalje po fajlu demo/scenario.md: istraži, isplaniraj i ispravi plan, implementiraj uz čitanje diff-a, komituj.)

Ako uživo ne uspe zbog mreže ili limita: puštam rezervni snimak iste demonstracije i komentarišem ga.

## 10. Gde Claude Code čuva sesije (0,75 min)

Jedna stvar koju malo ko zna: sve što ste videli ostaje zapisano na mom računaru. Claude Code čuva svaku sesiju lokalno, u skrivenom folderu .claude u mom korisničkom folderu. Za svaki projekat postoji poseban folder, čije je ime putanja projekta sa crticama umesto kosih crta. U njemu je po jedan fajl za svaku sesiju, u formatu JSONL: svaka linija je jedan zapis, poruka, poziv alata ili rezultat. Na slajdu je fajl sesije iz demonstracije; kad sam izašao iz alata, ispisao je komandu za nastavak sa istim ID-om.

Zato claude --continue nastavlja poslednju sesiju u tom folderu, a /resume nudi spisak starih.

Dve stvari treba znati. Posle 30 dana stare sesije se same brišu; to menja podešavanje cleanupPeriodDays. I fajlovi nisu šifrovani: ako agent pročita .env ili komanda ispiše lozinku, to ostaje zapisano u fajlu sesije.

## 11. Ograničenja (1,25 min)

Alat ima i mane, i treba ih reći.

Prva je iz moje probe: usred rada prešao je na engleski, iako sam sve pisao na srpskom.

Druga je funkcija ultracode. Uključuje se komandom /effort ultracode, i tada Claude svaki ozbiljniji zadatak pretvara u workflow: skriptu koja pokreće više agenata odjednom, podrazumevano do šesnaest istovremeno. Zvuči kao jača verzija, ali zvanična dokumentacija sama navodi cenu, i to je citat na slajdu: svaki zahtev troši više tokena i traje duže nego isti zahtev bez workflow-a, i to važi za svaki zadatak u sesiji. Na pretplati to znači da se ranije stiže do limita za sesiju ili za nedelju. Uz to, alat inače upozori kad workflow pređe 25 agenata ili milion i po tokena, ali dok je ultracode uključen, to upozorenje se ne prikazuje. Dokumentacija kaže da workflow ima smisla kad je zadatak veći nego što jedan agent može da drži u kontekstu. Naš zadatak to nije, pa bi ultracode ovde samo trošio. Isključuje se sa /effort ultracode off.

Opšta ograničenja su u donjem redu: nije besplatan, zavisi od mreže, rezultat nije isti svaki put, i ne treba mu slati poverljive podatke.

## 12. Agent piše kod. Inženjer odlučuje i proverava (0,5 min)

Da zaključim. Agent je pisao kod, ali sam ja odlučio šta se pravi, ispravio plan, pročitao svaku izmenu i proverio testovima. To su tri navike koje nosite odavde: plan pre koda, diff pre prihvatanja, testovi kao dokaz.

Sve što ste videli možete da ponovite: repozitorijum je javan, a u README-u su tačne komande i promptovi.

Kako agentu trajno reći pravila projekta i šta sme bez pitanja, to je sledeća tema, II-2. Hvala. Pitanja?
