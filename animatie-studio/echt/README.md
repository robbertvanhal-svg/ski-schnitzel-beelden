# Onkel Wiener in een echt filmpje

Eerste keer gebruikt op 27 december 2026: Onkel skiet onder een echte skilift door. De bronopname staat niet in deze (openbare) repo.
De instellingen (route, sprong, zoom, tijden) staan in `echt.py` zelf en horen bij dat ene filmpje. Voor een nieuwe opname pas je die aan.

Werkmap = map met `bron.mp4`, de beelden en `tts/`; geef die mee als `ECHT_MAP` of start vanuit die map.

1. `sfm.py`, `sfm2.py`: cameraposities uit losse beelden (pycolmap). Rijdt de camera recht vooruit, dan is `init_max_forward_motion=1.0` nodig.
2. `volg.py`: camera voor elk beeld (30 per seconde) -> `cam.npz`.
3. `grond.py`: hoogtekaart van de sneeuw in meters -> `grond.npz`.
4. `jodel.py`, `jodel_t.py`: jodel uit losse klanken van Onkels eigen stem, met mondstanden en tijden.
5. `geluid.py`: jodel, skigeluid, wind en "Tschüss!" -> `ruw.wav`; daarna met `loudnorm` naar `geluid.wav` (ongeveer -15 LUFS).
6. `echt.py`: `python echt.py still 3 9.9` voor losse beelden, `python echt.py uit.mp4` voor de film.

Let op:
- Luister eerst of er in het originele geluid mensen praten. Zo ja: gebruik het niet, maar maak eigen geluid.
- Houd de route vrij van bomen en laat hem groot genoeg in beeld komen: zoom in als hij ver weg is, sprong dicht bij de camera.
- Zwaaien met gebogen elleboog, hand naast het hoofd. Bekijk de beelden rond de sprong een voor een.
- Extra pakketten: `pycolmap`, `opencv-python-headless`, `pyworld`, `soundfile`, `scipy`.
- `Helling.schuin` is negatief als het omlaag gaat, net als in `piste.py`. Met het verkeerde teken wijzen de skipunten omhoog en lijkt hij te waterskiën. Meet altijd de hoogte van punt, voet en achterkant boven de sneeuw: hooguit ongeveer 15 cm verschil.

# Naast een echte skiër (`naast.py`)

Voor een opname waarin de telefoon achter iemand aan skiet (27 december 2026). Onkel sluit van achter de camera aan en skiet in hetzelfde ritme mee.

1. Beelden: `b/0001.jpg…` op 30 en `b60/` op 60 per seconde. `naast_meten/rot.py`: draaiing van de telefoon, met de bergen als houvast. `pose.py`: waar de skiër is.
2. `geo.py`: afstand van de skiër uit zijn lengte in beeld; `vaart.py`: snelheid uit de sneeuw vlak voor de camera; `pad.py`: camera, lijn van de skiër en hoogte van de sneeuw -> `scene.npz`. De hoek van de telefoon in het eerste beeld (22,5 graden omlaag) staat in `geo.py` en is per opname anders.
3. `naast.py still 2 8 14` voor losse beelden. `naast_meten/meet.py` drukt per tel plek in beeld, snelheid, leunen en hoogte boven de sneeuw af.
4. `naast_meten/regels.py` en `naast_geluid.py`: stem, juchzer, ski's en wind. Dan `naast.py uit.mp4`.

- `skien.py` kan sinds nu een gemeten lijn volgen: `"pad": [[t, x, y], ...]`.
- Niet laten zwaaien als hij van achteren te zien is: de arm lijkt dan gestrekt.
- Beelden van herkenbare mensen, en zeker van kinderen, komen nooit in deze openbare repo.
