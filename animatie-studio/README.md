# Animatie-studio: Onkel Wiener in oude tekenfilmstijl

Maakt stilstaande beelden (Instagramposts, stories) en korte filmpjes in de stijl van de Onkel Wiener-tekenfilms: de
voorstelfilm, de aankleedfilm, de hongerfilm en de TikTok-intro. Onkel is een 3D-figuur die Blender rendert; daarna
wordt er inkt, verf en papier van gemaakt en komt hij op de geschilderde decors, waaronder de berghut.

## Starten

Nodig: Python 3.13 en, voor filmpjes, `ffmpeg`. Een losse Blender hoeft niet, die zit in het pakket `bpy`. Een videokaart
is niet nodig.

```bash
cd animatie-studio
python3.13 -m venv .venv && . .venv/bin/activate      # Windows: py -3.13 -m venv .venv en .venv\Scripts\activate
pip install -r requirements.txt

python maak.py voorbeelden/nieuws-post.json uit.png         # post, 1080 x 1350
python maak.py voorbeelden/hut-post.json uit.png            # in de berghut, met pint
python maak.py voorbeelden/nieuws-reel.json uit.mp4         # filmpje van 6 seconden
python maak.py voorbeelden/nieuws-reel.json uit.png --moment 3
python maak.py --lijst                                      # alle decors, dingen, houdingen en kraaien
```

Op 4 processorkernen duurt een post een halve minuut en een filmpje van 6 seconden een paar minuten. Met `--snel` gaat het
sneller maar grover, handig om de opstelling te proberen. Tekeningen van Onkel worden bewaard in `.cache/`, dus alleen
tekst of decor wijzigen kost bijna geen tijd. Die map mag altijd weg.

De letters komen uit `../onkel-wiener/fonts`. Gebruik je de map los van deze repo, zet dan `STUDIO_FONTS` op een map met
`AlfaSlabOne-Regular.ttf`, `GrenzeGotisch.ttf` en `Alegreya.ttf` (alle drie van Google Fonts).

## Het json-bestand

```json
{
  "formaat": "post",
  "achtergrond": {"naam": "berghut_buiten", "zoom": 1.15, "x": 0.5, "y": 0.6, "wazig": 0},
  "lagen": [
    {"soort": "sneeuw"},
    {"soort": "bord", "kop": "Kop", "tekst": "Het nieuws", "x": 0.5, "y": 0.2, "breedte": 0.84, "touw": true},
    {"soort": "onkel", "houding": "wijs_omhoog", "x": 0.36, "y": 0.95, "hoogte": 0.56}
  ]
}
```

- `formaat`: `post` (1080x1350), `vierkant`, `story` of `reel` (1080x1920), of `[breedte, hoogte]`.
- `x` en `y` lopen van 0 tot 1 over het beeld. Breedtes zijn een deel van de beeldbreedte, hoogtes van de beeldhoogte.
- `achtergrond`: een naam uit `--lijst`, `stralen`, of het pad van een eigen beeld. `x` en `y` kiezen het midden van de uitsnede.
- Lagen worden in volgorde getekend; de laatste ligt bovenop. Zet sneeuw dus vóór de tekst, anders vallen er vlokken over de letters.
- `"oude_film": false` zet de korrel, de warme kleuren en de donkere hoeken uit.

| soort | velden |
|---|---|
| `onkel` | `houding`, `uitrusting` (`dracht`, `pak`, `ski`, of een gezinslid: `resi`, `poldi`, `wastl`), `x`, `y` (voeten), `hoogte`, `vast` (ding in de hand), `stem`, `leven` |
| `kraai` | `pose` (of `vlieg`), `x`, `y`, `hoogte`, `spiegel` |
| `bord` | `kop`, `tekst`, `breedte`, `stijl` (`papier`, `hout`), `touw`, `draai` |
| `tekst` | `tekst`, `grootte`, `kleur` (rood, geel, creme, groen, blauw, inkt, wit), `letter` (`slab`, `gotisch`, `gewoon`), `golf` |
| `ondertitel` | `tekst`, `y` |
| `foto` | `bestand` (pad vanaf het json-bestand), `breedte`, `hoogte`, `draai` |
| `ding` | `naam`, `breedte`, `draai` |
| `lichtjes` | kerstlichtjes en ster in een driehoek: `x` (midden), `y` (top), `onder`, `breedte`, `aantal`, `ster`; met `ballen`, `slinger` (aantal bogen) en `fonkel` (sterretjes) een volle kerstboom |
| `pakjes` | kerstpakjes met lint: `x`, `y` (midden onderkant), `breedte` |
| `raam` | raam in de muur met nachtlucht en vallende sneeuw: `x`, `y` (midden), `breedte`, `hoogte` |
| `vuurgloed` | flakkerende oranje gloed, bv. bij de kachel: `x`, `y`, `straal`, `sterkte` |
| `lantaarn` | warme lantaarngloed (ook in een nachtshot): `x`, `y`, `straal`, `sterkte` |
| `kaart` | kaart van Oostenrijk (crème papier, inktrand) met weer-pins: `x`, `y`, `breedte`, `pins` = [{naam, lat, lon, icoon, temp}], `licht` = [[t, i]] (pin i licht op vanaf t; -1 = overzicht met alle namen). Ligt op het scherm, beweegt niet mee met de camera. |
| `prent` | getekend kaartje naast Onkel bij de zin: `prent` (`lawine`, `sneeuw`, `helling`, `piste`, `status`, `getal`, `bad`, `snowpark`, `ding`, `telefoon`, `klok`, `kalender`, `huis`, `ski`, `racket`, `schans`, `nacht`, `slee`, `beker`, `mensen`, `lift`, `sauna`), `waarde`, `bij` (korte tekst eronder), `van`, `tot`. Plek en maat staan al goed. Uitleg per prentje: bovenin `prent.py`. |
| `clip` | vooraf getekend shot dat het hele beeld vult, met borden, ondertitels en stem eroverheen: `naam` (`ski_voor`, `ski_achter`, `ski_stop` = remt, `ski_steil` = zwarte piste, `ski_bos` = tussen de bomen, `ski_rustig` = brede blauwe piste, `ski_nacht` = nachtskiën onder lampen, `lift_stoel` = Onkel zit in de stoeltjeslift; alleen bij een stoeltjeslift, niet bij een gondel), `van`, `tot`, eventueel `begin` (seconde in het clipje). Is het clipje op, dan staat Onkel er weer; is het maar iets te kort, dan speelt het vanzelf wat rustiger. Kost geen tekentijd: Onkel wordt dan niet getekend. |
| `zon`, `wolk`, `wimpels`, `sneeuw`, `schaduw` | `x`, `y`, `straal`, `grootte`, `aantal`, `breedte` |

Met `"sjaal": 1` in een houding draagt een figuur een gebreide sjaal (dracht, resi, poldi, wastl; `onkel3d_model/sjaal.py`). Iets op het hoofd zetten: `"vast"` met
`"hand": "hoed"`. Meerdere scènes tot één film plakken: `plak.py`. Voorbeeld met alles: `../extra/familie-kerst-2026/bouw.py`.

Een houding is een naam, of een naam met eigen aanpassingen: `{"basis": "zwaai", "mond": [0, 1, 0], "draai": 20}`.
Alle knoppen staan bovenin `houdingen.py`. L is de hand die rechts in beeld staat.

**Nooit één gestrekte arm schuin omhoog**, want dat kan op een Hitlergroet lijken. `veilige_armen` in `houdingen.py` buigt zo'n arm
automatisch, ook tijdens overgangen. Zwaaien (`zwaai`) is wuiven met de hand naast het hoofd; wijzen gaat laag met gebogen arm.

## Filmpjes

- Zet `duur` (seconden) in het bestand en laat de uitvoer op `.mp4` eindigen.
- `van` en `tot` bepalen wanneer een laag te zien is.
- Getallen mogen verlopen: `"x": [[0, 0.5], [2, 0.36]]`.
- Houdingen ook: `"houding": [[0, "sta"], [1.5, "zwaai"]]`.
- `"stem": {"bestand": "zin.wav", "van": 1.0}` bij Onkel speelt de zin af en laat zijn mond meebewegen op het volume.
- `"geluid": [{"bestand": "muziek.mp3", "volume": 0.3}]` op het hoogste niveau voegt muziek toe. Met `"uitvloeien": 2.5` vloeit de muziek de laatste seconden uit. Is het liedje dan korter dan de film, dan loopt het vanzelf door (`doorlopen.py` zoekt een plek die bijna hetzelfde klinkt en last op de maat); `"herhaal": false` zet dat uit.
- Decors `dalstation_leeg`, `skihut_buiten_leeg` en `skihut_deur_leeg` zijn dezelfde tekeningen zonder het opschrift (Rittisbergbahn/Rittisstadl): die mogen bij elk gebied. De versies met opschrift alleen bij Rittisberg.
- `"stijl": "jaren50"` (optioneel): sfeer van een oude kersttekenfilm. Verzadigder, warmer decor met gloed rond lichtbronnen, decor en voorgrond bewegen apart (multiplane) met een trage camerabeweging, sterker meeveren van Onkel, lichte flikkering, donkere hoeken en een fijn raster. Onkel zelf wordt niet anders getekend. Borden, tekst en ondertitels liggen vast op het beeld.
- `"titel": {"duur": 2.4, "regels": [["De Ski-Schnitzel", .13, "gotisch"], ["presenteert", .06, "gewoon"]]}` (optioneel): openingstitel op een rood doek, met een iris naar het eerste shot.
- `"titel": {"vorm": "band", "duur": 1.8}` (optioneel): snel begin. Geen titelkaart vooraf; de naam hangt als bord boven in de eerste scène en gaat na `duur` omhoog. Kost geen tijd, dus de stem mag al op `van` .1 beginnen. Zet het eerste gewone `bord` op `van` = `duur` - .1. Eigen tekst: `"tekst"`.
- `"voorshots": [{"achtergrond": {...}, "duur": 3.4, "nacht": {"ramen_vanaf": .5}, "overvloei": .8, "lagen": [...]}]` (optioneel): korte shots vóór de hoofdscène, bv. de hut buiten in de blauwe nacht (`nacht`: alles koud blauw, warme ramen blijven geel en hun licht valt op de sneeuw). Ze vloeien over in de hoofdscène.
- Met titel of voorshots blijven alle tijden in de hoofdscène gelijk; de stemmen schuiven mee. `geluid` begint bij de titel, dus maak de muziek `duur` + titel + voorshots lang.

### Licht, camerawissels en diepte (bij `"stijl": "jaren50"`)

Alles hieronder is optioneel. Zie `voorbeelden/kerst-shots.json`.

- `"licht": {"x": 0.545, "y": 0.6, "straal": 0.52}`: de lichtbron van de scène (vuur, lamp, maan), als plek in het beeld. Het decor wordt warm rond de bron en koel en donker naar de randen, Onkel krijgt een lichtrand aan die kant en een zachte schaduwkant ertegenover, en zijn schaduw valt van de bron af. Verder instelbaar: `kleur` (RGB), `schaduw` (RGB, 0 tot 1), `sterkte`, `diepte` (hoe donker de hoeken) en `flakker` (`false` voor lamp of maan). Zijn tekening zelf verandert niet.
- `"shots": [{"van": 0, "zoom": 1.75, "x": 0.4, "y": 0.53}, {"van": 2.333, "zoom": 1}]`: camerastandpunten met harde wissels. `x` en `y` is het punt dat in het midden komt. Onkel wordt per shot op maat getekend en blijft scherp. Laat de wissel samenvallen met een nieuwe zin en een nieuwe houding, elke 2 tot 5 seconden.
- `{"soort": "voorgrond", "naam": "denneboom", "x": 1.0, "y": 0.93, "breedte": 0.8, "wazig": 10, "donker": 0.3}`: iets groots en onscherps vlak voor de camera. Het beweegt het meest mee en geeft diepte. Vooral voor buitenshots.
- Met `nacht` én `licht` samen houdt Onkel 's nachts zijn eigen kleuren, met blauwe schaduw en warm licht.
- Met `"regie": "auto"` ruimt de maker zelf op: een losse `@naam` (laag `tekst`) komt in het rood op de borden met ruimte in plaats van over Onkels hoed (zelf doen: `"tag": "@naam"` bij een `bord`), en een film die minstens twee keer over nachtskiën, een fakkeltocht of vuurwerk praat speelt 's nachts (uitzetten: `"nacht": false`).
- Bij een nieuwe houding neemt hij eerst een kleine aanloop, knippert hij en deinen hoed en veer na.

### Natuurlijk bewegen (`beweging`, sinds 25 december 2026)

Zet `"beweging": {...}` in een `onkel`-laag. `beweging.py` rekent dan voor elk beeldje de houding uit, met veren in plaats van sprongen van houding naar houding: voeten blijven staan of zetten echte stappen, het gewicht verplaatst, hij ademt, maakt gebaren op de woorden en kijkt naar wie er praat. Je geeft alleen doelen op:

- `houding`: tijdlijn `[[t, {...}], ...]` zoals altijd. Extra in een houding: `eigen_armen` (eigen armen houden tijdens het lopen) en `vaart` (sneller of trager van houding wisselen).
- `zaad` (elk figuur een eigen getal, dan beweegt niemand gelijk), `pas` (seconden per stap), `aandacht` `[[t, x of null], ...]` (waar hij naar kijkt).
- `acties` `[[t, naam, grootte], ...]`: `knik`, `schud`, `lach`, `hop`, `klap`, `kauw`, `buk`.
- `wereld`: verschuiving van de grond, voor een camera die met wandelaars meeloopt (zie scene 1 in `extra/familie-kerst-2026/bouw.py`).

Getallen op een tijdlijn mogen ook `{"lijn": [[t, waarde], ...]}` zijn: vloeiend, zonder doorschieten. `vast` mag een lijst zijn, met per ding `van`, `tot` en `achter`; dingen op het hoofd kantelen mee. Reken op bijna een nieuwe tekening per figuur per beeldje: het renderen duurt een stuk langer dan zonder `beweging`.

### Figuren die elkaar aanraken (`groep`, sinds 26 december 2026)

De laag `"soort": "groep"` zet een paar figuren en dingen samen in één echte 3D-ruimte (meters: x naar rechts, y naar de kijker, z omhoog) met één camera. Ze kunnen dan naast iemand knielen, een helm afnemen, iemand omdraaien of een deken over iemand trekken: per beeldpunt staat voorop wat het dichtst bij de camera is. Alle velden staan bovenaan `groep.py`; een volledig voorbeeld is `extra/pisteongeval-2026/bouw.py`.

- `raak`: `[[van, tot, "L", {"lid": "skier", "punt": [x, y, z]}], ...]` laat een hand een punt op een ander lid volgen, ook als dat beweegt.
  Op een liggend lid legt de hand zich vanzelf plat bovenop. `"wijst": [x, y, z]` zegt welke kant de hand op wijst (bijvoorbeeld om een ski heen); `{"plek": [x, y, z], "wijst": [...]}` zet de pols gewoon ergens in de ruimte. L en R zijn altijd de **pols**; het midden van de want zit ongeveer 0,1 m verder.
- `draagt`: `[[van, tot, "L", {"rx": -12, "rz": 158}], ...]`: hij heeft zijn telefoon in die hand. De telefoon zit dan vast aan de want en kan er nooit naast zweven. Leg hem pas als los ding (`telefoon`) neer op het moment dat de hand op die plek is.
- Waar iets vlak voor iets anders komt, valt vanzelf een zachte schaduw. Zo zie je dat een hand of een ding ergens op rust.
- Kijk elk beeld waarin hij iets aanraakt van dichtbij na: hand niet in een lichaam, geen vinger door een ding, bretellen heel, en geen voorwerp dat meebeweegt zonder hand.
- `lig`: iemand ligt op zijn rug; `rol` draait hem op zijn zij.
- `alleen`: teken maar een deel van een figuur, bijvoorbeeld alleen de helm of een losse ski.
- Figuren: `skier` (helm af te zetten), `redder` en alle bekende. Dingen (`"uitrusting": "ding"`): `deken`, `telefoon`, `akja` (reddingsslee), `kruk`.
- Reken op ongeveer 45 tekeningen per minuut per kern. Render scènes naast elkaar met `--werkers 1`.

### Skiën op een echte piste (`skien` en `piste`, sinds 26 december 2026)

Gebruik dit voor elke scène waarin iemand skiet. Schuif geen figuur meer met `"x": {"lijn": ...}` over een plaatje van een piste.

```json
{"formaat": "reel", "duur": 6, "stijl": "jaren50", "vloeiend": true, "maat": false, "lagen": [
  {"soort": "groep", "piste": {"zaad": 1},
   "camera": {"volg": "onkel", "kant": "voor", "afstand": 6, "hoog": 2.2, "hoogte": 5.6},
   "leden": {"onkel": {"uitrusting": "ski", "skien": {"van": [0, 0], "snelheid": 6.4, "bocht": 1.5, "hoek": 43, "stop": 4}}}}]}
```

- `skien` (`skien.py`) rekent de bochten na: leunen, kanten, door de knieën, stokinzet, een sneeuwwolk in elke bocht en sporen in de sneeuw. `stop` = remmen met een grote wolk.
- Langlaufen (`langlaufen.py`, 28 december 2026): zet `"stijl": "klassiek"`, `"dubbel"` (met twee stokken duwen) of `"skating"` in `skien`, met `snelheid` (0 = hij staat stil) en `pas`. Gebruik een bijna vlakke piste (`"helling": .03, "lift": false`) en `"helm": 0, "hoedaan": 1, "bril": null` in `gezicht`, dan heeft hij zijn hoed op. Poorten: `"dingen": [["poort_ziel", 40, 0]]` (of `poort_start`) met `"vrij": 2`. Andere lopers: uitrusting `resi`, `loper_rood`, `loper_blauw`. Voorbeeld: `extra/ramsau-verhaal-2026/`.
- `piste` (`piste.py`) maakt de besneeuwde helling met ribbels, bos, palen, borden en een stoeltjeslift. Een ander `zaad` geeft een andere piste; `helling`, `breedte`, `kronkel` en `bos` veranderen het karakter.
- `camera`: `"kant": "voor"` skiet hij naar de kijker toe, `"achter"` kijkt mee het dal in. Kies per scène een andere kant.
- Laat een tweede skiër ongeveer 4,5 meter hoger beginnen met een andere `fase`, zodat ze niet door elkaar skiën.
- Standaard staan er geen pisteborden. `"bord": "blauw"`, `"rood"` of `"zwart"` zet borden met een vast nummer (3, 7 en 9) neer: gebruik dat alleen als het bij de echte piste klopt, of maak een ander nummer met `decors3d/skipiste.py`.
- Voorbeeld met drie shots: `../extra/ski-proef-2026/bouw.py`. Nieuwe dingen langs de piste: `decors3d/skipiste.py`.
- Bekijk per scène minstens zes beelden: gezicht vrij, armen gebogen, geen boom vlak voor de camera.

**Skitechniek sinds 27 december 2026** (vergeleken met een echte skileraar): tussen twee bochten staat hij lang, in de bocht schuift de heup naar binnen, strekt het buitenbeen en blijft het bovenlijf rechtop; handen breed voor het lijf. Neem bochten van 1.1 tot 1.5 seconde; korter dan 1 seconde oogt gehaast. `"sprong": t` geeft een aanloop met inzakken en afzetten, gebruik daarna `los` en `dan`. Controleer elke nieuwe instelling eerst met `ski_proef.py`.

### Vallen, vliegen en rollen (`dan`, `stuif`, `wit`)

Voor grappige valpartijen, zonder verwondingen. Voorbeeld met zeven scènes: `../extra/skiblunders-2026/bouw.py`.

- `skien.los` = tijd waarop hij de controle verliest. Vanaf daar bepaalt `dan` waar hij is: `{"van": t, "x", "y", "z" (boven de sneeuw) of "zvast" (vaste hoogte), "rx", "ry", "rz", "spil", "houding": [[t, {...}], ...]}`. Positieve `rx` = voorover. Laat de eerste waarden precies aansluiten op de rit; `Rit.op(t)` in het voorbeeld geeft ze.
- `stuif` in de laag: sneeuw die op een moment opspat, los op een `plek` of met `volg` achter iemand aan. `"wolk_over": true` laat de wolk ook voor de figuur langs gaan.
- `wit` bij een lid (0..1) plakt sneeuw op hem, tot hij een sneeuwpop is.
- `piste.schans` maakt een springschans (wie erachter zit, is niet te zien), `piste.plas` smeltwater met kringen.
- Losse dingen (`"uitrusting": "ding"`): `ski` en `bal` (sneeuwbal met straal 1, groeit met `maat`).
- Camera: `tril` = uit de hand gefilmd, `schok` = klap op een moment.
- Gewicht (`val.py`), in `dan`: `slap` (0..1 of een lijn) laat handen, voeten, romp en hoofd aan veren meezwiepen en deukt het lijf in bij een klap; `paniek` (0..1 of een lijn) laat hem wieken en trappelen. `zspil` = hoogte van het draaipunt zelf, met `val.steunhoogte(rx, ry)` ligt hij precies op de sneeuw.
- `val.py` buigt elke arm die opzij of omhoog wijst sterk en legt hem voor de borst. Haal dat er niet uit.
- Opbouw van een grap: aanloop, even hangen, klap, reactie. Na de klap binnen een seconde weer iets laten bewegen.
- Geluid bij klappen (`klapgeluid.py`, zelf uitgerekend): `spoor([[t, naam, sterkte, duur], ...], lengte)`.
- `piste.vrij` = zoveel meter voor de camera staan geen bomen. `stuif` met `"water": true` spat turquoise water op.
- De armen zwaaien bij een val: controleer extra dat geen enkel beeld een gestrekte arm schuin omhoog heeft.

### Onkel in een echt filmpje (`echt/`, sinds 27 december 2026)

Onkel in een eigen telefoonopname zetten, met schaduw, spoor en juiste schaal: zie `echt/README.md`.

### Vuurwerk en avondfeest (`vuurwerk`, `helder`, sinds 31 december 2026)

- `"vuurwerk": [[4.2, .5, .2, .16, "rond"], [6, .5, .2, .4, "tekst:2027"]]`: tijd van de knal, plek, grootte en soort (`rond`, `dubbel`, `wilg`, `hart` of `tekst:...`). Een zesde waarde `[x, y]` is de plek waar de pijl vertrekt. Het licht valt ook op de sneeuw.
- `"helder": true` bij een `ding`: het houdt zijn kleuren in een nachtscene.
- Decor `silvesterstube` en dingen als `sektfles`, `klok` met `wijzer_groot` en `wijzer_klein`, `feesthoedje`, `vuurpot`: `decors3d/silvester.py`. Voorbeeld: `extra/oudejaar-2026/`.

### Leesbaarheid en geluid (alle filmpjes)

- `"vloeiend": true` (staat vanzelf aan bij `"regie": "auto"`, uit te zetten met false): 24 in plaats van 12 tekeningen per
  seconde, romp, hoofd en handen bewegen na elkaar en in een boog, de camera glijdt langzaam verder, en een bord met `touw`
  zakt naar beneden, schommelt uit en gaat weer omhoog. Rustige beelden worden tussen twee tekeningen in
  berekend (bijna de helft minder tekeningen); `"tussenbeelden": false` zet dat uit.
- Mond op de echte klanken: geef bij `stem` ook `"woorden"` mee, een lijst of json-bestand met [[begin, duur, "woord"], ...].
  Zonder `woorden` volgt de mond het volume, zoals eerst. De Steirische stem met gevoel staat in `stem.py`, uitleg in `STEM.md`.
- Met `vloeiend` en `woorden` samen zet hij vanzelf kracht bij de langste woorden: een knikje, wenkbrauwen, veer en een kleine
  handbeweging. De armen blijven daarbij altijd laag en gebogen.
- Bij `vloeiend` zweeft het oude-filmbeeld zacht (`rustig` in `teken.oude_film`). Zonder dat versprong het hele beeld 12 keer per
  seconde een beeldpunt, en dat zag eruit als haperen.
- `"vloeiend": "licht"`: rustige beweging vloeiend, snelle beweging op 12 tekeningen per seconde. Vraagt minder tekeningen dan `false`
  (245 tegen 286 voor 24 s) en is dus de goede keuze voor de dagelijkse films.
- Op de maat (alleen bij `jaren50`): Onkel veert op de tellen van het eerste bestand in `geluid`. Zit daar al stem in gemengd, geef dan het lied zelf als
  `"maat": "lied.mp3"`. `"maat": false` zet het uit. Is de maat niet duidelijk, dan veert hij zoals eerst. Meten: `python maatslag.py lied.mp3`.
- Levend decor (alleen bij `jaren50`): rook bij `berghut_buiten` en `bergdorp`, vuur in `berghut_kachel` en buiten een ademwolkje na elk stuk zin. De grote bomen in `bergdorp`, `loipe` en `piste` wiegen in de wind.
  Code en plekken staan in `leefdecor.py`; `"leefdecor": false` zet het uit.
- `"houding": "auto"` bij Onkel: per zin een houding die past bij het gevoel. Zet bij elke `stem` een `"gevoel"` of de Duitse
  `"tekst"`. De lijst staat in `BIJ_GEVOEL` in `houdingen.py`.
- Mimiek: `kijk` (waar hij heen kijkt, de ogen gaan voor het hoofd uit), `frons` (1 streng, -1 bezorgd), `knip` .5 = ogen half dicht.
  Hij knippert vanzelf en kijkt na een seconde weer naar de kijker.
- Losse dingen (pint, boom, bord eten) krijgen hetzelfde licht als Onkel; `"belicht": false` zet dat uit.
- `"geluiden": true` legt zelfgemaakte omgevingsgeluiden zacht onder de stem: wind buiten, knapperend vuur binnen, de sneeuwvlaag en
  het tikken van een bord. Een getal zoals .5 maakt ze zachter. Staat standaard uit.
- `python rapport.py film.json logboek.jsonl` meet na afloop tempo, melodie, pauzes, houdingen, knipperen en veilige armen en
  geeft tips voor de volgende film.
- Meerdere decors in één film: `"decors": [{"van": 0, "naam": "bergtop"}, {"van": 11, "naam": "berghut_kachel"}]`. Een vlaag
  stuifsneeuw waait het ene decor weg en het andere binnen. Elk decor krijgt zijn eigen licht; zon, sneeuw en voorgrond
  verdwijnen binnen. `"alleen": ["bergtop"]` bij een laag laat hem alleen in dat decor zien.
- Weer: `"weerbeeld": true` bij een film met een weerkaart (`kaart` met `pins` en `licht`). Het beeld volgt de plaats die oplicht: een bui zo dicht als de cm
  op het bord, zonlicht zonder vlokken bij `zon`/`zonwolk`, regen, en een rillende Onkel bij de koudste plaats (-8 of kouder). Zie `weerbeeld.py`.
- Rond: `"rondje": true` bij een film met een vraag als titel. In de laatste halve seconde waait het slotbeeld weg en staat het eerste beeld er weer,
  zodat een film die opnieuw begint geen harde overgang heeft.
- Een vast maatje: `"maatje": "auto"`. Een alpenkauw met een geruit halsdoekje landt halverwege op Onkels hoed en haalt een streek uit
  (`veer`, `napraten`, `dans` of `dutje`, te kiezen in plaats van `auto`). Onkels hoed wiebelt mee, de veer buigt en hij kijkt even omhoog.
  Bij "Tschüss" zit de vogel er weer en maakt hij een buiging. Hij vraagt `woorden` bij de stem en slaat films over gevaar of ongevallen, de
  weerkaart, clipjes en te lage borden over. Spelen: `maatje.py`. De 397 tekeningen staan klaar in `beelden/vogel`; alleen als de vogel zelf
  verandert maak je ze opnieuw met `python vogel_teken.py` (bewegingen in `vogel_acts.py`, figuur in `onkel3d_model/vogel.py`).
- Meteen beginnen: `"titel": {"vorm": "vraag", "tekst": "Een skihotel uit 1507?"}`. Onkel staat er vanaf het eerste beeld, met een korte
  vraag groot op een rood bord (hooguit 34 tekens; dat is ook de omslag). Na `duur` seconden (standaard 3) gaat het bord omhoog en komt het
  gewone bord. Dit kost geen tijd vooraf: laat de eerste zin op .35 beginnen.
- `"plekken": "auto"` kiest die decors zelf: bij elk bord een plek die past bij de tekst (lift = dalstation, afdaling = piste,
  eten = binnen in de hut, sauna = bij de kachel). De film begint en eindigt op de plek uit `achtergrond`. Zelf kiezen kan ook, per
  bord: `"plekken": [null, "piste", null, "berghut_kachel", null]`. Woorden toevoegen: `plekken.py`.
- `melodie.py` maakt de zinsmelodie levendiger bij een blije zin en rustiger bij een gezellige. Zonder het pakket
  `praat-parselmouth` blijft het geluid zoals het is.
- `"regie": "auto"` (naast `"stijl": "jaren50"`) vult zelf het licht en de camerawissels in: afwisselend dichtbij en totaal,
  op het moment dat er een nieuw bord of een nieuwe zin komt. Met een kaart in beeld, bij brede gebaren, als Onkel loopt of
  iets vasthoudt blijft de camera staan. Een eigen `licht` of `shots` in het bestand gaat altijd voor.
- Een `ondertitel` kan ook naast Onkel staan: `x` = midden, `breedte` en `regels` (standaard 2). Voor het weerbericht met kaart:
  Onkel `x` .23, `y` .95, `hoogte` .46 en de ondertitel `x` .655, `y` .74, `breedte` .43, `regels` 4, `grootte` .055.

- Een lange ondertitel wordt vanzelf in stukken van hooguit twee regels na elkaar getoond, verdeeld over `van`..`tot`.
  Er wordt bij voorkeur na een leesteken gesplitst. In staand formaat komt de tekst nooit lager dan `y` .80, ook als er
  .95 staat (daaronder zitten de knoppen van Instagram). `"vrij": true` zet die grens uit.
- De beelden worden met meerdere processen tegelijk gemonteerd (aantal kernen min 1, hooguit 6). Het resultaat is gelijk.

- `ondertitel`: laat `y` weg. De tekst staat dan boven de knoppen en het bijschrift van Instagram (onderste 320 van de 1920 beeldpunten). Regels worden gelijk verdeeld. Geef liever twee korte ondertitels na elkaar dan een van drie regels.
- Het geluid gaat naar -15 LUFS. Anders: `"luidheid": -14`.

Stemmen en muziek zitten niet in deze map. Voor filmpjes gelden de afspraken uit `../CLAUDE.md`: Onkel spreekt
Oostenrijks Duits met Nederlandse ondertitels, en elk filmpje eindigt op "Tschüss!".

## Wat staat waar

- `maak.py`: leest het json-bestand, laat Onkel tekenen en zet alles in elkaar.
- `onkel_teken.py`: rendert Onkel met Blender. `onkel3d_model/` bouwt de figuur: skelet, kleren, ski's en skipak.
- `schilder.py`: maakt van een 3D-weergave een tekening met inktlijn en verfvlakken. `teken.py`: borden, letters en filmlook.
- `houdingen.py`: de houdingen en de overgangen daartussen.
- `beelden/`: geschilderde decors, losse dingen en de kraai.
- Twee versies van de stem vergelijken: `python stemproef.py <tts-python> voorbeelden/verhaal-wolf.json nieuw.wav` spreekt een rij zinnen in zonder muziek.
