# GPT-NL embedding modellen getest

**TL;DR:** het kleine embedding model van GPT-NL is goed bruikbaar voor RAG op Nederlandse documenten. In deze repo vind je het hele onderzoek, met de code, de vragen en alle uitkomsten. [Zo reken je het na](#zelf-narekenen).

**De vijf uitkomsten**

Ik knipte alle documenten in korte stukken tekst: passages. De percentages hieronder zeggen bij hoeveel van de vragen de juiste passage in de top 5 stond. Staat die er niet bij, dan mist het LLM de informatie voor een goed antwoord.

- **Voor Nederlandse vragen is een klein model meestal genoeg.** GPT-NL e5-small vindt de juiste passage bij 94% van de vragen over Kamerstukken en 88% over bedrijfsdocumenten. Het bekende bge-m3 is bijna vijf keer zo groot en haalt 95% en 87%. Bij spreektaal over bedrijfsdocumenten is het grote model wel duidelijk beter: 85% tegen 79%.
- **De training van GPT-NL helpt het meest bij Engelse vragen over Nederlandse documenten.** Bij bedrijfsdocumenten gaat de score van 67% naar 78%. Bij Nederlandse vragen is de winst kleiner: van 84% naar 88%.
- **Zet hybrid search niet zomaar aan.** Hybrid search combineert een embedding model met zoeken op trefwoorden. Dat is een gangbaar advies, maar bij spreektaal over Kamerstukken daalt de score daardoor van 85% naar 69%. (Testopzet: embeddings en BM25, samengevoegd met reciprocal rank fusion.)
- **Laat een LLM de vraag herschrijven en zoek met beide versies.** Bij spreektaal stijgt de score dan van 84% naar 88% bij Kamerstukken, en van 79% naar 82% bij bedrijfsdocumenten.
- **Kies GPT-NL RobBERT-2026 voor lange passages uit overheidsstukken.** Bij vier keer zo lange passages haalt het 91%, tegen 84% voor GPT-NL e5-small. Je moet dan wel de limiet van 512 tokens verhogen naar 2.048.

## Wat ik wilde weten

TNO, SURF en het NFI bouwen met GPT-NL aan Nederlandse AI. In december 2026 brachten ze twee embedding modellen uit, allebei als bètaversie met een MIT-licentie. Je gebruikt zo'n model bijvoorbeeld voor RAG: een LLM geeft dan antwoord op basis van je eigen documenten. Het embedding model zoekt daarvoor de passages op waarin het antwoord staat.

- **[GPT-NL e5-small](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-multilingual-e5-small-beta-release)** is het kleine model, met 118 miljoen parameters. De basis is [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small), een meertalig embedding model.
- **[GPT-NL RobBERT-2026](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-RobBERT-2026-beta-release)** is twee keer zo groot, met 237 miljoen parameters. De basis is [RobBERT-2026](https://huggingface.co/pdelobelle/robbert-2026), een Nederlands taalmodel.

GPT-NL trainde deze twee bestaande modellen verder op Nederlandse en Engelse teksten. Dat heet bijtrainen. Het model waarmee ze begonnen, noem ik hieronder het basismodel.

GPT-NL testte de modellen zelf met de Nederlandse MTEB-benchmark, een vaste set van 40 taken. Het kleine model haalde daar gemiddeld 54,00 en het basismodel 51,02. De winst was het grootst bij de zoektaken. Bijtrainen helpt dus, maar de benchmark laat niet zien bij welk soort vragen en documenten.

Voor een zoeksysteem is dat wel belangrijk. Klanten stellen hun vraag vaak in spreektaal, medewerkers gebruiken eerder vaktermen. En een cao is anders geschreven dan een Kamerbrief. Daarom testte ik verschillende soorten documenten en verschillende manieren van vragen.

## De opzet

- **Documenten.** Ik gebruikte 365 Kamerstukken van 11 tot en met 23 december 2026, en 127 bedrijfsdocumenten: 28 polisvoorwaarden, 27 handleidingen, 28 contractvoorwaarden, 28 documenten voor personeel en leveranciers en 16 cao's. GPT-NL zette de modellen op 9 december op Hugging Face. De Kamerstukken zijn van daarna, dus de modellen zijn er niet op getraind. Bij de bedrijfsdocumenten kan dat wel. In deel 7 staat hoeveel overlap ik vond.
- **Passages.** Ik knipte de documenten in stukken van hooguit 260 woorden. Dat gaf 3.347 passages uit de Kamerstukken en 6.134 uit de bedrijfsdocumenten. Vrijwel elke passage past in 512 tokens, het maximum van GPT-NL e5-small. Een token is een woord of een deel van een woord.
- **Vragen.** Een LLM schreef 935 vragen: 300 over Kamerstukken en 635 over bedrijfsdocumenten. Vooraf lag vast in welke passage het antwoord staat. Een derde van de vragen is formeel, een derde gebruikt vakjargon en een derde is spreektaal. Elke vraag is er ook in het Engels. Daarnaast gebruikte ik 471 echte Kamervragen, met het antwoord van de minister als juiste passage.
- **Dubbele antwoorden.** Soms staat het antwoord ook in een andere passage. Een LLM controleerde daarom de passages die de modellen hoog in de lijst zetten. Zo tellen 86 extra passages ook als goed.
- **Modellen.** Ik testte de twee modellen van GPT-NL, negen andere open modellen en BM25. BM25 is een veelgebruikte methode die op trefwoorden zoekt. Sommige modellen zijn getraind met een vast woord of een vaste zin vóór de tekst, zodat ze een vraag van een passage kunnen onderscheiden. Bij GPT-NL e5-small is dat `query: ` voor een vraag en `passage: ` voor een passage, bij GPT-NL RobBERT-2026 `zoekvraag: ` en `document: `. Ik gebruikte bij elk model precies wat de makers opgeven. Drie modellen en BM25 hebben dit niet nodig.
- **Versies.** Van GPT-NL e5-small staan drie versies online en van GPT-NL RobBERT-2026 zes. Ze verschillen alleen in het startgetal van de training, de seed. Ik testte alle negen versies en noem het gemiddelde per model. Op de Nederlandse vragen verschillen de versies van één model hooguit 1,3 procentpunt.
- **Score.** De score is het percentage vragen waarbij een juiste passage in de top 5 staat. Dat heet hit@5. In de tekst zijn de scores afgerond. De precieze getallen staan in [de map results](#zelf-narekenen).
- **Toeval.** Met andere vragen waren de scores iets anders geweest. Een klein verschil tussen twee modellen kan dus toeval zijn. Daarom berekende ik bij elk verschil een foutmarge van 95%, met een paired bootstrap over de vragen. Is het verschil kleiner dan de foutmarge, dan schrijf ik dat het toeval kan zijn. Ik vergeleek veel modellen en corrigeerde daar niet voor. Een enkel groter verschil kan dus ook nog toeval zijn.

**De geteste modellen**

Alleen de eerste twee zijn van GPT-NL. De rest gebruik ik om mee te vergelijken.

| Model | Gemaakt door | Parameters |
|---|---|---|
| **[GPT-NL e5-small](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-multilingual-e5-small-beta-release)** | **GPT-NL** | 118 miljoen |
| **[GPT-NL RobBERT-2026](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-RobBERT-2026-beta-release)** | **GPT-NL** | 237 miljoen |
| [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small), het basismodel van GPT-NL e5-small | Microsoft | 118 miljoen |
| [E5-NL small](https://huggingface.co/clips/e5-small-trm-nl) | Universiteit Antwerpen | 41 miljoen |
| [RobBERT-2026 Retrieval](https://huggingface.co/pdelobelle/robbert-2026-retrieval) | De makers van RobBERT | 237 miljoen |
| [MiniLM-L12](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | Sentence Transformers | 118 miljoen |
| [gte-multilingual-base](https://huggingface.co/Alibaba-NLP/gte-multilingual-base) | Alibaba | 305 miljoen |
| [multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large) | Microsoft | 560 miljoen |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | BAAI | 568 miljoen |
| [arctic-embed-l-v2.0](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | Snowflake | 568 miljoen |
| [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | Alibaba | 596 miljoen |

## 1. Het kleine model scoort bijna gelijk aan een veel groter model

![Figuur 1. Score per model op Kamerstukken en op bedrijfsdocumenten.](figures/scores.png)

GPT-NL e5-small haalt 94% op Kamerstukken en 88% op bedrijfsdocumenten. Het bekende model bge-m3 is bijna vijf keer zo groot en haalt 95% en 87%. Die verschillen zijn zo klein dat ze toeval kunnen zijn. Dat bewijst niet dat de modellen even goed zijn. Met meer vragen kan alsnog blijken dat één van de twee iets beter is.

Het beste model in de test is arctic-embed, met 96% en 91%. Ook dat verschil met GPT-NL e5-small kan toeval zijn. Bij drie soorten vragen is het verschil groter dan de foutmarge:

- **Echte Kamervragen:** arctic-embed haalt 88% en GPT-NL e5-small 85%.
- **Spreektaal over bedrijfsdocumenten:** arctic-embed haalt 88%, bge-m3 85% en GPT-NL e5-small 79%.
- **Vakjargon over bedrijfsdocumenten:** hier is GPT-NL e5-small juist beter dan bge-m3, met 96% tegen 89%.

GPT-NL RobBERT-2026 haalt 93% op Kamerstukken, bijna evenveel als GPT-NL e5-small. Op bedrijfsdocumenten haalt het maar 78%. Zoeken op trefwoorden met BM25 haalt daar 76%. Dat verschil is zo klein dat het toeval kan zijn.

Nog een vergelijking: er bestaat ook een ander Nederlands model met dezelfde basis, E5-NL small. De naam lijkt erop, maar dit model is niet van GPT-NL. De Universiteit Antwerpen maakte het. Op bedrijfsdocumenten is GPT-NL e5-small beter: 88% tegen 82% voor E5-NL small. Op Kamerstukken is het 94% tegen 92%, en dat kan toeval zijn. E5-NL small is wel drie keer zo klein.

## 2. Bijtrainen helpt het meest bij Engelse vragen

Hier vergelijk ik GPT-NL e5-small met zijn basismodel, multilingual-e5-small. Zo zie je wat de training van GPT-NL toevoegt. De figuur toont het verschil in procentpunten: van 84% naar 88% is een winst van 4 procentpunt.

![Figuur 2. Winst van GPT-NL e5-small op zijn basismodel, per soort vraag.](figures/gains.png)

- **Engelse vragen over Nederlandse documenten.** Hier is de winst het grootst. Op Kamerstukken stijgt de score van 84% naar 93%, op bedrijfsdocumenten van 67% naar 78%. In de trainingsdata zitten voorbeelden die Nederlandse en Engelse tekst aan elkaar koppelen. Dat kan de verklaring zijn, maar dat heb ik niet getest.
- **Nederlandse vragen over Kamerstukken.** De winst zit hier bij spreektaal: van 77% naar 85%. Bij formele vragen vond het basismodel al elke juiste passage. Die score kon dus niet stijgen.
- **Nederlandse vragen over bedrijfsdocumenten.** De score stijgt van 84% naar 88%. De winst verschilt per soort document.

| Soort bedrijfsdocument | Basismodel | GPT-NL e5-small | Kan het toeval zijn? |
|---|---|---|---|
| Cao's | 84% | 94% | Nee |
| Contractvoorwaarden | 79% | 89% | Nee |
| Personeel en leveranciers | 86% | 89% | Ja |
| Polisvoorwaarden | 85% | 85% | Ja |
| Handleidingen | 85% | 85% | Ja |

Waarom juist cao's en contractvoorwaarden? Het zijn juridische teksten met artikelen, net als de wetten en besluiten in de trainingsdata. Dat kan de verklaring zijn. Maar polisvoorwaarden zijn ook juridische teksten, en daar is bijna geen winst. Van sommige cao's staat de tekst zelf in de bronnen van GPT-NL. Dat verklaart de winst niet: bij de acht cao's waarvan ik dat niet vond, is de winst niet kleiner.

Van GPT-NL RobBERT-2026 testte ik het basismodel niet. Wel testte ik RobBERT-2026 Retrieval, een versie die de makers van RobBERT zelf voor zoeken trainden. De versie van GPT-NL is beter. Bij Engelse vragen over Kamerstukken haalt die 79% tegen 70%, en over bedrijfsdocumenten 51% tegen 37%. Toch raad ik GPT-NL RobBERT-2026 niet aan voor Engelse vragen, want GPT-NL e5-small haalt daar 93% en 78%.

## 3. De manier van vragen maakt meer uit dan de keuze tussen goede modellen

Vragen in spreektaal scoren lager. Dat kan toeval zijn, als ze net bij de moeilijke passages horen. Daarom stelde ik over 98 passages dezelfde vraag op drie manieren. Een voorbeeld, met de plek waarop GPT-NL e5-small de juiste passage zet:

| Manier van vragen | Vraag | Plek |
|---|---|---|
| Spreektaal | in welke gemeente moesten de verkiezingen over omdat er gesjoemeld zou zijn met **stemmen namens iemand anders**? | 24 |
| Met één vakterm | in welke gemeente moesten de verkiezingen over omdat er gesjoemeld zou zijn met **volmachten**? | 3 |
| Formeel | In welke gemeente is een **herstemming** gehouden na signalen over het **ronselen van volmachten**? | 2 |

In de Kamerbrief staat "ronselen van volmachten" en "herstemming". Gebruikt de vraag één van die woorden, dan komt de passage in de top 5. De plekken komen van de standaardversie van het model (seed 42).

![Figuur 3. Score als je dezelfde vraag op drie manieren stelt.](figures/wording.png)

De passages en de antwoorden zijn steeds gelijk, alleen de formulering verandert. De modellen zoeken hier zonder hulp van BM25.

GPT-NL e5-small vindt de juiste passage bij 84% van de vragen in spreektaal. Met één vakterm is dat 97% en bij formele vragen 99%. Het beste grote model, arctic-embed, haalt bij spreektaal 91%. Een betere formulering levert GPT-NL e5-small dus meer op dan de overstap naar een groter model.

De oorzaak is dat de vraag andere woorden gebruikt dan de tekst. In het vak heet dat vocabulary mismatch. Let hierop als je zelf een zoeksysteem test. Bij formele vragen haalt zelfs BM25 99%. Test je alleen met zulke vragen, dan zie je bijna geen verschil tussen de systemen.

## 4. Zoeken op trefwoorden toevoegen helpt niet altijd

Een gangbaar advies is hybrid search: zoek met een embedding model én op trefwoorden, en voeg de twee ranglijsten samen. Ik combineerde elk model met BM25. Voor het samenvoegen gebruikte ik reciprocal rank fusion, een methode die alleen kijkt naar de plek in elke lijst. Beide lijsten telden even zwaar, met de gebruikelijke instelling k = 60.

![Figuur 4. Verandering van de score als je zoeken op trefwoorden toevoegt, per soort vraag.](figures/hybrid.png)

Bij GPT-NL e5-small hangt het effect af van het soort vraag:

- **Formele vragen over bedrijfsdocumenten:** de score stijgt van 89% naar 94%.
- **Spreektaal over Kamerstukken:** de score daalt van 85% naar 69%.
- **Engelse vragen:** de score daalt van 93% naar 74% op Kamerstukken, en van 78% naar 52% op bedrijfsdocumenten.

Bij spreektaal en bij Engelse vragen staan de woorden uit de vraag vaak niet in de juiste passage. BM25 zet dan andere passages bovenaan. Die tellen even zwaar mee, en daardoor valt de juiste passage buiten de top 5. Bij spreektaal over Kamerstukken gebeurt dit bij elk goed model in de test.

Bij Nederlandse vragen over bedrijfsdocumenten helpt hybrid search vooral de modellen die zonder BM25 laag scoren. GPT-NL RobBERT-2026 stijgt daar van 78% naar 85%.

Je kunt BM25 ook minder zwaar laten meetellen. Met een kwart van het gewicht haalt GPT-NL e5-small 92% op Kamerstukken en 90% op bedrijfsdocumenten. Zonder BM25 is dat 94% en 88%. Ik probeerde dit gewicht uit op dezelfde vragen als waarmee ik de score mat. Neem het dus niet over zonder eigen test.

Dit is gewone hybrid search, geen contextual retrieval. Bij contextual retrieval schrijft een LLM eerst bij elke passage een korte uitleg over het document. Die uitleg telt dan mee bij het zoeken op betekenis en op trefwoorden. Dat heb ik niet getest.

## 5. Laat een vraag in spreektaal herschrijven, maar zoek ook met de originele vraag

In deel 3 kende de schrijver van de vraag de juiste passage. In een echt zoeksysteem kan dat niet. Daarom deed ik nog een test. Een klein LLM kreeg alleen de vraag en het soort document, en herschreef 309 vragen in spreektaal naar vaktaal.

![Figuur 5. Spreektaalvragen: zoeken met de originele vraag, of met de originele en de herschreven vraag.](figures/rewrite.png)

| GPT-NL e5-small zoekt met | Kamerstukken | Bedrijfsdocumenten |
|---|---|---|
| Alleen de originele vraag | 84% | 79% |
| Alleen de herschreven vraag | 90% | 81% |
| Beide vragen | 88% | 82% |

Ik raad aan om met beide vragen te zoeken en de resultaten samen te voegen. Dan is de winst bij beide soorten documenten groter dan de foutmarge. Zoek je alleen met de herschreven vraag, dan kan de winst bij bedrijfsdocumenten toeval zijn.

Een voorbeeld waarbij herschrijven hielp. De juiste passage ging van plek 10 naar plek 1:

> **Origineel:** "hoeveel duurder mag een anvr reisorganisatie mijn vakantie nog maken als ik al geboekt heb?"
>
> **Herschreven:** "Hoeveel mag een ANVR-reisorganisatie de prijs van mijn reeds geboekte vakantie nog verhogen?"

Een voorbeeld waarbij het misging. De juiste passage ging van plek 2 naar plek 14:

> **Origineel:** "[...] krijg ik de uren van die cursus volledig doorbetaald volgens de cao beroepsgoederenvervoer?"
>
> **Herschreven:** "Vallen de uren van een door de werkgever verplichte nascholing [...] volledig onder doorbetaling?"

**De winst van herschrijven verschilt per keer.** Hetzelfde LLM herschrijft een vraag elke keer anders. Op 57 dezelfde vragen verschilden twee rondes ruim 10 procentpunt. Daarom liet ik alle vragen drie keer herschrijven en noem ik het gemiddelde. In een eerdere versie van deze test, met 35 bedrijfsdocumenten, leek herschrijven daar 9 procentpunt op te leveren. Met 127 documenten is dat nog geen 2 procentpunt.

## 6. GPT-NL RobBERT-2026 is beter bij lange passages uit overheidsstukken

GPT-NL RobBERT-2026 is twee keer zo groot als GPT-NL e5-small, maar scoort bij korte passages niet hoger. Waarom bestaat het dan? Volgens de modelkaart wilde GPT-NL weten of hun data een algemeen Nederlands taalmodel kan leren zoeken. Dat lukt: op bedrijfsdocumenten haalt het 78%, tegen 65% voor RobBERT-2026 Retrieval.

Er is ook een praktisch verschil. GPT-NL RobBERT-2026 kan teksten tot 8.192 tokens lezen, GPT-NL e5-small tot 512. Bij korte passages maakt dat niet uit. Daarom maakte ik ook lange passages, door er steeds vier samen te voegen. Daarna stelde ik dezelfde vragen opnieuw:

| Score bij lange passages | Kamerstukken | Bedrijfsdocumenten |
|---|---|---|
| GPT-NL e5-small, 512 tokens | 84% | 81% |
| GPT-NL RobBERT-2026, 512 tokens | 84% | 76% |
| GPT-NL RobBERT-2026, 2.048 tokens | 91% | 78% |
| bge-m3, 2.048 tokens | 92% | 87% |

Op Kamerstukken is GPT-NL RobBERT-2026 met 2.048 tokens duidelijk beter dan GPT-NL e5-small. Op bedrijfsdocumenten scoort het iets lager, maar dat kan toeval zijn. Het model staat standaard ingesteld op 512 tokens. Je verhoogt dat met `max_seq_length = 2048`. bge-m3 scoort op Kamerstukken ongeveer gelijk en op bedrijfsdocumenten hoger, maar is meer dan twee keer zo groot als GPT-NL RobBERT-2026.

Mijn advies: knip documenten in korte passages en gebruik GPT-NL e5-small. Moet een passage lang blijven, zoals een hele brief? Dan is GPT-NL RobBERT-2026 een goede keuze voor overheidstekst. Van elk model testte ik hier maar één versie. Deze uitkomst is dus minder zeker dan de andere.

## 7. Kende GPT-NL de testdocumenten al?

Een model kan een tekst makkelijker terugvinden als die in de trainingsdata zat. Bij de 365 Kamerstukken is dat uitgesloten, want ze verschenen toen de modellen al online stonden. Wel bevatten ze vaste zinnen die ook in oudere stukken staan. De bedrijfsdocumenten stonden vaak al langer op internet. Daar is overlap dus mogelijk.

De trainingsset zelf is niet openbaar. De modelkaart noemt wel de bronnen, en een deel daarvan staat in het GPT-NL Public Corpus. Ik knipte alle testdocumenten in stukjes van 12 woorden. Die zocht ik letterlijk op in zeven delen van dat corpus, zoals de officiële bekendmakingen, de rechtspraak en de Woo-documenten. Woo-documenten zijn stukken die de overheid openbaar maakt onder de Wet open overheid.

- **Alle bedrijfsdocumenten:** van 26 van de 127 documenten staat minstens 5% van de tekst in die bronnen. Bij de andere 101 is het minder of niets.
- **Cao's:** hier is de overlap het grootst. Van 8 van de 16 cao's staat minstens 5% in de bronnen, en van vier cao's ongeveer twee derde. De minister verklaart veel cao's algemeen verbindend. De tekst komt dan in de Staatscourant.
- **Handleidingen:** die staan er vrijwel niet in.
- **Polissen en voorwaarden:** van sommige staat een deel erin, bijvoorbeeld omdat een rechter eruit citeert.

Daarna liet ik die 26 documenten weg en berekende ik de scores opnieuw:

- **De score van GPT-NL e5-small blijft gelijk:** 88%.
- **Bijtrainen helpt nog steeds.** Bij Nederlandse vragen gaat de score van 85% naar 88%, bij Engelse vragen van 69% naar 79%.
- **Eén conclusie verandert.** arctic-embed haalt nu 92% en GPT-NL e5-small 88%. Dat verschil is groter dan de foutmarge, dus hier is arctic-embed beter.

Deze meting geeft geen zekerheid, om drie redenen:

- GPT-NL gebruikte volgens de modelkaart maar een klein deel van de verzamelde data. Een tekst uit het corpus is dus niet altijd gebruikt voor de training.
- Ik kon niet alle bronnen doorzoeken. Een oudere versie van een document, met andere zinnen, herken ik ook niet.
- Van de andere modellen weet ik niet of ze deze documenten kennen.

Bij de Kamerstukken is overlap uitgesloten. Die uitkomsten zijn op dit punt dus het betrouwbaarst.

## Wat ik zou bouwen

1. **Begin met GPT-NL e5-small.** Het is klein genoeg voor een laptop en heeft een MIT-licentie. Je documenten hoeven dus niet naar een externe dienst.
2. **Laat vragen in spreektaal herschrijven en zoek met beide versies.** Dat kost één extra aanroep van een klein LLM.
3. **Geef het LLM tien passages in plaats van één.** Bij bedrijfsdocumenten staat de juiste passage bij 57% van de vragen op plek 1, en bij 94% in de top 10.
4. **Voeg zoeken op trefwoorden pas toe als een test met je eigen vragen laat zien dat het helpt.** Begin met een laag gewicht.
5. **Test met echte vragen van je gebruikers.** Vragen die je zelf bij een document bedenkt, lijken vaak te veel op de tekst.

Krijg je vooral vragen in spreektaal, bijvoorbeeld van klanten of burgers? Kies dan arctic-embed, als je genoeg rekenkracht hebt.

## Drie ideeën voor het team van GPT-NL

**Meet de score per manier van vragen.** Volgens de modelkaart is de winst het grootst bij zoektaken. Splits die taken in formele vragen, vakjargon en spreektaal. Dan zie je bij welke vragen de trainingsdata helpt.

**Voeg zoekvragen in spreektaal toe aan de trainingsdata.** Volgens de modelkaart is een deel van de zoekvragen synthetisch: een LLM schreef ze bij echte documenten. De kaart zegt niet in welke stijl. In deze test scoort bijna elk model het laagst op spreektaal. Laat het LLM daarom per document ook een vraag in spreektaal schrijven.

**Vermeld bij GPT-NL RobBERT-2026 waar het goed in is: Nederlandse vragen over lange overheidsteksten.** De kaart noemt Nederlands en Engels, maar bij Engelse vragen is GPT-NL e5-small beter. Vermeld ook dat 2.048 tokens op lange Kamerstukken beter werkt dan de standaardinstelling van 512.

De testset is ook geschikt voor de volgende bètaversie. Ik draai de test graag opnieuw.

## Beperkingen van deze test

- **Een LLM schreef de 935 vragen, en een LLM van dezelfde familie herschreef ze.** Echte gebruikers stellen hun vragen anders. Alleen de 471 Kamervragen zijn door mensen geschreven.
- **Niet elke vraag is gecontroleerd.** Ik keek zelf 116 van de 935 vragen na: 35 over Kamerstukken en 81 over bedrijfsdocumenten. Bij alle 116 paste het antwoord bij de vraag.
- **GPT-NL kan bedrijfsdocumenten uit de test al kennen.** Bij de Kamerstukken is dat uitgesloten. Zie deel 7.
- **De Kamerstukken lijken op de trainingsdata.** De documenten zelf zijn nieuw, maar GPT-NL trainde ook op oudere parlementaire documenten.
- **De bedrijfsdocumenten zijn openbaar, en ik koos ze zelf uit.** Ze zijn niet representatief voor wat bedrijven intern hebben. E-mail, offertes, wiki's en scans zijn niet getest. Zeven cao's van meer dan 200 passages liet ik weg, omdat ze een te groot deel van alle passages zouden vormen. Ik berekende de foutmarge ook over documenten in plaats van over vragen. De conclusies bleven gelijk.
- **De test zoekt in een klein aantal passages.** Met miljoenen passages is de juiste moeilijker te vinden. De scores zijn dan lager.
- **De modellen zijn bètaversies.** GPT-NL noemt ze zelf vroege prototypes, getraind op een klein deel van de verzamelde data.
- **Niet getest:** gesloten modellen, contextual retrieval, snelheid, de kwaliteit van het uiteindelijke antwoord en reranking (de gevonden passages opnieuw sorteren met een tweede model).

## Vervolgonderzoek

Deze test meet alleen het zoeken, met vragen waarvan het antwoord in één passage staat. Twee vervolgstappen zijn nuttig.

**Multi-hop vragen.** Bij zo'n vraag staat het antwoord verspreid over twee of meer passages. Een voorbeeld: "Hoeveel vakantiedagen heb ik volgens de cao, en hoe vraag ik ze aan volgens het personeelshandboek?" Hit@5 is dan niet genoeg, want één gevonden passage telt al als goed. Je wilt weten of álle benodigde passages in de top 5 staan. Dat meet je met recall@5: het deel van de juiste passages dat in de top 5 staat.

**Een complete RAG-toepassing.** Met de juiste passage heb je nog geen goed antwoord. Laat daarom een LLM antwoorden met de passages van elk embedding model, steeds met dezelfde prompt, en beoordeel ook die antwoorden. [DeepEval](https://deepeval.com/guides/guides-rag-evaluation), een open source framework voor het testen van LLM-toepassingen, heeft daar vijf metrics voor:

| Metric | Vraag die hij beantwoordt |
|---|---|
| Contextual precision | Staan de relevante passages hoger dan de irrelevante? |
| Contextual recall | Is alle informatie gevonden die voor het juiste antwoord nodig is? |
| Contextual relevancy | Hoeveel van de gevonden tekst gaat echt over de vraag? |
| Faithfulness | Klopt het antwoord met de gevonden passages? |
| Answer relevancy | Gaat het antwoord in op de vraag? |

De eerste drie gaan over het zoeken, de laatste twee over het antwoord. Zo zie je of een beter embedding model ook betere antwoorden oplevert. DeepEval laat de antwoorden standaard door een LLM beoordelen. Een mens moet dus een deel van die oordelen nakijken.

## Zelf narekenen

Alle scores staan in [results/summary.md](results/summary.md) (Kamerstukken), [results/bedrijf/summary.md](results/bedrijf/summary.md) (bedrijfsdocumenten), [results/extra.md](results/extra.md) (hybrid search en herschrijven), [results/long.json](results/long.json) (lange passages) en [results/bedrijf/overlap_effect.json](results/bedrijf/overlap_effect.json) (scores zonder de documenten die GPT-NL mogelijk kende).

De zoekresultaten van elk model staan in de repo. Je kunt de scores dus narekenen zonder een model te downloaden:

```
uv sync
uv run python -I scripts/07_score.py
uv run python -I scripts/07_score.py --bench bedrijf
```

Wil je zelf modellen draaien op de bedrijfsdocumenten, dan heb je de teksten nodig. De rechten daarvan liggen bij anderen, dus in de repo staan alleen links. Deze scripts downloaden de documenten en knippen ze in passages. Je hebt `curl` en `pdftotext` (uit poppler) nodig:

```
python3 -I scripts/15_fetch_business.py
python3 -I scripts/16_build_business_corpus.py
python3 -I scripts/18_build_business_benchmark.py --corpus-only
```

Soms vervangt een uitgever een pdf. Het eerste script meldt dat, want van elk bestand is een controlegetal (sha256) bewaard. De scores op zo'n document zijn dan niet meer vergelijkbaar. Op 29 december was de autopolis van InShared al vervangen.

Alle modellen samen zijn ongeveer 16 GB. De twee RobBERT-modellen voeren code uit die in hun eigen repo staat. Draai ze daarom in een afgeschermde omgeving, zoals een container:

```
scripts/download_models.sh
uv run python -I scripts/06_run_models.py --force
uv run python -I scripts/06_run_models.py --bench bedrijf --force
```

**Wat staat waar**

- `data/benchmark/` en `data/bedrijf/benchmark/`: passages, vragen en juiste antwoorden, in de indeling van BEIR en MTEB.
- `prompts/`: de instructies waarmee de LLM's vragen schreven, beoordeelden en herschreven.
- `scripts/`: alle stappen, genummerd in volgorde.
- `results/`: zoekresultaten en scores per model en per vraag.
- `figures/`: de figuren van deze README.

Klopt er iets niet, of mis je een model? Open dan een issue.

## Licentie

De code en de vragen vallen onder de [MIT-licentie](LICENSE). De Kamerstukken komen uit de open data van de Tweede Kamer. De modellen hebben elk hun eigen licentie.

## Dank en bronnen

Dank aan Claartje Barkhof, Bram Vanroy, Julia Boers en Nick Perez Zambrano, die de modellen met een uitgebreide modelkaart deelden.

De modelkaarten: [GPT-NL e5-small](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-multilingual-e5-small-beta-release) en [GPT-NL RobBERT-2026](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-RobBERT-2026-beta-release) op Hugging Face.
