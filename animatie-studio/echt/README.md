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
