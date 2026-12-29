# GPT-NL embedding modellen getest

**TL;DR:** het kleine embedding model van GPT-NL is goed bruikbaar voor RAG op Nederlandse documenten. In deze repo vind je het hele onderzoek, met de code, de vragen en alle uitkomsten. [Zo reken je het na](#zelf-narekenen).

**De vijf uitkomsten**

De percentages zeggen bij hoeveel van de vragen de juiste passage in de top 5 stond. Staat die er niet bij, dan mist het LLM de informatie voor een goed antwoord.

- **Voor Nederlandse vragen is een klein model meestal genoeg.** GPT-NL e5-small vindt de juiste passage bij 94% van de vragen over Kamerstukken en 88% over bedrijfsdocumenten. Het bekende bge-m3 is bijna vijf keer zo groot en haalt 95% en 87%. Bij spreektaal over bedrijfsdocumenten is het grote model wel duidelijk beter: 85% tegen 79%.
- **De training van GPT-NL helpt het meest bij Engelse vragen over Nederlandse documenten.** Bij bedrijfsdocumenten gaat de score van 67% naar 78%. Bij Nederlandse vragen is de winst kleiner: van 84% naar 88%.
- **Zet hybrid search niet zomaar aan.** Zoeken op trefwoorden toevoegen is een gangbaar advies. Maar bij spreektaal over Kamerstukken zakt de score daardoor van 85% naar 69%.
- **Laat een LLM de vraag herschrijven en zoek met beide versies.** Bij spreektaal stijgt de score dan van 84% naar 88% bij Kamerstukken, en van 79% naar 82% bij bedrijfsdocumenten.
- **Kies RobBERT-2026 voor lange passages uit overheidsstukken.** Bij vier keer zo lange passages haalt het 91%, tegen 84% voor e5-small. Je moet dan wel de limiet van 512 tokens verhogen naar 2.048.

## Wat ik wilde weten

TNO, SURF en het NFI bouwen met GPT-NL aan Nederlandse AI. In december 2026 brachten ze twee embedding modellen uit, allebei als bètaversie met een MIT-licentie. Een embedding model zoekt in een RAG-systeem de passages waarin het antwoord op een vraag staat.

- **[GPT-NL e5-small](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-multilingual-e5-small-beta-release)** is het kleine model, met 118 miljoen parameters. De basis is [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small), een meertalig embedding model.
- **[GPT-NL RobBERT-2026](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-RobBERT-2026-beta-release)** is twee keer zo groot, met 237 miljoen parameters. De basis is [RobBERT-2026](https://huggingface.co/pdelobelle/robbert-2026), een Nederlands taalmodel.

GPT-NL trainde beide modellen bij op Nederlandse en Engelse teksten. De modelkaart van e5-small meldt een gemiddelde van 54,00 op de Nederlandse MTEB-benchmark, tegen 51,02 voor het basismodel. Dat is een gemiddelde over 40 taken, en retrieval wint het meest. Het laat zien dat bijtrainen werkt, maar niet bij welke vragen.

Dat laatste wil je weten als je een zoeksysteem bouwt. Medewerkers vragen anders dan klanten, en een cao leest anders dan een Kamerbrief. Daarom varieerde ik twee dingen: het soort document en de manier van vragen.

## De opzet

- **Documenten.** 365 Kamerstukken van 11 tot en met 23 december 2026, en 127 bedrijfsdocumenten: 28 polisvoorwaarden, 27 handleidingen, 28 contractvoorwaarden, 28 documenten voor personeel en leveranciers en 16 cao's. De gewichten van GPT-NL stonden op 9 december op Hugging Face. De Kamerstukken kunnen dus niet in de trainingsdata zitten. Bij de bedrijfsdocumenten kan dat wel. In deel 7 staat hoeveel overlap ik vond.
- **Passages.** 3.347 uit de Kamerstukken en 6.134 uit de bedrijfsdocumenten, van hooguit 260 woorden. Vrijwel alles past in 512 tokens.
- **Vragen.** 935 vragen, geschreven door een LLM bij een vooraf gekozen passage: 300 over Kamerstukken en 635 over bedrijfsdocumenten, vijf per document. Een derde is formeel, een derde gebruikt vakjargon en een derde is spreektaal. Alle vragen zijn ook in het Engels gesteld. Daarnaast 471 echte Kamervragen, met het antwoord van de minister als juiste passage.
- **Dubbele antwoorden.** Documenten herhalen feiten. Een LLM beoordeelde de passages die modellen hoog zetten. In totaal tellen 86 extra passages ook als goed.
- **Systemen.** De twee modellen van GPT-NL, negen andere open modellen en BM25, dat op trefwoorden zoekt. Elk model kreeg de prompts uit zijn eigen configuratie of modelkaart.
- **Seeds.** GPT-NL publiceerde drie trainingsruns van e5-small en zes van RobBERT-2026. Ik draaide ze alle negen en rapporteer het gemiddelde. Op de Nederlandse vragen liggen de runs van één model hooguit 1,3 procentpunt uit elkaar.
- **Maat.** Hit@5: bij welk deel van de vragen staat een juiste passage in de top 5?
- **Foutmarge.** Een paired bootstrap over de vragen, 95%. Ik noem een verschil alleen aantoonbaar als dat interval nul niet bevat. Ik corrigeerde niet voor het aantal vergelijkingen.

## 1. Klein houdt groot bij, maar niet overal

![Figuur 1. Score per model op Kamerstukken en op bedrijfsdocumenten.](figures/scores.png)

Op Kamerstukken haalt GPT-NL e5-small 93,9%, op bedrijfsdocumenten 88,0%. Bij bge-m3 is dat 95,0% en 86,9%. Die verschillen vallen binnen de foutmarge. "Geen verschil gemeten" is iets anders dan "even goed": een verschil van een paar punten kan deze test missen.

Met arctic-embed, het beste model in de test, is er op deze twee vragensets ook geen aantoonbaar verschil. Dat verandert als ik de documenten weglaat die GPT-NL mogelijk al kende (deel 7). Op de 471 echte Kamervragen wel: daar is arctic-embed 3,6 procentpunt beter. En splits je de vragen over bedrijfsdocumenten op stijl, dan zie je ook verschillen:

- **Vakjargon:** e5-small haalt 95,7% en is aantoonbaar beter dan bge-m3, met 7,1 procentpunt.
- **Spreektaal:** arctic-embed is 9,0 procentpunt beter en bge-m3 6,2.

GPT-NL RobBERT-2026 scoort op Kamerstukken bijna gelijk aan e5-small, maar zakt op bedrijfsdocumenten naar 78,3%. Dat is niet aantoonbaar beter of slechter dan BM25.

De lat waar het model zelf naar kijkt is E5-NL small, een Nederlandse bewerking van hetzelfde basismodel. Op bedrijfsdocumenten wint GPT-NL met 6,1 procentpunt. Op Kamerstukken is het verschil van 1,9 niet aantoonbaar. E5-NL small heeft wel een derde van de parameters.

## 2. Bijtrainen helpt, maar niet overal evenveel

![Figuur 2. Winst van GPT-NL e5-small op zijn basismodel, per soort vraag.](figures/gains.png)

Dit is de uitkomst die ik het interessantst vind. Het basismodel, multilingual-e5-small, vindt bij formele vragen over Kamerstukken al alles. Daar valt niets te winnen. De winst op Kamerstukken zit bij spreektaal: 7,7 procentpunt.

Het sterkst is de winst bij Engelse vragen over Nederlandse documenten: 8,6 procentpunt op Kamerstukken en 11,4 op bedrijfsdocumenten. De modelkaart noemt voorbeelden die Nederlands en Engels aan elkaar koppelen als deel van de trainingsdata. Dat is een logische verklaring, maar ik heb die niet getest.

Op Nederlandse vragen over bedrijfsdocumenten is de winst 4,2 procentpunt. Daar zit hij niet speciaal bij spreektaal. Wel verschilt het per soort document:

- **Cao's en contractvoorwaarden:** allebei 10,0 procentpunt winst, en dat is aantoonbaar.
- **Polissen, handleidingen en personeelsdocumenten:** 0,5, 0,2 en 2,6 procentpunt, geen van drie aantoonbaar.

Cao's en contracten zijn juridische teksten met artikelen, net als wetten en besluiten. Die staan in de trainingsdata. Dat kan de verklaring zijn, maar polissen passen er niet goed bij. Van sommige cao's staat zelfs de tekst zelf in de bronnen van GPT-NL. Dat verklaart de winst niet: bij de acht cao's waar dat niet zo is, is hij niet kleiner (deel 7).

RobBERT-2026 laat de grens zien. Ook daar helpt het bijtrainen: op Engelse vragen wint het 9,1 en 13,6 procentpunt op RobBERT-2026 Retrieval. Maar het begint als Nederlands taalmodel en blijft in het Engels ver achter: 51,1% op bedrijfsdocumenten, tegen 78,5% voor e5-small.

## 3. De formulering telt zwaarder dan de keuze tussen goede modellen

Spreektaalvragen kunnen toevallig bij moeilijke passages horen. Daarom kregen 98 passages dezelfde vraag in drie formuleringen:

- **Spreektaal:** in welke gemeente moesten de verkiezingen over omdat er gesjoemeld zou zijn met stemmen namens iemand anders?
- **Met één vakterm:** in welke gemeente moesten de verkiezingen over omdat er gesjoemeld zou zijn met volmachten?
- **Formeel:** In welke gemeente is een herstemming gehouden na signalen over het ronselen van volmachten?

![Figuur 3. Dezelfde vraag in drie formuleringen.](figures/wording.png)

Dezelfde passages, hetzelfde antwoord, en alleen het embeddingmodel: er zoekt geen BM25 mee. Bij GPT-NL e5-small scheelt de formulering 14,6 procentpunt. Op de spreektaalvragen scheelt het met het beste grote model 6,5. Eén vakterm haalt het grootste deel van het verschil al weg.

Dit heet vocabulary mismatch en is bekend. Het gevolg voor testen wordt vaak vergeten: bij formele vragen haalt zelfs BM25 99,0%. Test je met vragen in de taal van je documenten, dan lijken alle systemen goed.

## 4. Hybrid search is geen gratis winst

Het standaardadvies is om trefwoorden en embeddings te combineren. Ik deed dat met reciprocal rank fusion, met de gebruikelijke k = 60 en gelijke gewichten. Die methode telt alleen de plek in beide lijsten, niet hoe zeker een systeem is.

![Figuur 4. Effect van BM25 toevoegen, per soort vraag.](figures/hybrid.png)

Bij formele vragen over bedrijfsdocumenten helpt het: 4,7 procentpunt. Bij spreektaal over Kamerstukken verliest GPT-NL e5-small 15,3 procentpunt. Bij Engelse vragen is het verlies 19,0 en 26,0.

Dat is te verklaren. Als de woorden niet overeenkomen, zet BM25 verkeerde passages bovenaan. Bij gelijke gewichten tellen die even zwaar mee en duwen ze de juiste passage uit de top 5. Bijna elk goed model in de test heeft hier last van.

RobBERT-2026 heeft er op bedrijfsdocumenten juist baat bij: het gaat van 78,3% naar 84,6%. Hybrid search helpt dus vooral een model dat zelf woorden mist.

Een lager gewicht voor BM25 beperkt de schade. Met een kwart van het gewicht haalt e5-small 92,1% op Kamerstukken en 90,0% op bedrijfsdocumenten. Zonder BM25 is dat 93,9% en 88,0%. Dat is een verkenning op dezelfde vragen, dus geen instelling om over te nemen.

## 5. Herschrijven helpt, maar gooi de oude vraag niet weg

Als spreektaal het probleem is, kun je de vraag laten herschrijven. In deel 3 kende de schrijver de passage. In een echt systeem is dat niet zo. Daarom een blinde test: een klein LLM kreeg alleen de vraag en het soort documenten, en herschreef 309 spreektaalvragen naar vaktaal.

![Figuur 5. Spreektaalvragen: zoeken met de oude vraag, of met de oude en de herschreven vraag.](figures/rewrite.png)

Op Kamerstukken gaat GPT-NL e5-small van 84,4% naar 90,2%. Dat is ongeveer gelijk aan arctic-embed. Op bedrijfsdocumenten is de winst klein: van 79,1% naar 80,7%, en dat is niet aantoonbaar.

Beter is zoeken met beide versies en de twee lijsten samenvoegen. Dat helpt op allebei aantoonbaar: 88,0% op Kamerstukken en 81,8% op bedrijfsdocumenten. De oude vraag vangt dan een slechte herschrijving op.

Zo ziet een geslaagde herschrijving eruit:

> "hoeveel duurder mag een anvr reisorganisatie mijn vakantie nog maken als ik al geboekt heb?" werd "Hoeveel mag een ANVR-reisorganisatie de prijs van mijn reeds geboekte vakantie nog verhogen?" De juiste passage ging van plek 10 naar plek 1.

En zo een mislukte:

> "[...] krijg ik de uren van die cursus volledig doorbetaald volgens de cao beroepsgoederenvervoer?" werd "Vallen de uren van een door de werkgever verplichte nascholing [...] volledig onder doorbetaling?" De juiste passage ging van plek 2 naar plek 14.

**Een waarschuwing over mijn eigen test.** In een eerdere versie, met 35 bedrijfsdocumenten, leek herschrijven daar 9 procentpunt op te leveren. Met 127 documenten bleef daar weinig van over. Ook geeft hetzelfde LLM elke keer een andere herschrijving. Op 57 dezelfde vragen scheelden twee rondes ruim 10 procentpunt. Daarom liet ik alles drie keer herschrijven en rapporteer ik het gemiddelde.

## 6. Waar RobBERT-2026 voor is: lange passages

RobBERT-2026 is twee keer zo groot als e5-small en scoort in deel 1 niet hoger. Waarom zou je het dan gebruiken? Volgens de modelkaart was het een proef: kan deze data een algemeen Nederlands taalmodel leren zoeken? Dat lukt, want het wint 13,1 procentpunt op RobBERT-2026 Retrieval.

Er is ook een praktische reden. De architectuur kan 8.192 tokens lezen, e5-small 512. Mijn passages zijn kort, dus dat telde niet mee. Daarom plakte ik steeds vier passages aan elkaar en stelde ik dezelfde vragen opnieuw:

- **Kamerstukken:** e5-small haalt 84,3%, RobBERT-2026 91,0%. Dat verschil is aantoonbaar.
- **Bedrijfsdocumenten:** e5-small haalt 81,1%, RobBERT-2026 77,8%. Daar is het verschil niet aantoonbaar.

Let op: het model staat standaard op 512 tokens. Met die instelling haalt het op de lange Kamerstukken 84,0%. De winst komt pas met `max_seq_length = 2048`.

Ter vergelijking: bge-m3, meer dan twee keer zo groot als RobBERT, haalt 91,7% en 87,2%.

Kun je je documenten in korte passages knippen, kies dan e5-small. Moet een passage lang blijven, zoals een hele brief of een heel artikel, dan is RobBERT-2026 op overheidstekst een goede keuze. Deze test draaide op één seed per model.

## 7. Kende GPT-NL de testdocumenten al?

Een model dat een tekst uit de training kent, kan die makkelijker terugvinden. Bij de 365 Kamerstukken is dat uitgesloten: ze verschenen nadat de gewichten online stonden. Er staan alleen vaste zinnen in die ook in oudere stukken voorkomen. Bij de bedrijfsdocumenten kan het wel, want die stonden vaak al langer op internet.

De trainingsset zelf is niet openbaar. De modelkaart noemt wel de bronnen, en een deel daarvan staat in het GPT-NL Public Corpus. Ik knipte alle testdocumenten in stukjes van 12 woorden en zocht die letterlijk op in zeven delen van dat corpus. Dat zijn onder meer de officiële bekendmakingen, de Woo-documenten en de rechtspraak.

- **Van 26 van de 127 bedrijfsdocumenten staat minstens 5% van de tekst in die bronnen.** Bij de andere 101 is het minder of niets.
- **Het meest bij cao's.** Van 8 van de 16 cao's staat minstens 5% erin, en van vier zelfs ongeveer twee derde. De minister verklaart cao's algemeen verbindend, en dan verschijnt de tekst in de Staatscourant.
- **Handleidingen staan er vrijwel niet in.** Polissen en voorwaarden soms voor een deel, bijvoorbeeld omdat een rechter eruit citeert.

Daarna liet ik die 26 documenten weg en rekende ik opnieuw:

- **De score van GPT-NL e5-small blijft gelijk:** 88,1%, tegen 88,0% op alle documenten.
- **De winst van het bijtrainen blijft aantoonbaar:** 3,6 procentpunt in plaats van 4,2. Bij Engelse vragen 11,0 in plaats van 11,4.
- **Eén conclusie verandert.** Zonder deze documenten is arctic-embed wel aantoonbaar beter, met 3,6 procentpunt.

Deze meting heeft grenzen. Volgens de modelkaart is maar een klein deel van de data gebruikt, dus een tekst in het corpus is niet zeker een tekst uit de training. Andersom zag ik niet alle bronnen, en een oudere versie met andere zinnen herken ik niet. Van de andere modellen weet ik ook niet of ze deze documenten kennen. Overlap blijft bij de bedrijfsdocumenten dus mogelijk. De Kamerstukken zijn daarom de zuiverste test.

## Wat ik zou bouwen

1. **Begin met GPT-NL e5-small.** Het heeft 118 miljoen parameters, een MIT-licentie en draait op een laptop. Je documenten blijven dus binnen.
2. **Laat spreektaal herschrijven en zoek met beide versies.** Dat kost één extra aanroep van een klein LLM.
3. **Geef het LLM tien passages.** Bij bedrijfsdocumenten staat de juiste in 94,5% van de gevallen in de top 10. Op plek 1 is dat 56,7%.
4. **Voeg BM25 pas toe als je eigen vragen laten zien dat het helpt.** Begin met een laag gewicht.
5. **Test met vragen van je gebruikers,** niet met vragen in de taal van je documenten.

Komen de vragen vooral van klanten of burgers, in spreektaal, en heb je de rekenkracht? Neem dan arctic-embed.

## Drie ideeën voor het team van GPT-NL

**Meet per register.** De modelkaart laat zien dat retrieval het meest wint. Splits die taken verder in formele vragen, jargon en spreektaal. Dan zie je bij welke vragen de data werkt.

**Varieer het register in de synthetische zoekvragen.** Volgens de modelkaart vullen LLM's de data aan met zoekvragen bij echte documenten. In welke stijl staat er niet bij. Spreektaal is hier voor bijna elk model het zwakste punt. Bij elke passage ook een vraag in spreektaal laten schrijven is een goedkoop experiment.

**Zet bij RobBERT-2026 waar het sterk in is: Nederlandse vragen over lange tekst.** De kaart noemt Nederlands en Engels, maar op Engelse vragen is e5-small de betere keuze. En het model staat ingesteld op 512 tokens, terwijl het met 2.048 op lange Kamerstukken duidelijk beter zoekt.

De testset staat klaar voor de volgende bèta. Ik draai hem graag opnieuw.

## Wat deze test niet zegt

- **Een LLM schreef de 935 vragen, en een LLM van dezelfde familie herschreef ze.** Echte gebruikers vragen anders. Alleen de 471 Kamervragen zijn door mensen geschreven.
- **De controle was een steekproef.** Ik keek zelf 116 van de 935 vragen na: 35 over Kamerstukken en 81 over bedrijfsdocumenten. Bij alle 116 paste het antwoord bij de vraag.
- **GPT-NL kan bedrijfsdocumenten uit de test al kennen.** Bij de Kamerstukken is dat uitgesloten. Zie deel 7.
- **Kamerstukken lijken wel op de trainingsdata.** De documenten zelf zijn nieuw, maar in het overzicht van GPT-NL staan ook oudere parlementaire documenten.
- **De bedrijfsdocumenten zijn openbaar en met de hand gekozen.** Het is geen doorsnede van wat bedrijven intern hebben. E-mail, offertes, wiki's en scans zijn niet getest. Zeven cao's van meer dan 200 passages liet ik weg, want die zouden een te groot deel van de collectie vormen. Trek ik de steekproeven voor de foutmarge over documenten in plaats van over vragen, dan blijven de conclusies gelijk.
- **De collecties zijn klein.** Bij miljoenen passages dalen de scores.
- **De modellen zijn bèta's.** GPT-NL noemt ze zelf vroege prototypes, getraind op een klein deel van de verzamelde data.
- **Niet getest:** gesloten modellen, reranking, snelheid en de kwaliteit van het uiteindelijke antwoord.

## Vervolgonderzoek

Deze test meet alleen het zoeken, met vragen waarvan het antwoord in één passage staat. Twee stappen liggen voor de hand.

**Multi-hop vragen.** Bij zo'n vraag staat het antwoord verspreid over twee of meer passages. Een voorbeeld: "Hoeveel vakantiedagen heb ik volgens de cao, en hoe vraag ik ze aan volgens het personeelshandboek?" Hit@5 is dan niet genoeg, want één gevonden passage telt al als goed. Je wilt weten of álle benodigde passages in de top 5 staan. Dat meet recall@5: het deel van de juiste passages dat het model vindt.

**Een complete RAG-toepassing.** De juiste passage vinden is nog geen goed antwoord. Zet daarom een LLM achter elk embeddingmodel, geef steeds dezelfde prompt en beoordeel ook het antwoord. [DeepEval](https://deepeval.com/guides/guides-rag-evaluation), een open source framework voor het testen van LLM-toepassingen, heeft daar vijf metrics voor:

| Metric | Vraag die hij beantwoordt |
|---|---|
| Contextual precision | Staan de relevante passages hoger dan de irrelevante? |
| Contextual recall | Is alle informatie gevonden die voor het juiste antwoord nodig is? |
| Contextual relevancy | Hoeveel van de gevonden tekst gaat echt over de vraag? |
| Faithfulness | Klopt het antwoord met de gevonden passages? |
| Answer relevancy | Gaat het antwoord in op de vraag? |

De eerste drie gaan over het zoeken, de laatste twee over het antwoord. Zo zie je of een beter embeddingmodel ook betere antwoorden geeft, of dat het LLM het verschil opvangt. Standaard is een LLM de beoordelaar. Een mens moet dus een steekproef nakijken, net als hier bij de vragen.

## Zelf narekenen

Alle scores staan in [results/summary.md](results/summary.md) (Kamerstukken), [results/bedrijf/summary.md](results/bedrijf/summary.md) (bedrijfsdocumenten), [results/extra.md](results/extra.md) (hybrid search en herschrijven) [results/long.json](results/long.json) (lange passages) en [results/bedrijf/overlap_effect.json](results/bedrijf/overlap_effect.json) (scores zonder de documenten die GPT-NL mogelijk kende).

De ranglijsten van elk model staan in de repo. De scores reken je dus na zonder een model te downloaden:

```
uv sync
uv run python -I scripts/07_score.py
uv run python -I scripts/07_score.py --bench bedrijf
```

Wil je zelf modellen draaien op de bedrijfsdocumenten, dan heb je de teksten nodig. Die zijn van anderen, dus er staan alleen links. Met `curl` en `pdftotext` (poppler) bouw je de passages op:

```
python3 -I scripts/15_fetch_business.py
python3 -I scripts/16_build_business_corpus.py
python3 -I scripts/18_build_business_benchmark.py --corpus-only
```

Soms vervangt een uitgever een pdf. Het eerste script meldt dat, want van elk bestand is de sha256 bewaard. Op 29 december was de autopolis van InShared al vervangen. De scores op zo'n document zijn dan niet meer vergelijkbaar.

De modellen draaien kost ongeveer 16 GB aan downloads. De twee RobBERT-modellen voeren code uit hun eigen repo uit, dus draai ze in een afgeschermde omgeving:

```
scripts/download_models.sh
uv run python -I scripts/06_run_models.py --force
uv run python -I scripts/06_run_models.py --bench bedrijf --force
```

**Wat staat waar**

- `data/benchmark/` en `data/bedrijf/benchmark/`: passages, vragen en juiste antwoorden, in de indeling van BEIR en MTEB.
- `prompts/`: de instructies waarmee de LLM's vragen schreven, beoordeelden en herschreven.
- `scripts/`: alle stappen, genummerd in volgorde.
- `results/`: ranglijsten en scores per model en per vraag.
- `figures/`: de figuren van deze README.

Klopt er iets niet, of mis je een model? Open een issue. Ik pas het aan en vermeld het erbij.

## Licentie

De code en de vragen vallen onder de [MIT-licentie](LICENSE). De Kamerstukken komen uit de open data van de Tweede Kamer. De modellen hebben elk hun eigen licentie.

## Dank en bronnen

Dank aan Claartje Barkhof, Bram Vanroy, Julia Boers en Nick Perez Zambrano, die de modellen met een uitgebreide modelkaart deelden.

De modelkaarten: [GPT-NL e5-small](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-multilingual-e5-small-beta-release) en [GPT-NL RobBERT-2026](https://huggingface.co/GPT-NL/GPT-NL-fine-tuned-RobBERT-2026-beta-release) op Hugging Face.
