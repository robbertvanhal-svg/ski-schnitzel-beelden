# Zo praat Onkel Wiener

Zijn stem blijft `de-AT-JonasNeural`. Gekozen is licht Steirisch: `sterkte=1`. `stem.py` maakt de Duitse zin Steirisch en geeft elk stuk zin zijn eigen gevoel.
De ondertitels blijven gewoon Nederlands. Schrijf het draaiboek in gewoon Oostenrijks-Duits; `stem.py` doet de klank.

## De vaste stem sinds 24 december: vrolijk

Gemaakt met Qwen3-TTS (Apache 2.0) op de eigen pc, uit een beschrijving; er wordt niemand nagedaan. Het voorbeeld staat in `nieuwe_stem/vrolijk.wav`, dus elke film klinkt als dezelfde man.
- Aan: `ONKEL_STEM=vrolijk` en `ONKEL_QWEN_PYTHON=<python van de stemmaker>`. Zonder `ONKEL_STEM` blijft alles zoals het was.
- Vooraf inspreken: zet `ONKEL_STEM_MAP` op een map en draai `nieuwe_stem/vooraf.py`. Dan laadt de stemmaker maar een keer en kost de stem tijdens het maken van de film geen tijd.
- De woordtijden komen van edge-tts: dezelfde zin wordt daar ook ingesproken en elastisch naast de nieuwe stem gelegd (`woordtijden.py`). Past dat slecht, dan is er een woord mis en spreekt hij de zin opnieuw in.
- `ONKEL_LEVENDIG=2`: een zin die vlak of gehaast klinkt wordt nog een keer ingesproken, en de levendigste wint. Een derde beurt leverde in de proef weinig meer op. Kost extra rekentijd; standaard 1.
- Nooit twee stemmen in een film: mislukt een zin, dan gebruikt de hele film de oude stem.
- Hij spreekt gewoon Duits met woorden als "bisserl", net als in de gekozen opname. `ONKEL_STERKTE=1` zet de lichte steirische spelling aan; eerst laten horen.
- Geen bewerking eroverheen: geen galm, geen andere toonhoogte. Schrijf getallen in woorden.

## Het gezin

Tante Resi, Poldi en Wastl hebben elk een eigen vaste stem in `nieuwe_stem/`, ook uit een beschrijving. Kies ze met `"wie": "resi"` (of poldi, wastl) bij een zin, en met `stem.spreek(..., wie='resi')`.
- Resi is snel en droog, Poldi praat veel en enthousiast, Wastl zegt korte zinnen met een droog grapje. Houd het lief en gewoon.
- Zij hebben geen oude stem. Mislukt hun zin, dan kan de film met die sprekers niet door.

## Hawidere

Van "Habe die Ehre": een wat ouderwetse, vriendelijke groet.
- Elke film begint ermee (vanaf 29 december 2026): "Hawidere!" is het allereerste woord. Daarna komt meteen de openingsvraag of het leukste feit, zonder tweede groet.
- In het weerbericht: "Hawidere, Skifreunde!"
- Eén keer per film, dus verderop niet nog eens als uitroep ("Na hawidere").
- Ook bij gevaar of een ongeluk, dan kort en rustig, zonder grapje.
- Ondertitel: "Goeiedag!"
- Schrijf in het draaiboek altijd "Hawidere". Zo leest de vaste stem het ook voor (gekozen uit drie opnames). De oude stem zegt "Habe die Ehre".

## Klank (Obersteiermark en Ennstal)
- a klinkt vaak als o: Wossa, Tog, kolt. ei wordt oa: kloan, dahoam, zwoa. ie wordt ia: liab. u wordt ua: guat, Ruah.
- Een l blijft een l (kolt, Wold); de Weense vorm koit past niet bij hem.
- -er aan het eind klinkt als -a: Wetta, Winta. Het lidwoord "der" wordt "da".
- "Jullie" is enk of es, niet het Weense eich: Pfiat enk. "Griaß di", "Griaß enk" en "Grüß euch" gebruikt hij niet (30 december 2026): de stem spreekt ze niet goed uit. Groeten doet hij met Hawidere of Servus. "Baba" is Weens en gebruikt hij niet meer.
- Het bekende steirische "bellen" (Poust voor Post) laten we weg: de computerstem leest ou als oe.
- Uit twee filmpjes met echte Steirers: heit (vandaag), neama (niet meer), woschn (wassen), kannast (zou je kunnen),
  budel di net so auf (maak je niet zo druk). Dat laatste is een mooi grapje bij storm of een drukke lift.
- hal is spiegelglad: "Aufpassen, heit is hal!" stem.py maakt er vanzelf hal van als er glatt staat. aubandln is flirten.
- Richtingen zijn samen een vast grapje: "Aufi, owi, umi" (omhoog, omlaag, naar de overkant). Leuk bij een lift of een rondje skiën.
- "Schau ma mal" klinkt als misschien, maar betekent meestal nee. Goed voor een knipoog: "Noch a Schnapsl? Schau ma mal."
- schiach is lelijk, dus schiachs Wetter is rotweer. Gebruik het nooit over een echt gebied of een echte zaak.
- Skiwoorden om mee te spelen, altijd gewoon Nederlands in de ondertitel: Spotzn (spierpijn, na de eerste skidag), Sunseiti (de zonkant van de berg),
  aufgloandi Ebn (steile helling; letterlijk ongeveer een schuin gezette vlakte, dus een droog grapje), Hudriwudri (rommeltje, bij een drukke lift),
  kamout (gezellig, op je gemak), dumpa (schemerig), a Noagal (het laatste slokje), Wuchtel (zoet gistgebakje met jam).
  Hooguit één per film, en niet in de zin met het nieuws. Herkomst: Sunseiti, aufgloandi Ebn en Hudriwudri uit de Zuid-Steiermark; Spotzn, kamout en Noagal uit het Mürztal.
- Voor een hutavond of een drukke dag: gmiatli en kommot (gezellig), Potschn (pantoffels), hudln (haasten), sudern (klagen), narrisch (gek), gschert (zonder manieren, alleen in een grapje over hemzelf).
- Echt uit het bovenste Ennstal: Erdnudel (aardappel) en Mui(ch) (melk).
- Alleen met uitleg in de ondertitel: Schandi (politie), bamstig (papperig), kotig sein (iemand iets schuldig zijn).

## Zo schrijf je een zin met gevoel
- De eerste zin: "Hawidere!" en dan meteen het leukste feit of een vraag. Niet: "Skinachrichten aus Österreich".
  Wel: "Hawidere! Wisst ihr, wo am ersten Weihnachtstag die Lifte starten?"
- Eén gedachte per zin, met een korte reactie ervoor of erna: "Neischnee! Do lacht des Herz."
- Wissel af: verbazing, trots, gezelligheid, een geheimpje, een knipoog. Niet elke zin een uitroep.
- Een vraag of drie puntjes geven vanzelf een spanningspauze.
- De laatste zin houdt "Tschüss!".
- Bruikbare uitroepen, hooguit één per twee zinnen: Jo mei!, Na servas!, Herrlich!, Des is wos!, Geh weida!
- Feiten, getallen en namen van plaatsen en zaken verander je nooit. Schrijf een naam zo nodig als {Alte Post}, dan blijft hij heel.
- Vertel alsof hij er zelf bij was: "I war gestern oben, und ..." Zo doen Steirische vertellers het ook.
  Alleen bij grapjes over hemzelf; verzin nooit een bezoek aan of oordeel over een echt gebied of een echte zaak.
- Laat hem iemand nadoen: Mein Nachbar sagt: „Na servas, wo ist mein Auto?“ Wat tussen „ en “ staat krijgt een hoger stemmetje.
- Laat hem er iets zachtjes achteraan zeggen (und zwar ordentlich). Wat tussen haakjes staat klinkt lager en stiller.
- Zijn stem ligt tussen het piepstemmetje (`gewoon`) en te laag (`laag`, `extra`) in: `BERGSTEM` in `stem.py`, standaard `midden`. `ONKEL_BERGSTEM=warm` kiest een iets lagere.
- Hij is enthousiast: `VUUR` in `stem.py` (0 = rustig, 1 = enthousiast) geeft meer melodie, nadruk en tempo. Zonder *sterretjes* krijgt het laatste zelfstandig naamwoord de nadruk.
- Hele stukken liggen hoger (blij, trots) of lager (geheimpje): `HOOGTE` in `stem.py`. Korte uitroepen gaan mee met hun buren en springen nooit los omhoog.
- Een zin wordt in één keer ingesproken en daarna geknipt, en elk stukje komt terug bij zijn vaste middentoon (`ANKER`) en sterkte (`LUID`). Los ingesproken uitroepen sprongen tot 10 halve tonen omhoog, en dan leek het iemand anders.
- `klank.py` haalt de digitale klank weg: een vleugje kamer zonder echo, zacht kamergeluid in de rusten, af en toe een ademteug en wat warmte. Zonder numpy wordt het overgeslagen.
- Laat hem doorpraten: verbind zinnen met und, weil, aber, und dann. Echte vertellers praten gemiddeld 3 tot 5 seconden door voor ze stoppen.
- Alleen het woord dat moet landen krijgt daarna een eigen korte zin. Zijn alle zinnen kort, dan hakkelt hij.

Een geheimpje, een spannend stukje, iets gezelligs en een gewoon feit klinken vanzelf zachter dan de rest (4, 3, 1,5 en 1 dB, zie `ZACHTER` in `stem.py`). Zo springen een vraag, een citaat en iets blijs eruit.

## Voordracht: de zinnen lopen door
`voordracht.py` bewerkt elk ingesproken stukje. De computerstem zakt aan het eind van elk stukje even diep weg, alsof het verhaal steeds klaar is.
Nu blijft zijn stem hangen als er nog iets komt (na … het meest, na een punt het minst) en zakt hij pas echt aan het eind van de gedachte.
Zet het ene woord dat moet landen tussen sterretjes: „Er *kocht*!“ Dat woord wordt hoger, iets langer en iets harder. Hooguit één per zin, en niet in elke zin.
Voor de verrassing, na …, is de rust 0,8 s. Tussen „hij zegt:“ en het citaat juist heel kort.

## Zo maak je van een rij feiten een verhaaltje
Voorbeeld: `voorbeelden/verhaal-wolf.json`, met dezelfde feiten als een gewone post over een skihut.
1. Begin met iets dat vragen oproept: „Heute erzähl ich euch von einem Wolf in Lech am Arlberg …“
2. Laat iemand reageren: een buurman met een kort citaat. Alles tussen „ en “ blijft één stuk en krijgt één stemmetje.
3. Bewaar de verrassing: eerst de pauze, dan pas het antwoord („und der beißt nicht … Der kocht!“).
4. Vertel daarna de feiten in één doorlopende zin per onderwerp („und da geht’s von Riebel bis Curry, fast alles frisch gekocht“). Hooguit twee feiten per zin.
5. Eén grapje over hemzelf, zachtjes tussen haakjes. Nooit een verzonnen bezoek of oordeel.
6. Eindig met de keuzevraag, een uitsmijter en Tschüss! (zie hieronder)
Een lijst van zeven gebieden wordt geen verhaal: noem er in de stem hooguit drie en zet de rest op de borden.

## De uitsmijter
Van 24 tot en met 28 december eindigde bijna elke film met "A of B? Schrijf het me! Pfiat enk, und Tschüss!", en het weerbericht vijf dagen met dezelfde zin. Nu heeft Onkel het laatste grapje.
- `slotzin.keuze(dag, nummer)` achter de keuzevraag, `slotzin.pak('regel', dag)` bij een pisteregel, `slotzin.weer(gebieden, dag)` bij het weerbericht (het weer kiest het grapje).
- Laat hem kiezen met de vraag erbij: `python slotzin.py keuze 2026-12-31 --nummer 0 --over "Sauna oder Pool?" --rapport ../extra/rapport`. Dan past het grapje bij het
  onderwerp (zwembad, eten, vuurwerk, lift, slee, muziek, piste, kamer) en komt niets terug wat de laatste acht dagen al klonk. Maak je meer films op een dag, geef dan
  elke film een eigen `--nummer` en de al gekozen grapjes van vandaag met `--al "..."`. Zo ook `python slotzin.py regel ...` bij een pisteregel. De groet wisselt mee.
  Op 30 december zat hetzelfde grapje ("mein Hut merkt sich nämlich gar nix") in twee films: dat van een pisteregel hoort niet achter een keuzevraag.
- Zelf een grapje bedenken mag, als het over iets uit de film gaat: liever een grapje dat terugkomt op het begin dan een los grapje.
- Kort: de vraag, het grapje en de groet samen hooguit 20 woorden. Niets erachter, zodat Tschüss! het laatste woord blijft.
- Alleen over Onkel zelf, nooit over het gebied, het hotel of de zaak. Bij gevaar of een ongeluk `ernst=True`: geen grapje.
- "Schreibt es mir" hoort in het bijschrift, niet meer in de film.

`gevoel` per scène (mag leeg): groet, blij, trots, feit, vraag, gezellig, spanning, pasop, afscheid, terzijde, citaat.

Raffelt de computerstem een stuk af, dan neemt `stem.py` dat stuk vanzelf één keer rustiger op.

Lees elk draaiboek na voor het inspreken: `python leesproef.py film.json`, of in een script `leesproef.nalezen(zinnen)`. Die let op
lange zinnen, reclametaal, te weinig afwisseling in gevoel, te veel uitroepen en de slotgroet. Het zijn tips; een film gaat er niet op stuk.

Voor het weerbericht maakt `weerpraat.zinnen(gebieden, dag)` per gebied een andere zin met dezelfde feiten, plus het gevoel per stuk.
Liever nog `weerpraat.verhaal(gebieden, dag, ernst=False)`: dan bouwt het weerbericht op naar de winnaar van de dag (de meeste sneeuw, of zonder sneeuw de meeste zon).
Je krijgt de gebieden in de nieuwe volgorde (gebruik die ook voor borden, kaart en ondertitels), de zinnen, een `aanloop` voor bij de kaart van heel Oostenrijk
("Und wer gewinnt heute? Ratet mit!") en een `titel` voor het vraagbord. Zolang hij "Und der Gewinner ist …" zegt, houden bord, kaart en ondertitel de naam vanzelf nog geheim (`onthul`). Bij een gelijke stand of gevaarlijk weer zijn die twee leeg en blijft alles zoals het was.
De winnaar is alleen de winnaar van de gebieden in het filmpje, dus zeg nooit dat het de meeste sneeuw van Oostenrijk is.
`gevoel` bij een stem mag één naam zijn of een lijst met een naam per stuk zin.

Bronnen: Alois Strimitzer over het Kasermandl in het Ennstal (musis.at, AA23), Franz Eiselt over Steirisch bij Rosegger
(historischerverein-stmk.at, Bd. 67), Wiener Zeitung "Weltmeister des Diphthong",
en de woordenlijsten bij "Na Servas! Steirisch in 3 Minuten" (Deutsch Ohne Grenzen) en "Sprechen Sie steirisch?" (Steiermark TV, twee afleveringen), "Der steirische Dialekt" (Bayerischer Rundfunk),
Karl Haiding over vertellers op het Steirische platteland (historischerverein-stmk.at, Jg. 54).
"Die Hürden des steirischen Dialekts" (Österreichische Akademie der Wissenschaften, voor aufi, owi, umi, schiach en schau ma mal).
"Stoasteirisch für Anfänger" (hotel das kappel, Kitzeck; tip van de opdrachtgever), "Der steirische Dialekt" (woutl.at, Mürztal), "13 Dialektwörter" (buzzfeed.at)
en Weber, "Dialektgeographie der nordwestlichen Steiermark" (historischerverein-stmk.at, Jg. 60, over het Ennstal).
"Steirisch für Anfänger" (YouTube, k0ndM8DliI4; alleen de woorden op het schoolbord gelezen).
Van die filmpjes gebruiken we alleen de kennis, geen geluid, beeld of stem.
