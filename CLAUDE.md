# De Ski-Schnitzel: afspraken voor filmpjes

Deze regels gelden voor elke sessie die in deze repository aan filmpjes werkt.

## Onkel Wiener

- Taal: Onkel Wiener spreekt Oostenrijks Duits, met Nederlandse ondertitels. Geen Nederlandse stem.
- Elk filmpje eindigt op "Tschüss!". `ow_film.maak` weigert een filmpje waarvan de laatste zin dat niet bevat.
- Stem: `de-AT-JonasNeural` via `onkel-wiener/tts.py` (edge-tts, rate +4%, volume +10%). Gebruik `ow_film.spreek`; die levert ook de woordtijden die de mondanimatie nodig heeft.
- Animatie: gebruik de klasse `Onkel` uit `onkel-wiener/onkel.py` (lipsync op woordtijden, knipperen, hoofdkanteling, veer). Teken het karakter niet opnieuw in een eigen script.
- Renderen: `onkel-wiener/vertelt.py` voor filmpjes met foto of bergpaneel, `onkel-wiener/weerbericht.py` voor het weerbericht. Maak geen aparte renderer of stem per filmpje; breid deze scripts uit als er iets ontbreekt.
- Voorbeelden van hoe een nieuw format wordt opgezet: `onkel_wiener_skiwoord.py` en `onkel_wiener_weer.py`.

## Weer

- Weercijfers komen uit `onkel-wiener/weerbronnen.py` (Open-Meteo, MET Norway en GeoSphere Austria, mediaan per gebied). Verzin nooit weercijfers; lukt het ophalen niet, dan komt er geen filmpje.
- Leid sneeuw of zon niet af uit een weercode van één bron.

## Dagelijkse weerfilmpjes

- `klaar/weer-vandaag.mp4` en `klaar/weer-morgen.mp4` worden elke ochtend ververst op de branch `claude/festive-dirac-556eeg`. `klaar/overzicht.json` bevat per filmpje de vaste link, de gebieden, de gesproken tekst en het bijschrift.
- Staat er bij een filmpje `fouten` of ontbreekt het bestand, post het dan niet.
