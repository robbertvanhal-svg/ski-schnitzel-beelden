# Bronnen waar Onkel Wiener van leert

Per bron: wat we eruit halen en waar het in de code zit. We gebruiken alleen kennis, geen beeld, stem of muziek van anderen.

## Beweging en muziek
- Mark Mayerson, "Bar sheets and metronomes" (mayersononanimation.blogspot.com, 2006). Eerst de maat vastleggen, dan de beweging; studio's werkten met vaste tellen van 8, 10 of 12 beelden. → `maatslag.py`: Onkel veert op de maat van het lied.
- Daniel Ellis, "Beat Tracking by Dynamic Programming" (2007). De rekenmethode achter `maatslag.py`.

## Acteren
- Animation Mentor, "Top 10 advanced performance tips". Het gevoel bepaalt de houding, niet elk los woord; weinig hoofdhoudingen met kleine gebaren erin; een korte stilte voor een reactie. → `uit_gevoel` en `nadruk` in `houdingen.py`.
- CG Channel, "10 subtle tricks to improve your character animation" (2024). Lippen bij m, b en p een paar beelden dicht, oogsprongetjes, niet elk accent even ver. → `klanken.py`, `leven`.
- Salla Oona, scriptie over getekende effecten (Theseus, 2017). Rook begint snel en remt af, stoom verdwijnt meteen, vuur nooit twee keer gelijk. → `leefdecor.py`.
- NVIDIA GPU Gems 3, hoofdstuk 16 (developer.nvidia.com), over planten in de wind: eerst buigt de stam als geheel, hoe hoger hoe meer; daar overheen bewegen de takken klein en op een ander moment, met snelheden die niet samenvallen (0,375 en 0,793 keer per seconde). → `bomen` in `leefdecor.py`.
- Raymond Schlitter, "Pixelblog 33, wind effects" (slynyrd.com, 2021). Takken gaan na elkaar, niet allemaal tegelijk. → de wind komt van links en de tweede boom volgt later.
- School of Motion, "Follow through": een los onderdeel volgt later en beweegt nog door als het lijf al stilstaat. Er staan geen getallen bij; de veerkracht is zelf
  uitgeprobeerd. → `hoedveer` in `houdingen.py`: de veer op zijn hoed wordt meegesleept, zwiept door en deint uit.

## Stem en gevoel
- Trouvain en Möbius, Universiteit van het Saarland (2018), over pauzes bij voorlezen. Mensen rusten aan het eind van een zin ongeveer 0,8 s en binnen een zin 0,3 s; computerstemmen vaak te kort. Kleine proef: zes sprekers, één verhaal. → de rust per gevoel in `stem.py` is langer, maar korter dan bij een voorlezer, omdat een reel vlot moet blijven.
- Schröder (2001) en Burkhardt over gevoel in Duitse computerstemmen. → `GEVOEL` in `stem.py`, doelen in `melodie.py` en `rapport.py`.

## Steirisch
- Zie de lijst onder aan `STEM.md` (Haiding, Eiselt, Steiermark TV en andere).
- Steiermark Tourismus over de Steirische taal: in de Obersteiermark ligt een dialectgrens, dus het Ennstal klinkt anders dan Feldbach.
- INTERSPORT Rent, dialectwoordenboek voor skiërs: Brettln (ski's), wedln (bochtjes maken), pomale (rustig aan), zach (zwaar). Algemeen Oostenrijks, niet speciaal Steirisch.

- Österreichische Akademie der Wissenschaften, "Die Hürden des steirischen Dialekts": aufi, owi, umi, schiach en "schau ma mal" (meestal nee). → `STEM.md`, `stem.py`.
- "Stoasteirisch für Anfänger" (daskappel.at): woordenlijst uit de Zuid-Steiermark, met onder meer Sunseiti, aufgloandi Ebn en Hudriwudri. → `STEM.md`.
- "Der steirische Dialekt" (woutl.at): woorden uit het Mürztal, zoals Spotzn (spierpijn) en kamout (gezellig). → `STEM.md`.
- Weber, "Beiträge zu einer Dialektgeographie der nordwestlichen Steiermark" (1969): het enige stuk dat echt over het bovenste Ennstal gaat. Vooral boerenwoorden, niets over sneeuw.
- "Steirisch für Anfänger" (YouTube, KlangKraft by Johannes): alleen losse woorden van het schoolbord in beeld, zoals gmiatli, hudln en Potschn. Geen tekst of klank van het lied. → `STEM.md`.
- Nog te lezen: Unger en Khull, "Steirischer Wortschatz" (archive.org), een oud woordenboek. Het opende hier maar voor een klein deel.

## Korte video's
- SocialPilot over het Reels-algoritme (2026), met Adam Mosseri van Instagram als bron: kijktijd, likes en doorsturen tellen het zwaarst. De rest van die pagina is mening van de schrijver. → eerste zin meteen met nieuws, in `leesproef.py`.
- Instagram zelf, via Social Media Today (augustus 2026): de eerste paar seconden beslissen; knip alles weg wat het begin vertraagt en kijk naar het aantal mensen dat wegveegt.
- Emplifi, 10.110 reels op Facebook: spraak in de eerste drie seconden gaf bijna 25% meer kijkers na tien seconden, een mens in beeld ongeveer 10%. Gemeten op Facebook, niet op Instagram.
  → `"titel": {"vorm": "band"}`: Onkel is er vanaf het eerste beeld en begint meteen te praten.
- Theune, Meijs, Heylen en Ordelman, "Generating Expressive Speech for Storytelling Applications" (IEEE, 2006): gemeten bij echte vertellers. Nadruk is ongeveer 40 Hz hoger en 2 dB harder, vertellen gaat langzamer dan nieuws lezen, en voor een verrassing valt ruim een seconde stilte. Klinkers te veel rekken vonden luisteraars overdreven. Gebruikt in `voordracht.py`, voorzichtiger dan in het onderzoek.
