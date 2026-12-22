# Beleške za govor (II-7)

Uz svaki slajd: šta se kaže i koliko traje. Iste beleške su i u prezentaciji, uz svaki slajd (Claude Slides,
prikaz beleški). Ukupno oko 15 minuta govora i 5 minuta demonstracije; vidi `demo/scenario.md`.

## 1. Naslov (20 s)

Dobar dan. Ja sam Miljan Mitić i predstavljam poslednju temu grupe II: Claude Agent SDK. Napravio sam Log
detektiva, agenta koji čita logove našeg zajedničkog servisa, nalazi uzrok kvara i piše izveštaj.

## 2. Mesto u grupi II (40 s)

Pravila traže da na početku kažem kako se tema nadovezuje na kolege. Ja sam poslednji u grupi. Sve što ste
videli kod kolega, dozvole i hookove, sada koristim iz sopstvenog Python programa, nad istim servisom za
zadatke koji je napravio Luka u temi II-1. Skills, subagente i plugine SDK podržava, ali ih ovde ne koristim.

## 3. Problem (1 min)

Claude Code je napravljen za programera koji sedi i odobrava korake. Ali mnogi poslovi nisu takvi. Kad servis
padne u tri ujutru, niko ne sedi za terminalom. Zadatak često nije pisanje koda, nego čitanje i zaključivanje.
I ako agent radi sam, program mora da odredi granice. Petlju možemo da pišemo sami, kao u temi I-5, ali to je
mnogo posla i lako se pogreši.

## 4. Rešenje (1 min)

Agent SDK je biblioteka koja istu petlju iz Claude Code-a ugrađuje u naš program. Pip paket u sebi nosi sam
Claude Code, pa ga ne treba posebno instalirati. Cela petlja je jedan poziv funkcije `query`: šaljem prompt i
opcije, a poruke stižu kako agent radi: poziv alata, tekst, na kraju rezultat sa cenom.

## 5. Četiri poluge kontrole (1 min)

Alati: agent ima samo alate za čitanje, plus dva naša. Edit i Bash uopšte nema. Dozvole: `dontAsk` znači da se
sve što nije unapred dozvoljeno odbija, jer niko ne sedi da odobri. Hook: Python funkcija pre svakog čitanja,
ne da agentu da pročita tajne. Granice: najviše 25 koraka i pola dolara po pokretanju. I `setting_sources`
prazno: moj CLAUDE.md sa računara ne utiče na agenta.

## 6. Kako radi Log detektiv (1 min)

Moj program šalje prompt i opcije. Unutra je petlja iz Claude Code-a: model bira alat, hook proverava
putanju, alat vraća rezultat. Agent ništa ne upisuje. Izveštaj upisuje moj program kada agent završi.
Bitno: redosled koraka bira model sam, ja ga samo opisujem u sistemskom promptu.

## 7. Kod (1 min)

Ovo je srce programa. Sve sa prethodnog slajda je jedan objekat sa opcijama. Sistemski prompt sa postupkom i
oblikom izveštaja, model, tri ugrađena alata, naš MCP server sa dva alata, dozvole, hook, i granice.

## 8. Sopstveni alat (1 min)

Zašto sopstveni alati, kad agent ume da čita fajlove? Log ima stotine redova. Python besplatno i uvek isto
prebroji i grupiše, a model dobije kratak tekst i nad njim rasuđuje. Alat je obična async funkcija sa
dekoratorom `tool`; SDK od dve takve funkcije pravi MCP server koji radi u mom procesu. Same funkcije su
obične i testiraju se pytest-om, bez ključa.

## 9. Hook (1 min)

Ista ideja kao u temi II-5, samo napisana kao Python funkcija. SDK je zove pre svakog Read, Grep ili Glob
poziva. Ako je putanja tajna ili van repozitorijuma, vraćam `deny` i razlog, i model to vidi kao odbijen
poziv. Model ne može da pregovara sa ovom funkcijom. Svi slučajevi iz tabele su u testovima.

## 10. Tri scenarija (1 min)

Servis nije imao logove, pa sam dodao middleware koji svaki zahtev upisuje kao jedan JSON red, i dva kvara
koji se uključuju promenljivom okruženja, podrazumevano isključeni, pa Lukini testovi i dalje prolaze. Treći
scenario je najvažniji: tu servis nije kriv, nego klijent. Tako proveravam da li agent stvarno zaključuje.

## 11. Demonstracija (5 min)

Po `demo/scenario.md`. Najkraće: jedan red loga, pokretanje nad `pad.log`, izveštaj u VS Code-u, testovi za
hook. Ako ima vremena, `los_klijent.log`.

## 12. Rezultati (1 min)

Rezultati iz pokretanja 18. decembra. Sva tri uzroka tačna. Najvažniji je treći red: agent je zaključio da je
kriv klijent i nije ni otvarao kod, jer nije bilo traceback-a. Sve brojke iz izveštaja proverio sam u
logovima. I dobro je što agent jasno kaže šta zna, a šta zaključuje.

## 13. Bolji alat, jači dokaz (1 min)

U prvom pokretanju agent je za usporenje morao da zaključuje posredno i sam je to napisao. Dodao sam u
sažetak trend trajanja: log se deli na pet intervala. U sledećem pokretanju isti model nad istim logom naveo
je tu tabelu kao dokaz. Pouka: agent vidi onoliko koliko mu alati pokažu.

## 14. Troškovi (45 s)

Jedno pokretanje košta oko četiri centa, sva četiri ukupno 17 centi. Za pet dolara kredita to je oko sto
pokretanja. Testovi ne koštaju ništa. Važno: Pro pretplata nije dovoljna, SDK traži API ključ, i besplatna
varijanta ne postoji.

## 15. Poređenje (45 s)

Ako sami pišemo petlju, kao u I-5, imamo potpunu kontrolu, ali i sav posao. `claude -p` iz VIII-3 je dobar
za jedan zadatak bez koda. SDK je između: petlju piše Anthropic, a ja biram alate, dozvole i hookove. Tema
VIII-7 radi istu vrstu zadatka, ali je tamo fokus na održavanju.

## 16. Ograničenja (1 min)

Sve stvarni slučajevi. Agent je napravio dve sitne greške, pa izveštaj treba proveriti. Kvarovi su obeleženi
u kodu radi razumljivosti, što agentu olakšava posao. Rezultat se menja od pokretanja do pokretanja. Hook
proverava putanju, ali nije pravi sandbox. I logovi su veštački; pravi mogu da sadrže lične podatke, a sve
što agent pročita ide modelu.

## 17. Zaključak (30 s)

Agent SDK daje proverenu petlju iz Claude Code-a, a program daje granice: alate, dozvole, hook i budžet.
Agent je u tri od tri slučaja našao tačan uzrok, za četiri centa po pokretanju. Upotreba AI-ja: plan, kod,
testove i README pisao je Claude po mojim odlukama; sve je opisano u README-u. Hvala, pitanja.
