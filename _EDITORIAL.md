# Verejné vydanie

Použi čistú aktuálnu kópiu main. D je dátum uzávierky YYYY-MM-DD. Do vydania/D.md ulož iba verejný text. YAML obsahuje layout default, issue true, issue_date ako reťazec D, edition, title, description, permalink /vydania/D/ a questions. Questions je slovník s presným textom každého nadpisu ### ako kľúčom a jednou konkrétnou diskusnou otázkou k prípadu ako hodnotou. Pod jediným # nasleduje úvod a rubriky podľa pravidiel formátu 2.0. Každá správa má nadpis ### a zdroje v tvare [text](https://...). Prázdne rubriky od prechodu vynechaj. Nepoužívaj HTML ani Liquid.

Do _edition/D.txt zapíš len verejné údaje podľa vzoru _edition/2026-12-14.txt. Prvý riadok tvorí krátky slovenský titulok na kartu, krátky anglický a plný anglický titulok oddelené znakom |. Každý ďalší riadok patrí jednej správe ### v rovnakom poradí. Formát je:

ES,FR CNIL health,vendor 4|English headline|Complete English story with all qualifications and dates.

Polia pred zvislou čiarou sú krajiny, orgán (alebo -), témy a redakčná priorita 1 až 5. Kódy nájdeš v _data/labels.json (assets/labels.json je len šablóna). Pri novej krajine doplň jej názvy do súboru v samostatnej redakčnej úprave alebo použi platný dvojpísmenový kód, ktorý sa zobrazí priamo. INT použi pre nadnárodnú tému. Hodnoť prenositeľnosť, novosť, silu dôkazov a konkrétny následok. Päť bodov vyhraď najsilnejším príbehom týždňa. Vyhni sa opakovaniu rovnakej udalosti. V nedeľnom vydaní porovnaj hodnotenie s predošlými dňami. Plné texty a názvy píš bez znaku |. Zdrojové URL prevezme generátor.

Pred publikovaním porovnaj oba texty s verejnými zdrojmi. Nikdy nevkladaj neverejné podklady, interné pokyny ani texty určené pre iné kanály. Závislosti sú Python 3.10+, Pillow a PyYAML. Príkaz python _publish.py D /absolutna/cesta/review.json spusti v čistom klone s týmito dvoma novými súbormi. Vytvorí a odošle len šesť súborov vydania vrátane indexu. Nepoužívaj force push. Pri prístupe výlučne cez konektor vytvor výstupy cez python _build.py a až po úspechu totožnej kontroly _quality.py vytvor jeden nedeliteľný commit rovnakých šiestich súborov nad overenou revíziou main. Pri konflikte najprv znovu načítaj main a skontroluj, či už vydanie nepribudlo. Stav webu over samostatne.

Za základnými riadkami pridávaj samostatné riadky @ a bez medzery JSON podľa vzoru 2026-12-13.txt. Každé n označuje poradie správy od 1, všetky jej doplnky patria do jedného objektu. Pokutu označ "fine":true len pri doloženej pokute. Pri pokračovaní prevezmi rovnaký "case" ako v archíve iba pri totožnom prípade. "events" obsahuje zoznam [dátum ISO, poradové číslo odkazu od 1, slovenská veta, anglická veta]. Odlíš dátum udalosti od zverejnenia. Použi iba overené verejné informácie. Pri doloženom zistení porušenia možno pridať "articles":["5","32"] podľa skutočného výroku. Neodvodzuj porušenie len z témy.
Vyber maximálne jeden doložený prípad v kalendárnom týždni pre rubriku Rozhodli by ste rovnako? Pred výberom skontroluj, či už v tomto týždni nevyšiel. Odpoveď vysvetľuje, ako sa rozhodlo v danom prípade. Bez skóre a hodnotenia čitateľa. Pole quiz má 7 prvkov v poradí index správnej odpovede od 0, číslo odkazu od 1, otázka, tri alternatívy a vecné vysvetlenie výsledku. Všetkých päť textov je vždy dvojica [sk,en]. Over, že číslo odkazu smeruje na rozhodnutie alebo úradný súhrn. Ak v týždni chýba doložený prípad, nevymýšľaj ho. Pre hlasné čítanie a Espresso používaj samostatne zrozumiteľné titulky.

Pre radar používaj čísla článkov bez odsekov, raz na jednu správu. Pri relevantných správach priraď sector podľa najbližšieho odvetvia z public, education, tech, energy, gaming, media, industry, chat, housing, health, finance, travel, shopping, work. Pri prierezových témach ho môžeš vynechať.

## Plnohodnotné SK a EN vydanie
Tretie pole každého riadku obsahuje celý redakčne spracovaný anglický text vrátane konkrétnych dátumov, názvov, porovnateľných detailov, stavu konania, dôsledkov aj neistoty. Medzi odsekmi vlož doslovné znaky \n. Nikdy neposielaj len perex. Zachovaj poradie a význam správ. Pred vydaním skontroluj oba texty po odsekoch a zdrojoch. Všetky odkazy zo slovenskej správy generátor vloží aj do anglickej.
V jednom @ objekte pre každé n je povinná q (anglická otázka k prípadu zakončená otáznikom), pri n=1 aj intro (plný anglický úvod). Priraď pick 1 až 5 bez medzier najviac piatim položkám, pri menšom počte všetkým. Jednotka nesie hlavný príbeh. Ku každému pick vlož quick ako dve samostatne zrozumiteľné vety [sk,en], po jednej v každom jazyku. Neskracuj preč podstatnú neistotu.
Porovnanie rôznych prípadov má tvar "compare":["2026-12-08#5","Slovenské porovnanie","English comparison"]. Referencia D#n musí smerovať na skoršiu položku. Pomenuj odlišné fakty, právomoc, výsledok a medze porovnania. Zdroje musia byť pri oboch správach. Pokračovania toho istého prípadu prepájaj cez case a events. Každý nový verejný posun ulož iba raz. Stav a dátum kontroluj v pôvodných registroch aj pri neskoršom zrušení, odvolaní či doplnení prvého odhadu. Staršie články neprepisuj.
Pole note je dvojica [sk,en] výlučne pre autorom výslovne schválený osobný komentár v oboch jazykoch. Bez schválenia pole vynechaj. Žiadne zoznamy sledovaných spoločností ani vyhodnocovanie záujmu o konkrétnu firmu.

## Kontrola pred zverejnením
Spusti python _build.py a potom python _quality.py D /absolutna/cesta/review.json --template. D je YYYY-MM-DD. Záznam patrí mimo repozitára. Pri zmene súborov priprav nový záznam. Pri každom kanáli uveď skontrolované registre, správy a RSS, rozsah skutočne prečítaných dátumov, status checked alebo fallback s konkrétnou náhradou. Medzeru bez náhrady označ gap.
Pri každom n uveď published (YYYY-MM-DD prvého zverejnenia konkrétnej novinky), event (dátum veci alebo vysvetlenie neznámeho dátumu), new_fact, evidence (pasáž či bod), source (jedna URL zo zoznamu), status (vecný stav). Po prečítaní každého odkazu nastav jeho hodnotu v links na ok, hold alebo fail. Rovnako translation, duplicate (ok pri vylúčení duplicity), legal, language. Vyplň second_pass a omissions s výsledkom druhej kontroly a dôvodmi vynechaní. Nastav verdict GREEN, HOLD alebo RED.
python _quality.py D /absolutna/cesta/review.json overuje úplnosť, interval a odtlačky. Pravdivosť zápisov musí overiť redaktor. Iba GREEN umožní publikovanie. Pri AMBER vyžiadaj kontrolu a po odstránení pochybností zopakuj overenie. RED znamená opravu a nový audit. Neposielaj kontrolný záznam do GitHubu. Historické opravy nasadzuj oddelene. Pole archive je vyhradené na retrospektívne opravy.

### Ručné redakčné doplnenia
Výnimočne môže editor výslovne schváliť konkrétnu dosiaľ nepoužitú staršiu novinku pre konkrétne denné vydanie. Nejde o automatické rozšírenie časového okna. Pri každej takej položke začni telo viditeľnou poznámkou s pravým dátumom prvého zverejnenia SK „Doplnenie: stanovisko z 23. decembra 2026.“ a EN „Additional item: opinion dated 23 December 2026.“ (druh dokumentu a dátum prispôsob skutočnosti). Nepouži ju v pick, quick, hlavnom príbehu, karte ani ako nový prípad weekly. Zachovaj pôvodné dátumy, zdroj, deduplikáciu, úplné overenie a samostatného kontrolóra. V súkromnom review vyplň `editorial_exceptions` iba pre príslušné čísla n; každý záznam má presne kľúče `close` (D), `published` (skutočný pôvodný dátum), `source` (presná overená URL), `title` (dvojica titulkov SK/EN), `approved_on` (dátum ranného vydania R), `approval` (konkrétny doklad výslovného schválenia editorom) a `reason` (dôvod, prečo prípad doplniť). Bez skutočného súhlasu záznam nevytváraj. Pri riadnych správach nechaj pole prázdne. Budúce dátumy, neoznačené doplnenia, nezhody a nadbytočné výnimky kontrola odmieta. Toto povoľuje iba výnimku z veku konkrétnej správy; pokrytie, dôkazy, nezávislé schválenie, GREEN a šesť súborov denného commitu ostávajú bez zmeny.


## Súkromie pri každej zmene
Pri novej funkcii zaznamenaj účel, údaje, príjemcu, spúšťač, trvanie a vymazanie. Spolu s kódom skontroluj sukromie.html aj en/privacy.html a obe jazykové rozhrania. Pri pasívnom čítaní nevytváraj profil, záznam návštev ani aplikačnú cache. Čitateľ musí vedieť zrušiť svoju voľbu. Neodovzdávaj súkromné voľby do odkazov, RSS ani AI. Pred nasadením spusti testy na aktuálnom výstupe webu. Zmeny šablóny patria do samostatnej revízie mimo denného vydania.


## Záverečná čitateľská redakcia

Po faktickej kontrole prečítaj finálny text oboch vydaní od začiatku do konca očami čitateľa bez znalosti rešerše. Pri každom samostatnom bode si over, že aj bez otvorenia zdroja je zrejmé, kto a v akej veci konal, čo pribudlo, aký je stav a čím je konkrétny prípad zaujímavý. Doplň nevyhnutný kontext z overených zdrojov, odstráň vatu, nejasné skratky či preklady a opakovania. Dôvod výberu nech vyplýva z faktov v texte. Každý titulok, perex, krátky náhľad, otázka aj záver musia zodpovedať textu a zachovať neistotu. Prečítaj SK a EN osobitne a porovnaj význam aj pri samostatne zobrazených položkách. Po oprave si text znovu prečítaj, regeneruj odvodené súbory a kontrolné odtlačky. Do súkromného auditného záznamu zapíš výsledok čitateľskej kontroly vrátane konkrétnych úprav a prípadných nejasností. Bez dokončenej redakcie neoznač vydanie za GREEN ani ho nepublikuj.

## 1.1 • Údržba od uzávierky 2026-12-21

Denne používaj aktuálny main. Over nasadenie 1.1 podľa tejto sekcie. Uchovaj existujúce ID a poradie správ. Pridaj do SK YAML published_at ako citovaný čas redakčného vydania ISO 8601 s časovým posunom, až keď je čas vydania známy. EN ho preberie. Staršie RSS používajú prvý commit každej stránky v _data/uploads.json. Predchádzajúce záznamy nikdy neposúvaj na čas nového buildu.

Každý incident a rozhodnutie má case a events s odkazmi a dátumami podľa pravidiel vyššie. Pri pokračovaní skontroluj posledných 14 dní aj celý katalóg a vynechaj už uložené udalosti. Ak poznáš len dátum oznámenia, uveď práve oznámenie. Pri prierezových témach nevynucuj sektor. Použi Datatilsynet-DK alebo Datatilsynet-NO, pri viacerých orgánoch oddeľ kódy lomkou. Skontroluj otázky, filtre a väzby, zhodu oboch jazykov, RSS a odkazy. Doplnenie archívu odovzdaj zvlášť.

V pondelok vlož do objektu @ s n=1 nedeľného vydania pole weekly. Obsahuje 1 až 5 rôznych správ z pondelka až nedele podľa uzávierok v poradí výberu. Riadok má tri hodnoty ["YYYY-MM-DD#n","Konkrétny dôvod výberu po slovensky.","Specific reason for including this story in English."]. Vyber po prečítaní celého týždňa, nepridávaj archívne opravy ani dve správy o tom istom prípade. Kvíz maximálne raz za týždeň po overení zdroja a výsledku. Chýbajúci vhodný prípad zdokumentuj súkromne.

V piatok v súkromnom audite skontroluj aj funkcie archívu. Prvý piatok v mesiaci over všetky vydania, odkazy, obsah po presmerovaní, jazyky, RSS, Radar, režim offline, ochranu súkromia a bezpečnosť. Pri zmene dátových tokov urob kontrolu pred nasadením. Bez zmien webu počas auditu. Na publikovanie naďalej platí pôvodná kontrola GREEN a šesť povolených súborov.

## Výber pre DPO

Každé pracovné ráno porovnaj pôvodné zdroje so samostatnou rešeršou európskej praxe. Zahrň aj aktuality a metodické výstupy úradov, ak menia odpoveď na konkrétnu otázku. Usmernenia a stanoviská patria do čítania. Pri rozhodnutiach vysvetli skutok, výrok a hranice použitia. Dátum rozsudku a dátum novej verejnej informácie over oddelene. Výber nesľubuje úplnosť. Ak prevažuje jeden úrad, prever medzery inde, bez kvót a bez rozšírenia obdobia.

V piatok pokrývajú správy štvrtok. Za úvodom pred prvým nadpisom druhej úrovne môže byť krátky samostatný odsek **Týždeň v súvislostiach** / **The week in context** s dátumami od predchádzajúceho piatka do štvrtka. Z dvoch overených prípadov vyber jednu spoločnú praktickú otázku, vysvetli rozhodujúci rozdiel aj hranicu porovnania. Odkáž na oba pôvodné verejné zdroje. Ak porovnanie nič nepridáva, odsek vynechaj. Použi bežný Markdown v úvode SK a rovnaký obsah v intro EN pri n=1 (oddeľ odseky dvoma znakmi nového riadka zapísanými ako JSON escape). Bez ďalšej správy, karty či záznamu v katalógu. Skontroluj oba úvody aj odkazy osobitne, nezapočítaj ich medzi novinky.

V pondelok prever piatok, sobotu a nedeľu osobitne vrátane oznámení zverejnených cez víkend. Každú udalosť spoj do jednej správy s posledným doloženým stavom k uzávierke. Samostatný Výber týždňa podľa uzávierok pondelok až nedeľa zostáva zachovaný.

### Výslovný súhlas pri medzere pokrytia

Pri AMBER spôsobenom medzerami pokrytia môže editor výslovne schváliť vydanie s konkrétnou uzávierkou D a zdokumentovaným rozsahom medzier. Súhlas s iným vydaním, všeobecný pokyn publikovať, automatické spustenie ani schválenie mechanizmu výnimiek nie sú súhlasom pre konkrétne vydanie. Najprv dokonči nezávislú kontrolu konečných súborov; vydanie s nedoloženými tvrdeniami alebo iným neúspešným testom nepublikuj. Pri každej medzere zachovaj skutočný status, kanály, dátumy a náhradnú cestu alebo dôvod jej absencie; preukázanú a nepreukázanú kontrolu nezlučuj.

V súkromnom review (mimo webu) vlož `coverage_exception` presne s kľúčmi `version` (číslo 2), `close` (D), `approved_on` (R = D+1), `approval` (konkrétny doklad výslovného súhlasu editora s týmto vydaním, citácia a súkromný odkaz alebo identifikácia správy), `reason` (dôvod výnimky), `gaps` (lexikograficky zoradený zoznam všetkých kódov nedostatočne pokrytých oblastí), `public_sha256` (presná mapa SHA-256 všetkých šiestich nezávisle schválených verejných súborov) a `coverage_sha256` (SHA-256 UTF-8 serializácie celého objektu coverage cez json.dumps(sort_keys=True, ensure_ascii=False, separators=(',', ':'))). V tom istom review uveď `independent_review` s identitou `agent`, `verdict` PASS, `items` (mapa všetkých n na PASS) a rovnakou mapou `public_sha256`. Ak sa po súhlase zmenia súbory alebo pokrytie, vyžiadaj nový súhlas, neprepisuj odtlačky na zachovanie starého súhlasu. Kontrola odtlačkov sama nepotvrdzuje pravosť súhlasu; jeho pôvod v používateľovej správe musí overiť redaktor. Pri absencii skutočného súhlasu výnimku nevytváraj.

Len ak všetky ostatné kontroly prejdú, výsledok je označený GREEN (manual coverage exception). Pokrytie zostáva neúplné a audit ho takto vedie, autorizácia je obmedzená na jedinú uzávierku a presné súbory. Starý formát výnimky bez odtlačkov v review je prípustný iba pre pôvodný jednorazový súhlas s uzávierkou 2026-12-27 a pôvodnými pevnými odtlačkami. Žiadny súkromný súhlas ani záznam sa nesmie dostať do verejného commitu.


### Ranné vydanie cez pripojený GitHub

Ak nie je k dispozícii prihlásený git, vychádzaj z aktuálneho main a overenej úplnej kópie repozitára. GitHub poskytne SHA main, SHA jeho stromu a celý výsledok GET git/trees/SHA?recursive=1. Mimo webu priprav base.json s kľúčmi repo (owner/name), branch (main), head (SHA commitu), tree (celá odpoveď pre strom). Zachovaj všetky kontroly vrátane súkromného review.json a GREEN.

Pred každým spustením nastav KAVA_PRIVATE_PATTERNS na absolútnu cestu k súkromnému zoznamu blokovaných reťazcov mimo pracovného stromu. Súbor UTF-8 musí byť čitateľný iba pre vlastníka, s prvým riadkom presne `# kava-private-v1` a aspoň tromi rôznymi výrazmi, každý na vlastnom riadku. Riadky začínajúce # sú komentáre. Pred spustením over zhodu so súkromným zoznamom mimo repozitára. Chýbajúci alebo neúplný zoznam zastaví prípravu. Zoznam nesmie byť súčasťou commitu ani verejného archívu.

Spusti python3 _publish.py D /private/review.json --prepare-github /private/base.json. Režim iba pripraví zoznam šiestich overených súborov a odtlačky. Pred zápisom potvrď zhodu main, rodiča a základného stromu. Cez GitHub vytvor nad týmto stromom iba šesť povolených blobov vrátane oboch PNG, porovnaj SHA každého s výstupom a over celý rozdiel stromov pred vytvorením commitu. Aktualizuj main len s expected_sha rodiča a force=false. Pri konflikte zastav a zopakuj kontrolu s novým základom. Over SHA main, úspech Pages a text na oboch URL. Nikdy nezapisuj súkromné súbory. Samotná príprava ani commit nie sú potvrdením nasadenia.

## 2.0 • Výber, váženie a zdroje

Titulka, perex, karty a pick 1 sledujú najsilnejší príbeh bez ohľadu na poradie v súbore. Hodnoť zmenu práce DPO (35 %), dosah (25 %), novosť (20 %), časovú citlivosť (10 %) a slovenskú relevanciu (10 %). Päť bodov znamená zásadnú zmenu v praxi, štyri prenositeľný záver, tri užitočný detail. Slabšie správy spravidla vynechaj. Kvalitný zdroj je podmienka. Agregátor a jeho prepisy samy nestačia. Vyhľadaj originál alebo médium s vlastným overením.

Samostatne prever slovenské a české úrady, súdy a predpisy vrátane prípravy zákonov, inštitúcie EÚ a Úradný vestník. Vychádzaj výlučne z verejných podkladov. Vlastné zapojenie autora vyžaduje predchádzajúce schválenie formulácie. Praktický krok uveď iba tam, kde je podložený a čitateľ vie, koho sa týka.

Cieľom je 4–6 plných správ, po zavedení krátkeho formátu aj 2–5 stručných a najviac jedna záverečná zaujímavosť v rámci plných správ. Pri slabom dni menej. Výraznú koncentráciu na jedinú krajinu alebo prekročenie rozsahu vysvetli v súkromnej kontrole. Dôvody výberu, interné výnimky ani kontrolný záznam nepatria do verejných dát.

### Formát od uzávierky 2026-12-21

Pôvodné štyri rubriky podľa poradia ostávajú len v starších vydaniach. Nové používajú presné nadpisy v tomto poradí. Vynechaj celé prázdne rubriky. Číslo správy n určuje jej pozícia, pick 1 môže byť kdekoľvek.

| Nadpis po ## | English | k |
|---|---|---|
| 📜 Pravidlá a usmernenia | Rules and guidance | 2 |
| ⚖️ Rozhodnutia | Decisions | 1 |
| 🔓 Úniky dát | Data breaches and incidents | 0 |
| ⚡ Krátko | In brief | 4 |
| 🔍 Na záver | One last thing | 3 |

Každý @ riadok môže niesť scope (eu pre inštitúcie EÚ, home pre SK/CZ), voliteľné act a local ako dvojice [sk,en] po 20 až 320 znakov. Použi len doložené, konkrétne poznámky. Pri local vždy over účinné ustanovenie. Po texte daj odkazy na samostatný riadok. Pri pravidlách a rozhodnutiach uveď status ako dvojicu [sk,en] vrátane rozlíšenia návrhu, prijatia, účinnosti, konzultácie, usmernenia, procesného kroku či rozsudku. V texte vysvetli stav aj bez štítkov. Použi HTTPS.

Každý incident a každé rozhodnutie vrátane krátkych majú case a events. Pri incidente je stage najpresnejší doložený stav z možností suspected, access, exfiltration, published, availability, integrity. Ďalšie následky a neistotu vysvetli v texte. Pri plnom rozhodnutí pridaj facts v tvare {"ref":"","decided":"","outcome":["Výrok.","Outcome."],"final":"unknown","amount":null,"currency":""}. Dátum rozhodnutia má formát YYYY-MM-DD. Právoplatnosť yes/no/unknown vyžaduje samostatné overenie. Pri preukázanej pokute nastav fine na true, sumu ako číslo a menu ako kód ISO. Neznámy dátum, spis a menu nechaj prázdne.

Krátko má najviac šesť položiek, každá jednu vetu do 280 znakov a vlastný zdroj. Povinný type je breach, decision alebo reading. Pri decision uveď status. Bez act. Dodrž questions aj q, poradie zdrojov a zhodu významu SK/EN.

V súkromnom review doplň selection.eu_reason a home_reason pri absencii danej oblasti, override pri prekročení orientačných limitov alebo nízkej priorite. Kontroluj action, local, facts, deadlines a status_check podľa prítomnosti poľa (ok/hold/na). Hodnoty počtov sa počítajú automaticky. Kontrola pôvodného dôkazu je vždy na redaktorovi.

### Termíny

Pri konkrétnom budúcom termíne použi v @ poli deadlines zoznam riadkov ["YYYY-MM-DD","kind","Presný účel SK.","Precise purpose EN.",1,"stated"]. Číslo odkazuje na zdroj od 1. Kind je effect, application, deadline, consultation, judgment, opinion alebo meeting. Pri computed vysvetli výpočet v oboch jazykoch. Over dátum, dotknuté osoby, prípadnú výnimku a príslušné časové pásmo. Termín bez overeného dátumu nepridávaj ako dátum. Skontroluj zhodu so základným kalendárom _data/calendar.json (assets/calendar-seed.json je len šablóna) a celým katalógom, aby sa nezdvojil. Opravy základného kalendára, odklady a zrušenia rieš udržiavacou revíziou oddelene od vydania. Pri zmene si poznač pôvodný aj nový termín a zdroj. Import do osobného kalendára je jednorazový.

Pri scope=home musí byť medzi krajinami SK alebo CZ. Pri scope=eu uveď EU a skutočný podklad z inštitúcie EÚ. Samotná pôsobnosť vnútroštátneho úradu v členskom štáte nestačí. V súkromnom review pozri selection.no_action. Pri plných správach o pravidlách, rozhodnutiach a incidentoch bez Čo s tým môžeš stručne uviesť dôvod v action_reason. Všeobecné odporúčanie radšej vynechaj. Chýbajúca poznámka sama osebe nemení výsledok kontroly.

V rubrike Pravidlá a usmernenia vyber doc podľa podkladu (legislation, proposal, guidance, consultation, opinion, report, procedure). Pri nejednoznačnosti vynechaj. Zverejnenú výšku pokuty uvádzaj spolu s aktuálnym stavom vrátane zrušenia alebo zníženia. Pri zrušení neuvádzaj pôvodnú sumu ako uloženú pokutu vo facts.amount.

Kalendár na titulke aj predvolený výber v SK a EN sú určené pre podstatné dátumy s dosahom naprieč EÚ. Termíny jednotlivých štátov a zasadnutia ostávajú vo filtroch. Nevypĺňaj prázdny kalendár lokálnymi správami. Pri každom termíne rozlíš účinnosť (effect) a začiatok uplatňovania (application). Pri postupnom uplatňovaní vysvetli, koho sa dátum týka. Pri neistote nedávaj dátum do deadlines.

## Archív a vydanie od 21. decembra 2026

Každá uzávierka D má vlastný verejný index _data/editions/D.json. Je to šiesty súbor namiesto prepisovania assets/catalog.json. Ďalších päť ciest ostáva bez zmeny. assets/catalog.json a menšie prehľady sú šablóny GitHub Pages. Nikdy do nich nepíš denné dáta. Vydanie vzniká v čistom pracovnom strome s aktuálnym main. Pri redakčnej oprave ešte nezverejneného návrhu pred zostavením odstráň iba jeho odvodený JSON mimo hlavnej vetvy po overení, že na main dané vydanie nejestvuje. Historické súbory nikdy neupravuj.

Pred výberom spusti python3 _archive.py --find "identifikátor prípadu alebo URL alebo kľúčové slová". Vráti najviac šesť tipov, pri presnej zhode ID alebo odkazu najskôr túto zhodu. Porovnaj relevantné originály a jednotlivé prípady. Neprenášaj kompletný archív do konverzácie. Vyhľadanie tipov nenahrádza kontrolu aktuálnosti. Pokračovanie je spoločné case, vecné porovnanie je compare. Podobné témy sa počítajú lokálne pri zostavení podľa starších správ. Pri nedostatočnej zhode nič nevkladaj ručne.

Po python3 _build.py spusti python3 _regression.py. Zlyhanie blokuje prípravu. Ďalej použi _quality.py a _publish.py. Výsledok over podľa príslušného indexu, počtu správ a verejného /assets/catalog.json po dokončení Pages. Pri kontrole počtu všetkých správ sčítaj dĺžky rows v _data/editions/*.json. Každý nový index ulož aj do verejného ZIP na príslušnú cestu. Bez súkromných súborov.

## Vzhľad Žalúzie

Titulku skladá Jekyll z najnovšieho vydania cez _includes/zaluzie.html, denne sa v šablónach nič nemení. Lamela je nadpis ### s celým textom a zdrojmi. Krajiny berie z c, druh z k, type a doc. Navrchu a otvorená je správa s pick 1. Krátky titulok na kartu píš bežnou vetnou sadzbou, nie veľkými písmenami. Titulka je bez skriptov a bez inline štýlov, stráži to _regression.py.
