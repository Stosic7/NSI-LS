# Beleške za govor (II-4)

Isti tekst je u beleškama slajdova u subagenti.pptx.

## 1. Naslov

Dobar dan. Ja sam Aleksandar Filipović i govorim o subagentima i agentnim timovima u Claude Code-u: kako glavni agent deli posao na specijalizovane pomoćnike i šta se time dobija.

## 2. Mesto u grupi II

Sve teme grupe II rade na istom malom REST servisu. Luka je u II-1 pokazao osnovni tok rada sa jednim agentom. Ja pokazujem šta se dešava kad se taj posao podeli: pregled koda i testovi idu posebnim agentima. Veštine iz II-3 su srodna tema; razliku ću pokazati za par minuta.

## 3. Problem

Kad jedan agent radi sve, sve završava u jednom kontekstu: kod koji je pročitao, diff, ceo ispis testova, razmišljanje o pregledu. Kontekst je ograničen; što je puniji, model lošije prati bitno i sesija se ranije sažima. Drugi problem su uloge: isti agent piše kod, pregleda ga i testira. To je kao da programer sam sebi radi code review.

## 4. Rešenje

Subagent je poseban agent sa svojim kontekstom, svojim uputstvom i ograničenim alatima. Glavni agent mu napiše zadatak; subagent radi i vraća samo sažetak. Diff, ispis testova i fajlovi koje je čitao ostaju kod njega. Glavni agent ostaje čist za ono što je njegov posao.

## 5. Fajl subagenta

Ovo je ceo subagent: zaglavlje i obično uputstvo. Tri polja su bitna. Description čita glavni agent da odluči kada da ga pozove; reč PROAKTIVNO ga podstiče da to radi sam. Tools: revizor nema Edit ni Write, pa ne može da menja kod koji pregleda. Model: rutinski pregled radi Sonnet, jeftiniji model. Fajl je u .claude/agents, pa ga dobija svako ko klonira repozitorijum.

## 6. Kada da, kada ne

Subagent počinje od nule: ne vidi razgovor, pa mu sve mora pisati u zadatku. Zato se isplati za samostalan posao koji proizvodi mnogo izlaza, kao testovi ili pregled, ili za posao sa drugačijim dozvolama. Za brzu izmenu ili česta pitanja sa programerom samo usporava i troši tokene.

## 7. Subagent ili veština

Nikola je u II-3 pokazao veštine. Razlika: veština se učitava u isti kontekst glavnog agenta, kao dodatno uputstvo. Subagent je drugi agent sa svojim kontekstom. Ako agentu treba znanje, to je veština. Ako treba da neko drugi uradi posao i javi rezultat, to je subagent. Mogu i zajedno: subagent može da učita veštinu.

## 8. Demonstracija

Prelazim u terminal. Prompt je u ii-4/demo/promptovi.md. Tražim novi endpoint sa brojem zadataka i kažem da pregled radi code-reviewer, a testove test-writer. Dok radi, pokazujem kako se pojavljuju dva subagenta i šta glavni agent od njih dobija. Na kraju /context. Ako demonstracija ne uspe, puštam snimak.

## 9. Rezultati

Isti zadatak sam pustio sa i bez subagenata, na dva zadatka: mali endpoint i pregled celog servisa sa testovima. Očekivao sam da će kontekst glavnog agenta biti manji. Nije: razlika je manja od jednog procenta. Iz zapisa se vidi zašto: glavni agent je pre delegiranja sam pročitao sav kod, da bi napisao dobar zadatak, i na kraju je sam ponovo pokrenuo testove. Subagenti štede kontekst tek kad glavni agent ne radi isti posao i kad je izlaz velik, a ovaj projekat je mali. Ono što se promenilo: skupi model je na većem zadatku napisao 62 odsto manje, jer je posao radio Sonnet; testova je bilo 66 umesto 44, a pregled je prijavio pet problema umesto tri. Na malom zadatku je agent bez subagenata našao grešku koju revizor nije video, jer je revizor gledao samo diff.

## 10. Agentni timovi

Agentni tim je korak dalje: više punih Claude Code sesija, jedna je vođa. Članovi šalju poruke jedni drugima i uzimaju zadatke sa zajedničke liste. Funkcija je eksperimentalna i uključuje se promenljivom okruženja, radi samo u interaktivnoj sesiji i troši znatno više tokena. Dokumentacija je preporučuje za istraživanje iz više uglova i nezavisne module; za ovakav sekvencijalan posao bolji su subagenti.

## 11. Podela posla u timu

Tema traži vezu sa podelom posla u timu, i ona je direktna. Subagenti preslikavaju uloge koje tim ljudi već ima: neko piše, neko pregleda, neko testira, i svako ima svoja prava. Agentni tim liči na tim koji se sam organizuje oko table sa zadacima, pa ima i iste probleme kao ljudi.

## 12. Ograničenja

Ovo su stvarni slučajevi iz mojih proba. Prvo: glavni agent je posao radio dvaput, pa ušteda konteksta nije došla. Drugo: zadatak koji glavni agent napiše jači je od uputstva u fajlu subagenta; tražio je nov fajl sa testovima i subagent ga je poslušao. Treće: revizor vidi samo ono što mu se da; dobio je diff i nije video staru grešku u PATCH-u. Četvrto: revizor ima Bash, pa je „samo čita“ dogovor, a ne zabrana; pravu zabranu daju dozvole ili hook, teme II-2 i II-5. Agentni timovi su uz to eksperimentalni i rade samo interaktivno.

## 13. Zaključak

Zaključak u jednoj rečenici: podeli posao, ne kontekst. Subagent dobija svoj kontekst i svoja pravila, a glavnom agentu vraća samo sažetak. Sve što sam pokazao, sa uputstvom za ponavljanje i izmerenim brojevima, je u repozitorijumu. Hvala; pitanja?
